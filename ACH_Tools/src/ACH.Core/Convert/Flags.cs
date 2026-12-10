namespace ACH.Core.Convert;

/// <summary>ODOL ↔ MLOD flag mapping. Every rule here was measured by binarizing test MLODs with Binarize v75 (docs/FORMAT.md).</summary>
public static class Flags
{
    // MLOD point flags
    public const uint OnLand = 0x1, UnderLand = 0x2, AboveLand = 0x4, KeepLand = 0x8;
    public const uint Decal = 0x100, VDecal = 0x200;
    public const uint NoLight = 0x10, Ambient = 0x20, FullLight = 0x40, HalfLight = 0x80;
    public const uint NoFog = 0x1000, SkyFog = 0x2000;
    public const uint UserStep = 0x10000;
    public const uint Hidden = 0x1000000;

    // MLOD face flags
    public const uint FaceIsShadow = 0x8, FaceNoShadow = 0x10, FaceZBiasStep = 0x100;

    // ODOL section "special" bits
    private const uint SecNoShadow = 0x20, SecIsShadow = 0x40, SecHidden = 0x400000;
    private const int SecZBiasShift = 26;

    /// <summary>ODOL vertex clip flags → MLOD point flags.</summary>
    public static uint ClipToPoint(uint c)
    {
        uint f = 0;
        switch (c & 0xF00)
        {
            case 0x100: f |= OnLand; break;
            case 0x200: f |= UnderLand; break;
            case 0x400: f |= AboveLand; break;
            case 0x800: f |= KeepLand; break;
        }
        switch (c & 0x3000)
        {
            case 0x1000: f |= Decal; break;
            case 0x2000: f |= VDecal; break;
        }
        switch (c & 0xC000)
        {
            case 0x4000: f |= NoFog; break;
            case 0x8000: f |= SkyFog; break;
        }
        // The user byte (bits 20..27) also carries the lighting mode: Binarize stores
        // NoLight/Ambient/HalfLight/FullLight as the reserved user values 200..203.
        uint user = (c >> 20) & 0xFF;
        f |= user switch
        {
            200 => NoLight,
            201 => Ambient,
            202 => HalfLight,
            203 => FullLight,
            _ => user * UserStep,
        };
        return f;
    }

    /// <summary>ODOL section special → MLOD face flags (shadow casting and z-bias; lighting goes to vertices).</summary>
    public static uint SectionToFace(uint special)
    {
        uint f = 0;
        if ((special & SecNoShadow) != 0) f |= FaceNoShadow;
        if ((special & SecIsShadow) != 0) f |= FaceIsShadow;
        f |= ((special >> SecZBiasShift) & 3) * FaceZBiasStep;
        return f;
    }

    public static bool SectionHidden(uint special) => (special & SecHidden) != 0;
}
