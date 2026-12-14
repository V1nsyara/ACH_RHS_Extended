using ACH.Core.Bi;
using ACH.Core.Pbo;

namespace ACHTools;

internal sealed partial class Rpc
{
    private void RegisterPbo()
    {
        On("pbo.open", async p =>
        {
            var file = Need(p, "file", "PBO");
            return await Task.Run(() =>
            {
                var a = PboArchive.Open(file);
                return new
                {
                    file,
                    prefix = a.Prefix,
                    props = a.Properties.Select(x => new { key = x.Key, value = x.Value }).ToList(),
                    hasHash = a.Hash != null,
                    signed = SignInfo(a, null, null).Select(x => x.Valid ? x.Name + " ✓" : $"{x.Name} ✗ ({x.Reason})").ToList(),
                    total = a.Entries.Sum(e => (long)e.Size),
                    totalText = HumanSize(a.Entries.Sum(e => (long)e.Size)),
                    entries = a.Entries.Select(e => new { name = e.Name, size = e.Size, sizeText = HumanSize(e.Size), packed = e.Compressed, time = e.TimeStamp > 0 ? e.Time.ToString("yyyy-MM-dd HH:mm") : "—" }).ToList(),
                };
            });
        });

        On("pbo.verify", async p =>
        {
            var file = Need(p, "file", "PBO");
            return await Task.Run(() => PboArchive.Open(file).VerifyHash());
        });

        On("pbo.extract", async p =>
        {
            var file = Need(p, "file", "PBO");
            var dest = Need(p, "dest", "папка назначения");
            var names = List(p, "names");
            return await Task.Run(() =>
            {
                var a = PboArchive.Open(file);
                int total = names.Count > 0 ? names.Count : a.Entries.Count, done = 0;
                Log("info", $"Распаковка {Path.GetFileName(file)} → {dest}", "PBO");
                int n = a.Extract(dest, names.Count > 0 ? names : null, true, name =>
                {
                    int d = ++done;
                    if (d % 25 == 0 || d == total) Progress("pbo", d, total, name);
                });
                Log("ok", $"Распаковано файлов: {n}" + (a.Prefix.Length > 0 && names.Count == 0 ? $", префикс {a.Prefix} записан в $PBOPREFIX$" : ""), "PBO");
                return new { count = n, dest };
            });
        });

        On("pbo.guessPrefix", p => PboArchive.GuessPrefix(Need(p, "folder", "папка")));

        On("pbo.pack", async p =>
        {
            var folder = Need(p, "folder", "папка с файлами");
            var outDir = Need(p, "outDir", "папка назначения");
            var prefix = Str(p, "prefix");
            var key = Str(p, "key");
            bool sign = Bool(p, "sign");
            bool bin = Bool(p, "bin");
            if (!Directory.Exists(folder)) throw new DirectoryNotFoundException("Папка не найдена: " + folder);
            if (sign && !File.Exists(key)) throw new FileNotFoundException("Не найден приватный ключ .biprivatekey: " + key);
            var excl = List(p, "exclude");
            // PBO is named after the addon folder
            var output = Path.Combine(Path.GetFullPath(outDir), new DirectoryInfo(Path.GetFullPath(folder)).Name + ".pbo");
            Log("info", $"Упаковка {folder} → {output} (префикс {(prefix.Length > 0 ? prefix : "—")})" + (bin ? ", config.cpp бинаризуется" : ""), "PBO");
            string tempBin = null;
            (int Files, long Bytes) r;
            try
            {
                var files = await Task.Run(() => PboArchive.ListFiles(folder, excl.Count > 0 ? excl : null, output));
                var mlod = await Task.Run(() => PboArchive.FindMlod(files));
                if (mlod.Count > 0)
                {
                    var text = $"{mlod.Count} p3d не бинаризованы (MLOD): {PboArchive.DescribeMlod(mlod)}";
                    if (!Bool(p, "allowMlod"))
                        throw new InvalidOperationException(text + ". Игра бинаризует такие модели при каждой загрузке (подвисание при спавне, PBO в разы тяжелее). Бинаризуйте модели (vkit build / Binarize) или включите «Разрешить MLOD».");
                    Log("warn", text + " — разрешено", "PBO");
                }
                if (bin)
                {
                    var b = await BinarizeConfigs(files, folder);
                    files = b.Files; tempBin = b.Temp;
                    if (b.Count > 0) Log("ok", $"config.cpp → config.bin: {b.Count}", "PBO");
                }
                r = await Task.Run(() =>
                {
                    int done = 0;
                    int total = files.Count;
                    return PboArchive.PackFiles(files, output, prefix, null, name =>
                    {
                        int d = ++done;
                        if (d % 25 == 0) Progress("pbo", d, total, name);
                    });
                });
            }
            finally { if (tempBin != null) try { Directory.Delete(tempBin, true); } catch { } }
            Progress("pbo", 1, 1, "");
            Log("ok", $"PBO: {r.Files} файлов, {HumanSize(r.Bytes)}", "PBO");
            string bisign = null;
            if (sign)
            {
                var tools = Settings.Current.Paths();
                foreach (var old in Directory.EnumerateFiles(Path.GetDirectoryName(output), Path.GetFileName(output) + ".*.bisign")) File.Delete(old);
                var res = await ToolRunner.RunAsync(tools.DsSignFile, [key, output], timeoutMs: 300_000);
                bisign = Directory.EnumerateFiles(Path.GetDirectoryName(output), Path.GetFileName(output) + ".*.bisign").FirstOrDefault();
                if (res.ExitCode != 0 || bisign == null)
                    throw new InvalidOperationException("DSSignFile не подписал PBO: " + (res.TimedOut ? "таймаут" : res.Output.Trim()));
                Log("ok", "Подпись → " + bisign, "PBO");
            }
            return new { files = r.Files, bytes = r.Bytes, output, bisign };
        });

        On("pbo.sign", async p =>
        {
            var files = List(p, "files");
            var key = Need(p, "key", "приватный ключ");
            if (files.Count == 0) throw new ArgumentException("Нет PBO для подписи");
            if (!File.Exists(key)) throw new FileNotFoundException("Не найден приватный ключ .biprivatekey: " + key);
            string keyBase = Path.GetFileNameWithoutExtension(key);
            var selected = TryKey(key);
            var known = KnownKeys(key);
            int ok = 0, failed = 0, done = 0;
            var results = new List<object>();
            Log("info", $"Подпись: {files.Count} PBO ключом {keyBase}", "PBO");
            foreach (var f in files)
            {
                string status = "ok", message;
                string bisign = null;
                try
                {
                    if (!File.Exists(f)) throw new FileNotFoundException("файл не найден");
                    if (!f.EndsWith(".pbo", StringComparison.OrdinalIgnoreCase)) throw new InvalidOperationException("не PBO");
                    var dir = Path.GetDirectoryName(f);
                    foreach (var x in SignInfo(PboArchive.Open(f), selected, null))
                        Log(x.Valid ? "info" : "warn", $"{Path.GetFileName(f)}: уже подписан ключом {x.Name} — " +
                            (x.Valid ? "подпись действительна" : x.Reason) +
                            (x.Mine ? ", ваш ключ → подпись будет пересоздана" : x.Name.Equals(keyBase, StringComparison.OrdinalIgnoreCase) ? ", ДРУГОЙ ключ с тем же именем → будет заменён" : ", подпись останется рядом"), "PBO");
                    bisign = await SignPbo(key, f);
                    ok++;
                    message = Path.GetFileName(bisign);
                    Log("ok", $"{Path.GetFileName(f)} → {Path.GetFileName(bisign)}", "PBO");
                }
                catch (Exception e)
                {
                    status = "failed"; failed++; message = e.Message;
                    Log("error", $"{Path.GetFileName(f)}: {e.Message}", "PBO");
                }
                results.Add(new { path = f, status, message, bisign, signs = SignsOrError(f, selected, known) });
                Progress("pbo", ++done, files.Count, Path.GetFileName(f));
            }
            Log(failed > 0 ? "error" : "ok", $"Подписано: {ok}, ошибок {failed}", "PBO");
            return new { ok, failed, files = results };
        });

        On("pbo.checkSigns", async p =>
        {
            var files = List(p, "files");
            var key = Str(p, "key");
            return await Task.Run(() =>
            {
                var selected = TryKey(key);
                var known = KnownKeys(key);
                return files.Select(f => new { path = f, signs = SignsOrError(f, selected, known) }).ToList();
            });
        });

        On("pbo.createKey", async p =>
        {
            var raw = Need(p, "name", "имя ключа");
            var folder = Need(p, "folder", "папка для ключа");
            var name = new string(raw.Where(c => char.IsLetterOrDigit(c) || c is '_' or '-').ToArray());
            if (name.Length == 0) throw new ArgumentException("Имя ключа может содержать только буквы, цифры, _ и -");
            Directory.CreateDirectory(folder);
            var priv = Path.Combine(folder, name + ".biprivatekey");
            var pub = Path.Combine(folder, name + ".bikey");
            if (File.Exists(priv) && !Bool(p, "force")) throw new InvalidOperationException($"Ключ {name} уже есть в этой папке");
            var tools = Settings.Current.Paths();
            Log("info", $"Создание ключа {name} в {folder}", "PBO");
            // DSCreateKey пишет <name>.bikey и <name>.biprivatekey в рабочую папку
            var res = await ToolRunner.RunAsync(tools.DsCreateKey, [name], folder, 120_000);
            if (res.ExitCode != 0 || !File.Exists(priv) || !File.Exists(pub))
                throw new InvalidOperationException("DSCreateKey не создал ключ: " + (res.TimedOut ? "таймаут" : LastLines(res.Output)));
            Log("ok", $"Ключ создан: {name}.biprivatekey (приватный, не публиковать) + {name}.bikey (в папку Keys сервера)", "PBO");
            return new { biprivatekey = priv, bikey = pub, name };
        });
    }

