using ACH.Core.Geometry;
using ACH.Core.Mlod;
using ACH.Core.Odol;

namespace ACH.Core.Convert;

public sealed class ConvertOptions
{
    /// <summary>Merge the vertices Binarize split (UV seams, normals, sections) back into shared points.</summary>
    public bool Weld = true;
    /// <summary>Undo Binarize's shadow-volume processing (degenerate edge quads) so the LOD is a closed mesh again.</summary>
    public bool CleanShadows = true;
    public bool SharpEdges = true;
    public bool ModelCfg = true;
}

public sealed class LodReport
{
    public string Name = "";
    public int Vertices, Points, Faces, FacesOut, DroppedFaces, ProxiesMatched, ProxiesRebuilt, SharpEdges, Selections;
    public string Mass = "";
    public override string ToString()
    {
        var s = $"{Name,-22} вершины {Vertices,7} → точки {Points,7}, грани {FacesOut,7}";
        if (DroppedFaces > 0) s += $" (−{DroppedFaces} вырожд.)";
        s += $", выделения {Selections}";
        if (ProxiesMatched + ProxiesRebuilt > 0) s += $", прокси {ProxiesMatched + ProxiesRebuilt}" + (ProxiesRebuilt > 0 ? $" ({ProxiesRebuilt} восстановлено)" : "");
        if (SharpEdges > 0) s += $", острые рёбра {SharpEdges}";
        if (Mass.Length > 0) s += ", " + Mass;
        return s;
    }
}

/// <summary>One ODOL LOD → one MLOD LOD.</summary>
internal sealed class LodConverter
{
    private sealed class VSel
    {
        public string Name = "";
        /// <summary>Vertex weight 0..255 (ODOL scale, 255 = 100 %) from explicit lists and bones; part of the weld signature.</summary>
        public byte[] W;
        public bool[] F;
        /// <summary>Points also follow the selected faces (sections, proxies); not part of the weld signature.</summary>
        public bool FacePoints;
        public bool Keep;
        public bool Bone;
        public bool AnyW;
    }

    private readonly OdolModel _m;
    private readonly OdolLod _l;
    private readonly ConvertOptions _o;
    private readonly List<string> _notes;
    private readonly LodReport _rep;
    private readonly Vec3 _bc;

    // working copies (proxies may append geometry)
    private readonly List<Vec3> _pos = [];
    private readonly List<uint> _clip = [];
    private readonly List<Vec3> _nrm = [];
    private readonly List<float[]> _uv = []; // per set: flat u,v
    private readonly List<int[]> _faces = [];
    private readonly List<int> _faceSec = [];
    private readonly List<(OdolProxy Proxy, int Face)> _proxyFaces = [];

    private readonly List<VSel> _sels = [];
    private readonly Dictionary<string, VSel> _selByName = new(StringComparer.OrdinalIgnoreCase);

    public LodConverter(OdolModel m, OdolLod l, ConvertOptions o, List<string> notes, LodReport rep)
    {
        _m = m; _l = l; _o = o; _notes = notes; _rep = rep;
        _bc = m.Info.BoundingCenter;
    }

    private string LodName => Resolution.Name(_l.Resolution);

