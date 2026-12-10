using System.Buffers.Binary;
using System.IO.Compression;
using System.Text;
using ACH.Core.IO;

namespace ACH.Core.Paa;

public sealed class PaaMip
{
    public int Width, Height;
    public bool Lzo;
    public int DataSize;
}

/// <summary>Arma texture (.paa/.pac). Decodes the top mipmap to RGBA8.</summary>
public sealed class PaaImage
{
    public ushort Type;
    public string Format = "";
    public int Width, Height;
    public byte[] Rgba; // top mip, RGBA8
    public readonly List<PaaMip> Mips = [];
    public readonly List<string> Taggs = [];
    public uint? AverageColor, MaxColor;
    public bool HasAlpha;
    /// <summary>SWIZ tag: for destination channels A,R,G,B the source code (0..3 = A,R,G,B; 4..7 = inverted; 8 = one).</summary>
    public byte[] Swizzle;

    public static string FormatName(ushort t) => t switch
    {
        0xFF01 => "DXT1", 0xFF02 => "DXT2", 0xFF03 => "DXT3", 0xFF04 => "DXT4", 0xFF05 => "DXT5",
        0x4444 => "ARGB4444", 0x1555 => "ARGB1555", 0x8888 => "ARGB8888", 0x8080 => "AI88", _ => $"0x{t:X4}",
    };

    public static PaaImage Load(string path) => Read(File.ReadAllBytes(path));

    public static PaaImage Read(byte[] d)
    {
        var img = new PaaImage();
        int o = 0;
        img.Type = BinaryPrimitives.ReadUInt16LittleEndian(d);
        img.Format = FormatName(img.Type);
        o = 2;
        while (o + 12 <= d.Length && Encoding.ASCII.GetString(d, o, 4) == "GGAT")
        {
            string name = Encoding.ASCII.GetString(d, o + 4, 4);
            int len = BinaryPrimitives.ReadInt32LittleEndian(d.AsSpan(o + 8));
            img.Taggs.Add(new string(name.Reverse().ToArray()));
            if (name == "CGVA" && len >= 4) img.AverageColor = BinaryPrimitives.ReadUInt32LittleEndian(d.AsSpan(o + 12));
            if (name == "CXAM" && len >= 4) img.MaxColor = BinaryPrimitives.ReadUInt32LittleEndian(d.AsSpan(o + 12));
            if (name == "GALF" && len >= 4) img.HasAlpha = (BinaryPrimitives.ReadUInt32LittleEndian(d.AsSpan(o + 12)) & 1) != 0;
            if (name == "ZIWS" && len >= 4) img.Swizzle = d.AsSpan(o + 12, 4).ToArray();
            o += 12 + len;
        }
        int nPal = BinaryPrimitives.ReadUInt16LittleEndian(d.AsSpan(o));
        o += 2 + nPal * 3;

        bool dxt = (img.Type & 0xFF00) == 0xFF00;
        bool first = true;
        while (o + 4 <= d.Length)
        {
            int w = BinaryPrimitives.ReadUInt16LittleEndian(d.AsSpan(o));
            int h = BinaryPrimitives.ReadUInt16LittleEndian(d.AsSpan(o + 2));
            o += 4;
            if (w == 0 && h == 0) break;
            var mip = new PaaMip { Lzo = (w & 0x8000) != 0 };
            mip.Width = w & 0x7FFF;
            mip.Height = h;
            mip.DataSize = d[o] | d[o + 1] << 8 | d[o + 2] << 16;
            o += 3;
            img.Mips.Add(mip);
            if (first)
            {
                img.Width = mip.Width;
                img.Height = mip.Height;
                int expected = ExpectedSize(img.Type, mip.Width, mip.Height);
                byte[] raw;
                if (dxt && mip.Lzo)
                {
                    int ip = o;
                    raw = Lzo.Decompress(d, ref ip, expected);
                }
                else if (!dxt && mip.DataSize != expected)
                {
                    int ip = o;
                    raw = Lzss.Decompress(d, ref ip, expected, Lzss.Checksum.None);
                }
                else raw = d.AsSpan(o, Math.Min(mip.DataSize, expected)).ToArray();
                img.Rgba = Decode(img.Type, raw, mip.Width, mip.Height);
                first = false;
            }
            o += mip.DataSize;
        }
        if (img.Rgba == null) throw new InvalidDataException("В PAA нет ни одного мипмапа");
        if (img.Swizzle != null) Unswizzle(img.Rgba, img.Swizzle);
        return img;
    }

