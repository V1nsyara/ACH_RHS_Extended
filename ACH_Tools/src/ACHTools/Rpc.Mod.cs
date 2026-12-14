using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using ACH.Core.Pbo;

namespace ACHTools;

/// <summary>
/// Mods: one-click build of a whole @mod from source folders (pack → sign → keys → deploy, only what changed)
/// and the audit of a mod folder (signatures, stray .bisign, keys).
/// </summary>
internal sealed partial class Rpc
{
    private sealed class ModProfile
    {
        public string Name = "";
        public string Src = "";      // mod source: folder with addons\<addon> (or the addon folders directly)
        public string Out = "";      // @mod folder; PBOs go to <out>\addons
        public string Key = "";      // .biprivatekey
        public bool Sign = true;
        public bool Keys = true;     // put the .bikey into <out>\keys
        public bool Bin = true;      // rapify config.cpp → config.bin inside the PBO (sources untouched)
        public bool AllowMlod = false;     // pack non-binarized (MLOD) p3d anyway; by default such an addon is not built
        public string Exclude = "";
        public List<string> Disabled = [];
        public List<string> Deploy = []; // extra folders (mod roots or addons folders) to copy the result into
    }

    private sealed class BuildCacheEntry
    {
        public string Fp = "";
        public long Size;
        public long Time;
    }

    private static readonly string BuildCachePath = Path.Combine(Settings.Dir, "build-cache.json");
    private static readonly object BuildCacheLock = new();

    private static readonly string[] AlwaysExclude = ["$PBOPREFIX$", "$PBOPREFIX$.txt", "$PREFIX$", "*.bisign", "*.pbo"];

    private void RegisterMod()
    {
        On("mod.scan", async p =>
        {
            var m = ReadProfile(p, needOut: false);
            return await Task.Run(() => ScanMod(m));
        });

        On("mod.build", async p =>
        {
            var m = ReadProfile(p, needOut: true);
            bool force = Bool(p, "force");
            return await BuildMod(m, force);
        });

        // where the build puts its files (shown in the "Назначение" section)
        On("mod.dest", p =>
        {
            var m = (p.ValueKind == JsonValueKind.Object && p.TryGetProperty("profile", out var pe) ? pe.Deserialize<ModProfile>(Json) : null) ?? new ModProfile();
            m.Deploy ??= [];
            if (string.IsNullOrWhiteSpace(m.Out)) return new { root = (string)null, addons = (string)null, keys = (string)null, targets = new List<object>() };
            var root = ModRoot(m.Out);
            var targets = m.Deploy.Where(t => !string.IsNullOrWhiteSpace(t)).Select(t =>
            {
                bool exists = Directory.Exists(t);
                var dest = exists ? DeployAddonsDir(t) : t;
                string keys = null;
                if (exists && m.Sign && m.Keys && Path.GetFileName(dest).Equals("addons", StringComparison.OrdinalIgnoreCase))
                {
                    var parent = Path.GetDirectoryName(dest);
                    keys = new[] { "keys", "Keys" }.Select(k => Path.Combine(parent, k)).FirstOrDefault(Directory.Exists);
                }
                return (object)new { target = t, exists, addons = dest, keys };
            }).ToList();
            return new { root, addons = Path.Combine(root, "addons"), keys = m.Sign && m.Keys ? Path.Combine(root, "keys") : null, targets };
        });

        On("mod.audit", async p =>
        {
            var folders = List(p, "folders");
            var key = Str(p, "key");
            return await Task.Run(() =>
            {
                var selected = TryKey(key);
                var known = KnownKeys(key);
                return folders.Select(f => AuditMod(f, selected, known)).ToList();
            });
        });

        On("mod.fix", async p =>
        {
            var folder = Need(p, "folder", "папка мода");
            var key = Str(p, "key");
            var actions = List(p, "actions");
            return await FixMod(folder, key, actions);
        });
    }

    // ---------------------------------------------------------------- profile, discovery

