using ACH.Core.Geometry;
using ACH.Core.IO;

namespace ACH.Core.Odol;

public sealed class OdolProxy
{
    public string Model = "";
    public Mat4 Transform;
    public int SequenceId, NamedSelectionIndex, BoneIndex, SectionIndex = -1;

    public static OdolProxy Read(BinReader r)
    {
        var p = new OdolProxy
        {
            Model = r.Asciiz(),
            Transform = new Mat4(r.V3(), r.V3(), r.V3(), r.V3()),
            SequenceId = r.I32(),
            NamedSelectionIndex = r.I32(),
            BoneIndex = r.I32(),
        };
        if (r.Version >= 40) p.SectionIndex = r.I32();
        return p;
    }
}

public sealed class OdolSection
{
    /// <summary>Offsets into the in-memory polygon buffer (not face indices).</summary>
    public int FaceLowerOffset, FaceUpperOffset;
    public int MinBoneIndex, BonesCount;
    public short TextureIndex;
    public uint Special;
    public int MaterialIndex;
    public string MaterialName; // only when MaterialIndex == -1
    public float[] AreaOverTex = [];

    public static OdolSection Read(BinReader r)
    {
        var s = new OdolSection
        {
            FaceLowerOffset = r.I32(),
            FaceUpperOffset = r.I32(),
            MinBoneIndex = r.I32(),
            BonesCount = r.I32(),
        };
        r.U32(); // mat index cache / unused
        s.TextureIndex = r.I16();
        s.Special = r.U32();
        s.MaterialIndex = r.I32();
        if (s.MaterialIndex == -1) s.MaterialName = r.Asciiz();
        if (r.Version >= 36)
        {
            int n = r.I32();
            s.AreaOverTex = new float[n];
            for (int i = 0; i < n; i++) s.AreaOverTex[i] = r.F32();
            if (r.Version >= 67 && r.I32() >= 1) r.Skip(11 * 4);
        }
        else s.AreaOverTex = [r.F32()];
        return s;
    }
}

public sealed class OdolNamedSelection
{
    public string Name = "";
    public int[] SelectedFaces = [];
    public bool IsSectional;
    public int[] Sections = [];
    public int[] SelectedVertices = [];
    public byte[] SelectedVerticesWeights = [];

    public static OdolNamedSelection Read(BinReader r)
    {
        var n = new OdolNamedSelection { Name = r.Asciiz() };
        n.SelectedFaces = r.CompressedVertexIndexArray();
        r.I32(); // always 0
        n.IsSectional = r.Bool();
        n.Sections = r.CompressedArray(4, x => x.I32());
        n.SelectedVertices = r.CompressedVertexIndexArray();
        int wn = r.I32();
        n.SelectedVerticesWeights = r.Compressed(wn);
        return n;
    }
}

public sealed class Keyframe
{
    public float Time;
    public Vec3[] Points = [];

    public static Keyframe Read(BinReader r)
    {
        var k = new Keyframe { Time = r.F32() };
        int n = r.I32();
        k.Points = new Vec3[n];
        for (int i = 0; i < n; i++) k.Points[i] = r.V3();
        return k;
    }
}

/// <summary>Skinning of one vertex: up to 4 (sub-skeleton bone, weight 0..255) pairs.</summary>
public readonly struct BoneRef
{
    public readonly byte Count;
    public readonly byte B0, W0, B1, W1, B2, W2, B3, W3;

    public BoneRef(BinReader r)
    {
        int n = r.I32();
        var s = r.Bytes(8);
        Count = (byte)Math.Clamp(n, 0, 4);
        B0 = s[0]; W0 = s[1]; B1 = s[2]; W1 = s[3]; B2 = s[4]; W2 = s[5]; B3 = s[6]; W3 = s[7];
    }

    public (byte bone, byte weight) this[int i] => i switch
    {
        0 => (B0, W0), 1 => (B1, W1), 2 => (B2, W2), _ => (B3, W3),
    };
}

public sealed class OdolUVSet
{
    public float[] UV = []; // u0,v0,u1,v1…
    public short[] Raw; // quantized values (v45+), for diagnostics
    public float MinU, MinV, MaxU, MaxV;

