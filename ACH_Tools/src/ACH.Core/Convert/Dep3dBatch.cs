using System.Collections.Concurrent;
using System.Text;
using ACH.Core.Mlod;
using ACH.Core.Odol;

namespace ACH.Core.Convert;

public sealed class Dep3dBatchOptions
{
    public ConvertOptions Convert = new();
    /// <summary>Output folder; null = next to the source.</summary>
    public string Out;
    /// <summary>File name suffix; null = "_mlod" next to the source, "" with <see cref="Out"/>.</summary>
    public string Suffix;
    public bool Recursive, Force, Rvmat;
    public int Jobs = Environment.ProcessorCount;
}

public sealed record Dep3dJob(string Src, string Dst, string ModelName, string OutDir);

public enum Dep3dStatus { Ok, Skipped, Failed }

public sealed class Dep3dFileResult
{
    public Dep3dJob Job;
    public Dep3dStatus Status;
    public string Message = "";
    public readonly List<string> Lines = [];
    public ConversionResult Result;
}

public sealed class Dep3dSummary
{
    public int Ok, Skipped, Failed;
    public readonly List<string> CfgFiles = [];
    public int Rvmats;
    public TimeSpan Elapsed;
}

/// <summary>Batch ODOL → MLOD conversion shared by the Dep3d CLI and ACH TOOLS.</summary>
public static class Dep3dBatch
{
    public static List<Dep3dJob> Collect(IEnumerable<string> inputs, Dep3dBatchOptions o, Action<string> warn = null)
    {
        var jobs = new List<Dep3dJob>();
        string suffix = o.Suffix ?? (o.Out == null ? "_mlod" : "");
        var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var input in inputs)
        {
            IEnumerable<string> files;
            string root;
            if (File.Exists(input)) { files = [input]; root = Path.GetDirectoryName(input); }
            else if (Directory.Exists(input))
            {
                root = input;
                files = Directory.EnumerateFiles(input, "*.p3d", o.Recursive ? SearchOption.AllDirectories : SearchOption.TopDirectoryOnly)
                    .Where(f => suffix.Length == 0 || !Path.GetFileNameWithoutExtension(f).EndsWith(suffix, StringComparison.OrdinalIgnoreCase))
                    .OrderBy(f => f, StringComparer.OrdinalIgnoreCase);
            }
            else { warn?.Invoke("Не найдено: " + input); continue; }

            foreach (var f in files)
            {
                if (!seen.Add(Path.GetFullPath(f))) continue;
                string name = Path.GetFileNameWithoutExtension(f);
                string outDir = o.Out == null ? Path.GetDirectoryName(f) : Path.Combine(o.Out, Path.GetRelativePath(root, Path.GetDirectoryName(f)));
                jobs.Add(new Dep3dJob(f, Path.GetFullPath(Path.Combine(outDir, name + suffix + ".p3d")), name, Path.GetFullPath(outDir)));
            }
        }
        return jobs;
    }

    public static Dep3dSummary Run(IReadOnlyList<Dep3dJob> jobs, Dep3dBatchOptions o, Action<Dep3dFileResult> onFile, CancellationToken ct = default)
    {
        var sw = System.Diagnostics.Stopwatch.StartNew();
        var sum = new Dep3dSummary();
        var cfgs = new ConcurrentDictionary<string, ConcurrentBag<(string Src, ModelCfgEntry Entry)>>(StringComparer.OrdinalIgnoreCase);
        var rvmats = new ConcurrentDictionary<string, EmbeddedMaterial>(StringComparer.OrdinalIgnoreCase);

        Parallel.ForEach(jobs, new ParallelOptions { MaxDegreeOfParallelism = Math.Max(1, o.Jobs), CancellationToken = ct }, job =>
        {
            var r = new Dep3dFileResult { Job = job };
            try
            {
                if (string.Equals(job.Src, job.Dst, StringComparison.OrdinalIgnoreCase))
                    Skip(r, "результат совпал бы с исходным файлом (задайте суффикс или папку вывода)");
                else if (MlodModel.IsMlod(job.Src)) Skip(r, "уже MLOD");
                else if (!OdolModel.IsOdol(job.Src)) Skip(r, "не p3d (нет сигнатуры ODOL/MLOD)");
                else if (File.Exists(job.Dst) && !o.Force) Skip(r, "результат уже существует (включите перезапись)");
                else
                {
                    var odol = OdolModel.Load(job.Src);
                    var res = ModelConverter.Convert(odol, job.ModelName, o.Convert);
                    Directory.CreateDirectory(job.OutDir);
                    res.Mlod.Save(job.Dst);
                    r.Result = res;
                    r.Status = Dep3dStatus.Ok;
                    r.Message = $"ODOL v{odol.Version}, LOD: {odol.Lods.Length}";
                    foreach (var l in res.Lods) r.Lines.Add(l.ToString());
                    if (res.Cfg != null && !res.Cfg.IsEmpty)
                    {
                        string outName = Path.GetFileNameWithoutExtension(job.Dst);
                        if (!string.Equals(outName, job.ModelName, StringComparison.OrdinalIgnoreCase))
                            res.Cfg.Aliases.Add(ModelCfgBuilder.SafeClass(outName));
                        cfgs.GetOrAdd(job.OutDir, _ => []).Add((job.Src, res.Cfg));
                        var c = res.Cfg;
                        r.Lines.Add($"model.cfg: кости {c.Skeleton?.Bones.Length ?? 0}, секции {c.Sections.Count}, анимации {c.Animations.Count}" +
                                    (c.MatchedAxes + c.GeneratedAxes > 0 ? $" (оси: найдено {c.MatchedAxes}, добавлено {c.GeneratedAxes})" : ""));
                    }
                    if (o.Rvmat)
                        foreach (var l in odol.Lods)
                            foreach (var m in l.Materials)
                                if (m.Name.Length > 0) rvmats.TryAdd(Path.Combine(job.OutDir, "_rvmat", m.Name.TrimStart('\\')), m);
                    foreach (var n in res.Notes) r.Lines.Add("! " + n);
                }
            }
            catch (Exception e)
            {
                r.Status = Dep3dStatus.Failed;
                r.Message = e.Message;
            }
            switch (r.Status)
            {
                case Dep3dStatus.Ok: Interlocked.Increment(ref sum.Ok); break;
                case Dep3dStatus.Skipped: Interlocked.Increment(ref sum.Skipped); break;
                default: Interlocked.Increment(ref sum.Failed); break;
            }
            onFile?.Invoke(r);
        });

        foreach (var (dir, bag) in cfgs)
        {
            var entries = bag.OrderBy(b => b.Src, StringComparer.OrdinalIgnoreCase).Select(b => b.Entry).ToList();
            string path = Path.Combine(dir, "model.cfg");
            if (File.Exists(path) && !File.ReadLines(path).FirstOrDefault("").StartsWith(ModelCfgBuilder.Header))
                path = Path.Combine(dir, "model.dep3d.cfg");
            File.WriteAllText(path, ModelCfgBuilder.Render(entries), new UTF8Encoding(false));
            sum.CfgFiles.Add(path);
        }
        foreach (var (path, m) in rvmats)
        {
            if (File.Exists(path) && !o.Force) continue;
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            File.WriteAllText(path, m.ToRvmat());
            sum.Rvmats++;
        }
        sum.Elapsed = sw.Elapsed;
        return sum;

        static void Skip(Dep3dFileResult r, string why) { r.Status = Dep3dStatus.Skipped; r.Message = why; }
    }
}