    public MlodLod Convert()
    {
        int nV0 = _l.VertexCount;
        _rep.Name = LodName;
        _rep.Vertices = nV0;
        _rep.Faces = _l.Faces.Length;

        _pos.AddRange(_l.Vertices);
        _clip.AddRange(_l.Clip);
        _nrm.AddRange(_l.Normals);
        foreach (var set in _l.UVSets)
        {
            var a = set?.UV ?? [];
            if (a.Length < nV0 * 2) Array.Resize(ref a, nV0 * 2);
            _uv.Add(a);
        }
        if (_uv.Count == 0) _uv.Add(new float[nV0 * 2]);
        _faces.AddRange(_l.Faces);
        _faceSec.AddRange(_l.FaceSections());

        MatchProxies();
        BuildSelections();

        int nV = _pos.Count, nF = _faces.Count;
        var pflags = new uint[nV];
        for (int v = 0; v < nV; v++) pflags[v] = Flags.ClipToPoint(_clip[v]);
        for (int f = 0; f < nF; f++)
        {
            int s = _faceSec[f];
            if (s >= 0 && Flags.SectionHidden(_l.Sections[s].Special))
                foreach (int v in _faces[f]) pflags[v] |= Flags.Hidden;
        }

        var vp = Weld(pflags, out int nP, out int[] rep);
        var lod = new MlodLod { Resolution = _l.Resolution };
        for (int p = 0; p < nP; p++)
        {
            lod.Points.Add(_pos[rep[p]] + _bc);
            lod.PointFlags.Add(pflags[rep[p]]);
        }
        lod.Normals.AddRange(_nrm);
        _rep.Points = nP;

        // faces
        var faceMap = new int[nF];
        var seenFaces = new HashSet<string>();
        // only shadow VOLUMES are processed by Binarize; shadow buffers are plain (often alpha-textured, double-sided) meshes
        bool clean = _o.CleanShadows && _o.Weld && Resolution.IsShadowVolume(_l.Resolution);
        var outFaces = new List<int>();
        for (int f = 0; f < nF; f++)
        {
            var src = _faces[f];
            int n = src.Length;
            if (clean)
            {
                var pts = src.Select(v => vp[v]).ToArray();
                if (pts.Distinct().Count() < n || Area(lod, pts) < 1e-10f) { faceMap[f] = -1; _rep.DroppedFaces++; continue; }
                var key = FaceKey(pts);
                if (!seenFaces.Add(key)) { faceMap[f] = -1; _rep.DroppedFaces++; continue; }
            }
            var mf = new MlodFace { N = n };
            for (int k = 0; k < n; k++)
            {
                int vi = src[n - 1 - k]; // ODOL winding is reversed
                mf.V[k] = new FaceVertex { Point = vp[vi], Normal = vi, U = _uv[0][vi * 2], V = _uv[0][vi * 2 + 1] };
            }
            int s = _faceSec[f];
            if (s >= 0)
            {
                var sec = _l.Sections[s];
                mf.Texture = sec.TextureIndex >= 0 && sec.TextureIndex < _l.Textures.Length ? _l.Textures[sec.TextureIndex] : "";
                mf.Material = sec.MaterialIndex >= 0 && sec.MaterialIndex < _l.Materials.Length ? _l.Materials[sec.MaterialIndex].Name : (sec.MaterialName ?? "");
                mf.Flags = Flags.SectionToFace(sec.Special);
            }
            faceMap[f] = lod.Faces.Count;
            lod.Faces.Add(mf);
            outFaces.Add(f);
        }
        _rep.FacesOut = lod.Faces.Count;

        // UV sets
        for (int s = 0; s < _uv.Count; s++)
        {
            var uv = new float[lod.Faces.Count][];
            for (int i = 0; i < outFaces.Count; i++)
            {
                var src = _faces[outFaces[i]];
                int n = src.Length;
                var a = new float[n * 2];
                for (int k = 0; k < n; k++)
                {
                    int vi = src[n - 1 - k];
                    a[k * 2] = _uv[s][vi * 2];
                    a[k * 2 + 1] = _uv[s][vi * 2 + 1];
                }
                uv[i] = a;
            }
            lod.UVSets.Add((s, uv));
        }

        // selections
        foreach (var sel in _sels)
        {
            var pb = new byte[nP];
            var fb = new byte[lod.Faces.Count];
            bool any = false;
            if (sel.AnyW)
                for (int v = 0; v < nV; v++)
                {
                    byte w = sel.W[v];
                    if (w == 0) continue;
                    int p = vp[v];
                    byte b = (byte)(256 - w);
                    if (pb[p] == 0 || b < pb[p]) pb[p] = b; // smaller byte = bigger weight
                    any = true;
                }
            for (int f = 0; f < nF; f++)
            {
                if (!sel.F[f] || faceMap[f] < 0) continue;
                fb[faceMap[f]] = 1;
                any = true;
                if (sel.FacePoints)
                    foreach (int v in _faces[f])
                        if (pb[vp[v]] == 0) pb[vp[v]] = 1;
            }
            if (!any && !sel.Keep) continue;
            lod.Selections.Add(new MlodSelection { Name = sel.Name, Points = pb, Faces = fb });
        }
        _rep.Selections = lod.Selections.Count;

        foreach (var (n, v) in _l.Properties) lod.Properties.Add((n, v));

        foreach (var fr in _l.Frames)
        {
            var pts = new Vec3[nP];
            for (int p = 0; p < nP; p++) pts[p] = (rep[p] < fr.Points.Length ? fr.Points[rep[p]] : _pos[rep[p]]) + _bc;
            lod.Frames.Add((fr.Time, pts));
        }

        if (Resolution.IsGeometry(_l.Resolution)) lod.Mass = MassFit.Fit(lod.Points, _m.Info.Mass, _m.Info.CenterOfMass + _bc, out _rep.Mass);

        if (_o.SharpEdges && _o.Weld && Resolution.IsVisual(_l.Resolution)) BuildSharpEdges(lod, outFaces, vp);
        _rep.SharpEdges = lod.SharpEdges.Count;
        return lod;
    }

