using System.Text;
using ACH.Core.Geometry;
using ACH.Core.IO;

namespace ACH.Core.Mlod;

public struct FaceVertex
{
    public int Point, Normal;
    public float U, V;
}

public sealed class MlodFace
{
    public FaceVertex[] V = new FaceVertex[4];
    public int N;
    public uint Flags;
    public string Texture = "", Material = "";
}

public sealed class MlodSelection
{
    public string Name = "";
    /// <summary>MLOD weight bytes: 0 = not selected, 1 = 100 %, b → (256 − b) / 255.</summary>
    public byte[] Points;
    public byte[] Faces;
}

public sealed class MlodLod
{
    public float Resolution;
    public List<Vec3> Points = [];
    public List<uint> PointFlags = [];
    public List<Vec3> Normals = [];
    public List<MlodFace> Faces = [];
    /// <summary>UV set index → per face, per vertex (u, v). Set 0 duplicates the face UVs.</summary>
    public List<(int Index, float[][] Uv)> UVSets = [];
    public float[] Mass; // per point, Geometry LOD only
    public List<(string Name, string Value)> Properties = [];
    public List<MlodSelection> Selections = [];
    public List<(int A, int B)> SharpEdges = [];
    public List<(float Time, Vec3[] Points)> Frames = [];
    public List<(string Name, byte[] Data)> OtherTaggs = [];

    public int AddPoint(Vec3 p, uint flags)
    {
        Points.Add(p);
        PointFlags.Add(flags);
        return Points.Count - 1;
    }

    public MlodSelection FindSelection(string name) =>
        Selections.FirstOrDefault(s => string.Equals(s.Name, name, StringComparison.OrdinalIgnoreCase));
}

public sealed class MlodModel
{
    public List<MlodLod> Lods = [];

    // ---------------------------------------------------------------- write

    public void Save(string path)
    {
        using var fs = new FileStream(path, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20);
        using var w = new BinaryWriter(fs, Encoding.Latin1);
        w.Write("MLOD"u8);
        w.Write(257);
        w.Write(Lods.Count);
        foreach (var l in Lods) WriteLod(w, l);
    }

    private static void Z(BinaryWriter w, string s)
    {
        w.Write(Encoding.Latin1.GetBytes(s));
        w.Write((byte)0);
    }

    private static void TaggHeader(BinaryWriter w, string name, long size)
    {
        w.Write((byte)1);
        Z(w, name);
        w.Write((uint)size);
    }

    private static void WriteLod(BinaryWriter w, MlodLod l)
    {
        int nP = l.Points.Count, nF = l.Faces.Count;
        w.Write("P3DM"u8);
        w.Write(28);
        w.Write(256);
        w.Write(nP);
        w.Write(l.Normals.Count);
        w.Write(nF);
        w.Write(0);
        for (int i = 0; i < nP; i++)
        {
            var p = l.Points[i];
            w.Write(p.X); w.Write(p.Y); w.Write(p.Z);
            w.Write(l.PointFlags[i]);
        }
        foreach (var n in l.Normals) { w.Write(n.X); w.Write(n.Y); w.Write(n.Z); }
        foreach (var f in l.Faces)
        {
            w.Write(f.N);
            for (int k = 0; k < 4; k++)
            {
                var v = k < f.N ? f.V[k] : default;
                w.Write(v.Point); w.Write(v.Normal); w.Write(v.U); w.Write(v.V);
            }
            w.Write(f.Flags);
            Z(w, f.Texture);
            Z(w, f.Material);
        }
        w.Write("TAGG"u8);

        foreach (var (idx, uv) in l.UVSets)
        {
            long size = 4;
            for (int f = 0; f < nF; f++) size += 8L * l.Faces[f].N;
            TaggHeader(w, "#UVSet#", size);
            w.Write((uint)idx);
            for (int f = 0; f < nF; f++)
            {
                var fu = uv[f];
                for (int k = 0; k < l.Faces[f].N; k++) { w.Write(fu[k * 2]); w.Write(fu[k * 2 + 1]); }
            }
        }
        if (l.Mass != null)
        {
            TaggHeader(w, "#Mass#", 4L * nP);
            for (int i = 0; i < nP; i++) w.Write(i < l.Mass.Length ? l.Mass[i] : 0f);
        }
        foreach (var (name, value) in l.Properties)
        {
            TaggHeader(w, "#Property#", 128);
            w.Write(Fixed64(name));
            w.Write(Fixed64(value));
        }
        foreach (var s in l.Selections)
        {
            TaggHeader(w, s.Name, (long)nP + nF);
            WritePadded(w, s.Points, nP);
            WritePadded(w, s.Faces, nF);
        }
        if (l.SharpEdges.Count > 0)
        {
            TaggHeader(w, "#SharpEdges#", 8L * l.SharpEdges.Count);
            foreach (var (a, b) in l.SharpEdges) { w.Write(a); w.Write(b); }
        }
        foreach (var (name, data) in l.OtherTaggs)
        {
            TaggHeader(w, name, data.Length);
            w.Write(data);
        }
        foreach (var (time, pts) in l.Frames)
        {
            TaggHeader(w, "#Animation#", 4 + 12L * pts.Length);
            w.Write(time);
            for (int i = 0; i < nP; i++)
            {
                var p = i < pts.Length ? pts[i] : l.Points[i];
                w.Write(p.X); w.Write(p.Y); w.Write(p.Z);
            }
        }
        TaggHeader(w, "#EndOfFile#", 0);
        w.Write(l.Resolution);
    }

