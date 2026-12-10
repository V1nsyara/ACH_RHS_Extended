using ACH.Core.Config;
using ACH.Core.Vfs;

namespace ACHTools;

/// <summary>Merged class tree over many PBOs/mods: inheritance, where each value comes from, what mods override.</summary>
internal sealed partial class Rpc
{
    private static ConfigTree _tree;

    private void RegisterCfgTree()
    {
        On("cfgtree.load", async p =>
        {
            var inputs = List(p, "inputs");
            bool game = Bool(p, "game", true);
            var tools = Settings.Current.Paths();
            if (!game && inputs.Count == 0) throw new ArgumentException("Добавьте моды/PBO или включите «Игра Arma 3»");
            return await Task.Run(async () =>
            {
                var configs = new List<UnitConfig>();
                var units = new List<(VfsUnit U, bool Game)>();
                if (game)
                {
                    // dta (bin.pbo, core) first, as the game does
                    foreach (var f in FileIndex.GamePbos(tools.Arma3)
                                 .OrderBy(f => f.Contains("\\Dta\\", StringComparison.OrdinalIgnoreCase) ? 0 : 1)
                                 .ThenBy(f => f, StringComparer.OrdinalIgnoreCase))
                        try { units.Add((new PboUnit(f), true)); } catch { }
                }
                foreach (var i in inputs)
                {
                    try { units.AddRange(VfsUnit.Discover(i).Select(u => (u, false))); }
                    catch (Exception e) { Log("error", $"{i}: {e.Message}", "CFG"); }
                }
                Log("info", $"Загрузка конфигов: {units.Count} PBO/папок", "CFG");
                int done = 0;
                foreach (var (u, g) in units)
                {
                    if (++done % 20 == 0 || !g) Progress("cfg", done, units.Count, u.Name);
                    if (!u.Files.Any(f => Path.GetFileName(f) is var n && (n.Equals("config.bin", StringComparison.OrdinalIgnoreCase) || n.Equals("config.cpp", StringComparison.OrdinalIgnoreCase)))) continue;
                    configs.AddRange(await ConfigLoader.LoadAsync(u, tools.CfgConvert, g));
                }
                foreach (var c in configs.Where(c => c.Error != null)) Log("warn", $"{c.Display}: {c.Error}", "CFG");
                var t = ConfigTree.Build(configs, (i, n, s) => { if (i % 50 == 0) Progress("cfg", i, n, s); });
                _tree = t;
                Progress("cfg", 1, 1, "");
                int mods = t.Sources.Count(s => !s.IsGame);
                Log("ok", $"Классов: {t.All.Count:N0}, конфигов: {t.Sources.Count} (модов: {mods})", "CFG");
                return new
                {
                    classes = t.All.Count,
                    sources = t.Sources.Select((s, i) => new { i, name = s.Display, game = s.IsGame, patches = s.Patches }).Where(s => !s.game).ToList(),
                    gameSources = t.Sources.Count(s => s.IsGame),
                    errors = configs.Where(c => c.Error != null).Select(c => $"{c.Display}: {c.Error}").ToList(),
                    roots = Kids(t, t.Root),
                };
            });
        });

        On("cfgtree.kids", p =>
        {
            var t = Tree();
            var n = t.Find(Str(p, "path")) ?? throw new KeyNotFoundException("Класс не найден");
            return Kids(t, n);
        });

        On("cfgtree.search", p =>
        {
            var t = Tree();
            return t.Search(Str(p, "q"), 300).Select(n => new { path = n.Path, name = n.Name, ext = n.Extern, mod = TouchedByMod(t, n) }).ToList();
        });

        On("cfgtree.class", p =>
        {
            var t = Tree();
            var n = t.Find(Need(p, "path", "класс")) ?? throw new KeyNotFoundException("Класс не найден");
            bool inherited = Bool(p, "inherited", true);
            var chain = t.Chain(n);
            var props = inherited ? t.AllProps(n) : t.OwnProps(n);
            string Src(int i) => t.Sources[i].Display;
            return new
            {
                path = n.Path, name = n.Name, @base = n.Base, ext = n.Extern,
                deletedBy = n.DeletedBy >= 0 ? Src(n.DeletedBy) : null,
                baseFound = n.Base.Length == 0 || t.BaseOf(n) != null,
                chain = chain.Select(c => new { path = c.Path, name = c.Name, ext = c.Extern }).ToList(),
                defs = n.Defs.Select(d => new { src = Src(d.Src), game = t.Sources[d.Src].IsGame }).ToList(),
                baseChanges = (n.BaseChanges ?? []).Select(b => new { src = Src(b.Src), from = b.From, to = b.To }).ToList(),
                props = props.Select(x => new
                {
                    name = x.Name, value = x.Value, src = Src(x.Src), game = t.Sources[x.Src].IsGame,
                    from = x.From, own = x.From == n.Path,
                    history = x.History.Select(h => new { src = Src(h.Src), value = h.Value }).ToList(),
                }).ToList(),
                kids = n.Order?.Select(k => k.Name).ToList() ?? [],
            };
        });

        On("cfgtree.conflicts", p =>
        {
            var t = Tree();
            var list = new List<object>();
            foreach (var n in t.All)
            {
                // only definitions that set values count: containers like CfgVehicles are declared by every mod
                var modDefs = n.Defs.Where(d => !t.Sources[d.Src].IsGame && t.Sources[d.Src].Rap.Entries(d.Body)
                        .Any(e => e.Kind is RapKind.Value or RapKind.Array or RapKind.ArrayAppend))
                    .Select(d => t.Sources[d.Src].Display).Distinct().ToList();
                var bc = n.BaseChanges?.Where(b => !t.Sources[b.Src].IsGame).ToList();
                bool multi = modDefs.Count >= 2;
                bool rebased = bc is { Count: > 0 };
                if (!multi && !rebased) continue;
                list.Add(new
                {
                    path = n.Path,
                    kind = rebased ? "base" : "multi",
                    text = rebased
                        ? string.Join("; ", bc.Select(b => $"база {(b.From.Length > 0 ? b.From : "—")} → {(b.To.Length > 0 ? b.To : "—")} ({t.Sources[b.Src].Display})"))
                        : "меняют: " + string.Join(", ", modDefs),
                });
                if (list.Count >= 1000) break;
            }
            return list;
        });
    }

    private static ConfigTree Tree() => _tree ?? throw new InvalidOperationException("Сначала загрузите конфиги");

    private static bool TouchedByMod(ConfigTree t, CfgNode n) => n.Defs.Any(d => !t.Sources[d.Src].IsGame);

    private static object Kids(ConfigTree t, CfgNode n) =>
        (n.Order ?? []).OrderBy(k => k.Name, StringComparer.OrdinalIgnoreCase).Select(k => new
        {
            name = k.Name, path = k.Path, kids = k.KidCount, ext = k.Extern, deleted = k.DeletedBy >= 0,
            mod = TouchedByMod(t, k), rebased = k.BaseChanges != null, @base = k.Base,
        }).ToList();
}
