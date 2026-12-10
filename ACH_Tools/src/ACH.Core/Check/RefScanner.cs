using System.Text;
using System.Text.RegularExpressions;
using ACH.Core.Config;
using ACH.Core.Mlod;
using ACH.Core.Odol;
using ACH.Core.Vfs;

namespace ACH.Core.Check;

/// <summary>A file path referenced from a config, model, material or script.</summary>
public sealed record FileRef(string Path, string From, string Context, string Kind);

/// <summary>Finds file references in addon content (configs, p3d, rvmat, scripts).</summary>
public static class RefScanner
{
    private static readonly HashSet<string> FileExt = new(StringComparer.OrdinalIgnoreCase)
    {
        ".p3d", ".paa", ".pac", ".rvmat", ".sqf", ".sqs", ".fsm", ".ogg", ".wss", ".wav", ".rtm", ".bikb",
        ".jpg", ".png", ".tga", ".bisurf", ".lip", ".hpp", ".html", ".ext", ".bin", ".emat", ".wrp", ".shp",
    };

    private static readonly Regex Embedded = new(@"\\[A-Za-z0-9_\-\.]+(?:\\[A-Za-z0-9_\-\. ]+)*\.(p3d|paa|pac|rvmat|sqf|sqs|fsm|ogg|wss|wav|rtm|bikb|jpg|png|tga|bisurf|lip|hpp|html|ext)\b",
        RegexOptions.IgnoreCase | RegexOptions.Compiled);

    private static readonly Regex Quoted = new("\"([^\"\\r\\n]*)\"|'([^'\\r\\n]*)'", RegexOptions.Compiled);

    /// <summary>Path a config string points to, or null. Extension-less model/picture values get .p3d/.paa.</summary>
    public static string Candidate(string s, string key)
    {
        if (s == null) return null;
        var t = s.Trim();
        if (t.StartsWith('@')) t = t[1..];
        if (t.Length < 3 || t[0] == '#' || t[0] == '$' || t.Contains('%') || t.Contains('*') || t.Contains('\n') || t.Contains('"')) return null;
        if (!t.TrimStart('\\').Contains('\\')) return null;
        if (t.Contains(' ') && !t.TrimStart().StartsWith('\\')) return null;
        var ext = Path.GetExtension(t);
        if (FileExt.Contains(ext)) return t;
        if (ext.Length > 0 && ext.Length <= 5 && !char.IsDigit(ext[1])) return null; // some other extension
        var k = key.ToLowerInvariant();
        if (k.Contains("model") && !k.Contains("sides")) return t + ".p3d";
        if (k.Contains("picture") || k.Contains("icon") || k.Contains("texture") || k.Contains("logo") || k.Contains("image") || k == "overview")
            return t + ".paa";
        return null;
    }

    // ---------------------------------------------------------------- configs

    public static IEnumerable<FileRef> FromConfig(UnitConfig c)
    {
        var list = new List<FileRef>();
        if (c.Rap == null) return list;
        Walk(c.Rap, c.Rap.Root, "", c.Display, list);
        Functions(c, list);
        return list;
    }

    private static void Walk(RapFile f, int body, string path, string from, List<FileRef> list)
    {
        foreach (var e in f.Entries(body))
        {
            if (e.Kind == RapKind.Class) { Walk(f, e.Body, path.Length == 0 ? e.Name : path + " » " + e.Name, from, list); continue; }
            if (e.Kind is not (RapKind.Value or RapKind.Array or RapKind.ArrayAppend)) continue;
            var ctx = (path.Length == 0 ? "" : path + " » ") + e.Name + (e.Kind == RapKind.Value ? "" : "[]");
            foreach (var s in RapFile.Strings(e.Value))
            {
                var cand = Candidate(s, e.Name);
                if (cand != null) { list.Add(new FileRef(cand, from, ctx, "config")); continue; }
                foreach (Match m in Embedded.Matches(s)) list.Add(new FileRef(m.Value, from, ctx, "config"));
            }
        }
    }

    /// <summary>CfgFunctions: functions without their own file come from &lt;category file | tag file\category&gt;\fn_&lt;name&gt;.sqf.</summary>
    private static void Functions(UnitConfig c, List<FileRef> list)
    {
        var f = c.Rap;
        var root = f.Entries(f.Root).FirstOrDefault(e => e.Kind == RapKind.Class && e.Name.Equals("CfgFunctions", StringComparison.OrdinalIgnoreCase));
        if (root == null) return;
        static string Str(List<RapEntry> es, string n) => es.FirstOrDefault(e => e.Kind == RapKind.Value && e.Name.Equals(n, StringComparison.OrdinalIgnoreCase))?.Value as string;
        foreach (var tag in f.Entries(root.Body).Where(e => e.Kind == RapKind.Class))
        {
            var tagE = f.Entries(tag.Body);
            var tagName = Str(tagE, "tag") ?? tag.Name;
            var tagFile = Str(tagE, "file");
            foreach (var cat in tagE.Where(e => e.Kind == RapKind.Class))
            {
                var catE = f.Entries(cat.Body);
                var catFile = Str(catE, "file") ?? (tagFile != null ? tagFile.TrimEnd('\\') + "\\" + cat.Name : null);
                foreach (var fn in catE.Where(e => e.Kind == RapKind.Class))
                {
                    var fnE = f.Entries(fn.Body);
                    if (Str(fnE, "file") != null) continue; // checked as a plain value
                    if (catFile == null) continue;      // mission-style relative path, can't check
                    var ext = Str(fnE, "ext") ?? ".sqf";
                    list.Add(new FileRef(catFile.TrimEnd('\\') + "\\fn_" + fn.Name + ext, c.Display,
                        $"CfgFunctions » {tag.Name} » {cat.Name} » {fn.Name} ({tagName}_fnc_{fn.Name})", "function"));
                }
            }
        }
    }

