using System.Text;
using ACH.Core.Geometry;
using ACH.Core.Mlod;
using ACH.Core.Odol;

namespace ACH.Core.Convert;

/// <summary>The model.cfg part of one model: skeleton, sections and animations.</summary>
public sealed class ModelCfgEntry
{
    public string ModelName = "";
    public List<string> Aliases = [];
    public Skeleton Skeleton;
    public string SkeletonName = "";
    public List<string> Sections = [];
    public List<string> Animations = []; // rendered classes
    public int GeneratedAxes, MatchedAxes;
    public List<string> GeneratedNames = [];

    public bool IsEmpty => SkeletonName.Length == 0 && Sections.Count == 0 && Animations.Count == 0;
}

/// <summary>
/// Rebuilds model.cfg from the ODOL. What Binarize stores (measured with test models):
/// - axes of rotation/translation are kept per LOD in ODOL space (shifted by −boundingCenter), "direct" axes are raw;
/// - rotation: axisPos = first axis point, axisDir = normalized (second − first);
/// - rotationX/Y/Z: axisPos = centre of the axis selection; translation: axisDir = second − first (full length);
/// - translationX/Y/Z: axisPos = centre, no direction; direct: angle in radians (model.cfg wants degrees);
/// - sourceAddress 0 clamp, 1 loop, 2 mirror; minPhase/maxPhase are not stored (always = min/maxValue).
/// The axis is matched to an existing Memory LOD selection by coordinates; when nothing matches,
/// a new memory selection "dep3d_axis_&lt;animation&gt;" with the exact points is added.
/// </summary>
public static class ModelCfgBuilder
{
    private const float Eps = 1e-3f;

    public static ModelCfgEntry Build(OdolModel m, MlodModel mlod, string modelName, List<string> notes)
    {
        var e = new ModelCfgEntry { ModelName = SafeClass(modelName) };
        var skel = m.Info.Skeleton;
        if (skel.Bones.Length > 0 || skel.Name.Length > 0)
        {
            e.Skeleton = skel;
            e.SkeletonName = skel.Name.Length > 0 ? skel.Name : modelName + "_skeleton";
        }

        var secSeen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var l in m.Lods)
            foreach (var ns in l.NamedSelections)
                if (ns.IsSectional && !ns.Name.StartsWith("proxy:", StringComparison.OrdinalIgnoreCase) && secSeen.Add(ns.Name))
                    e.Sections.Add(ns.Name);

        var anims = m.Animations;
        if (anims == null || anims.Anims.Length == 0) return e;

        var bc = m.Info.BoundingCenter;
        MlodLod mem = mlod.Lods.FirstOrDefault(l => Resolution.Kind(l.Resolution) == LodKind.Memory);
        var memSels = mem == null ? [] : mem.Selections.Select(s => (s.Name, Pts: Enumerable.Range(0, s.Points.Length).Where(i => s.Points[i] != 0).Select(i => mem.Points[i]).ToArray())).ToList();

