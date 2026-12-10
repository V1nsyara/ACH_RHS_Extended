using ACH.Core.Bi;
using ACH.Core.Vfs;

namespace ACH.Core.Config;

/// <summary>One config file of a unit (a PBO can hold several config.bin/config.cpp in subfolders).</summary>
public sealed class UnitConfig
{
    public VfsUnit Unit;
    public string Rel = "";
    public RapFile Rap;
    public string Error;
    public bool IsGame;
    public string Display => Unit.Name + (Rel.Contains('\\') ? "\\" + Rel : "");
    public List<string> Patches = [];
    public List<string> Requires = [];
}

public static class ConfigLoader
{
    private static readonly HashSet<string> TextExt = new(StringComparer.OrdinalIgnoreCase)
        { ".cpp", ".hpp", ".h", ".inc", ".ext", ".cfg", ".txt", ".sqf", ".fsm", ".xml", ".rvmat" };

    /// <summary>config.bin / config.cpp files of a unit (text configs go through CfgConvert).</summary>
    public static async Task<List<UnitConfig>> LoadAsync(VfsUnit u, string cfgConvert, bool isGame = false)
    {
        var res = new List<UnitConfig>();
        var cfgs = u.Files
            .Where(f => Path.GetFileName(f) is var n && (n.Equals("config.bin", StringComparison.OrdinalIgnoreCase) || n.Equals("config.cpp", StringComparison.OrdinalIgnoreCase)))
            .GroupBy(f => Path.GetDirectoryName(f) ?? "", StringComparer.OrdinalIgnoreCase)
            .Select(g => g.OrderBy(f => f.EndsWith(".bin", StringComparison.OrdinalIgnoreCase) ? 0 : 1).First())
            .OrderBy(f => f.Count(c => c == '\\')).ThenBy(f => f, StringComparer.OrdinalIgnoreCase)
            .ToList();
        string temp = null;
        try
        {
            foreach (var rel in cfgs)
            {
                var c = new UnitConfig { Unit = u, Rel = rel, IsGame = isGame };
                try
                {
                    var data = u.Read(rel);
                    if (RapConfig.IsRap(data)) c.Rap = RapFile.Parse(data);
                    else
                    {
                        string src;
                        if (u is FolderUnit fu) src = fu.Full(rel);
                        else
                        {
                            if (temp == null)
                            {
                                temp = Path.Combine(Path.GetTempPath(), "achtools_cfg_" + Guid.NewGuid().ToString("N"));
                                foreach (var f in u.Files.Where(f => TextExt.Contains(Path.GetExtension(f))))
                                {
                                    var d = Path.Combine(temp, f);
                                    Directory.CreateDirectory(Path.GetDirectoryName(d));
                                    File.WriteAllBytes(d, u.Read(f));
                                }
                            }
                            src = Path.Combine(temp, rel);
                        }
                        var dst = Path.Combine(Path.GetTempPath(), $"achtools_{Guid.NewGuid():N}.bin");
                        try
                        {
                            var r = await ToolRunner.RunAsync(cfgConvert, ["-bin", "-dst", dst, src], Path.GetDirectoryName(src), 120_000);
                            if (r.ExitCode != 0 || !File.Exists(dst) || new FileInfo(dst).Length == 0)
                                throw new InvalidDataException("CfgConvert: " + (r.TimedOut ? "таймаут" : LastLine(r.Output)));
                            c.Rap = RapFile.Parse(File.ReadAllBytes(dst));
                        }
                        finally { try { File.Delete(dst); } catch { } }
                    }
                    ReadPatches(c);
                }
                catch (Exception e) { c.Error = e.Message; }
                res.Add(c);
            }
        }
        finally { if (temp != null) try { Directory.Delete(temp, true); } catch { } }
        return res;
    }

    private static string LastLine(string s) =>
        s.Split('\n').Select(l => l.Trim()).LastOrDefault(l => l.Length > 0) ?? "ошибка";

    private static void ReadPatches(UnitConfig c)
    {
        var patches = c.Rap.Entries(c.Rap.Root).FirstOrDefault(e => e.Kind == RapKind.Class && e.Name.Equals("CfgPatches", StringComparison.OrdinalIgnoreCase));
        if (patches == null) return;
        foreach (var p in c.Rap.Entries(patches.Body).Where(e => e.Kind == RapKind.Class))
        {
            c.Patches.Add(p.Name);
            var req = c.Rap.Entries(p.Body).FirstOrDefault(e => e.Kind == RapKind.Array && e.Name.Equals("requiredAddons", StringComparison.OrdinalIgnoreCase));
            if (req != null) c.Requires.AddRange(RapFile.Strings(req.Value));
        }
    }
}

