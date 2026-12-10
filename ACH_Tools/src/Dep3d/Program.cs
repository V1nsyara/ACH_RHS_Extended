using System.Collections.Concurrent;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using ACH.Core;
using ACH.Core.Convert;
using ACH.Core.Mlod;
using ACH.Core.Odol;

namespace Dep3d;

internal static class Program
{
    private sealed class Options
    {
        public readonly List<string> Inputs = [];
        public string Out;
        public string Suffix;
        public bool Recursive, Force, Info, Rvmat;
        public bool? Pause;
        public int Jobs = Environment.ProcessorCount;
        public readonly ConvertOptions Convert = new();
    }


    private static readonly object ConsoleLock = new();

    [STAThread]
    private static int Main(string[] args)
    {
        try { Console.OutputEncoding = Encoding.UTF8; } catch { }
        var o = new Options();
        int code;
        try
        {
            if (!ParseArgs(args, o)) return 2;
            if (o.Inputs.Count == 0 && !PickFiles(o)) { Usage(); return Finish(o, 0); }
            code = o.Info ? RunInfo(o) : RunConvert(o);
        }
        catch (Exception e)
        {
            Console.Error.WriteLine("Ошибка: " + e.Message);
            code = 1;
        }
        return Finish(o, code);
    }

    private static int Finish(Options o, int code)
    {
        if (o.Pause ?? LaunchedFromExplorer())
        {
            Console.WriteLine();
            Console.WriteLine("Нажмите любую клавишу…");
            try { Console.ReadKey(true); } catch { }
        }
        return code;
    }

    [DllImport("kernel32.dll")]
    private static extern uint GetConsoleProcessList(uint[] list, uint count);

    private static bool LaunchedFromExplorer()
    {
        try { return GetConsoleProcessList(new uint[4], 4) <= 1; } catch { return false; }
    }

    private static void Usage()
    {
        Console.WriteLine($"""
            Dep3d {typeof(Program).Assembly.GetName().Version?.ToString(3)} — ODOL (бинаризованный p3d) → MLOD + model.cfg

            Использование:
              Dep3d.exe                              окно выбора файлов
              Dep3d.exe модель.p3d [...]             → модель_mlod.p3d рядом + model.cfg
              Dep3d.exe папка [папка_вывода]         все p3d папки (как в старой версии)
              Можно просто перетащить файлы/папки на Dep3d.exe.

            Параметры:
              -o, --out <папка>    куда сохранять (по умолчанию рядом с исходником)
              -s, --suffix <текст> суффикс имени (по умолчанию "_mlod"; при -o — без суффикса)
              -r, --recursive      обходить подпапки (с -o структура папок сохраняется)
              -f, --force          перезаписывать существующие файлы
              -j, --jobs <n>       сколько моделей обрабатывать параллельно (по умолчанию {Environment.ProcessorCount})
                  --no-weld        не сшивать вершины (точка MLOD = вершина ODOL, как в старой версии)
                  --no-sharp       не восстанавливать острые рёбра (#SharpEdges#)
                  --keep-shadows   не чистить теневые LOD'ы от вырожденных граней Binarize
                  --no-modelcfg    не создавать model.cfg
                  --rvmat          выгрузить встроенные материалы в .rvmat (папка _rvmat)
                  --info           только показать сведения о моделях
                  --pause / --no-pause  ждать клавишу в конце
            """);
    }

    private static bool ParseArgs(string[] args, Options o)
    {
        for (int i = 0; i < args.Length; i++)
        {
            string a = args[i];
            string Next()
            {
                if (i + 1 >= args.Length) throw new ArgumentException($"после {a} нужно значение");
                return args[++i];
            }
            switch (a.ToLowerInvariant())
            {
                case "-h" or "--help" or "/?" or "-?": Usage(); return false;
                case "-o" or "--out": o.Out = Path.GetFullPath(Next()); break;
                case "-s" or "--suffix": o.Suffix = Next(); break;
                case "-r" or "--recursive": o.Recursive = true; break;
                case "-f" or "--force": o.Force = true; break;
                case "-j" or "--jobs": o.Jobs = Math.Max(1, int.Parse(Next())); break;
                case "--no-weld": o.Convert.Weld = false; break;
                case "--no-sharp": o.Convert.SharpEdges = false; break;
                case "--keep-shadows": o.Convert.CleanShadows = false; break;
                case "--no-modelcfg": o.Convert.ModelCfg = false; break;
                case "--rvmat": o.Rvmat = true; break;
                case "--info": o.Info = true; break;
                case "--pause": o.Pause = true; break;
                case "--no-pause": o.Pause = false; break;
                default:
                    if (a.StartsWith('-') && !File.Exists(a) && !Directory.Exists(a)) throw new ArgumentException($"неизвестный параметр {a}");
                    o.Inputs.Add(Path.GetFullPath(a.Trim('"')));
                    break;
            }
        }
        // compatibility with P3DDebinarizer: "inputFolder outputFolder"
        if (o.Out == null && o.Inputs.Count == 2 && Directory.Exists(o.Inputs[0]) && !File.Exists(o.Inputs[1]) &&
            !o.Inputs[1].EndsWith(".p3d", StringComparison.OrdinalIgnoreCase))
        {
            o.Out = o.Inputs[1];
            o.Inputs.RemoveAt(1);
        }
        return true;
    }