    private static void WritePadded(BinaryWriter w, byte[] a, int n)
    {
        if (a == null) { w.Write(new byte[n]); return; }
        if (a.Length >= n) w.Write(a, 0, n);
        else { w.Write(a); w.Write(new byte[n - a.Length]); }
    }

    private static byte[] Fixed64(string s)
    {
        var b = new byte[64];
        var src = Encoding.Latin1.GetBytes(s);
        Array.Copy(src, b, Math.Min(63, src.Length));
        return b;
    }

    // ---------------------------------------------------------------- read

    public static bool IsMlod(string path)
    {
        using var f = File.OpenRead(path);
        Span<byte> sig = stackalloc byte[4];
        return f.Read(sig) == 4 && sig.SequenceEqual("MLOD"u8);
    }

    public static MlodModel Load(string path) => Read(File.ReadAllBytes(path));

    public static MlodModel Read(byte[] data)
    {
        var r = new BinReader(data);
        if (r.Ascii(4) != "MLOD") throw new InvalidDataException("Not an MLOD p3d");
        int ver = r.I32();
        if (ver != 257) throw new InvalidDataException($"MLOD version {ver} is not supported");
        int n = r.I32();
        var m = new MlodModel();
        for (int i = 0; i < n; i++) m.Lods.Add(ReadLod(r));
        return m;
    }

    private static MlodLod ReadLod(BinReader r)
    {
        var sig = r.Ascii(4);
        if (sig != "P3DM") throw new InvalidDataException($"LOD signature {sig} is not supported (only P3DM)");
        r.I32(); r.I32();
        int nP = r.I32(), nN = r.I32(), nF = r.I32();
        r.I32();
        var l = new MlodLod();
        for (int i = 0; i < nP; i++) { l.Points.Add(r.V3()); l.PointFlags.Add(r.U32()); }
        for (int i = 0; i < nN; i++) l.Normals.Add(r.V3());
        for (int i = 0; i < nF; i++)
        {
            var f = new MlodFace { N = r.I32() };
            for (int k = 0; k < 4; k++) f.V[k] = new FaceVertex { Point = r.I32(), Normal = r.I32(), U = r.F32(), V = r.F32() };
            f.Flags = r.U32();
            f.Texture = r.Asciiz();
            f.Material = r.Asciiz();
            l.Faces.Add(f);
        }
        if (r.Ascii(4) != "TAGG") throw new InvalidDataException("TAGG expected");
        for (;;)
        {
            r.U8();
            string name = r.Asciiz();
            int size = r.I32();
            int start = r.Pos;
            if (name == "#EndOfFile#") break;
            switch (name)
            {
                case "#UVSet#":
                {
                    int idx = r.I32();
                    var uv = new float[nF][];
                    for (int f = 0; f < nF; f++)
                    {
                        int fn = l.Faces[f].N;
                        uv[f] = new float[fn * 2];
                        for (int k = 0; k < fn * 2; k++) uv[f][k] = r.F32();
                    }
                    l.UVSets.Add((idx, uv));
                    break;
                }
                case "#Mass#":
                    l.Mass = new float[size / 4];
                    for (int i = 0; i < l.Mass.Length; i++) l.Mass[i] = r.F32();
                    break;
                case "#Property#":
                    l.Properties.Add((r.Ascii(64).Split('\0')[0], r.Ascii(64).Split('\0')[0]));
                    break;
                case "#SharpEdges#":
                    for (int i = 0; i < size / 8; i++) l.SharpEdges.Add((r.I32(), r.I32()));
                    break;
                case "#Animation#":
                {
                    float t = r.F32();
                    var pts = new Vec3[(size - 4) / 12];
                    for (int i = 0; i < pts.Length; i++) pts[i] = r.V3();
                    l.Frames.Add((t, pts));
                    break;
                }
                default:
                    if (name.StartsWith('#')) l.OtherTaggs.Add((name, r.Bytes(size)));
                    else l.Selections.Add(new MlodSelection { Name = name, Points = r.Bytes(nP), Faces = r.Bytes(nF) });
                    break;
            }
            r.Pos = start + size;
        }
        l.Resolution = r.F32();
        return l;
    }
}