        for (int i = 0; i < anims.Anims.Length; i++)
        {
            var a = anims.Anims[i];
            int bone = -1;
            AnimBinding? bind = null;
            foreach (var per in anims.Anims2Bones)
            {
                if (bone < 0 && per[i].Bone >= 0) bone = per[i].Bone;
                if (bind == null && per[i].HasAxis && (per[i].AxisDir != Vec3.Zero || per[i].AxisPos != Vec3.Zero)) bind = per[i];
            }
            string boneName = bone >= 0 && bone < skel.Bones.Length ? skel.Bones[bone] : "";

            var sb = new StringBuilder();
            void P(string k, string v) => sb.Append($"\t\t\t\t{k} = {v};\r\n");
            sb.Append($"\t\t\tclass {SafeClass(a.Name)}\r\n\t\t\t{{\r\n");
            P("type", Q(TypeName(a.Type)));
            P("source", Q(a.Source));
            P("selection", Q(boneName));
            if (boneName.Length == 0) sb.Append("\t\t\t\t// the bone of this animation is not used by any LOD\r\n");

            if (a.HasAxis)
            {
                string axis = null;
                bool implicitAxis = false;
                if (bind is { } b)
                {
                    axis = ResolveAxis(a, b, bc, boneName, memSels, out bool generated, out Vec3[] newPts);
                    if (generated && IsImplicitCentre(m, i))
                    {
                        // Binarize derives this position by itself when "axis" is missing
                        axis = null;
                        generated = false;
                        implicitAxis = true;
                    }
                    if (generated)
                    {
                        mem ??= AddMemoryLod(mlod);
                        AddMemorySelection(mem, axis, newPts);
                        memSels.Add((axis, newPts));
                        e.GeneratedAxes++;
                        e.GeneratedNames.Add($"{a.Name} ({TypeName(a.Type)})");
                    }
                    else if (axis != null) e.MatchedAxes++;
                }
                if (axis != null) P("axis", Q(axis));
                else if (implicitAxis) sb.Append("\t\t\t\t// no axis: Binarize uses the centre of the bone (as in the source)\r\n");
                else if (a.Type is AnimType.TranslationX or AnimType.TranslationY or AnimType.TranslationZ) { }
                else sb.Append("\t\t\t\t// no axis in the source model\r\n");
            }

            if (a.SourceAddress == 1) P("sourceAddress", Q("loop"));
            else if (a.SourceAddress == 2) P("sourceAddress", Q("mirror"));
            P("minValue", Fmt.F(a.MinValue));
            P("maxValue", Fmt.F(a.MaxValue));
            if (a.MinPhase != a.MinValue || a.MaxPhase != a.MaxValue)
            {
                P("minPhase", Fmt.F(a.MinPhase));
                P("maxPhase", Fmt.F(a.MaxPhase));
            }
            switch (a.Type)
            {
                case AnimType.Rotation or AnimType.RotationX or AnimType.RotationY or AnimType.RotationZ:
                    P("angle0", Fmt.F(a.Angle0)); P("angle1", Fmt.F(a.Angle1)); break;
                case AnimType.Translation:
                    P("offset0", Fmt.F(a.Offset0)); P("offset1", Fmt.F(a.Offset1)); break;
                case AnimType.TranslationX or AnimType.TranslationY or AnimType.TranslationZ:
                    P("offset0", Fmt.F(a.Offset0)); P("offset1", Fmt.F(a.Offset1));
                    if (a.Offset0 == 0 && a.Offset1 == 0)
                        sb.Append("\t\t\t\t// Binarize stores no offsets for translationX/Y/Z (always 0): set the real values by hand\r\n");
                    break;
                case AnimType.Direct:
                    P("axisPos[]", $"{{{Fmt.F(a.AxisPos.X)}, {Fmt.F(a.AxisPos.Y)}, {Fmt.F(a.AxisPos.Z)}}}");
                    P("axisDir[]", $"{{{Fmt.F(a.AxisDir.X)}, {Fmt.F(a.AxisDir.Y)}, {Fmt.F(a.AxisDir.Z)}}}");
                    P("angle", Fmt.F((float)(a.Angle * 180.0 / Math.PI)));
                    P("axisOffset", Fmt.F(a.AxisOffset));
                    break;
                case AnimType.Hide:
                    P("hideValue", Fmt.F(a.HideValue));
                    if (a.UnHideValue != -1) P("unHideValue", Fmt.F(a.UnHideValue));
                    break;
            }
            if (a.AnimPeriod != 0) P("animPeriod", Fmt.F(a.AnimPeriod));
            if (a.InitPhase != 0) P("initPhase", Fmt.F(a.InitPhase));
            sb.Append("\t\t\t};\r\n");
            e.Animations.Add(sb.ToString());
        }
        if (e.GeneratedAxes > 0)
            notes.Add($"model.cfg: для {e.GeneratedAxes} анимаций нет подходящей оси в Memory LOD — добавлены точки dep3d_axis_*: {string.Join(", ", e.GeneratedNames.Take(8))}{(e.GeneratedNames.Count > 8 ? ", …" : "")}");
        return e;
    }

    private static string ResolveAxis(AnimDef a, AnimBinding b, Vec3 bc, string bone, List<(string Name, Vec3[] Pts)> mem, out bool generated, out Vec3[] newPts)
    {
        generated = false;
        newPts = null;
        Vec3 pos = b.AxisPos + bc, dir = b.AxisDir;
        string hint = a.Name + " " + bone;
        var cands = new List<(string Name, int Score)>();
        switch (a.Type)
        {
            case AnimType.Rotation:
            {
                if (dir == Vec3.Zero) return null;
                var dn = dir.Normalized();
                foreach (var (name, pts) in mem)
                    if (pts.Length >= 1 && pts[0].Near(pos, Eps) && Vec3.Dot(AxisVector(pts, true), dn) > 0.9999f)
                        cands.Add((name, Score(name, hint) + (pts.Length == 2 ? 10 : 0)));
                newPts = [pos, pos + dn];
                break;
            }
            case AnimType.Translation:
            {
                if (dir == Vec3.Zero) return null;
                foreach (var (name, pts) in mem)
                    if (pts.Length >= 2 && AxisVector(pts, false).Near(dir, Eps))
                        cands.Add((name, Score(name, hint) + (pts.Length == 2 ? 10 : 0)));
                Vec3 o = b.AxisPos == Vec3.Zero ? Vec3.Zero : pos;
                newPts = [o, o + dir];
                break;
            }
            case AnimType.RotationX or AnimType.RotationY or AnimType.RotationZ:
            {
                foreach (var (name, pts) in mem)
                    if (pts.Length >= 1 && Centre(pts).Near(pos, Eps))
                        cands.Add((name, Score(name, hint) + (pts.Length <= 2 ? 10 : 0)));
                newPts = [pos];
                break;
            }
            case AnimType.TranslationX or AnimType.TranslationY or AnimType.TranslationZ:
            {
                // offsets are in metres, the axis only matters as a reference; keep it when it can be matched
                foreach (var (name, pts) in mem)
                    if (pts.Length >= 1 && Centre(pts).Near(pos, Eps))
                        cands.Add((name, Score(name, hint) + (pts.Length <= 2 ? 10 : 0)));
                if (cands.Count == 0) return null;
                break;
            }
            default:
                return null;
        }
        if (cands.Count > 0) return cands.OrderByDescending(c => c.Score).First().Name;
        generated = true;
        return "dep3d_axis_" + a.Name;
    }

    /// <summary>
    /// rotationX/Y/Z and translationX/Y/Z without "axis": Binarize puts the centre at the centroid of the bone's
    /// vertices in each LOD (Binarize v75; older ones used the proxy origin for proxy-only bones). True when
    /// every LOD binding of the animation equals one of those.
    /// </summary>
    private static bool IsImplicitCentre(OdolModel m, int ai)
    {
        var a = m.Animations.Anims[ai];
        if (a.Type is not (AnimType.RotationX or AnimType.RotationY or AnimType.RotationZ or AnimType.TranslationX or AnimType.TranslationY or AnimType.TranslationZ))
            return false;
        bool any = false;
        for (int li = 0; li < m.Lods.Length && li < m.Animations.Anims2Bones.Length; li++)
        {
            var b = m.Animations.Anims2Bones[li][ai];
            if (b.Bone < 0 || !b.HasAxis) continue;
            var l = m.Lods[li];
            double x = 0, y = 0, z = 0;
            int n = 0;
            for (int v = 0; v < l.VertexBoneRef.Length && v < l.VertexCount; v++)
            {
                var r = l.VertexBoneRef[v];
                for (int k = 0; k < r.Count; k++)
                {
                    int sub = r[k].bone;
                    if (sub < l.SubSkeletonToSkeleton.Length && l.SubSkeletonToSkeleton[sub] == b.Bone)
                    {
                        x += l.Vertices[v].X; y += l.Vertices[v].Y; z += l.Vertices[v].Z; n++;
                        break;
                    }
                }
            }
            bool ok = n > 0 && new Vec3((float)(x / n), (float)(y / n), (float)(z / n)).Near(b.AxisPos, Eps);
            if (!ok && n == 0 && b.AxisPos == Vec3.Zero) ok = true;
            if (!ok) return false;
            any = true;
        }
        return any;
    }

    /// <summary>Binarize: from the first point to the first point that differs from it; degenerate → +X.</summary>
    private static Vec3 AxisVector(Vec3[] pts, bool normalize)
    {
        foreach (var p in pts)
            if ((p - pts[0]).Length > 1e-6f) return normalize ? (p - pts[0]).Normalized() : p - pts[0];
        return normalize ? new Vec3(1, 0, 0) : Vec3.Zero;
    }

    private static Vec3 Centre(Vec3[] pts)
    {
        double x = 0, y = 0, z = 0;
        foreach (var p in pts) { x += p.X; y += p.Y; z += p.Z; }
        return new Vec3((float)(x / pts.Length), (float)(y / pts.Length), (float)(z / pts.Length));
    }

    private static int Score(string name, string hint)
    {
        var t = new HashSet<string>(Tokens(hint));
        return Tokens(name).Count(t.Contains);
    }

    private static IEnumerable<string> Tokens(string s) =>
        s.ToLowerInvariant().Split((char[])[' ', '_', '-', '.', '\\', '/'], StringSplitOptions.RemoveEmptyEntries);

    private static MlodLod AddMemoryLod(MlodModel mlod)
    {
        var l = new MlodLod { Resolution = 1e15f };
        mlod.Lods.Add(l);
        return l;
    }

    private static void AddMemorySelection(MlodLod mem, string name, Vec3[] pts)
    {
        int start = mem.Points.Count;
        foreach (var p in pts) mem.AddPoint(p, 0);
        int nP = mem.Points.Count;
        foreach (var s in mem.Selections) if (s.Points.Length < nP) Array.Resize(ref s.Points, nP);
        var sel = new MlodSelection { Name = name, Points = new byte[nP], Faces = new byte[mem.Faces.Count] };
        for (int i = start; i < nP; i++) sel.Points[i] = 1;
        mem.Selections.Add(sel);
        if (mem.Mass != null && mem.Mass.Length < nP) Array.Resize(ref mem.Mass, nP);
    }

    private static string TypeName(AnimType t) => t switch
    {
        AnimType.Rotation => "rotation", AnimType.RotationX => "rotationX", AnimType.RotationY => "rotationY", AnimType.RotationZ => "rotationZ",
        AnimType.Translation => "translation", AnimType.TranslationX => "translationX", AnimType.TranslationY => "translationY",
        AnimType.TranslationZ => "translationZ", AnimType.Direct => "direct", _ => "hide",
    };

    private static string Q(string s) => "\"" + s.Replace("\"", "\"\"") + "\"";

    public static string SafeClass(string s)
    {
        var sb = new StringBuilder();
        foreach (char c in s) sb.Append(char.IsAsciiLetterOrDigit(c) || c == '_' ? c : '_');
        if (sb.Length == 0) sb.Append('_'); // a leading digit is fine for Binarize (e.g. "2a42recoil")
        return sb.ToString();
    }

    // ------------------------------------------------------------------ file

    public const string Header = "// model.cfg rebuilt by Dep3d";

    public static string Render(IReadOnlyList<ModelCfgEntry> entries)
    {
        var sb = new StringBuilder();
        sb.Append(Header).Append(" from binarized models.\r\n");
        sb.Append("// Skeletons, sections and animation values come from the ODOL exactly; axis names are matched by coordinates.\r\n\r\n");

        // skeletons: one class per name; different bone lists with the same name get a suffix
        var skelClasses = new Dictionary<string, (string Class, string[] Bones, string[] Parents, bool Discrete)>(StringComparer.OrdinalIgnoreCase);
        var usedNames = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var e in entries)
        {
            if (e.SkeletonName.Length == 0) continue;
            var key = e.SkeletonName + "|" + string.Join(",", e.Skeleton.Bones) + "|" + string.Join(",", e.Skeleton.Parents) + "|" + e.Skeleton.IsDiscrete;
            if (skelClasses.TryGetValue(key, out var have)) { e.SkeletonName = have.Class; continue; }
            string cls = SafeClass(e.SkeletonName);
            if (!usedNames.Add(cls)) { cls = SafeClass(e.SkeletonName + "_" + e.ModelName); usedNames.Add(cls); }
            skelClasses[key] = (cls, e.Skeleton.Bones, e.Skeleton.Parents, e.Skeleton.IsDiscrete);
            e.SkeletonName = cls;
        }

        sb.Append("class CfgSkeletons\r\n{\r\n");
        sb.Append("\tclass Default\r\n\t{\r\n\t\tisDiscrete = 1;\r\n\t\tskeletonInherit = \"\";\r\n\t\tskeletonBones[] = {};\r\n\t};\r\n");
        foreach (var (cls, bones, parents, discrete) in skelClasses.Values)
        {
            sb.Append($"\tclass {cls}: Default\r\n\t{{\r\n\t\tisDiscrete = {(discrete ? 1 : 0)};\r\n\t\tskeletonInherit = \"\";\r\n\t\tskeletonBones[] =\r\n\t\t{{\r\n");
            for (int i = 0; i < bones.Length; i++)
                sb.Append($"\t\t\t{Q(bones[i])}, {Q(parents[i])}{(i < bones.Length - 1 ? "," : "")}\r\n");
            sb.Append("\t\t};\r\n\t};\r\n");
        }
        sb.Append("};\r\n\r\n");

        sb.Append("class CfgModels\r\n{\r\n");
        sb.Append("\tclass Default\r\n\t{\r\n\t\tsectionsInherit = \"\";\r\n\t\tsections[] = {};\r\n\t\tskeletonName = \"\";\r\n\t};\r\n");
        foreach (var e in entries)
        {
            sb.Append($"\tclass {e.ModelName}: Default\r\n\t{{\r\n");
            sb.Append($"\t\tskeletonName = {Q(e.SkeletonName)};\r\n");
            if (e.Sections.Count == 0) sb.Append("\t\tsections[] = {};\r\n");
            else
            {
                sb.Append("\t\tsections[] =\r\n\t\t{\r\n");
                for (int i = 0; i < e.Sections.Count; i++)
                    sb.Append($"\t\t\t{Q(e.Sections[i])}{(i < e.Sections.Count - 1 ? "," : "")}\r\n");
                sb.Append("\t\t};\r\n");
            }
            sb.Append("\t\tclass Animations\r\n\t\t{\r\n");
            foreach (var a in e.Animations) sb.Append(a);
            sb.Append("\t\t};\r\n\t};\r\n");
            foreach (var alias in e.Aliases)
                sb.Append($"\tclass {alias}: {e.ModelName} {{}};\r\n");
        }
        sb.Append("};\r\n");
        return sb.ToString();
    }
}
