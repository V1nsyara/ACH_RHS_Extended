using ACH.Core.Pbo;

namespace ACH.Core.Vfs;

/// <summary>Game virtual paths: lowercase, backslashes, no leading slash.</summary>
public static class Vpath
{
    public static string Norm(string p)
    {
        if (string.IsNullOrEmpty(p)) return "";
        var s = p.Replace('/', '\\').Trim().TrimStart('\\').ToLowerInvariant();
        while (s.Contains("\\\\")) s = s.Replace("\\\\", "\\");
        return s;
    }

    /// <summary>64-bit FNV-1a of a normalized path (1.5M paths → collision chance ~1e-7).</summary>
    public static ulong Hash(string norm)
    {
        ulong h = 14695981039346656037UL;
        foreach (char c in norm) { h ^= c; h *= 1099511628211UL; }
        return h;
    }

    public static string Join(string prefix, string rel) =>
        Norm(string.IsNullOrEmpty(prefix) ? rel : prefix.TrimEnd('\\') + "\\" + rel);
}

/// <summary>A set of files under one prefix: a PBO, or an unpacked addon folder (prefix from $PBOPREFIX$).</summary>
public abstract class VfsUnit
{
    public string Path = "";
    public string Prefix = "";
    public abstract string Kind { get; }
    /// <summary>Relative paths with backslashes, in BI order.</summary>
    public abstract IReadOnlyList<string> Files { get; }
    public abstract byte[] Read(string rel);
    public abstract long Size(string rel);
    public abstract DateTime Time(string rel);
    public string Name => System.IO.Path.GetFileName(Path.TrimEnd('\\'));
    public string Virtual(string rel) => Vpath.Join(Prefix, rel);

    public static bool IsAddonFolder(string d) =>
        File.Exists(System.IO.Path.Combine(d, "config.cpp")) || File.Exists(System.IO.Path.Combine(d, "config.bin")) ||
        File.Exists(System.IO.Path.Combine(d, "$PBOPREFIX$")) || File.Exists(System.IO.Path.Combine(d, "$PBOPREFIX$.txt")) ||
        File.Exists(System.IO.Path.Combine(d, "$PREFIX$"));

    public static VfsUnit Open(string path) =>
        File.Exists(path) ? new PboUnit(path) : new FolderUnit(path);

    /// <summary>
    /// Units under a dropped path: a PBO; an addon folder; or every PBO and addon folder inside a mod/source folder.
    /// </summary>
    public static List<VfsUnit> Discover(string path)
    {
        var list = new List<VfsUnit>();
        if (File.Exists(path))
        {
            if (path.EndsWith(".pbo", StringComparison.OrdinalIgnoreCase)) list.Add(new PboUnit(path));
            return list;
        }
        if (!Directory.Exists(path)) throw new DirectoryNotFoundException("Не найдено: " + path);
        if (IsAddonFolder(path)) { list.Add(new FolderUnit(path)); return list; }
        foreach (var f in Directory.EnumerateFiles(path, "*.pbo", SearchOption.AllDirectories).OrderBy(f => f, StringComparer.OrdinalIgnoreCase))
            list.Add(new PboUnit(f));
        void Walk(string d, int depth)
        {
            foreach (var sub in Directory.EnumerateDirectories(d).OrderBy(x => x, StringComparer.OrdinalIgnoreCase))
            {
                var n = System.IO.Path.GetFileName(sub);
                if (n.StartsWith('.')) continue;
                if (IsAddonFolder(sub)) list.Add(new FolderUnit(sub));
                else if (depth < 3) Walk(sub, depth + 1);
            }
        }
        Walk(path, 0);
        return list;
    }
}

public sealed class PboUnit : VfsUnit
{
    public readonly PboArchive Archive;
    private readonly Dictionary<string, PboEntry> _map = new(StringComparer.OrdinalIgnoreCase);
    private readonly List<string> _files = [];

    public PboUnit(string path)
    {
        Path = path;
        Archive = PboArchive.Open(path);
        Prefix = Archive.Prefix;
        foreach (var e in Archive.Entries)
        {
            var rel = e.Name.Replace('/', '\\');
            if (_map.TryAdd(rel, e)) _files.Add(rel);
        }
    }

    public override string Kind => "PBO";
    public override IReadOnlyList<string> Files => _files;
    public override byte[] Read(string rel) => Archive.Read(_map[rel]);
    public override long Size(string rel) => _map[rel].Size;
    public override DateTime Time(string rel) => _map[rel].TimeStamp > 0 ? _map[rel].Time : DateTime.MinValue;
    public PboEntry Entry(string rel) => _map.GetValueOrDefault(rel);
}

public sealed class FolderUnit : VfsUnit
{
    private readonly List<string> _files;
    private readonly string _root;

    public FolderUnit(string folder, IEnumerable<string> exclude = null)
    {
        _root = System.IO.Path.GetFullPath(folder);
        Path = _root;
        Prefix = PboArchive.GuessPrefix(_root);
        _files = PboArchive.ListFiles(_root, exclude ?? PboArchive.DefaultExclude).Select(f => f.Rel.Replace('/', '\\')).ToList();
    }

    public override string Kind => "Папка";
    public override IReadOnlyList<string> Files => _files;
    public override byte[] Read(string rel) => File.ReadAllBytes(System.IO.Path.Combine(_root, rel));
    public override long Size(string rel) => new FileInfo(System.IO.Path.Combine(_root, rel)).Length;
    public override DateTime Time(string rel) => File.GetLastWriteTime(System.IO.Path.Combine(_root, rel));
    public string Full(string rel) => System.IO.Path.Combine(_root, rel);
}