/// <summary>A class of the merged config: where it was defined, its base, and how mods changed it.</summary>
public sealed class CfgNode
{
    public string Name = "";
    public CfgNode Parent;
    public Dictionary<string, CfgNode> Kids;
    public List<CfgNode> Order;
    public List<(int Src, int Body)> Defs = [];
    public string Base = "";
    public List<(int Src, string From, string To)> BaseChanges;
    public bool Extern = true;
    public int DeletedBy = -1;

    public string Path => Parent == null ? "" : Parent.Parent == null ? Name : Parent.Path + "/" + Name;
    public int KidCount => Order?.Count ?? 0;
}

public sealed class CfgProp
{
    public string Name = "";
    public string Value = "";
    public int Src;
    public string From = ""; // class path where the value lives (for inherited ones)
    public List<(int Src, string Value)> History = [];
    public object Raw;
}

/// <summary>
/// Configs of many addons merged the way the game does it: load order from requiredAddons,
/// later definitions update classes, values and (with a warning in the RPT) base classes.
/// Values are read from the rap files only when a class is opened.
/// </summary>
public sealed class ConfigTree
{
    public readonly List<UnitConfig> Sources;
    public readonly CfgNode Root = new() { Extern = false };
    public readonly List<CfgNode> All = [];
    private readonly Dictionary<CfgNode, CfgNode> _baseCache = [];

    private ConfigTree(List<UnitConfig> ordered) { Sources = ordered; }

    public static ConfigTree Build(List<UnitConfig> configs, Action<int, int, string> progress = null)
    {
        // game first, then mods: every mod depends on the game in practice (CBA/A3_Data_F), even when the chain
        // goes through a mod that is not loaded here
        var ok = configs.Where(c => c.Rap != null).ToList();
        var t = new ConfigTree([.. LoadOrder(ok.Where(c => c.IsGame).ToList()), .. LoadOrder(ok.Where(c => !c.IsGame).ToList())]);
        for (int i = 0; i < t.Sources.Count; i++)
        {
            progress?.Invoke(i, t.Sources.Count, t.Sources[i].Display);
            t.Merge(t.Root, t.Sources[i].Rap, t.Sources[i].Rap.Root, i);
        }
        return t;
    }

    /// <summary>Stable topological order by CfgPatches/requiredAddons (unknown requirements are ignored).</summary>
    public static List<UnitConfig> LoadOrder(List<UnitConfig> list)
    {
        var provider = new Dictionary<string, UnitConfig>(StringComparer.OrdinalIgnoreCase);
        foreach (var c in list) foreach (var p in c.Patches) provider.TryAdd(p, c);
        var placed = new HashSet<UnitConfig>();
        var order = new List<UnitConfig>(list.Count);
        var left = new List<UnitConfig>(list);
        while (left.Count > 0)
        {
            int before = order.Count;
            for (int i = 0; i < left.Count; i++)
            {
                var c = left[i];
                bool ready = c.Requires.All(r => !provider.TryGetValue(r, out var pr) || pr == c || placed.Contains(pr));
                if (!ready) continue;
                order.Add(c); placed.Add(c); left.RemoveAt(i); i--;
            }
            if (order.Count == before) { order.Add(left[0]); placed.Add(left[0]); left.RemoveAt(0); } // cycle
        }
        return order;
    }

    private CfgNode Kid(CfgNode node, string name)
    {
        node.Kids ??= new Dictionary<string, CfgNode>(StringComparer.OrdinalIgnoreCase);
        if (node.Kids.TryGetValue(name, out var k)) return k;
        k = new CfgNode { Name = string.Intern(name), Parent = node };
        node.Kids[name] = k;
        (node.Order ??= []).Add(k);
        All.Add(k);
        return k;
    }

    private void Merge(CfgNode node, RapFile f, int body, int src)
    {
        foreach (var e in f.Entries(body))
        {
            switch (e.Kind)
            {
                case RapKind.Class:
                {
                    var k = Kid(node, e.Name);
                    var b = f.BaseOf(e.Body);
                    if (k.Extern) { k.Base = b; k.Extern = false; }
                    else if (!k.Base.Equals(b, StringComparison.OrdinalIgnoreCase))
                    {
                        (k.BaseChanges ??= []).Add((src, k.Base, b));
                        k.Base = b;
                    }
                    k.DeletedBy = -1;
                    k.Defs.Add((src, e.Body));
                    Merge(k, f, e.Body, src);
                    break;
                }
                case RapKind.Extern:
                    Kid(node, e.Name);
                    break;
                case RapKind.Delete:
                    if (node.Kids != null && node.Kids.TryGetValue(e.Name, out var d)) d.DeletedBy = src;
                    break;
            }
        }
    }

