using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using System.Xml;
using System.Xml.Linq;

namespace ACHTools;

/// <summary>stringtable.xml: keys × languages, saving back into the same file (comments and order kept), key usage.</summary>
internal sealed partial class Rpc
{
    private static readonly string[] StLangs =
    [
        "Original", "English", "Russian", "German", "French", "Spanish", "Italian", "Polish", "Czech", "Portuguese",
        "Turkish", "Korean", "Japanese", "Chinese", "Chinesesimp", "Ukrainian", "Hungarian",
    ];

    private static readonly Regex StrKey = new(@"\bSTR_[A-Za-z0-9_]+", RegexOptions.Compiled);
    private static readonly HashSet<string> StScanExt = new(StringComparer.OrdinalIgnoreCase)
        { ".cpp", ".hpp", ".h", ".inc", ".sqf", ".sqs", ".fsm", ".ext", ".sqm", ".bikb" };

    private sealed class StKey
    {
        public string Id = "";
        public string Pkg = "";
        public string Cont = "";
        public Dictionary<string, string> V = [];
    }

    private void RegisterStringtable()
    {
        On("st.open", async p =>
        {
            var file = Need(p, "file", "stringtable.xml");
            if (Directory.Exists(file)) file = Path.Combine(file, "stringtable.xml");
            if (!File.Exists(file)) throw new FileNotFoundException("Нет файла: " + file);
            return await Task.Run(() => StOpen(file));
        });

        On("st.save", async p =>
        {
            var file = Need(p, "file", "stringtable.xml");
            var keys = p.GetProperty("keys").Deserialize<List<StKey>>(Json) ?? [];
            var langs = List(p, "languages");
            var project = Str(p, "project");
            return await Task.Run(() =>
            {
                StSave(file, keys, langs, project);
                Log("ok", $"Сохранено: {keys.Count} ключей → {file}", "STR");
                return StOpen(file);
            });
        });
    }

    private object StOpen(string file)
    {
        var doc = XDocument.Load(file, LoadOptions.None);
        var root = doc.Root ?? throw new InvalidDataException("Пустой XML");
        var keys = new List<StKey>();
        var packages = new List<object>();
        var langs = new List<string>();
        foreach (var pkg in root.Elements("Package"))
        {
            var pname = (string)pkg.Attribute("name") ?? "";
            var conts = new List<string>();
            void Take(XElement parent, string cont)
            {
                foreach (var k in parent.Elements("Key"))
                {
                    var key = new StKey { Id = (string)k.Attribute("ID") ?? "", Pkg = pname, Cont = cont };
                    foreach (var l in k.Elements())
                    {
                        key.V[l.Name.LocalName] = l.Value;
                        if (!langs.Contains(l.Name.LocalName)) langs.Add(l.Name.LocalName);
                    }
                    keys.Add(key);
                }
            }
            Take(pkg, "");
            foreach (var c in pkg.Elements("Container"))
            {
                var cname = (string)c.Attribute("name") ?? "";
                conts.Add(cname);
                Take(c, cname);
            }
            packages.Add(new { name = pname, containers = conts });
        }
        langs = langs.OrderBy(l => Array.IndexOf(StLangs, l) is var i && i >= 0 ? i : 99).ThenBy(l => l).ToList();

        // where keys are used: this addon (missing = used here but not defined), sibling addons count for "used"
        var dir = Path.GetDirectoryName(file);
        var ownUse = Usage(dir);
        var parent = Path.GetDirectoryName(dir);
        var allUse = new Dictionary<string, List<string>>(ownUse, StringComparer.OrdinalIgnoreCase);
        if (parent != null && Path.GetFileName(parent).Equals("addons", StringComparison.OrdinalIgnoreCase))
            foreach (var sib in Directory.EnumerateDirectories(parent).Where(d => !d.Equals(dir, StringComparison.OrdinalIgnoreCase)))
                foreach (var (k, v) in Usage(sib))
                    if (!allUse.ContainsKey(k)) allUse[k] = v;
        var defined = new HashSet<string>(keys.Select(k => k.Id), StringComparer.OrdinalIgnoreCase);
        return new
        {
            file,
            project = (string)root.Attribute("name") ?? "",
            packages, languages = langs, allLanguages = StLangs,
            keys = keys.Select(k => new { id = k.Id, pkg = k.Pkg, cont = k.Cont, v = k.V, used = allUse.ContainsKey(k.Id) }).ToList(),
            missing = ownUse.Where(u => !defined.Contains(u.Key)).Select(u => new { id = u.Key, where = u.Value.Take(5).ToList() }).OrderBy(x => x.id).ToList(),
            unused = keys.Where(k => !allUse.ContainsKey(k.Id)).Select(k => k.Id).ToList(),
        };
    }

