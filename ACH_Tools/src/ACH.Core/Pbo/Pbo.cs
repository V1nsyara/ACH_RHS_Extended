using System.Security.Cryptography;
using System.Text;
using ACH.Core.IO;

namespace ACH.Core.Pbo;

public sealed class PboEntry
{
    public string Name = "";
    public uint Mime;
    public int OriginalSize, Reserved, TimeStamp, DataSize;
    public long DataOffset;

    public const uint MimeVers = 0x56657273, MimeCprs = 0x43707273, MimeEnco = 0x456e6372;
    public bool Compressed => Mime == MimeCprs && OriginalSize > 0 && OriginalSize != DataSize;
    public int Size => Compressed ? OriginalSize : DataSize;
    public DateTime Time => DateTimeOffset.FromUnixTimeSeconds(TimeStamp).LocalDateTime;
}

/// <summary>PBO archive: reading (incl. LZSS-compressed entries) and writing with header properties and SHA1.</summary>
public sealed class PboArchive
{
    public string Path = "";
    public readonly List<(string Key, string Value)> Properties = [];
    public readonly List<PboEntry> Entries = [];
    public byte[] Hash; // trailing SHA1, if present

    public string Prefix => Properties.FirstOrDefault(p => p.Key.Equals("prefix", StringComparison.OrdinalIgnoreCase)).Value ?? "";

    public static PboArchive Open(string path)
    {
        var a = new PboArchive { Path = path };
        using var fs = File.OpenRead(path);
        using var br = new BinaryReader(fs, Encoding.Latin1);
        string Z()
        {
            var b = new List<byte>(64);
            for (byte c; (c = br.ReadByte()) != 0;) b.Add(c);
            return Encoding.UTF8.GetString(b.ToArray());
        }
        bool first = true;
        for (;;)
        {
            var e = new PboEntry { Name = Z(), Mime = br.ReadUInt32(), OriginalSize = br.ReadInt32(), Reserved = br.ReadInt32(), TimeStamp = br.ReadInt32(), DataSize = br.ReadInt32() };
            if (e.Name.Length == 0)
            {
                if (first && e.Mime == PboEntry.MimeVers)
                {
                    for (string k; (k = Z()).Length > 0;) a.Properties.Add((k, Z()));
                    first = false;
                    continue;
                }
                break; // terminator
            }
            first = false;
            a.Entries.Add(e);
        }
        long off = fs.Position;
        foreach (var e in a.Entries) { e.DataOffset = off; off += e.DataSize; }
        if (off + 21 <= fs.Length)
        {
            fs.Position = off;
            if (br.ReadByte() == 0) a.Hash = br.ReadBytes(20);
        }
        return a;
    }

    /// <summary>p3d entries stored as MLOD (not binarized). The game still loads them, but binarizes them in memory on every load:
    /// spawning freezes for seconds and the PBO is several times bigger. Reads only the 4-byte header of each model.</summary>
    public List<(string Name, long Size)> MlodModels()
    {
        var r = new List<(string, long)>();
        using var fs = File.OpenRead(Path);
        var magic = new byte[4];
        foreach (var e in Entries)
        {
            if (!e.Name.EndsWith(".p3d", StringComparison.OrdinalIgnoreCase) || e.Compressed || e.DataSize < 4) continue;
            fs.Position = e.DataOffset;
            fs.ReadExactly(magic);
            if (Encoding.ASCII.GetString(magic) == "MLOD") r.Add((e.Name, e.DataSize));
        }
        return r;
    }

    /// <summary>The same check before packing: p3d files of a file list that are MLOD.</summary>
    public static List<(string Rel, long Size)> FindMlod(IEnumerable<(string Full, string Rel)> files)
    {
        var r = new List<(string, long)>();
        var magic = new byte[4];
        foreach (var f in files)
        {
            if (!f.Rel.EndsWith(".p3d", StringComparison.OrdinalIgnoreCase)) continue;
            using var fs = File.OpenRead(f.Full);
            if (fs.Length >= 4 && fs.Read(magic, 0, 4) == 4 && Encoding.ASCII.GetString(magic) == "MLOD") r.Add((f.Rel, fs.Length));
        }
        return r;
    }