    /// <summary>
    /// Replaces every config.cpp in the file list by a config.bin made with CfgConvert (sources stay untouched).
    /// Returns the new list (BI order) and a temp folder the caller must delete. Throws if CfgConvert fails.
    /// </summary>
    private async Task<(List<(string Full, string Rel)> Files, int Count, string Temp)> BinarizeConfigs(List<(string Full, string Rel)> files, string addonDir)
    {
        var cfgs = files.Where(f => Path.GetFileName(f.Rel).Equals("config.cpp", StringComparison.OrdinalIgnoreCase)).ToList();
        if (cfgs.Count == 0) return (files, 0, null);
        var tools = Settings.Current.Paths();
        if (!File.Exists(tools.CfgConvert)) throw new FileNotFoundException("Не найден CfgConvert (Arma 3 Tools): " + tools.CfgConvert);
        var temp = Path.Combine(Path.GetTempPath(), "achtools_bin_" + Guid.NewGuid().ToString("N"));
        var list = new List<(string Full, string Rel)>(files);
        int n = 0;
        try
        {
            foreach (var c in cfgs)
            {
                var binRel = Path.Combine(Path.GetDirectoryName(c.Rel) ?? "", "config.bin");
                if (files.Any(f => f.Rel.Equals(binRel, StringComparison.OrdinalIgnoreCase)))
                {
                    Log("warn", $"{binRel} уже есть рядом с {c.Rel} — config.cpp не бинаризуется", "PBO");
                    continue;
                }
                var dst = Path.Combine(temp, n.ToString(), "config.bin");
                Directory.CreateDirectory(Path.GetDirectoryName(dst));
                var r = await ToolRunner.RunAsync(tools.CfgConvert, ["-bin", "-dst", dst, c.Full], Path.GetDirectoryName(c.Full), 120_000);
                if (r.ExitCode != 0 || !File.Exists(dst) || new FileInfo(dst).Length == 0)
                {
                    var why = r.TimedOut ? "таймаут" : LastLines(r.Output);
                    if (r.Output.Contains("include", StringComparison.OrdinalIgnoreCase))
                        why += " (CfgConvert не разрешает абсолютные #include вида \\ACH_Mod\\… — используйте относительные пути)";
                    throw new InvalidOperationException($"не удалось бинаризовать {c.Rel}: {why}");
                }
                File.SetLastWriteTimeUtc(dst, File.GetLastWriteTimeUtc(c.Full));
                list.Remove(c);
                list.Add((dst, binRel));
                n++;
            }
        }
        catch
        {
            try { Directory.Delete(temp, true); } catch { }
            throw;
        }
        list = list.OrderBy(f => f.Rel.Replace('/', '\\').ToLowerInvariant(), StringComparer.Ordinal).ToList();
        return (list, n, n > 0 ? temp : null);
    }