    private static Dictionary<string, List<string>> Usage(string dir)
    {
        var res = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);
        foreach (var f in Directory.EnumerateFiles(dir, "*", SearchOption.AllDirectories))
        {
            if (!StScanExt.Contains(Path.GetExtension(f))) continue;
            string text;
            try { text = File.ReadAllText(f); } catch { continue; }
            foreach (Match m in StrKey.Matches(text))
            {
                if (!res.TryGetValue(m.Value, out var l)) res[m.Value] = l = [];
                var rel = Path.GetRelativePath(dir, f);
                if (l.Count < 5 && !l.Contains(rel)) l.Add(rel);
            }
        }
        return res;
    }

    /// <summary>
    /// Writes keys back into the existing XML in place: untouched keys, comments, blank lines and indentation stay
    /// byte-for-byte; new elements copy the indentation of their neighbours.
    /// </summary>
    private static void StSave(string file, List<StKey> keys, List<string> langOrder, string project)
    {
        var raw = File.ReadAllBytes(file);
        bool bom = raw.Length >= 3 && raw[0] == 0xEF && raw[1] == 0xBB && raw[2] == 0xBF;
        var text = Encoding.UTF8.GetString(raw).TrimStart('﻿');
        string nl = text.Contains("\r\n") ? "\r\n" : "\n";
        var indentMatch = Regex.Match(text, "\n([ \t]+)<Package");
        string unit = indentMatch.Success ? indentMatch.Groups[1].Value : "    ";

        var doc = XDocument.Parse(text, LoadOptions.PreserveWhitespace);
        var root = doc.Root;
        if (!string.IsNullOrWhiteSpace(project) && (string)root.Attribute("name") != project) root.SetAttributeValue("name", project);

        // indentation of an element = whitespace after the last newline before it
        static string IndentOf(XElement e) =>
            e.PreviousNode is XText t && t.Value.Contains('\n') ? t.Value[(t.Value.LastIndexOf('\n') + 1)..] : "";
        void RemoveWithSpace(XElement e)
        {
            if (e.PreviousNode is XText t && string.IsNullOrWhiteSpace(t.Value)) t.Remove();
            e.Remove();
        }
        // appends child after the parent's last element, before the parent's closing whitespace
        void Append(XElement parent, XElement child)
        {
            var last = parent.Elements().LastOrDefault();
            string ind = last != null ? IndentOf(last) : IndentOf(parent) + unit;
            if (last != null) { last.AddAfterSelf(new XText("\n" + ind), child); return; }
            parent.Add(new XText("\n" + ind), child, new XText("\n" + IndentOf(parent)));
        }

        var existing = root.Descendants("Key").ToList();
        var byId = new Dictionary<string, XElement>(StringComparer.OrdinalIgnoreCase);
        foreach (var e in existing) byId.TryAdd((string)e.Attribute("ID") ?? "", e);
        var keep = new HashSet<string>(keys.Select(k => k.Id), StringComparer.OrdinalIgnoreCase);
        foreach (var e in existing.Where(e => !keep.Contains((string)e.Attribute("ID") ?? ""))) RemoveWithSpace(e);

        int Rank(string l) { int i = langOrder.IndexOf(l); if (i < 0) i = Array.IndexOf(StLangs, l) + 100; return l == "Original" ? -1 : i; }

        foreach (var k in keys)
        {
            if (string.IsNullOrWhiteSpace(k.Id)) continue;
            if (!byId.TryGetValue(k.Id, out var el))
            {
                var pkgName = k.Pkg.Length > 0 ? k.Pkg : "Main";
                var pkg = root.Elements("Package").FirstOrDefault(x => ((string)x.Attribute("name") ?? "") == pkgName);
                if (pkg == null) { pkg = new XElement("Package", new XAttribute("name", pkgName)); Append(root, pkg); }
                XElement parent = pkg;
                if (k.Cont.Length > 0)
                {
                    parent = pkg.Elements("Container").FirstOrDefault(x => ((string)x.Attribute("name") ?? "") == k.Cont);
                    if (parent == null) { parent = new XElement("Container", new XAttribute("name", k.Cont)); Append(pkg, parent); }
                }
                el = new XElement("Key", new XAttribute("ID", k.Id));
                Append(parent, el);
                byId[k.Id] = el;
            }
            foreach (var (lang, val) in k.V.OrderBy(x => Rank(x.Key)))
            {
                var cur = el.Element(lang);
                if (string.IsNullOrEmpty(val)) { if (cur != null) RemoveWithSpace(cur); continue; }
                if (cur != null) { if (cur.Value != val) cur.Value = val; continue; }
                var add = new XElement(lang, val);
                // keep language order: insert before the first existing language that ranks after this one
                var before = el.Elements().FirstOrDefault(x => Rank(x.Name.LocalName) > Rank(lang));
                if (before != null) before.AddBeforeSelf(add, new XText("\n" + IndentOf(before)));
                else Append(el, add);
            }
            if (!el.HasElements && el.Nodes().All(n => n is XText)) el.RemoveNodes();
        }

        var settings = new XmlWriterSettings
        {
            Indent = false, Encoding = new UTF8Encoding(bom), NewLineChars = nl, NewLineHandling = NewLineHandling.Replace,
        };
        var tmp = file + ".tmp";
        using (var w = XmlWriter.Create(tmp, settings)) doc.Save(w);
        // backup outside the addon folder, so it never gets packed
        var bakDir = Path.Combine(Settings.Dir, "backup");
        Directory.CreateDirectory(bakDir);
        File.Copy(file, Path.Combine(bakDir, $"{Path.GetFileName(Path.GetDirectoryName(file))}_stringtable_{DateTime.Now:yyyyMMdd_HHmmss}.xml"), true);
        File.Move(tmp, file, true);
    }
}
