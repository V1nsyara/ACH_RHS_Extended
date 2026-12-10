using ACH.Core.Geometry;
using ACH.Core.IO;

namespace ACH.Core.Odol;

/// <summary>Binarized p3d (ODOL v28–v75). Only reading; everything the MLOD/model.cfg rebuild needs is kept.</summary>
public sealed class OdolModel
{
    public const int MinVersion = 28;
    public const int MaxKnownVersion = 75;

    public int Version;
    public uint AppId;
    public string MuzzleFlash = "";
    public float[] Resolutions;
    public ModelInfo Info;
    public AnimationBlock Animations; // null when the model has no model.cfg animations
    public OdolLod[] Lods;
    public readonly List<string> Warnings = [];

    public static bool IsOdol(string path)
    {
        using var f = File.OpenRead(path);
        Span<byte> sig = stackalloc byte[4];
        return f.Read(sig) == 4 && sig.SequenceEqual("ODOL"u8);
    }

    public static OdolModel Load(string path) => Read(File.ReadAllBytes(path));

    public static OdolModel Read(byte[] data)
    {
        var m = new OdolModel();
        var r = new BinReader(data);
        if (r.Ascii(4) != "ODOL") throw new InvalidDataException("Not an ODOL p3d (signature missing)");
        m.Version = r.I32();
        if (m.Version < MinVersion) throw new InvalidDataException($"ODOL v{m.Version} is too old (supported: {MinVersion}–{MaxKnownVersion})");
        if (m.Version > MaxKnownVersion) m.Warnings.Add($"ODOL v{m.Version} новее известной v{MaxKnownVersion}; читаю как v{MaxKnownVersion}");
        r.Version = m.Version;
        r.UseLzo = m.Version >= 44;
        r.UseCompressionFlag = m.Version >= 64;

        if (m.Version >= 59) m.AppId = r.U32();
        if (m.Version >= 74)
        {
            // v74+ (Arma 3 2.x Binarize) inserts two dwords here; they are zero in every file seen so far.
            r.U32(); r.U32();
        }
        if (m.Version >= 58) m.MuzzleFlash = r.Asciiz();

        int nLods = r.I32();
        if (nLods <= 0 || nLods > 1000) throw new InvalidDataException($"Bad LOD count {nLods}");
        m.Resolutions = new float[nLods];
        for (int i = 0; i < nLods; i++) m.Resolutions[i] = r.F32();

        m.Info = ModelInfo.Read(r, nLods);

        if (m.Version >= 30 && r.Bool())
            m.Animations = AnimationBlock.Read(r);

        var start = new uint[nLods];
        var end = new uint[nLods];
        var permanent = new bool[nLods];
        for (int i = 0; i < nLods; i++) start[i] = r.U32();
        for (int i = 0; i < nLods; i++) end[i] = r.U32();
        for (int i = 0; i < nLods; i++) permanent[i] = r.Bool();

        m.Lods = new OdolLod[nLods];
        for (int i = 0; i < nLods; i++)
        {
            if (!permanent[i]) LoadableLodInfo.Skip(r);
            var lr = new BinReader(data, (int)start[i]) { Version = r.Version, UseLzo = r.UseLzo, UseCompressionFlag = r.UseCompressionFlag };
            try
            {
                m.Lods[i] = OdolLod.Read(lr, m.Resolutions[i]);
            }
            catch (Exception e)
            {
                throw new InvalidDataException($"LOD {i} ({Resolution.Name(m.Resolutions[i])}): {e.Message}", e);
            }
            if (lr.Pos != end[i])
                m.Warnings.Add($"LOD {Resolution.Name(m.Resolutions[i])}: чтение закончилось на 0x{lr.Pos:X}, по таблице 0x{end[i]:X} — возможна неизвестная структура");
        }
        return m;
    }

    public OdolLod FindLod(float res) => Lods.FirstOrDefault(l => l.Resolution == res);
}

public static class LoadableLodInfo
{
    public static void Skip(BinReader r)
    {
        r.I32(); r.U32(); r.I32(); r.U32(); // nFaces, color, special, orHints
        if (r.Version >= 39) r.Bool();     // hasSkeleton
        if (r.Version >= 51) { r.I32(); r.F32(); } // nVertices, faceArea
    }
}

public sealed class Skeleton
{
    public string Name = "";
    public bool IsDiscrete;
    public string[] Bones = [];
    public string[] Parents = [];
    public string PivotsName = "";

    public static Skeleton Read(BinReader r)
    {
        var s = new Skeleton { Name = r.Asciiz() };
        if (s.Name.Length == 0) return s;
        if (r.Version >= 23) s.IsDiscrete = r.Bool();
        int n = r.I32();
        s.Bones = new string[n];
        s.Parents = new string[n];
        for (int i = 0; i < n; i++) { s.Bones[i] = r.Asciiz(); s.Parents[i] = r.Asciiz(); }
        if (r.Version > 40) s.PivotsName = r.Asciiz();
        return s;
    }
}

