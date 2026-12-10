namespace ACH.Core;

public enum LodKind
{
    Visual, ViewGunner, ViewPilot, ViewCargo, ShadowVolume, ShadowBuffer, Edit,
    Geometry, Buoyancy, PhysXOld, PhysX, Memory, LandContact, Roadway, Paths, HitPoints, ViewGeometry, FireGeometry,
    ViewCargoGeometry, ViewCargoFireGeometry, ViewCommander, ViewCommanderGeometry, ViewCommanderFireGeometry,
    ViewPilotGeometry, ViewPilotFireGeometry, ViewGunnerGeometry, ViewGunnerFireGeometry, SubParts,
    ShadowVolumeViewCargo, ShadowVolumeViewPilot, ShadowVolumeViewGunner, Wreck, Unknown,
}

public static class Resolution
{
    private static readonly (double Value, LodKind Kind, string Name)[] Special =
    [
        (1e13, LodKind.Geometry, "Geometry"), (2e13, LodKind.Buoyancy, "Geometry Buoyancy"), (3e13, LodKind.PhysXOld, "Geometry PhysX old"),
        (4e13, LodKind.PhysX, "Geometry PhysX"), (1e15, LodKind.Memory, "Memory"), (2e15, LodKind.LandContact, "LandContact"),
        (3e15, LodKind.Roadway, "Roadway"), (4e15, LodKind.Paths, "Paths"), (5e15, LodKind.HitPoints, "HitPoints"),
        (6e15, LodKind.ViewGeometry, "View Geometry"), (7e15, LodKind.FireGeometry, "Fire Geometry"),
        (8e15, LodKind.ViewCargoGeometry, "View Cargo Geometry"), (9e15, LodKind.ViewCargoFireGeometry, "View Cargo Fire Geometry"),
        (1e16, LodKind.ViewCommander, "View Commander"), (1.1e16, LodKind.ViewCommanderGeometry, "View Commander Geometry"),
        (1.2e16, LodKind.ViewCommanderFireGeometry, "View Commander Fire Geometry"), (1.3e16, LodKind.ViewPilotGeometry, "View Pilot Geometry"),
        (1.4e16, LodKind.ViewPilotFireGeometry, "View Pilot Fire Geometry"), (1.5e16, LodKind.ViewGunnerGeometry, "View Gunner Geometry"),
        (1.6e16, LodKind.ViewGunnerFireGeometry, "View Gunner Fire Geometry"), (1.7e16, LodKind.SubParts, "Sub Parts"),
        (1.8e16, LodKind.ShadowVolumeViewCargo, "Cargo Shadow Volume"), (1.9e16, LodKind.ShadowVolumeViewPilot, "Pilot Shadow Volume"),
        (2e16, LodKind.ShadowVolumeViewGunner, "Gunner Shadow Volume"), (2.1e16, LodKind.Wreck, "Wreck"),
    ];

    public static LodKind Kind(float res)
    {
        if (res < 1000f) return LodKind.Visual;
        if (Near(res, 1000)) return LodKind.ViewGunner;
        if (Near(res, 1100)) return LodKind.ViewPilot;
        if (Near(res, 1200)) return LodKind.ViewCargo;
        if (res >= 10000f && res < 11000f) return LodKind.ShadowVolume;
        if (res >= 11000f && res < 20000f) return LodKind.ShadowBuffer;
        if (res >= 20000f && res < 1e13f) return LodKind.Edit;
        foreach (var s in Special) if (Near(res, s.Value)) return s.Kind;
        return LodKind.Unknown;
    }

    private static bool Near(float r, double v) => Math.Abs(r - v) <= v * 1e-5;

    public static string Name(float res)
    {
        var k = Kind(res);
        switch (k)
        {
            case LodKind.Visual: return Fmt3(res);
            case LodKind.ViewGunner: return "View Gunner";
            case LodKind.ViewPilot: return "View Pilot";
            case LodKind.ViewCargo: return "View Cargo";
            case LodKind.ShadowVolume: return "ShadowVolume " + Fmt3(res - 10000f);
            case LodKind.ShadowBuffer: return "ShadowBuffer " + Fmt3(res - 11000f);
            case LodKind.Edit: return "Edit " + Fmt3(res - 20000f);
        }
        foreach (var s in Special) if (s.Kind == k) return s.Name;
        return res.ToString("G9", System.Globalization.CultureInfo.InvariantCulture);
    }

    private static string Fmt3(float v) => v.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture);

    public static bool IsShadow(float res) => Kind(res) is LodKind.ShadowVolume or LodKind.ShadowBuffer
        or LodKind.ShadowVolumeViewCargo or LodKind.ShadowVolumeViewPilot or LodKind.ShadowVolumeViewGunner;

    /// <summary>Shadow volume LODs: Binarize turns them into extrudable meshes (split vertices + degenerate edge quads).</summary>
    public static bool IsShadowVolume(float res) => Kind(res) is LodKind.ShadowVolume
        or LodKind.ShadowVolumeViewCargo or LodKind.ShadowVolumeViewPilot or LodKind.ShadowVolumeViewGunner;

    /// <summary>Rendered LODs, where smoothing (sharp edges) matters.</summary>
    public static bool IsVisual(float res) => Kind(res) is LodKind.Visual or LodKind.ViewGunner or LodKind.ViewPilot
        or LodKind.ViewCargo or LodKind.ViewCommander or LodKind.Wreck;

    public static bool IsGeometry(float res) => Kind(res) == LodKind.Geometry;
}