    private static bool PickFiles(Options o)
    {
        using var d = new OpenFileDialog
        {
            Filter = "Модели Arma (*.p3d)|*.p3d|Все файлы|*.*",
            Multiselect = true,
            Title = "Dep3d — выберите бинаризованные p3d",
        };
        if (d.ShowDialog() != DialogResult.OK) return false;
        o.Inputs.AddRange(d.FileNames);
        o.Pause ??= true;
        return true;
    }

    private static Dep3dBatchOptions BatchOptions(Options o) => new()
    {
        Convert = o.Convert,
        Out = o.Out,
        Suffix = o.Suffix,
        Recursive = o.Recursive,
        Force = o.Force,
        Rvmat = o.Rvmat,
        Jobs = o.Jobs,
    };

    // ---------------------------------------------------------------- convert

    private static int RunConvert(Options o)
    {
        var bo = BatchOptions(o);
        var jobs = Dep3dBatch.Collect(o.Inputs, bo, Console.WriteLine);
        if (jobs.Count == 0) { Console.WriteLine("Нет p3d для обработки."); return 1; }
        Console.WriteLine($"Dep3d {typeof(Program).Assembly.GetName().Version?.ToString(3)}: {jobs.Count} файл(ов)");
        var sum = Dep3dBatch.Run(jobs, bo, r =>
        {
            var log = new StringBuilder();
            log.AppendLine($"── {r.Job.Src}");
            switch (r.Status)
            {
                case Dep3dStatus.Skipped: log.AppendLine("   пропуск: " + r.Message); break;
                case Dep3dStatus.Failed: log.AppendLine("   ОШИБКА: " + r.Message); break;
                default:
                    log.AppendLine($"   {r.Message} → {r.Job.Dst}");
                    foreach (var l in r.Lines) log.AppendLine("   " + l);
                    break;
            }
            lock (ConsoleLock) Console.Write(log.ToString());
        });
        foreach (var c in sum.CfgFiles) Console.WriteLine($"model.cfg → {c}");
        if (sum.Rvmats > 0) Console.WriteLine($"Материалы: {sum.Rvmats} .rvmat в папке _rvmat");
        Console.WriteLine($"Готово за {sum.Elapsed.TotalSeconds:0.0} с: успешно {sum.Ok}, пропущено {sum.Skipped}, ошибок {sum.Failed}");
        return sum.Failed > 0 ? 1 : 0;
    }

    // ---------------------------------------------------------------- info

    private static int RunInfo(Options o)
    {
        int code = 0;
        foreach (var job in Dep3dBatch.Collect(o.Inputs, BatchOptions(o), Console.WriteLine))
        {
            Console.WriteLine($"── {job.Src}");
            try
            {
                if (MlodModel.IsMlod(job.Src))
                {
                    var ml = MlodModel.Load(job.Src);
                    Console.WriteLine($"   MLOD, LOD: {ml.Lods.Count}");
                    foreach (var l in ml.Lods)
                        Console.WriteLine($"   {Resolution.Name(l.Resolution),-22} точки {l.Points.Count,7}, грани {l.Faces.Count,7}, выделения {l.Selections.Count}, острые рёбра {l.SharpEdges.Count}" +
                                          (l.Mass != null ? $", масса {ACH.Core.Geometry.Fmt.F(l.Mass.Sum())}" : ""));
                    continue;
                }
                var m = OdolModel.Load(job.Src);
                var I = m.Info;
                Console.WriteLine($"   ODOL v{m.Version}, LOD: {m.Lods.Length}, масса {ACH.Core.Geometry.Fmt.F(I.Mass)}, центр масс {I.CenterOfMass + I.BoundingCenter}, autocenter {(I.AutoCenter ? 1 : 0)}");
                if (I.Skeleton.Bones.Length > 0) Console.WriteLine($"   скелет {I.Skeleton.Name}: {I.Skeleton.Bones.Length} костей");
                if (m.Animations != null) Console.WriteLine($"   анимаций model.cfg: {m.Animations.Anims.Length}");
                if (I.PropertyClass.Length > 0) Console.WriteLine($"   class = {I.PropertyClass}");
                foreach (var l in m.Lods)
                {
                    int sect = l.NamedSelections.Count(n => n.IsSectional);
                    Console.WriteLine($"   {Resolution.Name(l.Resolution),-22} вершины {l.VertexCount,7}, грани {l.Faces.Length,7}, секции {l.Sections.Length,3}, выделения {l.NamedSelections.Length,3}" +
                                      (sect > 0 ? $" ({sect} секц.)" : "") + (l.Proxies.Length > 0 ? $", прокси {l.Proxies.Length}" : ""));
                }
                foreach (var w in m.Warnings) Console.WriteLine("   ! " + w);
            }
            catch (Exception e) { Console.WriteLine("   ОШИБКА: " + e.Message); code = 1; }
        }
        return code;
    }
}
