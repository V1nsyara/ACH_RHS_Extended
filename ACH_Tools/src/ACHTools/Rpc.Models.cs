using System.Text.Json;
using ACH.Core;
using ACH.Core.Convert;
using ACH.Core.Geometry;
using ACH.Core.Mlod;
using ACH.Core.Odol;

namespace ACHTools;

internal sealed partial class Rpc
{
    private void RegisterModels()
    {
        On("dep3d.run", async p =>
        {
            var files = List(p, "files");
            if (files.Count == 0) throw new ArgumentException("Нет файлов для конвертации");
            var o = new Dep3dBatchOptions
            {
                Out = Str(p, "out") is { Length: > 0 } outDir ? outDir : null,
                Suffix = Str(p, "suffix", null),
                Force = Bool(p, "force"),
                Rvmat = Bool(p, "rvmat"),
                Recursive = true,
            };
            o.Convert.Weld = Bool(p, "weld", true);
            o.Convert.SharpEdges = Bool(p, "sharp", true);
            o.Convert.CleanShadows = Bool(p, "cleanShadows", true);
            o.Convert.ModelCfg = Bool(p, "modelCfg", true);
            var jobs = Dep3dBatch.Collect(files, o, w => Log("warn", w, "DEP3D"));
            if (jobs.Count == 0) throw new ArgumentException("Нет p3d для обработки");
            Log("info", $"Конвертация: {jobs.Count} файл(ов)", "DEP3D");
            int done = 0;
            var results = new List<object>();
            var sum = await Task.Run(() => Dep3dBatch.Run(jobs, o, r =>
            {
                int d = Interlocked.Increment(ref done);
                Progress("dep3d", d, jobs.Count, Path.GetFileName(r.Job.Src));
                string name = Path.GetFileName(r.Job.Src);
                switch (r.Status)
                {
                    case Dep3dStatus.Ok:
                        Log("ok", $"{name} → {r.Job.Dst}  ({r.Message})", "DEP3D");
                        foreach (var l in r.Lines) Log(l.StartsWith('!') ? "warn" : "info", "   " + l, "DEP3D");
                        break;
                    case Dep3dStatus.Skipped: Log("warn", $"{name}: пропуск — {r.Message}", "DEP3D"); break;
                    default: Log("error", $"{name}: {r.Message}", "DEP3D"); break;
                }
                lock (results) results.Add(new { src = r.Job.Src, dst = r.Job.Dst, status = r.Status.ToString().ToLowerInvariant(), message = r.Message });
            }));
            foreach (var c in sum.CfgFiles) Log("ok", "model.cfg → " + c, "DEP3D");
            if (sum.Rvmats > 0) Log("ok", $"Материалы: {sum.Rvmats} .rvmat в папке _rvmat", "DEP3D");
            Log(sum.Failed > 0 ? "error" : "ok", $"Готово за {sum.Elapsed.TotalSeconds:0.0} с: успешно {sum.Ok}, пропущено {sum.Skipped}, ошибок {sum.Failed}", "DEP3D");
            return new { sum.Ok, sum.Skipped, sum.Failed, cfg = sum.CfgFiles, files = results };
        });

        On("p3d.info", async p =>
        {
            var file = Need(p, "file", "файл p3d");
            return await Task.Run(() => P3dInfo(file));
        });
    }

    private static object P3dInfo(string file)
    {
        if (MlodModel.IsMlod(file))
        {
            var m = MlodModel.Load(file);
            return new
            {
                kind = "MLOD",
                file,
                lods = m.Lods.Select(l => new
                {
                    name = Resolution.Name(l.Resolution),
                    points = l.Points.Count,
                    faces = l.Faces.Count,
                    selections = l.Selections.Count,
                    proxies = l.Selections.Count(s => s.Name.StartsWith("proxy:", StringComparison.OrdinalIgnoreCase)),
                    sections = l.Faces.Select(f => f.Texture + "|" + f.Material).Distinct().Count(),
                    extra = l.SharpEdges.Count > 0 ? $"острые рёбра {l.SharpEdges.Count}" : "",
                }).ToList(),
                mass = m.Lods.FirstOrDefault(l => Resolution.IsGeometry(l.Resolution))?.Mass?.Sum() ?? 0,
                textures = m.Lods.SelectMany(l => l.Faces.Select(f => f.Texture)).Where(t => t.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(t => t).ToList(),
                materials = m.Lods.SelectMany(l => l.Faces.Select(f => f.Material)).Where(t => t.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(t => t).ToList(),
            };
        }
        if (!OdolModel.IsOdol(file)) throw new InvalidDataException("Файл не является p3d (нет сигнатуры ODOL/MLOD)");
        var o = OdolModel.Load(file);
        var I = o.Info;
        return new
        {
            kind = $"ODOL v{o.Version}",
            file,
            lods = o.Lods.Select(l => new
            {
                name = Resolution.Name(l.Resolution),
                points = l.VertexCount,
                faces = l.Faces.Length,
                selections = l.NamedSelections.Length,
                proxies = l.Proxies.Length,
                sections = l.Sections.Length,
                extra = l.NamedSelections.Count(n => n.IsSectional) is var s and > 0 ? $"секционных {s}" : "",
            }).ToList(),
            mass = I.Mass,
            centerOfMass = (I.CenterOfMass + I.BoundingCenter).ToString(),
            autoCenter = I.AutoCenter,
            skeleton = I.Skeleton.Bones.Length > 0 ? $"{I.Skeleton.Name} · {I.Skeleton.Bones.Length} костей" : "",
            animations = o.Animations?.Anims.Length ?? 0,
            propertyClass = I.PropertyClass,
            textures = o.Lods.SelectMany(l => l.Textures).Where(t => t.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(t => t).ToList(),
            materials = o.Lods.SelectMany(l => l.Materials.Select(x => x.Name)).Where(t => t.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(t => t).ToList(),
            warnings = o.Warnings,
        };
    }
}