    // ---------------------------------------------------------------- models

    public static IEnumerable<FileRef> FromModel(string from, byte[] data)
    {
        var list = new List<FileRef>();
        void Add(string p, string ctx, string kind)
        {
            if (string.IsNullOrWhiteSpace(p) || p.TrimStart().StartsWith('#')) return;
            list.Add(new FileRef(p, from, ctx, kind));
        }
        if (data.Length >= 4 && Encoding.ASCII.GetString(data, 0, 4) == "ODOL")
        {
            var m = OdolModel.Read(data);
            foreach (var l in m.Lods)
            {
                var lod = ACH.Core.Resolution.Name(l.Resolution);
                foreach (var t in l.Textures) Add(t, "LOD " + lod + " · текстура", "model");
                foreach (var mat in l.Materials)
                {
                    Add(mat.Name, "LOD " + lod + " · материал", "model");
                    foreach (var st in mat.Stages) Add(st.Texture, $"LOD {lod} · {Path.GetFileName(mat.Name)} · стадия {st.StageId}", "model");
                    if (!string.IsNullOrEmpty(mat.SurfaceFile)) Add(mat.SurfaceFile, $"LOD {lod} · {Path.GetFileName(mat.Name)} · surface", "model");
                }
                foreach (var p in l.Proxies) Add(p.Model + ".p3d", "LOD " + lod + " · прокси", "proxy");
            }
        }
        else if (data.Length >= 4 && Encoding.ASCII.GetString(data, 0, 4) == "MLOD")
        {
            var m = MlodModel.Read(data);
            foreach (var l in m.Lods)
            {
                var lod = ACH.Core.Resolution.Name(l.Resolution);
                foreach (var t in l.Faces.Select(x => x.Texture).Distinct(StringComparer.OrdinalIgnoreCase)) Add(t, "LOD " + lod + " · текстура", "model");
                foreach (var t in l.Faces.Select(x => x.Material).Distinct(StringComparer.OrdinalIgnoreCase)) Add(t, "LOD " + lod + " · материал", "model");
                foreach (var s in l.Selections.Where(s => s.Name.StartsWith("proxy:", StringComparison.OrdinalIgnoreCase)))
                {
                    var p = s.Name[6..];
                    int dot = p.LastIndexOf('.');
                    if (dot > 0 && p[(dot + 1)..].All(char.IsDigit)) p = p[..dot];
                    Add(p + ".p3d", "LOD " + lod + " · прокси", "proxy");
                }
            }
        }
        return list.DistinctBy(r => (Vpath.Norm(r.Path), r.Context)).ToList();
    }

    // ---------------------------------------------------------------- materials, scripts

    public static IEnumerable<FileRef> FromRvmat(string from, byte[] data)
    {
        var list = new List<FileRef>();
        if (RapConfig.IsRap(data))
        {
            var f = RapFile.Parse(data);
            Walk(f, f.Root, "", from, list);
            return list.Select(r => r with { Kind = "rvmat" }).ToList();
        }
        var text = Encoding.UTF8.GetString(data);
        foreach (Match m in Regex.Matches(text, "(\\w+)\\s*=\\s*\"([^\"]*)\""))
        {
            var cand = Candidate(m.Groups[2].Value, m.Groups[1].Value);
            if (cand != null) list.Add(new FileRef(cand, from, m.Groups[1].Value, "rvmat"));
        }
        return list;
    }

    /// <summary>Script strings that start with a backslash (absolute game paths); relative ones depend on the mission.</summary>
    public static IEnumerable<FileRef> FromScript(string from, byte[] data)
    {
        var text = Encoding.UTF8.GetString(data);
        var list = new List<FileRef>();
        int line = 1, pos = 0;
        foreach (Match m in Quoted.Matches(text))
        {
            for (; pos < m.Index; pos++) if (text[pos] == '\n') line++;
            var s = m.Groups[1].Success ? m.Groups[1].Value : m.Groups[2].Value;
            if (!s.StartsWith('\\')) continue;
            var cand = Candidate(s, "");
            if (cand != null) list.Add(new FileRef(cand, from, "строка " + line, "script"));
        }
        foreach (Match m in Regex.Matches(text, "#include\\s+[\"<]([^\">]+)[\">]"))
            if (m.Groups[1].Value.StartsWith('\\')) list.Add(new FileRef(m.Groups[1].Value, from, "#include", "script"));
        return list;
    }
}