    public static OdolUVSet Read(BinReader r)
    {
        bool discretized = false;
        float minU = 0, minV = 0, maxU = 0, maxV = 0;
        if (r.Version >= 45)
        {
            discretized = true;
            minU = r.F32(); minV = r.F32(); maxU = r.F32(); maxV = r.F32();
        }
        short[] rawOut = null;
        int n = r.I32();
        bool fill = r.Bool();
        int elem = r.Version >= 45 ? 4 : 8;
        var uv = new float[n * 2];
        double su = maxU - minU, sv = maxV - minV;
        // Binarize stores q = round(t * 65534) − 32767 with t = (u − min) / (max − min) (measured, 898/900 exact,
        // the rest float noise). The exact inverse makes re-binarizing reproduce the same q.
        float Dq(short q, double scale, float min) => (float)(min + (q + 32767) / 65534.0 * scale);
        if (fill)
        {
            var d = r.Bytes(elem);
            float u, v;
            if (discretized) { u = Dq(BitConverter.ToInt16(d, 0), su, minU); v = Dq(BitConverter.ToInt16(d, 2), sv, minV); }
            else { u = BitConverter.ToSingle(d, 0); v = BitConverter.ToSingle(d, 4); }
            for (int i = 0; i < n; i++) { uv[i * 2] = u; uv[i * 2 + 1] = v; }
        }
        else
        {
            var d = r.Compressed(n * elem);
            if (discretized) { var raw = new short[n * 2]; Buffer.BlockCopy(d, 0, raw, 0, n * 4); rawOut = raw; }
            for (int i = 0; i < n; i++)
            {
                if (discretized)
                {
                    uv[i * 2] = Dq(BitConverter.ToInt16(d, i * 4), su, minU);
                    uv[i * 2 + 1] = Dq(BitConverter.ToInt16(d, i * 4 + 2), sv, minV);
                }
                else
                {
                    uv[i * 2] = BitConverter.ToSingle(d, i * 8);
                    uv[i * 2 + 1] = BitConverter.ToSingle(d, i * 8 + 4);
                }
            }
        }
        return new OdolUVSet { UV = uv, Raw = rawOut, MinU = minU, MinV = minV, MaxU = maxU, MaxV = maxV };
    }
}

public sealed class OdolLod
{
    public float Resolution;
    public OdolProxy[] Proxies = [];
    public int[] SubSkeletonToSkeleton = [];
    public float FaceArea;
    public uint OrHints, AndHints;
    public Vec3 BMin, BMax, BCenter;
    public float BRadius;
    public string[] Textures = [];
    public EmbeddedMaterial[] Materials = [];
    /// <summary>Original MLOD point → vertex (may be empty: Binarize drops it for most LODs).</summary>
    public int[] PointToVertex = [];
    /// <summary>Vertex → original MLOD point (may be empty).</summary>
    public int[] VertexToPoint = [];
    public int[][] Faces = [];
    /// <summary>Face byte offsets in the polygon buffer (for mapping sections).</summary>
    public int[] FaceOffsets = [];
    public OdolSection[] Sections = [];
    public OdolNamedSelection[] NamedSelections = [];
    public (string Name, string Value)[] Properties = [];
    public Keyframe[] Frames = [];
    public int ColorTop, Color, Special;
    public bool VertexBoneRefIsSimple;
    public uint[] Clip = [];
    public OdolUVSet[] UVSets = [];
    public Vec3[] Vertices = [];
    public Vec3[] Normals = [];
    public BoneRef[] VertexBoneRef = [];

    public int VertexCount => Vertices.Length;

