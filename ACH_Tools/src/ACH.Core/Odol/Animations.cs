using ACH.Core.Geometry;
using ACH.Core.IO;

namespace ACH.Core.Odol;

public enum AnimType { Rotation, RotationX, RotationY, RotationZ, Translation, TranslationX, TranslationY, TranslationZ, Direct, Hide }

public sealed class AnimDef
{
    public AnimType Type;
    public string Name = "", Source = "";
    // Field order in the file is settled by the round-trip test (see docs).
    public float MinValue, MaxValue, MinPhase, MaxPhase;
    public float AnimPeriod, InitPhase;
    public int SourceAddress; // 0 clamp, 1 loop, 2 mirror
    public float Angle0, Angle1, Offset0, Offset1;
    public Vec3 AxisPos, AxisDir;
    public float Angle, AxisOffset;
    public float HideValue, UnHideValue = -1;

    public bool HasAxis => Type is not (AnimType.Direct or AnimType.Hide);

    public static AnimDef Read(BinReader r)
    {
        var a = new AnimDef();
        uint t = r.U32();
        if (t > 9) throw new InvalidDataException($"Unknown animation type {t}");
        a.Type = (AnimType)t;
        a.Name = r.Asciiz();
        a.Source = r.Asciiz();
        a.MinValue = r.F32();
        a.MaxValue = r.F32();
        a.MinPhase = r.F32();
        a.MaxPhase = r.F32();
        if (r.Version >= 56) { a.AnimPeriod = r.F32(); a.InitPhase = r.F32(); }
        a.SourceAddress = r.I32();
        switch (a.Type)
        {
            case AnimType.Rotation or AnimType.RotationX or AnimType.RotationY or AnimType.RotationZ:
                a.Angle0 = r.F32(); a.Angle1 = r.F32(); break;
            case AnimType.Translation or AnimType.TranslationX or AnimType.TranslationY or AnimType.TranslationZ:
                a.Offset0 = r.F32(); a.Offset1 = r.F32(); break;
            case AnimType.Direct:
                a.AxisPos = r.V3(); a.AxisDir = r.V3(); a.Angle = r.F32(); a.AxisOffset = r.F32(); break;
            case AnimType.Hide:
                a.HideValue = r.F32();
                if (r.Version >= 55) a.UnHideValue = r.F32();
                break;
        }
        return a;
    }
}

/// <summary>Per-LOD binding of an animation: the bone (skeleton index, -1 = not in this LOD) and the axis.</summary>
public struct AnimBinding
{
    public int Bone;
    public Vec3 AxisPos, AxisDir;
    public bool HasAxis;
}

public sealed class AnimationBlock
{
    public AnimDef[] Anims;
    /// <summary>[lod][bone] → animation indices.</summary>
    public int[][][] Bones2Anims;
    /// <summary>[lod][anim] → binding.</summary>
    public AnimBinding[][] Anims2Bones;

    public static AnimationBlock Read(BinReader r)
    {
        var b = new AnimationBlock { Anims = r.Array(AnimDef.Read) };
        int nLods = r.I32();
        b.Bones2Anims = new int[nLods][][];
        for (int l = 0; l < nLods; l++)
        {
            int nb = r.I32();
            b.Bones2Anims[l] = new int[nb][];
            for (int k = 0; k < nb; k++)
            {
                int c = r.I32();
                var arr = new int[c];
                for (int j = 0; j < c; j++) arr[j] = r.I32();
                b.Bones2Anims[l][k] = arr;
            }
        }
        b.Anims2Bones = new AnimBinding[nLods][];
        for (int l = 0; l < nLods; l++)
        {
            var per = new AnimBinding[b.Anims.Length];
            for (int i = 0; i < b.Anims.Length; i++)
            {
                per[i].Bone = r.I32();
                if (per[i].Bone != -1 && b.Anims[i].HasAxis)
                {
                    per[i].AxisPos = r.V3();
                    per[i].AxisDir = r.V3();
                    per[i].HasAxis = true;
                }
            }
            b.Anims2Bones[l] = per;
        }
        return b;
    }
}