    private static ModProfile ReadProfile(JsonElement p, bool needOut)
    {
        if (p.ValueKind != JsonValueKind.Object || !p.TryGetProperty("profile", out var el))
            throw new ArgumentException("Не передан профиль мода");
        var m = el.Deserialize<ModProfile>(Json) ?? new ModProfile();
        m.Disabled ??= [];
        m.Deploy ??= [];
        if (string.IsNullOrWhiteSpace(m.Src)) throw new ArgumentException("Не указана папка с исходниками мода");
        if (!Directory.Exists(m.Src)) throw new DirectoryNotFoundException("Папка исходников не найдена: " + m.Src);
        if (needOut && string.IsNullOrWhiteSpace(m.Out)) throw new ArgumentException("Не указана папка мода (@мод)");
        if (needOut && m.Sign && !File.Exists(m.Key)) throw new FileNotFoundException("Не найден приватный ключ .biprivatekey: " + m.Key);
        return m;
    }

    /// <summary>@mod root for a picked folder: "…\@mod\addons" → "…\@mod".</summary>
    private static string ModRoot(string folder)
    {
        folder = Path.GetFullPath(folder.TrimEnd('\\', '/'));
        return Path.GetFileName(folder).Equals("addons", StringComparison.OrdinalIgnoreCase) ? Path.GetDirectoryName(folder) : folder;
    }

    /// <summary>Folder that receives PBOs for a deploy target: its "addons" subfolder if present, else the folder itself.</summary>
    private static string DeployAddonsDir(string target)
    {
        var a = Path.Combine(target, "addons");
        return Directory.Exists(a) ? a : target;
    }

    private static bool IsAddonFolder(string d) =>
        File.Exists(Path.Combine(d, "config.cpp")) || File.Exists(Path.Combine(d, "config.bin")) || PrefixFile(d) != null;

    private static string PrefixFile(string d) =>
        new[] { "$PBOPREFIX$", "$PBOPREFIX$.txt", "$PREFIX$" }.Select(n => Path.Combine(d, n)).FirstOrDefault(File.Exists);

    private static List<string> FindAddons(string src)
    {
        if (IsAddonFolder(src)) return [src];
        var dir = Directory.Exists(Path.Combine(src, "addons")) ? Path.Combine(src, "addons") : src;
        return Directory.EnumerateDirectories(dir).Where(IsAddonFolder)
            .OrderBy(d => Path.GetFileName(d), StringComparer.OrdinalIgnoreCase).ToList();
    }

