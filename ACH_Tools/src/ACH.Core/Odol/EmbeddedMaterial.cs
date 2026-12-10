using System.Globalization;
using System.Text;
using ACH.Core.Geometry;
using ACH.Core.IO;

namespace ACH.Core.Odol;

/// <summary>Copy of an .rvmat that Binarize embeds into every LOD that uses it.</summary>
public sealed class EmbeddedMaterial
{
    public sealed class Stage
    {
        public int Filter = 3;
        public string Texture = "";
        public int StageId;
        public bool UseWorldEnvMap;
    }

    public sealed class TexGen
    {
        public int UvSource;
        public Mat4 Transform;
    }

    public string Name = "";
    public int Version;
    public float[] Emissive, Ambient, Diffuse, ForcedDiffuse, Specular, SpecularCopy;
    public float SpecularPower;
    public uint PixelShader, VertexShader;
    public int MainLight, FogMode;
    public string SurfaceFile = "";
    public uint RenderFlags;
    public Stage[] Stages = [];
    public TexGen[] TexGens = [];
    public Stage StageTI;

    public static EmbeddedMaterial Read(BinReader r)
    {
        var m = new EmbeddedMaterial { Name = r.Asciiz(), Version = r.I32() };
        float[] C() => [r.F32(), r.F32(), r.F32(), r.F32()];
        m.Emissive = C(); m.Ambient = C(); m.Diffuse = C(); m.ForcedDiffuse = C(); m.Specular = C(); m.SpecularCopy = C();
        m.SpecularPower = r.F32();
        m.PixelShader = r.U32();
        m.VertexShader = r.U32();
        m.MainLight = r.I32();
        m.FogMode = r.I32();
        int v = m.Version;
        if (v == 3) r.Bool();
        if (v >= 6) m.SurfaceFile = r.Asciiz();
        if (v >= 4) { r.U32(); m.RenderFlags = r.U32(); }
        int nStages = v > 6 ? r.I32() : 0;
        int nTexGens = v > 8 ? r.I32() : 0;
        Stage ReadStage()
        {
            var s = new Stage();
            if (v >= 5) s.Filter = r.I32();
            s.Texture = r.Asciiz();
            if (v >= 8) s.StageId = r.I32();
            if (v >= 11) s.UseWorldEnvMap = r.Bool();
            return s;
        }
        TexGen ReadTexGen() => new() { UvSource = r.I32(), Transform = new Mat4(r.V3(), r.V3(), r.V3(), r.V3()) };
        if (v < 8)
        {
            m.Stages = new Stage[nStages];
            m.TexGens = new TexGen[nStages];
            for (int i = 0; i < nStages; i++) { m.TexGens[i] = ReadTexGen(); m.Stages[i] = ReadStage(); }
        }
        else
        {
            m.Stages = new Stage[nStages];
            for (int i = 0; i < nStages; i++) m.Stages[i] = ReadStage();
            m.TexGens = new TexGen[nTexGens];
            for (int i = 0; i < nTexGens; i++) m.TexGens[i] = ReadTexGen();
        }
        if (v >= 10) m.StageTI = ReadStage();
        return m;
    }