    /// <summary>Undo the channel swizzle TexConvert applied (e.g. _nohq: X stored inverted in alpha), like ImageToPAA does on export.</summary>
    private static void Unswizzle(byte[] px, byte[] sw)
    {
        if (sw[0] == 0 && sw[1] == 1 && sw[2] == 2 && sw[3] == 3) return;
        ReadOnlySpan<int> rgbaOf = [3, 0, 1, 2]; // A,R,G,B → index in RGBA
        var stored = new byte[4];
        for (int i = 0; i < px.Length; i += 4)
        {
            for (int k = 0; k < 4; k++) stored[k] = px[i + k];
            for (int d = 0; d < 4; d++)
            {
                int c = sw[d];
                if (c >= 8) continue;
                byte v = stored[rgbaOf[d]];
                px[i + rgbaOf[c & 3]] = c >= 4 ? (byte)(255 - v) : v;
            }
        }
    }

    private static int ExpectedSize(ushort type, int w, int h) => type switch
    {
        0xFF01 => Math.Max(1, (w + 3) / 4) * Math.Max(1, (h + 3) / 4) * 8,
        0xFF02 or 0xFF03 or 0xFF04 or 0xFF05 => Math.Max(1, (w + 3) / 4) * Math.Max(1, (h + 3) / 4) * 16,
        0x8888 => w * h * 4,
        _ => w * h * 2,
    };

    private static byte[] Decode(ushort type, byte[] s, int w, int h)
    {
        var o = new byte[w * h * 4];
        switch (type)
        {
            case 0xFF01: DecodeDxt(s, o, w, h, 0); break;
            case 0xFF02 or 0xFF03: DecodeDxt(s, o, w, h, 3); break;
            case 0xFF04 or 0xFF05: DecodeDxt(s, o, w, h, 5); break;
            case 0x8888:
                for (int i = 0; i < w * h; i++) { o[i * 4] = s[i * 4 + 2]; o[i * 4 + 1] = s[i * 4 + 1]; o[i * 4 + 2] = s[i * 4]; o[i * 4 + 3] = s[i * 4 + 3]; }
                break;
            case 0x4444:
                for (int i = 0; i < w * h; i++)
                {
                    int v = s[i * 2] | s[i * 2 + 1] << 8;
                    o[i * 4] = (byte)(((v >> 8) & 15) * 17); o[i * 4 + 1] = (byte)(((v >> 4) & 15) * 17);
                    o[i * 4 + 2] = (byte)((v & 15) * 17); o[i * 4 + 3] = (byte)(((v >> 12) & 15) * 17);
                }
                break;
            case 0x1555:
                for (int i = 0; i < w * h; i++)
                {
                    int v = s[i * 2] | s[i * 2 + 1] << 8;
                    o[i * 4] = (byte)(((v >> 10) & 31) * 255 / 31); o[i * 4 + 1] = (byte)(((v >> 5) & 31) * 255 / 31);
                    o[i * 4 + 2] = (byte)((v & 31) * 255 / 31); o[i * 4 + 3] = (byte)((v & 0x8000) != 0 ? 255 : 0);
                }
                break;
            case 0x8080:
                for (int i = 0; i < w * h; i++) { o[i * 4] = o[i * 4 + 1] = o[i * 4 + 2] = s[i * 2]; o[i * 4 + 3] = s[i * 2 + 1]; }
                break;
            default:
                throw new NotSupportedException("Формат PAA не поддерживается: " + FormatName(type));
        }
        return o;
    }