public sealed class ModelInfo
{
    public int Special;
    public float BoundingSphere, GeometrySphere;
    public int Remarks, AndHints, OrHints;
    public Vec3 AimingCenter;
    public uint Color, ColorType;
    public float ViewDensity;
    public Vec3 BBoxMin, BBoxMax;
    public float LodDensityCoef, DrawImportance;
    public Vec3 BBoxMinVisual, BBoxMaxVisual;
    public Vec3 BoundingCenter, GeometryCenter, CenterOfMass;
    public Vec3[] InvInertia;
    public bool AutoCenter, LockAutoCenter, CanOcclude, CanBeOccluded, AiCovers;
    public float HtMin, HtMax, AfMax, MfMax, MFact, TBody;
    public bool ForceNotAlphaModel;
    public int SbSource;
    public bool PreferShadowVolume;
    public float ShadowOffset;
    public bool Animated;
    public Skeleton Skeleton;
    public byte MapType;
    public float[] MassArray;
    public float Mass, InvMass, Armor, InvArmor, ExplosionShielding;
    public sbyte GeometrySimple = -1, GeometryPhys = -1, Memory = -1, Geometry = -1, GeometryFire = -1, GeometryView = -1,
        GeometryViewPilot = -1, GeometryViewGunner = -1, GeometryViewCommander = -1, GeometryViewCargo = -1,
        LandContact = -1, Roadway = -1, Paths = -1, HitPoints = -1;
    public int MinShadow;
    public bool CanBlend;
    public string PropertyClass = "", PropertyDamage = "";
    public bool PropertyFrequent;

    public static ModelInfo Read(BinReader r, int nLods)
    {
        int v = r.Version;
        var m = new ModelInfo();
        m.Special = r.I32();
        m.BoundingSphere = r.F32();
        m.GeometrySphere = r.F32();
        m.Remarks = r.I32();
        m.AndHints = r.I32();
        m.OrHints = r.I32();
        m.AimingCenter = r.V3();
        m.Color = r.U32();
        m.ColorType = r.U32();
        m.ViewDensity = r.F32();
        m.BBoxMin = r.V3();
        m.BBoxMax = r.V3();
        if (v >= 70) m.LodDensityCoef = r.F32();
        if (v >= 71) m.DrawImportance = r.F32();
        if (v >= 52) { m.BBoxMinVisual = r.V3(); m.BBoxMaxVisual = r.V3(); }
        m.BoundingCenter = r.V3();
        m.GeometryCenter = r.V3();
        m.CenterOfMass = r.V3();
        m.InvInertia = [r.V3(), r.V3(), r.V3()];
        m.AutoCenter = r.Bool();
        m.LockAutoCenter = r.Bool();
        m.CanOcclude = r.Bool();
        m.CanBeOccluded = r.Bool();
        if (v >= 73) m.AiCovers = r.Bool();
        if ((v >= 42 && v < 10000) || v >= 10042) { m.HtMin = r.F32(); m.HtMax = r.F32(); m.AfMax = r.F32(); m.MfMax = r.F32(); }
        if ((v >= 43 && v < 10000) || v >= 10043) { m.MFact = r.F32(); m.TBody = r.F32(); }
        if (v >= 33) m.ForceNotAlphaModel = r.Bool();
        if (v >= 37) { m.SbSource = r.I32(); m.PreferShadowVolume = r.Bool(); }
        if (v >= 48) m.ShadowOffset = r.F32();
        m.Animated = r.Bool();
        m.Skeleton = Skeleton.Read(r);
        m.MapType = r.U8();
        m.MassArray = r.CompressedArray(4, x => x.F32());
        m.Mass = r.F32();
        m.InvMass = r.F32();
        m.Armor = r.F32();
        m.InvArmor = r.F32();
        if (v >= 72) m.ExplosionShielding = r.F32();
        if (v >= 53) m.GeometrySimple = (sbyte)r.U8();
        if (v >= 54) m.GeometryPhys = (sbyte)r.U8();
        m.Memory = (sbyte)r.U8();
        m.Geometry = (sbyte)r.U8();
        m.GeometryFire = (sbyte)r.U8();
        m.GeometryView = (sbyte)r.U8();
        m.GeometryViewPilot = (sbyte)r.U8();
        m.GeometryViewGunner = (sbyte)r.U8();
        m.GeometryViewCommander = (sbyte)r.U8();
        m.GeometryViewCargo = (sbyte)r.U8();
        m.LandContact = (sbyte)r.U8();
        m.Roadway = (sbyte)r.U8();
        m.Paths = (sbyte)r.U8();
        m.HitPoints = (sbyte)r.U8();
        m.MinShadow = r.I32();
        if (v >= 38) m.CanBlend = r.Bool();
        m.PropertyClass = r.Asciiz();
        m.PropertyDamage = r.Asciiz();
        m.PropertyFrequent = r.Bool();
        if (v >= 31) r.U32();
        if (v >= 57) r.Skip(nLods * 4 * 3); // preferred shadow volume / buffer / buffer-visual LOD per LOD
        return m;
    }
}