    private static readonly string[] PixelShaders =
    [
        "Normal", "NormalDXTA", "NormalMap", "NormalMapThrough", "NormalMapGrass", "NormalMapDiffuse", "Detail", "Interpolation",
        "Water", "WaterSimple", "White", "WhiteAlpha", "AlphaShadow", "AlphaNoShadow", "Dummy0", "DetailMacroAS",
        "NormalMapMacroAS", "NormalMapDiffuseMacroAS", "NormalMapSpecularMap", "NormalMapDetailSpecularMap",
        "NormalMapMacroASSpecularMap", "NormalMapDetailMacroASSpecularMap", "NormalMapSpecularDIMap",
        "NormalMapDetailSpecularDIMap", "NormalMapMacroASSpecularDIMap", "NormalMapDetailMacroASSpecularDIMap",
        "Terrain1", "Terrain2", "Terrain3", "Terrain4", "Terrain5", "Terrain6", "Terrain7", "Terrain8", "Terrain9",
        "Terrain10", "Terrain11", "Terrain12", "Terrain13", "Terrain14", "Terrain15", "TerrainSimple1", "TerrainSimple2",
        "TerrainSimple3", "TerrainSimple4", "TerrainSimple5", "TerrainSimple6", "TerrainSimple7", "TerrainSimple8",
        "TerrainSimple9", "TerrainSimple10", "TerrainSimple11", "TerrainSimple12", "TerrainSimple13", "TerrainSimple14",
        "TerrainSimple15", "Glass", "NonTL", "NormalMapSpecularThrough", "Grass", "NormalMapThroughSimple",
        "NormalMapSpecularThroughSimple", "Road", "Shore", "ShoreWet", "Road2Pass", "ShoreFoam", "NonTLFlare",
        "NormalMapThroughLowEnd", "TerrainGrass1", "TerrainGrass2", "TerrainGrass3", "TerrainGrass4", "TerrainGrass5",
        "TerrainGrass6", "TerrainGrass7", "TerrainGrass8", "TerrainGrass9", "TerrainGrass10", "TerrainGrass11",
        "TerrainGrass12", "TerrainGrass13", "TerrainGrass14", "TerrainGrass15", "Crater1", "Crater2", "Crater3", "Crater4",
        "Crater5", "Crater6", "Crater7", "Crater8", "Crater9", "Crater10", "Crater11", "Crater12", "Crater13", "Crater14",
        "Sprite", "SpriteSimple", "Cloud", "Horizon", "Super", "Multi", "TerrainX", "TerrainSimpleX", "TerrainGrassX",
        "Tree", "TreePRT", "TreeSimple", "Skin", "CalmWater", "TreeAToC", "GrassAToC", "TreeAdv", "TreeAdvSimple",
        "TreeAdvTrunk", "TreeAdvTrunkSimple", "TreeAdvAToC", "TreeAdvSimpleAToC", "TreeSN", "SpriteExtTi", "TerrainSNX",
        "SimulWeatherClouds", "SimulWeatherCloudsWithLightning", "SimulWeatherCloudsCPU",
        "SimulWeatherCloudsWithLightningCPU", "SuperExt", "SuperAToC",
    ];

    private static readonly string[] VertexShaders =
    [
        "Basic", "NormalMap", "NormalMapDiffuse", "Grass", "Dummy1", "Dummy2", "ShadowVolume", "Water", "WaterSimple",
        "Sprite", "Point", "NormalMapThrough", "Dummy3", "Terrain", "BasicAS", "NormalMapAS", "NormalMapDiffuseAS",
        "Glass", "NormalMapSpecularThrough", "NormalMapThroughNoFade", "NormalMapSpecularThroughNoFade", "Shore",
        "TerrainGrass", "Super", "Multi", "Tree", "TreeNoFade", "TreePRT", "TreePRTNoFade", "Skin", "CalmWater",
        "TreeAdv", "TreeAdvTrunk", "SimulWeatherClouds", "SimulWeatherCloudsCPU",
    ];

    private static readonly string[] UvSources = ["none", "tex", "texWaterAnim", "pos", "norm", "tex1", "worldPos", "worldNorm", "texShoreAnim"];
    private static readonly string[] Filters = ["Point", "Linear", "Trilinear", "Anisotropic"];
    private static readonly string[] MainLights = ["None", "Sun", "Sky", "Horizon", "Stars", "SunObject", "SunHaloObject", "MoonObject", "MoonHaloObject"];
    private static readonly string[] FogModes = ["None", "Fog", "Alpha", "FogAlpha"];