    /// <summary>Orientation-preserving key (double-sided faces with opposite winding stay distinct).</summary>
    internal static string FaceKey(int[] pts)
    {
        int k = 0;
        for (int i = 1; i < pts.Length; i++) if (pts[i] < pts[k]) k = i;
        var sb = new System.Text.StringBuilder();
        for (int i = 0; i < pts.Length; i++) sb.Append(pts[(k + i) % pts.Length]).Append(',');
        return sb.ToString();
    }

    internal static float Area(MlodLod lod, int[] pts)
    {
        var a = lod.Points[pts[0]];
        float s = 0;
        for (int k = 1; k + 1 < pts.Length; k++)
            s += Vec3.Cross(lod.Points[pts[k]] - a, lod.Points[pts[k + 1]] - a).Length;
        return s;
    }

    // ------------------------------------------------------------------ proxies

    /// <summary>
    /// Proxy triangle: right angle at the origin, the shorter leg points along "dir", the longer one along "up"
    /// (verified with Binarize). The ODOL proxy record also carries the section and the bone.
    /// </summary>
    private void MatchProxies()
    {
        if (_l.Proxies.Length == 0) return;
        // Several proxies may share one place (e.g. a wheel and its damaged variant): collect every candidate
        // with an error score (geometry, section, bone of the triangle's vertices) and assign the best first.
        var frames = new List<(int Face, Vec3 O, Vec3 D, Vec3 U)>();
        for (int f = 0; f < _l.Faces.Length; f++)
            if (TriangleFrame(f, out var o, out var d, out var u)) frames.Add((f, o, d, u));
        var cands = new List<(double Score, int P, int F)>();
        for (int p = 0; p < _l.Proxies.Length; p++)
        {
            var t = _l.Proxies[p].Transform;
            Vec3 dir = t.Dir.Normalized(), up = t.Up.Normalized();
            foreach (var (f, o, d, u) in frames)
            {
                float pe = o.DistanceTo(t.Pos), de = 1 - Vec3.Dot(d, dir), ue = 1 - Vec3.Dot(u, up);
                if (pe > 1e-3f || de > 1e-3f || ue > 1e-3f) continue;
                double score = pe + de + ue;
                if (_faceSec.Count > f && _l.Proxies[p].SectionIndex >= 0 && _faceSec[f] != _l.Proxies[p].SectionIndex) score += 0.5;
                if (!ProxyBoneMatches(_l.Proxies[p], f)) score += 1;
                cands.Add((score, p, f));
            }
        }
        var usedF = new HashSet<int>();
        var matched = new int[_l.Proxies.Length];
        Array.Fill(matched, -1);
        foreach (var (_, p, f) in cands.OrderBy(c => c.Score))
        {
            if (matched[p] >= 0 || usedF.Contains(f)) continue;
            matched[p] = f;
            usedF.Add(f);
        }
        for (int p = 0; p < _l.Proxies.Length; p++)
        {
            var px = _l.Proxies[p];
            if (matched[p] >= 0)
            {
                _proxyFaces.Add((px, matched[p]));
                _rep.ProxiesMatched++;
                continue;
            }
            // rebuild the triangle from the transform
            var t = px.Transform;
            int b = _pos.Count;
            Vec3 o = t.Pos, d = t.Dir.Normalized(), u = t.Up.Normalized();
            _pos.Add(o); _pos.Add(o + d * 0.5f); _pos.Add(o + u);
            for (int k = 0; k < 3; k++)
            {
                _clip.Add(0);
                _nrm.Add(Vec3.Cross(d, u).Normalized());
                for (int s = 0; s < _uv.Count; s++) { var a = _uv[s]; Array.Resize(ref a, a.Length + 2); _uv[s] = a; }
            }
            _faces.Add([b, b + 2, b + 1]);
            _faceSec.Add(px.SectionIndex >= 0 && px.SectionIndex < _l.Sections.Length ? px.SectionIndex : -1);
            _proxyFaces.Add((px, _faces.Count - 1));
            _rep.ProxiesRebuilt++;
        }
        if (_rep.ProxiesRebuilt > 0)
            _notes.Add($"{LodName}: треугольник прокси не найден ({_rep.ProxiesRebuilt} шт.) — построен заново по матрице прокси");
    }

