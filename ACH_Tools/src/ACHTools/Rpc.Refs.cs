using ACH.Core.Check;
using ACH.Core.Config;
using ACH.Core.Vfs;

namespace ACHTools;

/// <summary>Path check: every file referenced by configs, models, rvmats and scripts must exist in the sources or the library.</summary>
internal sealed partial class Rpc
{
    private static FileIndex _libIndex;
    private static string _libKey;

    private void RegisterRefs()
    {
        On("refs.check", async p =>
        {
            var inputs = List(p, "inputs");
            if (inputs.Count == 0) throw new ArgumentException("Добавьте аддон, мод или PBO для проверки");
            bool game = Bool(p, "game", true), workshop = Bool(p, "workshop");
            var folders = List(p, "folders");
            var tools = Settings.Current.Paths();
            if (Bool(p, "reindex")) _libIndex = null;
            return await Task.Run(async () =>
            {
                var lib = Library(tools.Arma3, game, workshop, folders);
                var units = new List<VfsUnit>();
                foreach (var i in inputs)
                {
                    try { units.AddRange(VfsUnit.Discover(i)); }
                    catch (Exception e) { Log("error", $"{i}: {e.Message}", "ПУТИ"); }
                }
                if (units.Count == 0) throw new InvalidOperationException("В указанных папках нет PBO и аддонов");
                var own = new FileIndex();
                foreach (var u in units) own.AddUnit(u, u.Name);

                var refs = new List<FileRef>();
                var errors = new List<string>();
                int done = 0, total = units.Sum(u => u.Files.Count);
                foreach (var u in units)
                {
                    foreach (var c in await ConfigLoader.LoadAsync(u, tools.CfgConvert))
                    {
                        if (c.Error != null) { errors.Add($"{c.Display}: {c.Error}"); continue; }
                        refs.AddRange(RefScanner.FromConfig(c));
                    }
                    foreach (var f in u.Files)
                    {
                        if (++done % 50 == 0) Progress("refs", done, total, u.Name + "\\" + f);
                        var ext = Path.GetExtension(f).ToLowerInvariant();
                        if (ext is not (".p3d" or ".rvmat" or ".sqf" or ".sqs" or ".fsm" or ".bisurf")) continue;
                        try
                        {
                            var from = u.Name + "\\" + f;
                            var data = u.Read(f);
                            refs.AddRange(ext switch
                            {
                                ".p3d" => RefScanner.FromModel(from, data),
                                ".rvmat" or ".bisurf" => RefScanner.FromRvmat(from, data),
                                _ => RefScanner.FromScript(from, data),
                            });
                        }
                        catch (Exception e) { errors.Add($"{u.Name}\\{f}: {e.Message}"); }
                    }
                }
                Progress("refs", total, total, "");

                var items = refs.GroupBy(r => Vpath.Norm(r.Path)).Select(g =>
                {
                    string found = own.Find(g.Key) ?? lib.Find(g.Key);
                    string status = found != null ? "ok" : "missing", alt = null;
                    if (found == null && Path.GetExtension(g.Key) is ".tga" or ".png")
                    {
                        var paa = Path.ChangeExtension(g.Key, ".paa");
                        var fa = own.Find(paa) ?? lib.Find(paa);
                        if (fa != null) { status = "alt"; found = fa; alt = Path.GetFileName(paa); }
                    }
                    return new
                    {
                        path = g.First().Path.TrimStart('\\'),
                        status, found, alt,
                        count = g.Count(),
                        refs = g.Take(30).Select(r => new { from = r.From, ctx = r.Context, kind = r.Kind }).ToList(),
                    };
                }).OrderBy(x => x.status == "missing" ? 0 : x.status == "alt" ? 1 : 2).ThenBy(x => x.path, StringComparer.OrdinalIgnoreCase).ToList();

                int missing = items.Count(x => x.status == "missing");
                foreach (var e in errors.Take(20)) Log("warn", e, "ПУТИ");
                Log(missing > 0 ? "warn" : "ok", $"Проверка путей: {units.Count} аддонов, ссылок {refs.Count} ({items.Count} разных), не найдено {missing}", "ПУТИ");
                return new
                {
                    units = units.Select(u => new { name = u.Name, kind = u.Kind, prefix = u.Prefix, path = u.Path }).ToList(),
                    library = lib.Count, libSources = lib.Sources.Count,
                    total = refs.Count, missing, items, errors,
                };
            });
        });
    }

    /// <summary>File index of the game, the Workshop mods and user folders; reused while the choice does not change.</summary>
    private FileIndex Library(string arma3, bool game, bool workshop, List<string> folders)
    {
        var key = $"{arma3}|{game}|{workshop}|{string.Join(";", folders)}";
        if (_libIndex != null && _libKey == key) return _libIndex;
        var idx = new FileIndex();
        var pbos = new List<(string Pbo, string Name)>();
        if (game) pbos.AddRange(FileIndex.GamePbos(arma3).Select(f => (f, "игра · " + Path.GetFileName(f))));
        if (workshop) pbos.AddRange(FileIndex.WorkshopPbos(arma3).Select(f => (f, ModName(f) + " · " + Path.GetFileName(f))));
        Log("info", $"Индекс библиотеки: {pbos.Count} PBO" + (folders.Count > 0 ? $" + папок {folders.Count}" : ""), "ПУТИ");
        int i = 0;
        foreach (var (pbo, name) in pbos)
        {
            if (++i % 100 == 0) Progress("refs", i, pbos.Count, Path.GetFileName(pbo));
            try { idx.AddPbo(pbo, name); } catch { }
        }
        foreach (var f in folders.Where(Directory.Exists))
        {
            try { idx.AddFolder(f, n => Progress("refs", 0, 1, n)); }
            catch (Exception e) { Log("warn", $"{f}: {e.Message}", "ПУТИ"); }
        }
        Log("ok", $"Библиотека: {idx.Count:N0} файлов", "ПУТИ");
        _libIndex = idx; _libKey = key;
        return idx;
    }

    /// <summary>"…\!Workshop\@CBA_A3\addons\x.pbo" → "@CBA_A3".</summary>
    private static string ModName(string pbo)
    {
        var d = Path.GetDirectoryName(pbo);
        while (d != null && !Path.GetFileName(d).StartsWith('@')) d = Path.GetDirectoryName(d);
        return d == null ? "мод" : Path.GetFileName(d);
    }
}