    public static string DescribeMlod(List<(string Rel, long Size)> l) =>
        string.Join(", ", l.Take(6).Select(x => $"{System.IO.Path.GetFileName(x.Rel)} {x.Size / 1048576.0:0.#} МБ")) + (l.Count > 6 ? $", … (всего {l.Count})" : "");

    public byte[] Read(PboEntry e)
    {
        using var fs = File.OpenRead(Path);
        fs.Position = e.DataOffset;
        var data = new byte[e.DataSize];
        fs.ReadExactly(data);
        if (!e.Compressed) return data;
        int ip = 0;
        return Lzss.Decompress(data, ref ip, e.OriginalSize, Lzss.Checksum.None);
    }

    /// <summary>Extracts entries (all when <paramref name="names"/> is null) into <paramref name="dest"/>, keeping folders.</summary>
    public int Extract(string dest, IEnumerable<string> names = null, bool writePrefixFile = true, Action<string> progress = null)
    {
        var set = names == null ? null : new HashSet<string>(names, StringComparer.OrdinalIgnoreCase);
        int n = 0;
        var root = System.IO.Path.GetFullPath(dest);
        foreach (var e in Entries)
        {
            if (set != null && !set.Contains(e.Name)) continue;
            var target = System.IO.Path.GetFullPath(System.IO.Path.Combine(root, e.Name.Replace('/', '\\').TrimStart('\\')));
            if (!target.StartsWith(root, StringComparison.OrdinalIgnoreCase)) throw new InvalidDataException("Недопустимый путь в PBO: " + e.Name);
            Directory.CreateDirectory(System.IO.Path.GetDirectoryName(target));
            File.WriteAllBytes(target, Read(e));
            if (e.TimeStamp > 0) try { File.SetLastWriteTime(target, e.Time); } catch { }
            progress?.Invoke(e.Name);
            n++;
        }
        if (writePrefixFile && set == null && Prefix.Length > 0)
            File.WriteAllText(System.IO.Path.Combine(root, "$PBOPREFIX$"), Prefix);
        return n;
    }

    // ------------------------------------------------------------------ write

    public static readonly string[] DefaultExclude =
        ["*.pbo", "*.bisign", "thumbs.db", "desktop.ini", "*.bak", "*.tmp", "*.psd", "*.blend", "*.blend1", ".git*", ".vs*", "$PBOPREFIX$", "$PREFIX$", "*.dep3d.cfg"];

    /// <summary>Files that <see cref="Pack"/> puts into the PBO, in BI order (lowercase, ordinal).</summary>
    public static List<(string Full, string Rel)> ListFiles(string folder, IEnumerable<string> exclude = null, string skipPath = null)
    {
        folder = System.IO.Path.GetFullPath(folder);
        var masks = (exclude ?? DefaultExclude).Select(GlobToRegex).ToArray();
        var skip = skipPath == null ? null : System.IO.Path.GetFullPath(skipPath);
        return Directory.EnumerateFiles(folder, "*", SearchOption.AllDirectories)
            .Select(f => (Full: f, Rel: System.IO.Path.GetRelativePath(folder, f)))
            .Where(f => !masks.Any(m => m.IsMatch(System.IO.Path.GetFileName(f.Rel)) || m.IsMatch(f.Rel)))
            .Where(f => skip == null || !string.Equals(System.IO.Path.GetFullPath(f.Full), skip, StringComparison.OrdinalIgnoreCase))
            .OrderBy(f => f.Rel.Replace('/', '\\').ToLowerInvariant(), StringComparer.Ordinal) // BI order: lowercase, ordinal
            .ToList();
    }

    /// <summary>Packs a folder (no compression, like Addon Builder's pack-only mode).</summary>
    public static (int Files, long Bytes) Pack(string folder, string pboPath, string prefix, IEnumerable<string> exclude = null,
        IEnumerable<(string, string)> extraProps = null, Action<string> progress = null) =>
        PackFiles(ListFiles(folder, exclude, pboPath), pboPath, prefix, extraProps, progress);