    /// <summary>Right-angled triangle → origin (right angle), shorter leg direction, longer leg direction.</summary>
    private bool TriangleFrame(int f, out Vec3 o, out Vec3 d, out Vec3 u)
    {
        o = d = u = default;
        var fv = _l.Faces[f];
        if (fv.Length != 3) return false;
        Vec3 a = _l.Vertices[fv[0]], b = _l.Vertices[fv[1]], c = _l.Vertices[fv[2]];
        float ab = a.DistanceTo(b), ac = a.DistanceTo(c), bc = b.DistanceTo(c);
        if (ab > ac) { (b, c) = (c, b); (ab, ac) = (ac, ab); }
        if (ab > bc) { (a, c) = (c, a); (ab, bc) = (bc, ab); }
        if (ac > bc) { (a, b) = (b, a); (ac, bc) = (bc, ac); }
        if (ab < 1e-6f) return false;
        d = (b - a).Normalized();
        u = (c - a).Normalized();
        o = a;
        return MathF.Abs(Vec3.Dot(d, u)) <= 0.05f;
    }

    private bool ProxyBoneMatches(OdolProxy px, int f)
    {
        if (_l.VertexBoneRef.Length == 0) return true;
        foreach (int v in _l.Faces[f])
        {
            if (v >= _l.VertexBoneRef.Length) return false;
            var br = _l.VertexBoneRef[v];
            if (px.BoneIndex < 0) { if (br.Count != 0) return false; continue; }
            bool hit = false;
            for (int k = 0; k < br.Count; k++)
            {
                int sub = br[k].bone;
                if (sub < _l.SubSkeletonToSkeleton.Length && _l.SubSkeletonToSkeleton[sub] == px.BoneIndex) hit = true;
            }
            if (!hit) return false;
        }
        return true;
    }

    // ------------------------------------------------------------------ selections

    private VSel Get(string name, int nV, int nF)
    {
        if (_selByName.TryGetValue(name, out var s)) return s;
        s = new VSel { Name = name, W = new byte[nV], F = new bool[nF] };
        _sels.Add(s);
        _selByName[name] = s;
        return s;
    }

    private static void SetW(VSel s, int v, byte w)
    {
        if (w == 0) return;
        if (w > s.W[v]) s.W[v] = w;
        s.AnyW = true;
    }

    private void BuildSelections()
    {
        int nV = _pos.Count, nF = _faces.Count;
        foreach (var ns in _l.NamedSelections)
        {
            var s = Get(ns.Name, nV, nF);
            s.Keep = true;
            bool weighted = ns.SelectedVerticesWeights.Length == ns.SelectedVertices.Length && ns.SelectedVertices.Length > 0;
            for (int k = 0; k < ns.SelectedVertices.Length; k++)
            {
                int v = ns.SelectedVertices[k];
                if (v >= 0 && v < nV) SetW(s, v, weighted ? ns.SelectedVerticesWeights[k] : (byte)255);
            }
            foreach (int f in ns.SelectedFaces) if (f >= 0 && f < nF) s.F[f] = true;
            if (ns.IsSectional)
            {
                s.FacePoints = true;
                foreach (int sec in ns.Sections)
                    if (sec >= 0 && sec < _l.Sections.Length)
                        foreach (int f in _l.SectionFaces(sec)) s.F[f] = true;
            }
            if (ns.Name.StartsWith("proxy:", StringComparison.OrdinalIgnoreCase)) s.FacePoints = true;
        }

        var skel = _m.Info.Skeleton;
        var boneSels = new List<VSel>();
        if (skel.Bones.Length > 0 && _l.VertexBoneRef.Length > 0)
        {
            var map = _l.SubSkeletonToSkeleton;
            int n = Math.Min(_l.VertexBoneRef.Length, _l.VertexCount);
            var subSel = new VSel[map.Length];
            for (int i = 0; i < map.Length; i++)
                if (map[i] >= 0 && map[i] < skel.Bones.Length)
                {
                    subSel[i] = Get(skel.Bones[map[i]], nV, nF);
                    subSel[i].Bone = true;
                }
            for (int v = 0; v < n; v++)
            {
                var br = _l.VertexBoneRef[v];
                for (int k = 0; k < br.Count; k++)
                {
                    var (sub, w) = br[k];
                    if (sub < subSel.Length && subSel[sub] != null) SetW(subSel[sub], v, w);
                }
            }
        }

        foreach (var (px, f) in _proxyFaces)
        {
            string name = px.NamedSelectionIndex >= 0 && px.NamedSelectionIndex < _l.NamedSelections.Length
                ? _l.NamedSelections[px.NamedSelectionIndex].Name
                : $"proxy:{px.Model}.{px.SequenceId:000}";
            var s = Get(name, nV, nF);
            s.FacePoints = true;
            s.Keep = true;
            s.F[f] = true;
            // the proxy record is the authority on the bone: clear whatever the vertices carry
            foreach (int v in _faces[f])
                foreach (var b in _sels)
                    if (b.Bone) b.W[v] = 0;
            if (px.BoneIndex >= 0 && px.BoneIndex < skel.Bones.Length)
            {
                var bs = Get(skel.Bones[px.BoneIndex], nV, nF);
                bs.Bone = true;
                foreach (int v in _faces[f]) SetW(bs, v, 255);
            }
        }
    }