    public static OdolLod Read(BinReader r, float resolution)
    {
        int v = r.Version;
        var l = new OdolLod { Resolution = resolution };
        l.Proxies = r.Array(OdolProxy.Read);
        l.SubSkeletonToSkeleton = r.Array(x => x.I32());
        r.Array(x => x.Array(y => y.I32())); // skeleton → sub-skeleton sets
        uint[] clipOld = null;
        if (v >= 50) r.U32(); // vertex count
        else clipOld = r.CondensedArray(4, x => x.U32());
        if (v >= 51) l.FaceArea = r.F32();
        l.OrHints = r.U32();
        l.AndHints = r.U32();
        l.BMin = r.V3();
        l.BMax = r.V3();
        l.BCenter = r.V3();
        l.BRadius = r.F32();
        l.Textures = r.Array(x => x.Asciiz());
        l.Materials = r.Array(EmbeddedMaterial.Read);
        l.PointToVertex = r.CompressedVertexIndexArray();
        l.VertexToPoint = r.CompressedVertexIndexArray();

        // polygons
        int nFaces = r.I32();
        r.U32(); // buffer size
        r.U16();
        l.Faces = new int[nFaces][];
        l.FaceOffsets = new int[nFaces + 1];
        int faceSize = v >= 69 ? 16 : 8, extra = v >= 69 ? 4 : 2, off = 0;
        for (int i = 0; i < nFaces; i++)
        {
            int n = r.U8();
            if (n < 3 || n > 4) throw new InvalidDataException($"Face {i} has {n} vertices");
            var f = new int[n];
            for (int k = 0; k < n; k++) f[k] = r.VertexIndex();
            l.Faces[i] = f;
            l.FaceOffsets[i] = off;
            off += faceSize + (n == 4 ? extra : 0);
        }
        l.FaceOffsets[nFaces] = off;

        l.Sections = r.Array(OdolSection.Read);
        l.NamedSelections = r.Array(OdolNamedSelection.Read);
        int np = r.I32();
        l.Properties = new (string, string)[np];
        for (int i = 0; i < np; i++) l.Properties[i] = (r.Asciiz(), r.Asciiz());
        l.Frames = r.Array(Keyframe.Read);
        l.ColorTop = r.I32();
        l.Color = r.I32();
        l.Special = r.I32();
        l.VertexBoneRefIsSimple = r.Bool();
        r.U32(); // size of the rest
        l.Clip = v >= 50 ? r.CondensedArray(4, x => x.U32()) : clipOld;

        var uv0 = OdolUVSet.Read(r);
        int nUV = r.I32();
        l.UVSets = new OdolUVSet[Math.Max(1, nUV)];
        l.UVSets[0] = uv0;
        for (int i = 1; i < nUV; i++) l.UVSets[i] = OdolUVSet.Read(r);

        l.Vertices = r.CompressedArray(12, x => x.V3());
        if (v >= 45) l.Normals = r.CondensedArray(4, x => DecodeNormal(x.I32()));
        else l.Normals = r.CondensedArray(12, x => x.V3());
        if (v >= 45) r.CompressedArray(8, x => { x.Skip(8); return 0; }); // ST (tangent space), recomputed by Binarize
        else r.CompressedArray(24, x => { x.Skip(24); return 0; });
        l.VertexBoneRef = r.CompressedArray(12, x => new BoneRef(x));
        r.CompressedArray(32, x => { x.Skip(32); return 0; }); // neighbour bone refs
        if (v >= 67) r.U32();
        if (v >= 68) r.U8();

        if (l.Clip.Length != l.Vertices.Length && l.Clip.Length != 0)
            throw new InvalidDataException($"clip flags {l.Clip.Length} != vertices {l.Vertices.Length}");
        if (l.Clip.Length == 0) l.Clip = new uint[l.Vertices.Length];
        if (l.Normals.Length != l.Vertices.Length) System.Array.Resize(ref l.Normals, l.Vertices.Length);
        return l;
    }

    private static Vec3 DecodeNormal(int value)
    {
        int x = value & 0x3FF, y = (value >> 10) & 0x3FF, z = (value >> 20) & 0x3FF;
        if (x > 511) x -= 1024;
        if (y > 511) y -= 1024;
        if (z > 511) z -= 1024;
        const float s = -1f / 511f;
        return new Vec3(x * s, y * s, z * s);
    }

    /// <summary>Face index → section index (-1 when the face is not covered by any section).</summary>
    public int[] FaceSections()
    {
        var map = new int[Faces.Length];
        System.Array.Fill(map, -1);
        for (int s = 0; s < Sections.Length; s++)
        {
            var sec = Sections[s];
            int lo = System.Array.BinarySearch(FaceOffsets, 0, Faces.Length, sec.FaceLowerOffset);
            if (lo < 0) lo = ~lo;
            for (int f = lo; f < Faces.Length && FaceOffsets[f] < sec.FaceUpperOffset; f++)
                if (map[f] < 0) map[f] = s;
        }
        return map;
    }

    public IEnumerable<int> SectionFaces(int s)
    {
        var sec = Sections[s];
        int lo = System.Array.BinarySearch(FaceOffsets, 0, Faces.Length, sec.FaceLowerOffset);
        if (lo < 0) lo = ~lo;
        for (int f = lo; f < Faces.Length && FaceOffsets[f] < sec.FaceUpperOffset; f++) yield return f;
    }
}