    /// <summary>Signs one PBO with DSSignFile (replacing this key's old .bisign) and verifies the result; returns the .bisign path.</summary>
    private static async Task<string> SignPbo(string key, string pbo)
    {
        var tools = Settings.Current.Paths();
        var dir = Path.GetDirectoryName(pbo);
        var expect = Path.Combine(dir, Path.GetFileName(pbo) + "." + Path.GetFileNameWithoutExtension(key) + ".bisign");
        if (File.Exists(expect)) File.Delete(expect);
        var res = await ToolRunner.RunAsync(tools.DsSignFile, [key, pbo], timeoutMs: 300_000);
        var bisign = File.Exists(expect) ? expect
            : Directory.EnumerateFiles(dir, Path.GetFileName(pbo) + ".*.bisign").OrderByDescending(File.GetLastWriteTimeUtc).FirstOrDefault();
        if (res.ExitCode != 0 || bisign == null)
            throw new InvalidOperationException(res.TimedOut ? "таймаут DSSignFile" : LastLines(res.Output));
        var bad = BiSign.Read(bisign).Verify(PboArchive.Open(pbo));
        if (bad != null) throw new InvalidOperationException("новая подпись не проходит проверку: " + bad);
        return bisign;
    }

    private sealed record SignState(string Name, uint Version, int Bits, string Fingerprint, bool Valid, string Reason,
        string Bisign, bool Mine, bool NameClash, string KnownAs);

