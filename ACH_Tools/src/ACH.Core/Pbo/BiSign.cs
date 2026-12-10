using System.Numerics;
using System.Security.Cryptography;
using System.Text;

namespace ACH.Core.Pbo;

/// <summary>Public half of a BI key (.bikey, .biprivatekey or the copy embedded in a .bisign).</summary>
public sealed class BiKey
{
    public string Name = "";
    public int Bits;
    public uint Exponent;
    public uint AlgId = 0x2400; // CALG_RSA_SIGN
    public byte[] Modulus = []; // little-endian, as stored by CryptoAPI

    /// <summary>Writes the public half as a .bikey, byte-for-byte what DSCreateKey produces.</summary>
    public void WriteBikey(string path)
    {
        using var ms = new MemoryStream();
        using (var w = new BinaryWriter(ms, Encoding.Latin1, leaveOpen: true))
        {
            w.Write(Encoding.UTF8.GetBytes(Name)); w.Write((byte)0);
            w.Write(20 + Modulus.Length);
            w.Write((byte)6); w.Write((byte)2); w.Write((ushort)0); w.Write(AlgId);
            w.Write(Encoding.ASCII.GetBytes("RSA1")); w.Write(Bits); w.Write(Exponent);
            w.Write(Modulus);
        }
        File.WriteAllBytes(path, ms.ToArray());
    }

    /// <summary>Short fingerprint of the modulus — equal fingerprints mean the same key pair.</summary>
    public string Fingerprint => System.Convert.ToHexString(SHA1.HashData(Modulus))[..16];

    public bool SameKey(BiKey other) => other != null && Exponent == other.Exponent && Modulus.AsSpan().SequenceEqual(other.Modulus);

    /// <summary>Reads a CryptoAPI PUBLICKEYBLOB/PRIVATEKEYBLOB (RSA1/RSA2) and keeps the public part.</summary>
    internal static BiKey ReadBlob(BinaryReader br, string name, int blobLen)
    {
        long end = br.BaseStream.Position + blobLen;
        byte type = br.ReadByte();
        br.ReadByte(); br.ReadUInt16(); // version, reserved
        uint alg = br.ReadUInt32();
        var magic = Encoding.ASCII.GetString(br.ReadBytes(4));
        if (!(type == 6 && magic == "RSA1") && !(type == 7 && magic == "RSA2"))
            throw new InvalidDataException("не RSA-ключ BI");
        var k = new BiKey { Name = name, AlgId = alg, Bits = br.ReadInt32(), Exponent = br.ReadUInt32() };
        if (k.Bits <= 0 || k.Bits > 16384) throw new InvalidDataException("неверная длина ключа");
        k.Modulus = br.ReadBytes(k.Bits / 8);
        br.BaseStream.Position = end;
        return k;
    }

    /// <summary>Reads a .bikey or .biprivatekey file (name + blob).</summary>
    public static BiKey Read(string path)
    {
        using var br = new BinaryReader(File.OpenRead(path), Encoding.Latin1);
        var name = BiSign.ReadZ(br);
        int len = br.ReadInt32();
        return ReadBlob(br, name, len);
    }
}

/// <summary>.bisign file: the signer's public key and three RSA signatures over PBO hashes (DSSignFile v2/v3).</summary>
public sealed class BiSign
{
    public string Path = "";
    public BiKey Key;
    public uint Version;
    public byte[] Sig1 = [], Sig2 = [], Sig3 = [];

    public string Name => Key?.Name ?? "";

    internal static string ReadZ(BinaryReader br)
    {
        var b = new List<byte>(32);
        for (byte c; (c = br.ReadByte()) != 0;) b.Add(c);
        return Encoding.UTF8.GetString(b.ToArray());
    }

    public static BiSign Read(string path)
    {
        using var br = new BinaryReader(File.OpenRead(path), Encoding.Latin1);
        var s = new BiSign { Path = path };
        var name = ReadZ(br);
        s.Key = BiKey.ReadBlob(br, name, br.ReadInt32());
        s.Sig1 = br.ReadBytes(br.ReadInt32());
        s.Version = br.ReadUInt32();
        s.Sig2 = br.ReadBytes(br.ReadInt32());
        s.Sig3 = br.ReadBytes(br.ReadInt32());
        if (s.Sig3.Length == 0) throw new InvalidDataException("обрезанный .bisign");
        return s;
    }

    /// <summary>All "&lt;pbo&gt;.*.bisign" files next to a PBO.</summary>
    public static IEnumerable<string> FindFor(string pbo)
    {
        var dir = System.IO.Path.GetDirectoryName(pbo);
        if (string.IsNullOrEmpty(dir)) dir = ".";
        return Directory.Exists(dir)
            ? Directory.EnumerateFiles(dir, System.IO.Path.GetFileName(pbo) + ".*.bisign").OrderBy(f => f, StringComparer.OrdinalIgnoreCase)
            : [];
    }