    // ------------------------------------------------------------------ welding

    /// <summary>
    /// Vertex → point. Vertices used by faces are merged when position, point flags and every
    /// vertex-level selection weight (bones, explicit lists) are identical.
    /// </summary>
    private int[] Weld(uint[] pflags, out int nP, out int[] rep)
    {
        int nV = _pos.Count;
        var vp = new int[nV];
        var reps = new List<int>(nV);
        bool weld = _o.Weld && _faces.Count > 0;
        if (!weld)
        {
            for (int v = 0; v < nV; v++) { vp[v] = v; reps.Add(v); }
            nP = nV; rep = reps.ToArray();
            return vp;
        }
        var usedByFace = new bool[nV];
        foreach (var f in _faces) foreach (int v in f) usedByFace[v] = true;

        // per-vertex signature lists of (selection, weight)
        var sig = new List<int>[nV];
        var hash = new ulong[nV];
        for (int si = 0; si < _sels.Count; si++)
        {
            var s = _sels[si];
            if (!s.AnyW) continue;
            for (int v = 0; v < nV; v++)
            {
                byte w = s.W[v];
                if (w == 0) continue;
                (sig[v] ??= []).Add(si << 8 | w);
                hash[v] = hash[v] * 1099511628211UL ^ (ulong)(si << 8 | w);
            }
        }

        var groups = new Dictionary<(int, int, int, uint, ulong), List<int>>();
        for (int v = 0; v < nV; v++)
        {
            if (!usedByFace[v]) { vp[v] = reps.Count; reps.Add(v); continue; }
            var p = _pos[v];
            var key = (BitConverter.SingleToInt32Bits(p.X), BitConverter.SingleToInt32Bits(p.Y), BitConverter.SingleToInt32Bits(p.Z), pflags[v], hash[v]);
            if (!groups.TryGetValue(key, out var cands)) { cands = []; groups[key] = cands; }
            int found = -1;
            foreach (int pi in cands)
                if (SameSig(sig[reps[pi]], sig[v])) { found = pi; break; }
            if (found < 0) { found = reps.Count; reps.Add(v); cands.Add(found); }
            vp[v] = found;
        }
        nP = reps.Count;
        rep = reps.ToArray();
        return vp;
    }

    private static bool SameSig(List<int> a, List<int> b)
    {
        if (a == null || b == null) return a == null && b == null;
        if (a.Count != b.Count) return false;
        for (int i = 0; i < a.Count; i++) if (a[i] != b[i]) return false;
        return true;
    }

    // ------------------------------------------------------------------ sharp edges

    /// <summary>An edge is sharp when the two faces meeting there had different normals at either end in the ODOL.</summary>
    private void BuildSharpEdges(MlodLod lod, List<int> outFaces, int[] vp)
    {
        var first = new Dictionary<long, (int va, int vb, int a)>();
        var sharp = new HashSet<long>();
        foreach (int f in outFaces)
        {
            var src = _faces[f];
            int n = src.Length;
            for (int k = 0; k < n; k++)
            {
                int va = src[k], vb = src[(k + 1) % n];
                int a = vp[va], b = vp[vb];
                if (a == b) continue;
                long key = a < b ? (long)a << 32 | (uint)b : (long)b << 32 | (uint)a;
                if (!first.TryGetValue(key, out var e)) { first[key] = (va, vb, a); continue; }
                // align endpoints by point
                int oa = e.a == a ? e.va : e.vb, ob = e.a == a ? e.vb : e.va;
                if (!SameNormal(oa, va) || !SameNormal(ob, vb)) sharp.Add(key);
            }
        }
        foreach (long k in sharp) lod.SharpEdges.Add(((int)(k >> 32), (int)(k & 0xFFFFFFFF)));
        lod.SharpEdges.Sort();
    }

    private bool SameNormal(int a, int b) => a == b || _nrm[a].Near(_nrm[b], 1e-4f);
}