    // ---------------------------------------------------------------- queries

    public CfgNode Find(string path)
    {
        var n = Root;
        foreach (var part in path.Split('/', StringSplitOptions.RemoveEmptyEntries))
        {
            if (n.Kids == null || !n.Kids.TryGetValue(part, out n)) return null;
        }
        return n;
    }

    /// <summary>The class a base name refers to: the container's own classes, its inherited classes, then outer scopes.</summary>
    public CfgNode BaseOf(CfgNode node)
    {
        if (node.Base.Length == 0 || node.Parent == null) return null;
        if (_baseCache.TryGetValue(node, out var cached)) return cached;
        _baseCache[node] = null; // guard against cycles
        CfgNode found = null, externOnly = null;
        for (var c = node.Parent; c != null && found == null; c = c.Parent)
        {
            if (c.Kids != null && c.Kids.TryGetValue(node.Base, out var k) && k != node)
            {
                if (!k.Extern) { found = k; break; }
                externOnly ??= k;
            }
            int guard = 0;
            for (var b = BaseOf(c); b != null && guard++ < 64; b = BaseOf(b))
                if (b.Kids != null && b.Kids.TryGetValue(node.Base, out var bk) && bk != node && !bk.Extern) { found = bk; break; }
        }
        found ??= externOnly;
        _baseCache[node] = found;
        return found;
    }

    public List<CfgNode> Chain(CfgNode node)
    {
        var l = new List<CfgNode>();
        var seen = new HashSet<CfgNode> { node };
        for (var b = BaseOf(node); b != null && seen.Add(b); b = BaseOf(b)) l.Add(b);
        return l;
    }

    /// <summary>Values defined in the class itself, merged over all its definitions in load order.</summary>
    public List<CfgProp> OwnProps(CfgNode node)
    {
        var map = new Dictionary<string, CfgProp>(StringComparer.OrdinalIgnoreCase);
        var order = new List<CfgProp>();
        foreach (var (src, body) in node.Defs)
        {
            var f = Sources[src].Rap;
            foreach (var e in f.Entries(body))
            {
                if (e.Kind is not (RapKind.Value or RapKind.Array or RapKind.ArrayAppend)) continue;
                string shown = RapFile.Show(e.Value);
                if (!map.TryGetValue(e.Name, out var p))
                {
                    p = new CfgProp { Name = e.Kind == RapKind.Value ? e.Name : e.Name + "[]", Src = src, Value = e.Kind == RapKind.ArrayAppend ? "+= " + shown : shown, Raw = e.Value, From = node.Path };
                    map[e.Name] = p;
                    order.Add(p);
                }
                else
                {
                    p.History.Add((p.Src, p.Value));
                    p.Value = e.Kind == RapKind.ArrayAppend ? p.Value + " += " + shown : shown;
                    p.Raw = e.Value;
                    p.Src = src;
                }
            }
        }
        return order;
    }

    /// <summary>Own values plus inherited ones not overridden (From = the class that holds the value).</summary>
    public List<CfgProp> AllProps(CfgNode node)
    {
        var res = OwnProps(node);
        var have = new HashSet<string>(res.Select(p => p.Name), StringComparer.OrdinalIgnoreCase);
        foreach (var b in Chain(node))
            foreach (var p in OwnProps(b))
                if (have.Add(p.Name)) res.Add(p);
        return res;
    }

    public IEnumerable<CfgNode> Search(string q, int limit)
    {
        q = q.Trim();
        if (q.Contains('/')) { var n = Find(q); if (n != null) return [n]; q = q[(q.LastIndexOf('/') + 1)..]; }
        if (q.Length == 0) return [];
        return All.Where(n => n.Name.Contains(q, StringComparison.OrdinalIgnoreCase))
            .OrderBy(n => n.Name.Equals(q, StringComparison.OrdinalIgnoreCase) ? 0 : n.Name.StartsWith(q, StringComparison.OrdinalIgnoreCase) ? 1 : 2)
            .ThenBy(n => n.Extern ? 1 : 0)
            .ThenBy(n => n.Name.Length)
            .Take(limit);
    }
}