    /// <summary>
    /// Checks the three signatures against the PBO with the key embedded in the .bisign.
    /// Returns null when the signature matches, otherwise the reason it does not.
    /// </summary>
    public string Verify(PboArchive pbo)
    {
        if (pbo.Hash == null) return "у PBO нет контрольной суммы SHA1";
        if (Version is not (2 or 3)) return $"неизвестная версия подписи v{Version}";
        int len = Key.Bits / 8;
        byte[] nameHash = NameHash(pbo);
        byte[] prefix = PrefixBytes(pbo);

        byte[] h1 = pbo.Hash;
        byte[] h2 = SHA1.HashData([.. h1, .. nameHash, .. prefix]);
        byte[] h3 = SHA1.HashData([.. FileHash(pbo, Version), .. nameHash, .. prefix]);

        if (!Check(Sig1, h1, len)) return "PBO изменён после подписи (не совпадает хеш 1)";
        if (!Check(Sig2, h2, len)) return "не совпадает хеш 2 (имена файлов / префикс)";
        if (!Check(Sig3, h3, len)) return "не совпадает хеш 3 (содержимое скриптов/конфигов)";
        return null;
    }

    private bool Check(byte[] sig, byte[] hash, int len)
    {
        if (sig.Length != len) return false;
        var n = new BigInteger(Key.Modulus, isUnsigned: true, isBigEndian: false);
        var m = BigInteger.ModPow(new BigInteger(sig, isUnsigned: true, isBigEndian: false), Key.Exponent, n);
        var got = m.ToByteArray(isUnsigned: true, isBigEndian: true);
        if (got.Length > len) return false;
        var padded = new byte[len];
        got.CopyTo(padded, len - got.Length);
        return padded.AsSpan().SequenceEqual(Pad(hash, len));
    }

    /// <summary>PKCS#1 v1.5 padding with the SHA1 DigestInfo prefix, big-endian.</summary>
    private static byte[] Pad(byte[] hash, int len)
    {
        byte[] info = [0x00, 0x30, 0x21, 0x30, 0x09, 0x06, 0x05, 0x2b, 0x0e, 0x03, 0x02, 0x1a, 0x05, 0x00, 0x04, 0x14];
        var b = new byte[len];
        b[1] = 1;
        for (int i = 2; i < len - info.Length - hash.Length; i++) b[i] = 0xFF;
        info.CopyTo(b, len - info.Length - hash.Length);
        hash.CopyTo(b, len - hash.Length);
        return b;
    }

    private static byte[] PrefixBytes(PboArchive pbo)
    {
        var p = pbo.Properties.FirstOrDefault(x => x.Key.Equals("prefix", StringComparison.OrdinalIgnoreCase)).Value;
        if (string.IsNullOrEmpty(p)) return [];
        if (!p.EndsWith('\\')) p += "\\";
        return Encoding.UTF8.GetBytes(p);
    }

    private static IEnumerable<PboEntry> Sorted(PboArchive pbo) =>
        pbo.Entries.Where(e => e.DataSize > 0)
            .OrderBy(e => e.Name.Replace('/', '\\').ToLowerInvariant(), StringComparer.Ordinal);

    private static byte[] NameHash(PboArchive pbo)
    {
        using var sha = IncrementalHash.CreateHash(HashAlgorithmName.SHA1);
        foreach (var e in Sorted(pbo))
            sha.AppendData(Encoding.UTF8.GetBytes(e.Name.Replace('/', '\\').ToLowerInvariant()));
        return sha.GetHashAndReset();
    }

    private static readonly HashSet<string> V2Skip = ["paa", "jpg", "p3d", "tga", "rvmat", "lip", "ogg", "wss", "png", "rtm", "pac", "fxy", "wrp"];
    private static readonly HashSet<string> V3Take = ["sqf", "inc", "bikb", "ext", "fsm", "sqm", "hpp", "cfg", "sqs", "h", "sqfc"];

    private static byte[] FileHash(PboArchive pbo, uint version)
    {
        using var sha = IncrementalHash.CreateHash(HashAlgorithmName.SHA1);
        bool any = false;
        using var fs = File.OpenRead(pbo.Path);
        foreach (var e in Sorted(pbo))
        {
            var ext = System.IO.Path.GetExtension(e.Name).TrimStart('.').ToLowerInvariant();
            if (version == 2 ? V2Skip.Contains(ext) : !V3Take.Contains(ext)) continue;
            fs.Position = e.DataOffset;
            var data = new byte[e.DataSize];
            fs.ReadExactly(data);
            sha.AppendData(data);
            any = true;
        }
        if (!any) sha.AppendData(Encoding.ASCII.GetBytes(version == 2 ? "nothing" : "gnihton"));
        return sha.GetHashAndReset();
    }
}
