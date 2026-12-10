using System.Buffers.Binary;
using System.Text;
using ACH.Core.Geometry;

namespace ACH.Core.IO;

/// <summary>Little-endian reader over an in-memory buffer with the BI compressed/condensed array conventions.</summary>
public sealed class BinReader
{
    private readonly byte[] _buf;
    public int Pos;

    /// <summary>ODOL version: element layouts depend on it.</summary>
    public int Version;
    /// <summary>LZO (v44+) instead of LZSS.</summary>
    public bool UseLzo;
    /// <summary>Compressed blocks start with a "compressed" flag byte (v64+).</summary>
    public bool UseCompressionFlag;

    public BinReader(byte[] buf, int pos = 0) { _buf = buf; Pos = pos; }

    private BinReader Sub(byte[] data) => new(data) { Version = Version, UseLzo = UseLzo, UseCompressionFlag = UseCompressionFlag };

    public int Length => _buf.Length;

    private void Need(int n)
    {
        if (n < 0 || Pos + n > _buf.Length)
            throw new InvalidDataException($"Unexpected end of data at 0x{Pos:X} (need {n} bytes)");
    }

    public byte U8() { Need(1); return _buf[Pos++]; }
    public bool Bool() { Need(1); return _buf[Pos++] != 0; }
    public short I16() { Need(2); var v = BinaryPrimitives.ReadInt16LittleEndian(_buf.AsSpan(Pos)); Pos += 2; return v; }
    public ushort U16() { Need(2); var v = BinaryPrimitives.ReadUInt16LittleEndian(_buf.AsSpan(Pos)); Pos += 2; return v; }
    public int I32() { Need(4); var v = BinaryPrimitives.ReadInt32LittleEndian(_buf.AsSpan(Pos)); Pos += 4; return v; }
    public uint U32() { Need(4); var v = BinaryPrimitives.ReadUInt32LittleEndian(_buf.AsSpan(Pos)); Pos += 4; return v; }
    public float F32() { Need(4); var v = BinaryPrimitives.ReadSingleLittleEndian(_buf.AsSpan(Pos)); Pos += 4; return v; }
    public Vec3 V3() => new(F32(), F32(), F32());

    public byte[] Bytes(int n) { Need(n); var r = _buf.AsSpan(Pos, n).ToArray(); Pos += n; return r; }
    public void Skip(int n) { Need(n); Pos += n; }

    public string Ascii(int n) { Need(n); var s = Encoding.Latin1.GetString(_buf, Pos, n); Pos += n; return s; }

    public string AsciizUtf8()
    {
        int e = System.Array.IndexOf(_buf, (byte)0, Pos);
        if (e < 0) throw new InvalidDataException($"Unterminated string at 0x{Pos:X}");
        var s = Encoding.UTF8.GetString(_buf, Pos, e - Pos);
        Pos = e + 1;
        return s;
    }

    public string Asciiz()
    {
        int e = System.Array.IndexOf(_buf, (byte)0, Pos);
        if (e < 0) throw new InvalidDataException($"Unterminated string at 0x{Pos:X}");
        var s = Encoding.Latin1.GetString(_buf, Pos, e - Pos);
        Pos = e + 1;
        return s;
    }

    /// <summary>A block of <paramref name="expected"/> bytes, LZO/LZSS compressed depending on version and size.</summary>
    public byte[] Compressed(int expected)
    {
        if (expected < 0) throw new InvalidDataException($"Negative block size at 0x{Pos:X}");
        if (expected == 0) return [];
        if (UseLzo)
        {
            bool packed = expected >= 1024;
            if (UseCompressionFlag) packed = Bool();
            return packed ? Lzo.Decompress(_buf, ref Pos, expected) : Bytes(expected);
        }
        return expected < 1024 ? Bytes(expected) : Lzss.Decompress(_buf, ref Pos, expected);
    }

    public T[] Array<T>(Func<BinReader, T> read)
    {
        int n = I32();
        if (n < 0 || n > 50_000_000) throw new InvalidDataException($"Bad array size {n} at 0x{Pos - 4:X}");
        var a = new T[n];
        for (int i = 0; i < n; i++) a[i] = read(this);
        return a;
    }

    public T[] CompressedArray<T>(int elemSize, Func<BinReader, T> read)
    {
        int n = I32();
        if (n < 0 || n > 50_000_000) throw new InvalidDataException($"Bad array size {n} at 0x{Pos - 4:X}");
        var r = Sub(Compressed(n * elemSize));
        var a = new T[n];
        for (int i = 0; i < n; i++) a[i] = read(r);
        return a;
    }

    /// <summary>Array that is either one default value for all items or a compressed block.</summary>
    public T[] CondensedArray<T>(int elemSize, Func<BinReader, T> read)
    {
        int n = I32();
        if (n < 0 || n > 50_000_000) throw new InvalidDataException($"Bad array size {n} at 0x{Pos - 4:X}");
        var a = new T[n];
        if (Bool())
        {
            var v = read(this);
            System.Array.Fill(a, v);
            return a;
        }
        var r = Sub(Compressed(n * elemSize));
        for (int i = 0; i < n; i++) a[i] = read(r);
        return a;
    }

    /// <summary>Vertex/face index: 32-bit since v69, 16-bit before (0xFFFF = -1).</summary>
    public int VertexIndex()
    {
        if (Version >= 69) return I32();
        ushort v = U16();
        return v == ushort.MaxValue ? -1 : v;
    }

    public int[] CompressedVertexIndexArray() =>
        Version >= 69 ? CompressedArray(4, r => r.I32()) : CompressedArray(2, r => { ushort v = r.U16(); return v == ushort.MaxValue ? -1 : (int)v; });
}
