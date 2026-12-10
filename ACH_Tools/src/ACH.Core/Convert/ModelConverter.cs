using ACH.Core.Mlod;
using ACH.Core.Odol;

namespace ACH.Core.Convert;

public sealed class ConversionResult
{
    public OdolModel Odol;
    public MlodModel Mlod;
    public ModelCfgEntry Cfg;
    public readonly List<LodReport> Lods = [];
    public readonly List<string> Notes = [];
}

public static class ModelConverter
{
    public static ConversionResult Convert(OdolModel odol, string modelName, ConvertOptions o)
    {
        var r = new ConversionResult { Odol = odol, Mlod = new MlodModel() };
        r.Notes.AddRange(odol.Warnings);
        foreach (var l in odol.Lods)
        {
            var rep = new LodReport();
            r.Mlod.Lods.Add(new LodConverter(odol, l, o, r.Notes, rep).Convert());
            r.Lods.Add(rep);
        }
        if (o.CleanShadows) DropGeneratedShadowBuffers(r);
        if (o.ModelCfg) r.Cfg = ModelCfgBuilder.Build(odol, r.Mlod, modelName, r.Notes);
        return r;
    }

    /// <summary>
    /// Binarize builds ShadowBuffer LOD 11000+x from ShadowVolume 10000+x by itself. If both are in the source
    /// the buffer would come out twice, so a buffer that is the same mesh as its volume is left out.
    /// </summary>
    private static void DropGeneratedShadowBuffers(ConversionResult r)
    {
        var lods = r.Mlod.Lods;
        for (int i = lods.Count - 1; i >= 0; i--)
        {
            var b = lods[i];
            if (Resolution.Kind(b.Resolution) != LodKind.ShadowBuffer) continue;
            var v = lods.FirstOrDefault(l => Resolution.Kind(l.Resolution) == LodKind.ShadowVolume && Math.Abs(l.Resolution - (b.Resolution - 1000f)) < 0.01f);
            if (v == null || b.Faces.Any(f => f.Texture.Length > 0)) continue; // textured buffers are the author's own
            if (!SameMesh(v, b)) continue;
            lods.RemoveAt(i);
            r.Lods[i].Name += " (пропущен: Binarize создаёт его из ShadowVolume)";
            r.Lods[i].FacesOut = 0;
            r.Lods[i].Points = 0;
        }
    }

    /// <summary>Same set of non-degenerate faces by point positions (degenerate edge quads ignored).</summary>
    private static bool SameMesh(MlodLod a, MlodLod b)
    {
        static HashSet<string> Faces(MlodLod l)
        {
            var set = new HashSet<string>();
            foreach (var f in l.Faces)
            {
                var pts = Enumerable.Range(0, f.N).Select(k => f.V[k].Point).ToArray();
                if (pts.Distinct().Count() < f.N || LodConverter.Area(l, pts) < 1e-10f) continue;
                var pos = pts.Select(p => l.Points[p]).Select(p => $"{p.X:R},{p.Y:R},{p.Z:R}").ToArray();
                int k0 = 0;
                for (int i = 1; i < pos.Length; i++) if (string.CompareOrdinal(pos[i], pos[k0]) < 0) k0 = i;
                set.Add(string.Join(";", Enumerable.Range(0, pos.Length).Select(i => pos[(k0 + i) % pos.Length])));
            }
            return set;
        }
        var fa = Faces(a);
        var fb = Faces(b);
        return fa.Count > 0 && fa.SetEquals(fb);
    }
}