    /// <summary>Every .bisign next to the PBO, checked against it; <paramref name="selected"/> marks the user's key.</summary>
    private static List<SignState> SignInfo(PboArchive pbo, BiKey selected, List<(string File, BiKey Key)> known)
    {
        var list = new List<SignState>();
        foreach (var bs in BiSign.FindFor(pbo.Path))
        {
            BiSign s;
            try { s = BiSign.Read(bs); }
            catch (Exception e)
            {
                list.Add(new SignState(Path.GetFileName(bs), 0, 0, "", false, "файл подписи повреждён: " + e.Message, Path.GetFileName(bs), false, false, null));
                continue;
            }
            string reason;
            try { reason = s.Verify(pbo); } catch (Exception e) { reason = "ошибка проверки: " + e.Message; }
            bool mine = s.Key.SameKey(selected);
            bool clash = !mine && selected != null && s.Name.Equals(selected.Name, StringComparison.OrdinalIgnoreCase);
            var match = known?.FirstOrDefault(k => k.Key.SameKey(s.Key)).File;
            list.Add(new SignState(s.Name, s.Version, s.Key.Bits, s.Key.Fingerprint, reason == null, reason,
                Path.GetFileName(bs), mine, clash, match));
        }
        return list;
    }

    private static object SignsOrError(string file, BiKey selected, List<(string File, BiKey Key)> known)
    {
        try
        {
            if (!File.Exists(file)) return new { error = "файл не найден" };
            return SignInfo(PboArchive.Open(file), selected, known).Select(x => new
            {
                name = x.Name, version = x.Version, bits = x.Bits, fingerprint = x.Fingerprint, valid = x.Valid,
                reason = x.Reason, bisign = x.Bisign, mine = x.Mine, nameClash = x.NameClash, knownAs = x.KnownAs,
            }).ToList();
        }
        catch (Exception e) { return new { error = e.Message }; }
    }

    private static BiKey TryKey(string path)
    {
        try { return !string.IsNullOrEmpty(path) && File.Exists(path) ? BiKey.Read(path) : null; } catch { return null; }
    }

    /// <summary>.bikey files we can name a signature by: next to the chosen key, in DSSignFile and in the game's Keys folder.</summary>
    private static List<(string File, BiKey Key)> KnownKeys(string selectedKey)
    {
        var tools = Settings.Current.Paths();
        var dirs = new[]
        {
            string.IsNullOrEmpty(selectedKey) ? null : Path.GetDirectoryName(selectedKey),
            Path.GetDirectoryName(tools.DsSignFile),
            string.IsNullOrEmpty(tools.Arma3) ? null : Path.Combine(tools.Arma3, "Keys"),
        };
        var res = new List<(string, BiKey)>();
        foreach (var d in dirs.Where(d => !string.IsNullOrEmpty(d) && Directory.Exists(d)).Distinct(StringComparer.OrdinalIgnoreCase))
            foreach (var f in Directory.EnumerateFiles(d, "*.bikey"))
            {
                var k = TryKey(f);
                if (k != null) res.Add((f, k));
            }
        return res;
    }
}