    private static List<string> Excludes(ModProfile m)
    {
        var l = m.Exclude.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries).ToList();
        if (l.Count == 0) l.AddRange(PboArchive.DefaultExclude);
        foreach (var x in AlwaysExclude) if (!l.Contains(x, StringComparer.OrdinalIgnoreCase)) l.Add(x);
        return l;
    }

    private static string Fingerprint(List<(string Full, string Rel)> files, string prefix, List<string> excl, bool bin)
    {
        using var h = IncrementalHash.CreateHash(HashAlgorithmName.SHA1);
        void S(string s) => h.AppendData(Encoding.UTF8.GetBytes(s + "\n"));
        S("v2|" + prefix + "|bin=" + (bin ? 1 : 0));
        S(string.Join(",", excl));
        foreach (var f in files)
        {
            var fi = new FileInfo(f.Full);
            S($"{f.Rel.Replace('/', '\\').ToLowerInvariant()}|{fi.Length}|{fi.LastWriteTimeUtc.Ticks}");
        }
        return System.Convert.ToHexString(h.GetHashAndReset());
    }

    private static Dictionary<string, BuildCacheEntry> LoadBuildCache()
    {
        lock (BuildCacheLock)
        {
            try
            {
                if (File.Exists(BuildCachePath))
                    return JsonSerializer.Deserialize<Dictionary<string, BuildCacheEntry>>(File.ReadAllText(BuildCachePath), Json)
                        ?? [];
            }
            catch { }
            return [];
        }
    }

    private static void SaveBuildCache(Dictionary<string, BuildCacheEntry> c)
    {
        lock (BuildCacheLock)
        {
            try
            {
                Directory.CreateDirectory(Settings.Dir);
                File.WriteAllText(BuildCachePath, JsonSerializer.Serialize(c, JsonIndented));
            }
            catch { }
        }
    }

    private sealed record AddonPlan(string Name, string Dir, string Prefix, bool PrefixFromFile, bool Enabled,
        List<(string Full, string Rel)> Files, long Bytes, string Fp, string Pbo, string State);

    /// <summary>What a build would do with each addon: new / changed / unknown (not built here) / same.</summary>
    private static List<AddonPlan> PlanAddons(ModProfile m, Dictionary<string, BuildCacheEntry> cache)
    {
        var excl = Excludes(m);
        var addonsOut = string.IsNullOrWhiteSpace(m.Out) ? null : Path.Combine(ModRoot(m.Out), "addons");
        var plans = new List<AddonPlan>();
        foreach (var d in FindAddons(m.Src))
        {
            var name = Path.GetFileName(d);
            var prefix = PboArchive.GuessPrefix(d);
            var files = PboArchive.ListFiles(d, excl);
            long bytes = files.Sum(f => new FileInfo(f.Full).Length);
            var fp = Fingerprint(files, prefix, excl, m.Bin);
            string pbo = addonsOut == null ? null : Path.Combine(addonsOut, name + ".pbo");
            string state;
            if (pbo == null || !File.Exists(pbo)) state = "new";
            else if (!cache.TryGetValue(pbo.ToLowerInvariant(), out var c)) state = "unknown";
            else
            {
                var fi = new FileInfo(pbo);
                state = c.Fp == fp && c.Size == fi.Length && c.Time == fi.LastWriteTimeUtc.Ticks ? "same" : "changed";
            }
            bool enabled = !m.Disabled.Contains(name, StringComparer.OrdinalIgnoreCase);
            plans.Add(new AddonPlan(name, d, prefix, PrefixFile(d) != null, enabled, files, bytes, fp, pbo, state));
        }
        return plans;
    }

    private static object ScanMod(ModProfile m)
    {
        var cache = LoadBuildCache();
        var selected = m.Sign ? TryKey(m.Key) : null;
        return PlanAddons(m, cache).Select(a => new
        {
            name = a.Name, dir = a.Dir, prefix = a.Prefix, prefixFromFile = a.PrefixFromFile, enabled = a.Enabled,
            files = a.Files.Count, sizeText = HumanSize(a.Bytes), state = a.State, pbo = a.Pbo,
            signedByMe = a.Pbo != null && File.Exists(a.Pbo) && selected != null && HasValidSignBy(a.Pbo, selected),
        }).ToList();
    }

    private static bool HasValidSignBy(string pbo, BiKey key)
    {
        try { return SignInfo(PboArchive.Open(pbo), key, null).Any(x => x.Valid && x.Mine); }
        catch { return false; }
    }

    // ---------------------------------------------------------------- build

    private async Task<object> BuildMod(ModProfile m, bool force)
    {
        var root = ModRoot(m.Out);
        var addonsOut = Path.Combine(root, "addons");
        Directory.CreateDirectory(addonsOut);
        var cache = LoadBuildCache();
        var plans = await Task.Run(() => PlanAddons(m, cache));
        var active = plans.Where(a => a.Enabled).ToList();
        if (active.Count == 0) throw new InvalidOperationException("Нет включённых аддонов для сборки");
        var selected = m.Sign ? TryKey(m.Key) : null;
        if (m.Sign && selected == null) throw new InvalidOperationException("Не удалось прочитать приватный ключ: " + m.Key);
        var excl = Excludes(m);

        Log("info", $"Сборка «{(m.Name.Length > 0 ? m.Name : Path.GetFileName(root))}»: {active.Count} аддонов → {addonsOut}" + (force ? " (пересобрать всё)" : ""), "МОД");
        var results = new List<object>();
        int built = 0, signed = 0, skipped = 0, failed = 0, done = 0;
        var touched = new List<string>(); // PBOs whose files changed (for deploy)
        foreach (var a in active)
        {
            Progress("mod", done, active.Count, a.Name);
            string status = "same", message = "без изменений";
            try
            {
                if (!a.PrefixFromFile)
                    Log("warn", $"{a.Name}: нет $PBOPREFIX$, префикс = имя папки «{a.Prefix}»", "МОД");
                bool rebuild = force || a.State != "same";
                if (rebuild)
                {
                    // models are packed as they are (no Binarize here): MLOD in a PBO freezes the game on spawn, so stop before touching the old PBO
                    var mlod = await Task.Run(() => PboArchive.FindMlod(a.Files));
                    if (mlod.Count > 0)
                    {
                        var text = $"{mlod.Count} p3d не бинаризованы (MLOD): {PboArchive.DescribeMlod(mlod)}";
                        if (!m.AllowMlod)
                            throw new InvalidOperationException(text + ". Игра бинаризует такие модели при каждой загрузке (подвисание при спавне, PBO в разы тяжелее). Бинаризуйте модели (vkit build / Binarize) или включите «Разрешить MLOD». Старый PBO не тронут.");
                        Log("warn", $"{a.Name}: {text} — разрешено в профиле", "МОД");
                    }
                    // rapify first: if CfgConvert fails, the old PBO and its signatures stay as they were
                    var packFiles = a.Files;
                    string tempBin = null;
                    if (m.Bin)
                    {
                        var b = await BinarizeConfigs(a.Files, a.Dir);
                        packFiles = b.Files; tempBin = b.Temp;
                        if (b.Count > 0) Log("ok", $"{a.Name}: config.cpp → config.bin ({b.Count})", "МОД");
                    }
                    var old = BiSign.FindFor(a.Pbo).ToList();
                    (int Files, long Bytes) r;
                    try
                    {
                        foreach (var b in old) File.Delete(b);
                        r = await Task.Run(() => PboArchive.PackFiles(packFiles, a.Pbo, a.Prefix));
                    }
                    finally { if (tempBin != null) try { Directory.Delete(tempBin, true); } catch { } }
                    var fi = new FileInfo(a.Pbo);
                    cache[a.Pbo.ToLowerInvariant()] = new BuildCacheEntry { Fp = a.Fp, Size = fi.Length, Time = fi.LastWriteTimeUtc.Ticks };
                    SaveBuildCache(cache);
                    built++;
                    status = "built";
                    message = $"собран: {r.Files} файлов, {HumanSize(fi.Length)}, префикс {a.Prefix}";
                    Log("ok", $"{a.Name}.pbo — {message}" + (old.Count > 0 ? $"; старые подписи удалены ({old.Count})" : ""), "МОД");
                    touched.Add(a.Pbo);
                }
                else skipped++;

                if (m.Sign && !HasValidSignBy(a.Pbo, selected))
                {
                    var bs = await SignPbo(m.Key, a.Pbo);
                    signed++;
                    if (!rebuild) { status = "signed"; message = "переподписан"; touched.Add(a.Pbo); }
                    else message += ", подписан";
                    Log("ok", $"{a.Name}.pbo → {Path.GetFileName(bs)}", "МОД");
                }
            }
            catch (Exception e)
            {
                failed++;
                status = "failed";
                message = e.Message;
                Log("error", $"{a.Name}: {e.Message}", "МОД");
            }
            results.Add(new { name = a.Name, pbo = a.Pbo, status, message });
            Progress("mod", ++done, active.Count, a.Name);
        }

        // mod.cpp / meta.cpp from the source root
        var srcRoot = IsAddonFolder(m.Src) ? Path.GetDirectoryName(m.Src) : m.Src;
        foreach (var n in new[] { "mod.cpp", "meta.cpp" })
        {
            var s = Path.Combine(srcRoot, n);
            var d = Path.Combine(root, n);
            if (File.Exists(s) && !SameFile(s, d)) { File.Copy(s, d, true); Log("ok", $"{n} → {root}", "МОД"); }
        }

        // public key next to the mod
        string bikey = null;
        if (m.Sign && m.Keys)
        {
            bikey = PutBikey(selected, Path.Combine(root, "keys"));
        }

        // other places that use the mod (game folder, server, the shared server pack)
        foreach (var t in m.Deploy.Where(t => !string.IsNullOrWhiteSpace(t)))
        {
            try { Deploy(active.Where(a => File.Exists(a.Pbo)).Select(a => a.Pbo).ToList(), t, selected, m.Sign && m.Keys, bikey != null ? root : null); }
            catch (Exception e) { failed++; Log("error", $"Копирование в {t}: {e.Message}", "МОД"); }
        }

        // PBOs in @mod\addons that no source folder produces
        var knownNames = new HashSet<string>(plans.Select(a => a.Name + ".pbo"), StringComparer.OrdinalIgnoreCase);
        foreach (var f in Directory.EnumerateFiles(addonsOut, "*.pbo"))
            if (!knownNames.Contains(Path.GetFileName(f)))
                Log("warn", $"{Path.GetFileName(f)} лежит в addons, но среди исходников такого аддона нет", "МОД");

        Log(failed > 0 ? "error" : "ok", $"Сборка завершена: собрано {built}, подписано {signed}, без изменений {skipped}, ошибок {failed}", "МОД");
        var audit = await Task.Run(() => AuditMod(root, selected, KnownKeys(m.Key)));
        return new { root, built, signed, skipped, failed, addons = results, audit };
    }

    private static bool SameFile(string a, string b)
    {
        if (!File.Exists(b)) return false;
        var fa = new FileInfo(a); var fb = new FileInfo(b);
        if (fa.Length != fb.Length) return false;
        return File.ReadAllBytes(a).AsSpan().SequenceEqual(File.ReadAllBytes(b));
    }

    /// <summary>Writes key's .bikey into <paramref name="keysDir"/> unless an identical one is there; returns its path.</summary>
    private string PutBikey(BiKey key, string keysDir)
    {
        Directory.CreateDirectory(keysDir);
        var path = Path.Combine(keysDir, key.Name + ".bikey");
        var existing = File.Exists(path) ? TryKey(path) : null;
        if (existing != null && existing.SameKey(key) && existing.Name == key.Name) return path;
        key.WriteBikey(path);
        Log("ok", $"{key.Name}.bikey → {keysDir}" + (existing != null ? " (заменён: там лежал другой ключ с этим именем)" : ""), "МОД");
        return path;
    }

    /// <summary>Copies built PBOs with their signatures into a target; drops the target's signatures the source no longer has.</summary>
    private void Deploy(List<string> pbos, string target, BiKey key, bool keys, string modRoot)
    {
        if (!Directory.Exists(target)) throw new DirectoryNotFoundException("папка не найдена");
        var dest = DeployAddonsDir(target);
        if (string.Equals(Path.GetFullPath(dest).TrimEnd('\\'), Path.GetFullPath(Path.GetDirectoryName(pbos.FirstOrDefault() ?? dest)).TrimEnd('\\'), StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("это и есть папка сборки");
        int copied = 0, removed = 0;
        foreach (var pbo in pbos)
        {
            var name = Path.GetFileName(pbo);
            var d = Path.Combine(dest, name);
            var fs = new FileInfo(pbo);
            var fd = new FileInfo(d);
            if (!fd.Exists || fd.Length != fs.Length || fd.LastWriteTimeUtc != fs.LastWriteTimeUtc) { File.Copy(pbo, d, true); copied++; }
            var srcSigns = BiSign.FindFor(pbo).ToList();
            var names = new HashSet<string>(srcSigns.Select(Path.GetFileName), StringComparer.OrdinalIgnoreCase);
            foreach (var s in srcSigns)
            {
                var sd = Path.Combine(dest, Path.GetFileName(s));
                if (!File.Exists(sd) || !SameFile(s, sd)) { File.Copy(s, sd, true); copied++; }
            }
            foreach (var old in BiSign.FindFor(d).Where(x => !names.Contains(Path.GetFileName(x))))
            {
                File.Delete(old);
                removed++;
            }
        }
        string keyNote = "";
        if (keys && key != null)
        {
            var parent = Path.GetFileName(dest).Equals("addons", StringComparison.OrdinalIgnoreCase) ? Path.GetDirectoryName(dest) : null;
            var kd = parent == null ? null : new[] { "keys", "Keys" }.Select(k => Path.Combine(parent, k)).FirstOrDefault(Directory.Exists);
            if (kd != null) { PutBikey(key, kd); keyNote = ", ключ в " + kd; }
        }
        Log("ok", $"→ {dest}: обновлено файлов {copied}" + (removed > 0 ? $", удалено старых подписей {removed}" : "") + keyNote, "МОД");
    }

    // ---------------------------------------------------------------- audit

    private static List<string> ModPboDirs(string root)
    {
        var dirs = new List<string>();
        foreach (var n in new[] { "addons", "optionals" })
        {
            var d = Path.Combine(root, n);
            if (Directory.Exists(d)) dirs.Add(d);
        }
        if (dirs.Count == 0) dirs.Add(root);
        return dirs;
    }

    private static object AuditMod(string folder, BiKey selected, List<(string File, BiKey Key)> known)
    {
        var root = ModRoot(folder);
        if (!Directory.Exists(root)) return new { root, name = Path.GetFileName(root), error = "папка не найдена" };
        var dirs = ModPboDirs(root);
        var pbos = dirs.SelectMany(d => Directory.EnumerateFiles(d, "*.pbo")).OrderBy(f => f, StringComparer.OrdinalIgnoreCase).ToList();
        var rows = new List<object>();
        var signers = new List<BiKey>();
        int valid = 0, invalid = 0, unsigned = 0, clash = 0, mineMissing = 0;
        var mlodFound = new List<(string, List<(string Name, long Size)>)>();
        foreach (var f in pbos)
        {
            List<SignState> s;
            string error = null;
            try { var arc = PboArchive.Open(f); s = SignInfo(arc, selected, known); var ml = arc.MlodModels(); if (ml.Count > 0) mlodFound.Add((f, ml)); }
            catch (Exception e) { s = []; error = e.Message; }
            if (error == null && s.Count == 0) unsigned++;
            valid += s.Count(x => x.Valid);
            invalid += s.Count(x => !x.Valid);
            clash += s.Count(x => x.NameClash);
            if (NeedsMySign(s)) mineMissing++;
            foreach (var bs in BiSign.FindFor(f))
            {
                try { var k = BiSign.Read(bs).Key; if (!signers.Any(x => x.SameKey(k))) signers.Add(k); } catch { }
            }
            var fi = new FileInfo(f);
            rows.Add(new
            {
                path = f, name = fi.Name, dir = fi.DirectoryName, sizeText = HumanSize(fi.Length),
                signs = error != null ? (object)new { error } : s.Select(x => new
                {
                    name = x.Name, version = x.Version, bits = x.Bits, fingerprint = x.Fingerprint, valid = x.Valid,
                    reason = x.Reason, bisign = x.Bisign, mine = x.Mine, nameClash = x.NameClash, knownAs = x.KnownAs,
                }).ToList(),
            });
        }

        var orphans = dirs.SelectMany(d => Directory.EnumerateFiles(d, "*.bisign"))
            .Where(b => { var p = OrphanTarget(b); return p == null || !File.Exists(p); })
            .Select(Path.GetFileName).ToList();

        var keysDir = new[] { "keys", "Keys", "key", "Key" }.Select(k => Path.Combine(root, k)).FirstOrDefault(Directory.Exists);
        List<(string File, BiKey Key)> modKeys = keysDir == null ? [] : Directory.EnumerateFiles(keysDir, "*.bikey").Select(f => (File: f, Key: TryKey(f))).Where(x => x.Key != null).ToList();
        var keys = modKeys.Select(k => new
        {
            file = Path.GetFileName(k.File), name = k.Key.Name, fingerprint = k.Key.Fingerprint,
            used = signers.Any(s => s.SameKey(k.Key)), mine = k.Key.SameKey(selected),
        }).ToList();

        var issues = new List<object>();
        void Issue(string level, string text) => issues.Add(new { level, text });
        if (pbos.Count == 0) Issue("warning", "PBO не найдены (ищутся в addons, optionals или в самой папке)");
        if (invalid > 0) Issue("danger", $"Недействительных подписей: {invalid} — PBO менялись после подписи, сервер их не пустит");
        if (unsigned > 0) Issue("warning", $"PBO без подписи: {unsigned}");
        foreach (var (pbo, list) in mlodFound)
            Issue("warning", $"{Path.GetFileName(pbo)}: модели не бинаризованы (MLOD): {PboArchive.DescribeMlod(list.Select(x => (x.Name, x.Size)).ToList())} — игра бинаризует их при каждой загрузке");
        if (orphans.Count > 0) Issue("warning", $"Лишние .bisign без своего PBO: {orphans.Count} ({string.Join(", ", orphans.Take(5))}{(orphans.Count > 5 ? ", …" : "")})");
        if (clash > 0) Issue("warning", $"Подписи другим ключом с тем же именем, что у вашего: {clash}");
        foreach (var k in signers.Where(k => !modKeys.Any(x => x.Key.SameKey(k))))
            Issue("warning", $"Ключа {k.Name} ({k.Fingerprint}) нет в " + (keysDir == null ? "папке keys (её нет)" : Path.GetFileName(keysDir)));
        foreach (var k in keys.Where(k => !k.used))
            Issue("info", $"{k.file} в {Path.GetFileName(keysDir)} не подходит ни к одной подписи мода");
        if (signers.Count > 1) Issue("info", "Подписи разными ключами: " + string.Join(", ", signers.Select(k => k.Name)));
        if (issues.Count == 0) Issue("ok", "Всё в порядке: все PBO подписаны, подписи действительны, ключи на месте");

        return new
        {
            root, name = Path.GetFileName(root), keysDir,
            counts = new { pbo = pbos.Count, valid, invalid, unsigned, orphans = orphans.Count, keys = modKeys.Count, toSign = mineMissing },
            pbos = rows, orphans, keys, issues,
        };
    }

    /// <summary>"x.pbo.key.bisign" → "x.pbo" next to it.</summary>
    private static string OrphanTarget(string bisign)
    {
        var n = Path.GetFileName(bisign);
        int i = n.LastIndexOf(".pbo.", StringComparison.OrdinalIgnoreCase);
        return i < 0 ? null : Path.Combine(Path.GetDirectoryName(bisign), n[..(i + 4)]);
    }

    /// <summary>
    /// Re-sign only what is broken: no valid signature at all, or our own signature is stale.
    /// PBOs validly signed by someone else's key are left as they are.
    /// </summary>
    private static bool NeedsMySign(List<SignState> s) =>
        s.Count == 0 || !s.Any(x => x.Valid) || s.Any(x => x.Mine && !x.Valid);

    private async Task<object> FixMod(string folder, string key, List<string> actions)
    {
        var root = ModRoot(folder);
        var selected = TryKey(key);
        bool wantsKey = actions.Contains("resign") || actions.Contains("bikey");
        if (wantsKey && selected == null) throw new FileNotFoundException("Укажите приватный ключ .biprivatekey");
        var dirs = ModPboDirs(root);

        if (actions.Contains("clean"))
        {
            int n = 0;
            foreach (var b in dirs.SelectMany(d => Directory.EnumerateFiles(d, "*.bisign")).ToList())
            {
                var target = OrphanTarget(b);
                string why = null;
                if (target == null || !File.Exists(target)) why = "нет PBO";
                else
                {
                    try { why = BiSign.Read(b).Verify(PboArchive.Open(target)); }
                    catch (Exception e) { why = e.Message; }
                }
                if (why == null) continue;
                File.Delete(b);
                n++;
                Log("ok", $"Удалён {Path.GetFileName(b)} ({why})", "МОД");
            }
            Log("info", $"Лишних подписей удалено: {n}", "МОД");
        }

        if (actions.Contains("resign"))
        {
            var todo = dirs.SelectMany(d => Directory.EnumerateFiles(d, "*.pbo"))
                .Where(f => { try { return NeedsMySign(SignInfo(PboArchive.Open(f), selected, null)); } catch { return false; } })
                .ToList();
            int ok = 0, failed = 0, done = 0;
            foreach (var f in todo)
            {
                Progress("mod", done, todo.Count, Path.GetFileName(f));
                try { var bs = await SignPbo(key, f); ok++; Log("ok", $"{Path.GetFileName(f)} → {Path.GetFileName(bs)}", "МОД"); }
                catch (Exception e) { failed++; Log("error", $"{Path.GetFileName(f)}: {e.Message}", "МОД"); }
                Progress("mod", ++done, todo.Count, Path.GetFileName(f));
            }
            Log(failed > 0 ? "error" : "ok", $"Переподписано: {ok}, ошибок {failed}", "МОД");
        }

        if (actions.Contains("bikey"))
        {
            var kd = new[] { "keys", "Keys", "key", "Key" }.Select(k => Path.Combine(root, k)).FirstOrDefault(Directory.Exists) ?? Path.Combine(root, "keys");
            PutBikey(selected, kd);
        }

        return await Task.Run(() => AuditMod(root, selected, KnownKeys(key)));
    }
}
