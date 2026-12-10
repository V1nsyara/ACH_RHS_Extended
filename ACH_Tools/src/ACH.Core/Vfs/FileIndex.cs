using ACH.Core.Pbo;

namespace ACH.Core.Vfs;

/// <summary>
/// "Which game paths exist": hashes of virtual paths from PBO headers and unpacked folders, with the source of each.
/// PBO headers are cached by path + size + mtime, so re-indexing the game takes a moment.
/// </summary>
public sealed class FileIndex
{
    public readonly List<string> Sources = [];
    private readonly Dictionary<ulong, int> _map = [];

    private sealed record PboHeader(long Size, DateTime Time, ulong[] Hashes);
    private static readonly Dictionary<string, PboHeader> HeaderCache = new(StringComparer.OrdinalIgnoreCase);
    private static readonly object CacheLock = new();

    public int Count => _map.Count;

    /// <summary>Source name of a path, or null when nothing provides it.</summary>
    public string Find(string path) => _map.TryGetValue(Vpath.Hash(Vpath.Norm(path)), out var i) ? Sources[i] : null;
    public bool Contains(string path) => _map.ContainsKey(Vpath.Hash(Vpath.Norm(path)));

    private int Source(string name) { Sources.Add(name); return Sources.Count - 1; }

    public void AddPbo(string pbo, string sourceName = null)
    {
        var fi = new FileInfo(pbo);
        PboHeader h;
        lock (CacheLock) HeaderCache.TryGetValue(pbo, out h);
        if (h == null || h.Size != fi.Length || h.Time != fi.LastWriteTimeUtc)
        {
            var a = PboArchive.Open(pbo);
            h = new PboHeader(fi.Length, fi.LastWriteTimeUtc, a.Entries.Select(e => Vpath.Hash(Vpath.Join(a.Prefix, e.Name))).ToArray());
            lock (CacheLock) HeaderCache[pbo] = h;
        }
        int s = Source(sourceName ?? Path.GetFileName(pbo));
        foreach (var x in h.Hashes) _map.TryAdd(x, s);
    }

    public void AddUnit(VfsUnit u, string sourceName = null)
    {
        int s = Source(sourceName ?? u.Name);
        foreach (var f in u.Files) _map.TryAdd(Vpath.Hash(u.Virtual(f)), s);
    }

    /// <summary>A folder whose relative paths are virtual paths (P: drive or any unpacked tree).</summary>
    public void AddRoot(string root, string sourceName = null)
    {
        int s = Source(sourceName ?? root);
        foreach (var f in Directory.EnumerateFiles(root, "*", SearchOption.AllDirectories))
            _map.TryAdd(Vpath.Hash(Vpath.Norm(Path.GetRelativePath(root, f))), s);
    }

    // ---------------------------------------------------------------- library: what the game and the mods provide

    /// <summary>Game + DLC folders (everything except !Workshop and @mods at the game root).</summary>
    public static IEnumerable<string> GamePbos(string arma3)
    {
        if (string.IsNullOrEmpty(arma3) || !Directory.Exists(arma3)) yield break;
        foreach (var d in Directory.EnumerateDirectories(arma3))
        {
            var n = Path.GetFileName(d);
            if (n.StartsWith('!') || n.StartsWith('@')) continue;
            foreach (var f in Directory.EnumerateFiles(d, "*.pbo", SearchOption.AllDirectories)) yield return f;
        }
    }

    public static IEnumerable<string> WorkshopPbos(string arma3)
    {
        var w = string.IsNullOrEmpty(arma3) ? null : Path.Combine(arma3, "!Workshop");
        if (w == null || !Directory.Exists(w)) yield break;
        foreach (var f in Directory.EnumerateFiles(w, "*.pbo", SearchOption.AllDirectories)) yield return f;
    }

    /// <summary>
    /// A user folder: drive root (P:) → virtual root; otherwise every PBO inside plus every unpacked addon ($PBOPREFIX$).
    /// </summary>
    public void AddFolder(string folder, Action<string> progress = null)
    {
        var full = Path.GetFullPath(folder);
        if (Path.GetPathRoot(full)?.TrimEnd('\\').Equals(full.TrimEnd('\\'), StringComparison.OrdinalIgnoreCase) == true)
        {
            progress?.Invoke(full);
            AddRoot(full, full);
            return;
        }
        foreach (var u in VfsUnit.Discover(full))
        {
            progress?.Invoke(u.Name);
            try
            {
                if (u is PboUnit p) AddPbo(p.Path);
                else AddUnit(u, u.Path);
            }
            catch { }
        }
    }
}