    /// <summary>Text .rvmat rebuilt from the embedded copy (approximation of the source: comments and unused stages are lost).</summary>
    public string ToRvmat()
    {
        var sb = new StringBuilder();
        string F(float x) => Fmt.F(x);
        string Col(float[] c) => $"{{{F(c[0])}, {F(c[1])}, {F(c[2])}, {F(c[3])}}}";
        string V(Vec3 x) => $"{{{F(x.X)}, {F(x.Y)}, {F(x.Z)}}}";
        sb.Append("// Rebuilt by Dep3d from the material embedded in a binarized p3d\r\n");
        sb.Append($"ambient[] = {Col(Ambient)};\r\n");
        sb.Append($"diffuse[] = {Col(Diffuse)};\r\n");
        sb.Append($"forcedDiffuse[] = {Col(ForcedDiffuse)};\r\n");
        sb.Append($"emmisive[] = {Col(Emissive)};\r\n");
        sb.Append($"specular[] = {Col(Specular)};\r\n");
        sb.Append($"specularPower = {F(SpecularPower)};\r\n");
        sb.Append($"PixelShaderID = \"{(PixelShader < PixelShaders.Length ? PixelShaders[PixelShader] : PixelShader.ToString(CultureInfo.InvariantCulture))}\";\r\n");
        sb.Append($"VertexShaderID = \"{(VertexShader < VertexShaders.Length ? VertexShaders[VertexShader] : VertexShader.ToString(CultureInfo.InvariantCulture))}\";\r\n");
        if (MainLight != 1 && MainLight >= 0 && MainLight < MainLights.Length) sb.Append($"mainLight = \"{MainLights[MainLight]}\";\r\n");
        if (FogMode != 1 && FogMode >= 0 && FogMode < FogModes.Length) sb.Append($"fogMode = \"{FogModes[FogMode]}\";\r\n");
        if (!string.IsNullOrEmpty(SurfaceFile)) sb.Append($"surfaceInfo = \"{SurfaceFile}\";\r\n");
        for (int i = 0; i < Stages.Length; i++)
        {
            if (i == 0) continue; // stage 0 is the face texture
            var s = Stages[i];
            sb.Append($"class Stage{i}\r\n{{\r\n");
            sb.Append($"\ttexture = \"{s.Texture}\";\r\n");
            if (s.Filter != 3 && s.Filter >= 0 && s.Filter < Filters.Length) sb.Append($"\tfilter = \"{Filters[s.Filter]}\";\r\n");
            if (s.UseWorldEnvMap) sb.Append("\tuseWorldEnvMap = \"true\";\r\n");
            int tg = Version >= 8 ? s.StageId : i;
            if (tg >= 0 && tg < TexGens.Length)
            {
                if (Version >= 8 && tg != 0) sb.Append($"\ttexGen = \"{tg}\";\r\n");
                else AppendTexGen(sb, TexGens[tg], "\t");
            }
            sb.Append("};\r\n");
        }
        if (Version >= 8)
            for (int i = 0; i < TexGens.Length; i++)
            {
                sb.Append($"class TexGen{i}\r\n{{\r\n");
                AppendTexGen(sb, TexGens[i], "\t");
                sb.Append("};\r\n");
            }
        if (StageTI != null && !string.IsNullOrEmpty(StageTI.Texture))
            sb.Append($"class StageTI\r\n{{\r\n\ttexture = \"{StageTI.Texture}\";\r\n}};\r\n");
        return sb.ToString();

        void AppendTexGen(StringBuilder b, TexGen g, string ind)
        {
            b.Append($"{ind}uvSource = \"{(g.UvSource >= 0 && g.UvSource < UvSources.Length ? UvSources[g.UvSource] : "tex")}\";\r\n");
            b.Append($"{ind}class uvTransform\r\n{ind}{{\r\n");
            b.Append($"{ind}\taside[] = {V(g.Transform.Aside)};\r\n{ind}\tup[] = {V(g.Transform.Up)};\r\n");
            b.Append($"{ind}\tdir[] = {V(g.Transform.Dir)};\r\n{ind}\tpos[] = {V(g.Transform.Pos)};\r\n{ind}}};\r\n");
        }
    }
}