    private static void DecodeDxt(byte[] s, byte[] o, int w, int h, int alphaMode)
    {
        int bw = Math.Max(1, (w + 3) / 4), bh = Math.Max(1, (h + 3) / 4);
        int blockSize = alphaMode == 0 ? 8 : 16;
        Span<byte> pal = stackalloc byte[16];
        Span<byte> alpha = stackalloc byte[16];
        for (int by = 0; by < bh; by++)
            for (int bx = 0; bx < bw; bx++)
            {
                int b = (by * bw + bx) * blockSize;
                if (b + blockSize > s.Length) return;
                int c = b;
                if (alphaMode == 3)
                {
                    for (int i = 0; i < 16; i++) alpha[i] = (byte)(((s[b + i / 2] >> (i % 2 * 4)) & 15) * 17);
                    c = b + 8;
                }
                else if (alphaMode == 5)
                {
                    int a0 = s[b], a1 = s[b + 1];
                    ulong bits = 0;
                    for (int i = 0; i < 6; i++) bits |= (ulong)s[b + 2 + i] << (8 * i);
                    for (int i = 0; i < 16; i++)
                    {
                        int k = (int)(bits >> (3 * i)) & 7;
                        alpha[i] = (byte)(k == 0 ? a0 : k == 1 ? a1
                            : a0 > a1 ? ((8 - k) * a0 + (k - 1) * a1) / 7
                            : k == 6 ? 0 : k == 7 ? 255 : ((6 - k) * a0 + (k - 1) * a1) / 5);
                    }
                    c = b + 8;
                }
                int c0 = s[c] | s[c + 1] << 8, c1 = s[c + 2] | s[c + 3] << 8;
                uint idx = BinaryPrimitives.ReadUInt32LittleEndian(s.AsSpan(c + 4));
                Rgb565(c0, pal, 0);
                Rgb565(c1, pal, 4);
                bool four = c0 > c1 || alphaMode != 0;
                for (int k = 0; k < 3; k++)
                {
                    pal[8 + k] = (byte)(four ? (2 * pal[k] + pal[4 + k]) / 3 : (pal[k] + pal[4 + k]) / 2);
                    pal[12 + k] = (byte)(four ? (pal[k] + 2 * pal[4 + k]) / 3 : 0);
                }
                pal[3] = pal[7] = pal[11] = 255;
                pal[15] = (byte)(four ? 255 : 0);
                for (int i = 0; i < 16; i++)
                {
                    int x = bx * 4 + i % 4, y = by * 4 + i / 4;
                    if (x >= w || y >= h) continue;
                    int k = (int)(idx >> (2 * i)) & 3;
                    int p = (y * w + x) * 4;
                    o[p] = pal[k * 4]; o[p + 1] = pal[k * 4 + 1]; o[p + 2] = pal[k * 4 + 2];
                    o[p + 3] = alphaMode == 0 ? pal[k * 4 + 3] : alpha[i];
                }
            }
    }

    private static void Rgb565(int c, Span<byte> pal, int at)
    {
        int r = (c >> 11) & 31, g = (c >> 5) & 63, b = c & 31;
        pal[at] = (byte)(r << 3 | r >> 2);
        pal[at + 1] = (byte)(g << 2 | g >> 4);
        pal[at + 2] = (byte)(b << 3 | b >> 2);
    }
}

/// <summary>Minimal PNG (RGBA8) encoder.</summary>
public static class Png
{
    private static readonly uint[] Crc = MakeCrc();

    private static uint[] MakeCrc()
    {
        var t = new uint[256];
        for (uint n = 0; n < 256; n++)
        {
            uint c = n;
            for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xEDB88320 ^ (c >> 1) : c >> 1;
            t[n] = c;
        }
        return t;
    }

    public static byte[] Encode(byte[] rgba, int w, int h)
    {
        using var ms = new MemoryStream();
        ms.Write([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]);
        var ihdr = new byte[13];
        BinaryPrimitives.WriteInt32BigEndian(ihdr, w);
        BinaryPrimitives.WriteInt32BigEndian(ihdr.AsSpan(4), h);
        ihdr[8] = 8; ihdr[9] = 6;
        Chunk(ms, "IHDR", ihdr);
        using (var raw = new MemoryStream())
        {
            using (var z = new ZLibStream(raw, CompressionLevel.Fastest, true))
            {
                for (int y = 0; y < h; y++)
                {
                    z.WriteByte(0);
                    z.Write(rgba, y * w * 4, w * 4);
                }
            }
            Chunk(ms, "IDAT", raw.ToArray());
        }
        Chunk(ms, "IEND", []);
        return ms.ToArray();
    }

    private static void Chunk(Stream s, string type, byte[] data)
    {
        Span<byte> b = stackalloc byte[4];
        BinaryPrimitives.WriteInt32BigEndian(b, data.Length);
        s.Write(b);
        var t = Encoding.ASCII.GetBytes(type);
        s.Write(t);
        s.Write(data);
        uint c = 0xFFFFFFFF;
        foreach (var x in t) c = Crc[(c ^ x) & 0xFF] ^ (c >> 8);
        foreach (var x in data) c = Crc[(c ^ x) & 0xFF] ^ (c >> 8);
        BinaryPrimitives.WriteUInt32BigEndian(b, c ^ 0xFFFFFFFF);
        s.Write(b);
    }
}
