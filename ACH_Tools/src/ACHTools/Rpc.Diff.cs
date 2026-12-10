using System.Text;
using ACH.Core.Config;
using ACH.Core.Text;
using ACH.Core.Vfs;

namespace ACHTools;

/// <summary>Compare two PBOs (or a PBO and an addon folder): files added/removed/changed, line diff of text and configs.</summary>
internal sealed partial class Rpc
{
    private static readonly HashSet<string> DiffTextExt = new(StringComparer.OrdinalIgnoreCase)
    {
        ".cpp", ".hpp", ".h", ".inc", ".sqf", ".sqs", ".fsm", ".ext", ".xml", ".txt", ".md", ".cfg", ".rvmat", ".bisurf",
        ".html", ".json", ".sqm", ".bikb", ".csv", ".bin", ".lip", ".surface", "",
    };

    private void RegisterDiff()
    {
        On("diff.units", async p =>
        {
            var a = Need(p, "a", "первый PBO / папка");
            var b = Need(p, "b", "второй PBO / папка");
            return await Task.Run(() =>
            {
                var ua = VfsUnit.Open(a);
                var ub = VfsUnit.Open(b);
                var setA = ua.Files.ToDictionary(f => f, StringComparer.OrdinalIgnoreCase);
                var setB = ub.Files.ToDictionary(f => f, StringComparer.OrdinalIgnoreCase);
                var names = setA.Keys.Union(setB.Keys, StringComparer.OrdinalIgnoreCase)
                    .OrderBy(n => n.ToLowerInvariant(), StringComparer.Ordinal).ToList();
                var files = new List<object>();
                int added = 0, removed = 0, changed = 0, same = 0, done = 0;
                foreach (var n in names)
                {
                    if (++done % 50 == 0) Progress("diff", done, names.Count, n);
                    bool inA = setA.TryGetValue(n, out var na), inB = setB.TryGetValue(n, out var nb);
                    long sa = inA ? ua.Size(na) : -1, sb = inB ? ub.Size(nb) : -1;
                    string st;
                    if (!inA) { st = "added"; added++; }
                    else if (!inB) { st = "removed"; removed++; }
                    else if (sa != sb || !ua.Read(na).AsSpan().SequenceEqual(ub.Read(nb))) { st = "changed"; changed++; }
                    else { st = "same"; same++; }
                    files.Add(new
                    {
                        name = n, status = st,
                        sizeA = sa, sizeB = sb,
                        sizeAText = sa < 0 ? "" : HumanSize(sa), sizeBText = sb < 0 ? "" : HumanSize(sb),
                        text = DiffTextExt.Contains(Path.GetExtension(n)),
                    });
                }
                Progress("diff", names.Count, names.Count, "");
                Log(added + removed + changed > 0 ? "info" : "ok",
                    $"Сравнение {ua.Name} ↔ {ub.Name}: добавлено {added}, удалено {removed}, изменено {changed}, без изменений {same}", "DIFF");
                return new
                {
                    a = new { path = a, name = ua.Name, kind = ua.Kind, prefix = ua.Prefix, files = ua.Files.Count },
                    b = new { path = b, name = ub.Name, kind = ub.Kind, prefix = ub.Prefix, files = ub.Files.Count },
                    added, removed, changed, same, files,
                };
            });
        });

        On("diff.file", async p =>
        {
            var a = Need(p, "a", "первый PBO / папка");
            var b = Need(p, "b", "второй PBO / папка");
            var name = Need(p, "name", "файл");
            return await Task.Run(() =>
            {
                var ua = VfsUnit.Open(a);
                var ub = VfsUnit.Open(b);
                string ta = TextOf(ua, name), tb = TextOf(ub, name);
                if (ta == null && tb == null) return (object)new { binary = true };
                var la = ta == null ? Array.Empty<string>() : LineDiff.Split(ta);
                var lb = tb == null ? Array.Empty<string>() : LineDiff.Split(tb);
                var hunks = LineDiff.Diff(la, lb);
                if (hunks == null) return new { tooBig = true, linesA = la.Length, linesB = lb.Length };
                return new
                {
                    linesA = la.Length, linesB = lb.Length,
                    plus = hunks.Sum(h => h.Lines.Count(l => l.Op == '+')),
                    minus = hunks.Sum(h => h.Lines.Count(l => l.Op == '-')),
                    hunks = hunks.Select(h => new { a = h.A, b = h.B, lines = h.Lines.Select(l => new { op = l.Op.ToString(), a = l.A, b = l.B, t = l.Text }).ToList() }).ToList(),
                };
            });
        });
    }

    /// <summary>Text of a file for diffing: rapified configs/rvmats are derapified; binary files → null.</summary>
    private static string TextOf(VfsUnit u, string name)
    {
        var rel = u.Files.FirstOrDefault(f => f.Equals(name, StringComparison.OrdinalIgnoreCase));
        if (rel == null) return null;
        var d = u.Read(rel);
        if (RapConfig.IsRap(d)) return RapConfig.Derapify(d);
        int probe = Math.Min(d.Length, 8000);
        for (int i = 0; i < probe; i++) if (d[i] == 0) return null;
        return Encoding.UTF8.GetString(d).TrimStart('﻿');
    }
}
