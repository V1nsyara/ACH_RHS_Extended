using System.Text;
using ACH.Core.Bi;
using ACH.Core.Config;
using ACH.Core.Pbo;

namespace ACHTools;

internal sealed partial class Rpc
{
    private void RegisterConfigs()
    {
        On("cfg.open", async p =>
        {
            var file = Need(p, "file", "файл конфига");
            return await Task.Run(() =>
            {
                string source, text;
                if (Path.GetExtension(file).Equals(".pbo", StringComparison.OrdinalIgnoreCase))
                {
                    var a = PboArchive.Open(file);
                    var e = a.Entries.FirstOrDefault(x => x.Name.Equals("config.bin", StringComparison.OrdinalIgnoreCase))
                            ?? a.Entries.FirstOrDefault(x => x.Name.Equals("config.cpp", StringComparison.OrdinalIgnoreCase))
                            ?? throw new InvalidDataException("В PBO нет config.bin / config.cpp в корне");
                    var data = a.Read(e);
                    source = $"{Path.GetFileName(file)} → {e.Name}";
                    text = RapConfig.IsRap(data) ? RapConfig.Derapify(data) : Encoding.UTF8.GetString(data).TrimStart('﻿');
                }
                else
                {
                    var data = File.ReadAllBytes(file);
                    bool rap = RapConfig.IsRap(data);
                    source = Path.GetFileName(file) + (rap ? " (rapified)" : " (текст)");
                    text = rap ? RapConfig.Derapify(data) : Encoding.UTF8.GetString(data).TrimStart('﻿');
                }
                int lines = text.Count(c => c == '\n') + 1;
                Log("ok", $"Открыт {source}: {lines} строк", "CFG");
                return new { file, source, text, lines };
            });
        });

        On("cfg.save", p =>
        {
            var path = Need(p, "path", "путь");
            var text = Str(p, "text");
            // UTF-8 with BOM: CfgConvert reads non-ASCII strings correctly only with the BOM (checked)
            File.WriteAllText(path, text, new UTF8Encoding(true));
            Log("ok", "Сохранено → " + path, "CFG");
            return path;
        });

        On("cfg.rapify", async p =>
        {
            var file = Need(p, "file", "config.cpp");
            var output = Str(p, "out");
            bool checkOnly = Bool(p, "check");
            var tools = Settings.Current.Paths();
            string dst = checkOnly ? Path.Combine(Path.GetTempPath(), $"achtools_check_{Guid.NewGuid():N}.bin")
                : (output.Length > 0 ? output : Path.ChangeExtension(file, ".bin"));
            Log("info", (checkOnly ? "Проверка " : "Бинаризация ") + file, "CFG");
            var r = await ToolRunner.RunAsync(tools.CfgConvert, ["-bin", "-dst", dst, file], Path.GetDirectoryName(file), 120_000);
            bool ok = r.ExitCode == 0 && File.Exists(dst) && new FileInfo(dst).Length > 0;
            if (checkOnly) try { File.Delete(dst); } catch { }
            var outText = r.Output.Trim();
            if (ok) Log("ok", checkOnly ? "Ошибок не найдено" : "config.bin → " + dst, "CFG");
            else
            {
                Log("error", "CfgConvert: " + (r.TimedOut ? "таймаут" : LastLines(outText, 6)), "CFG");
                if (outText.Contains("include", StringComparison.OrdinalIgnoreCase))
                    Log("warn", "CfgConvert не разрешает абсолютные #include вида \\ACH_Mod\\…; для проверки используйте относительные пути или hemtt", "CFG");
            }
            return new { ok, output = outText, dst = checkOnly ? null : dst };
        });
    }
}