    /// <summary>Packs an explicit file list (<see cref="ListFiles"/> output, possibly with substituted files such as a rapified config.bin).</summary>
    public static (int Files, long Bytes) PackFiles(List<(string Full, string Rel)> files, string pboPath, string prefix,
        IEnumerable<(string, string)> extraProps = null, Action<string> progress = null)
    {
        Directory.CreateDirectory(System.IO.Path.GetDirectoryName(System.IO.Path.GetFullPath(pboPath)));
        var tmp = pboPath + ".tmp";
        long bytes = 0;
        using (var fs = new FileStream(tmp, FileMode.Create, FileAccess.ReadWrite))
        {
            using (var w = new BinaryWriter(fs, Encoding.UTF8, leaveOpen: true))
            {
                void Z(string s) { w.Write(Encoding.UTF8.GetBytes(s)); w.Write((byte)0); }
                // header extension
                Z(""); w.Write(PboEntry.MimeVers); w.Write(0); w.Write(0); w.Write(0); w.Write(0);
                if (!string.IsNullOrEmpty(prefix)) { Z("prefix"); Z(prefix.Trim('\\')); }
                foreach (var (k, v) in extraProps ?? []) { Z(k); Z(v); }
                Z("");
                foreach (var f in files)
                {
                    var fi = new FileInfo(f.Full);
                    Z(f.Rel.Replace('/', '\\'));
                    w.Write(0u); w.Write(0); w.Write(0);
                    w.Write((int)new DateTimeOffset(fi.LastWriteTimeUtc).ToUnixTimeSeconds());
                    w.Write((int)fi.Length);
                }
                Z(""); w.Write(0u); w.Write(0); w.Write(0); w.Write(0); w.Write(0);
                foreach (var f in files)
                {
                    using var src = File.OpenRead(f.Full);
                    src.CopyTo(fs);
                    bytes += src.Length;
                    progress?.Invoke(f.Rel);
                }
            }
            fs.Flush();
            fs.Position = 0;
            var sha = SHA1.HashData(fs);
            fs.Position = fs.Length;
            fs.WriteByte(0);
            fs.Write(sha);
        }
        File.Move(tmp, pboPath, true);
        return (files.Count, bytes);
    }

    /// <summary>Prefix for a folder: $PBOPREFIX$ / $PREFIX$ file, else the folder name.</summary>
    public static string GuessPrefix(string folder)
    {
        foreach (var n in new[] { "$PBOPREFIX$", "$PBOPREFIX$.txt", "$PREFIX$" })
        {
            var f = System.IO.Path.Combine(folder, n);
            if (!File.Exists(f)) continue;
            var line = File.ReadAllLines(f).Select(l => l.Trim()).FirstOrDefault(l => l.Length > 0) ?? "";
            if (line.StartsWith("prefix", StringComparison.OrdinalIgnoreCase) && line.Contains('='))
                line = line[(line.IndexOf('=') + 1)..].Trim().TrimEnd(';').Trim('"');
            if (line.Length > 0) return line.Trim('\\');
        }
        return new DirectoryInfo(folder).Name;
    }

    private static System.Text.RegularExpressions.Regex GlobToRegex(string glob) =>
        new("^" + System.Text.RegularExpressions.Regex.Escape(glob).Replace(@"\*", ".*").Replace(@"\?", ".") + "$",
            System.Text.RegularExpressions.RegexOptions.IgnoreCase);

    /// <summary>Checks the trailing SHA1 against the content.</summary>
    public bool? VerifyHash()
    {
        if (Hash == null) return null;
        using var fs = File.OpenRead(Path);
        long len = Entries.Count == 0 ? fs.Length - 21 : Entries[^1].DataOffset + Entries[^1].DataSize;
        using var sha = IncrementalHash.CreateHash(HashAlgorithmName.SHA1);
        var buf = new byte[1 << 16];
        long left = len;
        while (left > 0)
        {
            int n = fs.Read(buf, 0, (int)Math.Min(buf.Length, left));
            if (n <= 0) break;
            sha.AppendData(buf, 0, n);
            left -= n;
        }
        return sha.GetHashAndReset().AsSpan().SequenceEqual(Hash);
    }
}
