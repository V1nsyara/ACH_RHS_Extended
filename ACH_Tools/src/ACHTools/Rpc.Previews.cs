using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Text;
using ACH.Core.Config;
using ACH.Core.Pbo;
using ACH.Core.Vfs;

namespace ACHTools;

/// <summary>
/// Editor previews through the game: a temporary helper mod starts BIS_fnc_exportEditorPreviews from an Eden event
/// handler on VR; the PNG screenshots are cropped to 16:9 and saved as 455×256 JPG (the size BI uses).
/// </summary>
internal sealed partial class Rpc
{
    private const string PreviewDone = "ACH_PREVIEWS_DONE";
    private const string PreviewStart = "ACH_PREVIEWS_START";
    private static readonly string PreviewWork = Path.Combine(Path.GetTempPath(), "achtools_previews");

    private void RegisterPreviews()
    {
        On("prev.classes", async p =>
        {
            var inputs = List(p, "inputs");
            if (inputs.Count == 0) throw new ArgumentException("Добавьте мод, PBO или папку аддона");
            var tools = Settings.Current.Paths();
            return await Task.Run(async () =>
            {
                var units = new List<VfsUnit>();
                foreach (var i in inputs)
                {
                    try { units.AddRange(VfsUnit.Discover(i)); }
                    catch (Exception e) { Log("error", $"{i}: {e.Message}", "EDEN"); }
                }
                var configs = new List<UnitConfig>();
                foreach (var u in units) configs.AddRange(await ConfigLoader.LoadAsync(u, tools.CfgConvert));
                foreach (var c in configs.Where(c => c.Error != null)) Log("warn", $"{c.Display}: {c.Error}", "EDEN");
                var tree = ConfigTree.Build(configs);
                var own = new FileIndex();
                foreach (var u in units) own.AddUnit(u);
                var cfgVehicles = tree.Find("CfgVehicles");
                var list = new List<object>();
                foreach (var n in cfgVehicles?.Order ?? [])
                {
                    if (n.Defs.Count == 0) continue;
                    var props = tree.AllProps(n);
                    string Val(string name) => props.FirstOrDefault(x => x.Name.Equals(name, StringComparison.OrdinalIgnoreCase))?.Raw switch
                    {
                        string s => s,
                        null => null,
                        var o => RapFile.Show(o),
                    };
                    var scope = Val("scope");
                    var prev = Val("editorPreview");
                    list.Add(new
                    {
                        name = n.Name, @base = n.Base,
                        displayName = Val("displayName") ?? "",
                        scope = scope ?? "?",
                        editorPreview = prev ?? "",
                        previewOk = !string.IsNullOrEmpty(prev) && own.Contains(prev),
                        src = tree.Sources[n.Defs[^1].Src].Display,
                    });
                }
                // mods that the game can load: "…\@Mod\addons\x.pbo" → "…\@Mod"
                var mods = units.OfType<PboUnit>().Select(u => Path.GetDirectoryName(Path.GetDirectoryName(u.Path)))
                    .Where(d => d != null && Path.GetFileName(d).StartsWith('@')).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
                var folders = units.OfType<FolderUnit>().Select(u => u.Path).ToList();
                Log("ok", $"Классов CfgVehicles: {list.Count}", "EDEN");
                return new { classes = list, mods, folders, outGuess = folders.Count == 1 ? Path.Combine(folders[0], "data", "editorpreviews") : "" };
            });
        });

        On("prev.run", async p =>
        {
            var classes = List(p, "classes").Where(c => c.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
            var mods = List(p, "mods");
            var outDir = Need(p, "out", "папка для превью");
            double delay = p.TryGetProperty("delay", out var dv) && dv.TryGetDouble(out var dd) ? Math.Clamp(dd, 0.2, 30) : 2;
            bool close = Bool(p, "close", true);
            var extra = Str(p, "extra");
            if (classes.Count == 0) throw new ArgumentException("Выберите классы");
            return await RunPreviews(classes, mods, outDir, delay, close, extra);
        });

        On("prev.collect", async p =>
        {
            var classes = List(p, "classes");
            var outDir = Need(p, "out", "папка для превью");
            return await Task.Run(() => CollectPreviews(classes, outDir, DateTime.MinValue));
        });
    }

    // ---------------------------------------------------------------- run the game

    private async Task<object> RunPreviews(List<string> classes, List<string> mods, string outDir, double delay, bool close, string extra)
    {
        var tools = Settings.Current.Paths();
        var exe = Path.Combine(tools.Arma3, "arma3_x64.exe");
        if (!File.Exists(exe)) throw new FileNotFoundException("Не найден arma3_x64.exe: " + exe);
        if (Process.GetProcessesByName("arma3_x64").Length > 0 || Process.GetProcessesByName("arma3").Length > 0)
            throw new InvalidOperationException("Arma 3 уже запущена — закройте её, превью снимаются в отдельном запуске");
        foreach (var m in mods.Where(m => !Directory.Exists(m)))
            throw new DirectoryNotFoundException("Нет папки мода: " + m);

        // helper mod + VR mission
        if (Directory.Exists(PreviewWork)) try { Directory.Delete(PreviewWork, true); } catch { }
        var helperSrc = Path.Combine(PreviewWork, "src");
        Directory.CreateDirectory(helperSrc);
        File.WriteAllText(Path.Combine(helperSrc, "config.cpp"), HelperConfig, new UTF8Encoding(false));
        File.WriteAllText(Path.Combine(helperSrc, "run.sqf"), HelperScript(classes, delay), new UTF8Encoding(false));
        var helperMod = Path.Combine(PreviewWork, "@ACH_PreviewHelper");
        PboArchive.Pack(helperSrc, Path.Combine(helperMod, "addons", "ach_previewhelper.pbo"), "ach_previewhelper");
        var mission = Path.Combine(PreviewWork, "ACH_Previews.VR", "mission.sqm");
        Directory.CreateDirectory(Path.GetDirectoryName(mission));
        File.WriteAllText(mission, MissionSqm, new UTF8Encoding(false));

        var args = new List<string>
        {
            "-mod=" + string.Join(";", mods.Append(helperMod)),
            "-skipIntro", "-noSplash", "-noPause", "-noPauseAudio",
        };
        args.AddRange(extra.Split(' ', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries));
        args.Add(mission);

        var started = DateTime.Now;
        var psi = new ProcessStartInfo(exe) { WorkingDirectory = tools.Arma3, UseShellExecute = false };
        foreach (var a in args) psi.ArgumentList.Add(a);
        Log("info", $"Запуск Arma 3: {classes.Count} классов, модов {mods.Count}, задержка {delay:0.#} с", "EDEN");
        Log("info", "Если редактор не откроется сам — откройте Eden на карте VR, съёмка начнётся автоматически", "EDEN");
        using var proc = Process.Start(psi) ?? throw new InvalidOperationException("Не удалось запустить Arma 3");

        // wait: RPT markers + new PNGs; ends on DONE, on game exit or on timeout
        string rpt = null;
        bool startSeen = false, done = false;
        long rptPos = 0;
        var timeout = TimeSpan.FromMinutes(6) + TimeSpan.FromSeconds(classes.Count * (delay + 4));
        var sw = Stopwatch.StartNew();
        string error = null;
        while (sw.Elapsed < timeout)
        {
            await Task.Delay(1500);
            rpt ??= LatestRpt(started);
            if (rpt != null)
            {
                foreach (var line in ReadNew(rpt, ref rptPos))
                {
                    if (line.Contains(PreviewStart)) { startSeen = true; Log("info", "Съёмка началась", "EDEN"); }
                    if (line.Contains(PreviewDone)) done = true;
                    if (line.Contains("No classes found")) error = "BIS_fnc_exportEditorPreviews: подходящих классов нет (нужен scope = 2, класс должен быть в загруженных модах)";
                }
            }
            int got = FindShots(classes, started).Count;
            Progress("prev", got, classes.Count, startSeen ? "съёмка" : "загрузка игры");
            if (done || error != null) break;
            if (proc.HasExited) { error ??= "Arma 3 закрылась до окончания съёмки"; break; }
        }
        if (!done && error == null) error = "Время ожидания вышло";
        if (close && !proc.HasExited)
        {
            Log("info", "Закрываю Arma 3", "EDEN");
            try { proc.CloseMainWindow(); } catch { }
            if (!proc.WaitForExit(20_000)) try { proc.Kill(); } catch { }
        }
        if (error != null) Log(done ? "warn" : "error", error, "EDEN");
        var res = await Task.Run(() => CollectPreviews(classes, outDir, started));
        return res;
    }

    private const string HelperConfig = """
        class CfgPatches
        {
            class ACH_PreviewHelper
            {
                name = "ACH TOOLS: editor previews";
                author = "ACH TOOLS";
                units[] = {};
                weapons[] = {};
                requiredVersion = 1;
                requiredAddons[] = {"3DEN"};
            };
        };
        class Cfg3DEN
        {
            class EventHandlers
            {
                class ACH_PreviewHelper
                {
                    OnTerrainNew = "[] spawn compile preprocessFileLineNumbers '\ach_previewhelper\run.sqf'";
                    OnMissionLoad = "[] spawn compile preprocessFileLineNumbers '\ach_previewhelper\run.sqf'";
                };
            };
        };
        """;

    private static string HelperScript(List<string> classes, double delay) =>
        "if (!isNil \"ACH_previews_started\") exitWith {};\n" +
        "if (toLower worldName != \"vr\") exitWith { systemChat \"ACH TOOLS: откройте карту VR — превью снимаются там\"; };\n" +
        "ACH_previews_started = true;\n" +
        "sleep 4;\n" +
        $"private _classes = [{string.Join(",", classes.Select(c => "\"" + c.Replace("\"", "") + "\""))}];\n" +
        $"diag_log \"{PreviewStart}\";\n" +
        $"[{delay.ToString(System.Globalization.CultureInfo.InvariantCulture)}, \"all\", [], [], [], _classes] call BIS_fnc_exportEditorPreviews;\n" +
        $"diag_log \"{PreviewDone}\";\n" +
        "systemChat \"ACH TOOLS: превью готовы\";\n";

    private const string MissionSqm = """
        version=54;
        class EditorData
        {
            moveGridStep=1;
            angleGridStep=0.2617994;
            scaleGridStep=1;
            autoGroupingDist=10;
            toggles=1;
            class ItemIDProvider { nextID=1; };
            class Camera
            {
                pos[]={1024,40,1000};
                dir[]={0,-0.5,0.86};
                up[]={0,0.86,0.5};
                aside[]={1,0,0};
            };
        };
        binarizationWanted=0;
        addons[]={};
        class AddonsMetaData { class List { items=0; }; };
        randomSeed=1;
        class ScenarioData { author="ACH TOOLS"; };
        class Mission
        {
            class Intel
            {
                timeOfChanges=1800.0002;
                startWeather=0;
                startWind=0;
                startWaves=0;
                forecastWeather=0;
                forecastWind=0;
                forecastWaves=0;
                year=2035;
                month=5;
                day=28;
                hour=10;
                minute=0;
            };
        };
        """;

    private static string LatestRpt(DateTime since)
    {
        var dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Arma 3");
        if (!Directory.Exists(dir)) return null;
        return Directory.EnumerateFiles(dir, "*.rpt").Select(f => new FileInfo(f))
            .Where(f => f.CreationTime >= since.AddSeconds(-5)).OrderByDescending(f => f.CreationTime).FirstOrDefault()?.FullName;
    }

    private static IEnumerable<string> ReadNew(string file, ref long pos)
    {
        try
        {
            using var fs = new FileStream(file, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete);
            if (fs.Length < pos) pos = 0;
            fs.Position = pos;
            using var sr = new StreamReader(fs, Encoding.UTF8);
            var text = sr.ReadToEnd();
            int cut = text.LastIndexOf('\n');
            if (cut < 0) return [];
            pos += Encoding.UTF8.GetByteCount(text[..(cut + 1)]);
            return text[..cut].Split('\n');
        }
        catch { return []; }
    }

    /// <summary>Screenshots folders of all profiles: Documents\Arma 3\Screenshots and …\Arma 3 - Other Profiles\*\Screenshots.</summary>
    private static IEnumerable<string> ShotDirs()
    {
        var docs = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
        var main = Path.Combine(docs, "Arma 3", "Screenshots", "EditorPreviews");
        if (Directory.Exists(main)) yield return main;
        var other = Path.Combine(docs, "Arma 3 - Other Profiles");
        if (!Directory.Exists(other)) yield break;
        foreach (var prof in Directory.EnumerateDirectories(other))
        {
            var d = Path.Combine(prof, "Screenshots", "EditorPreviews");
            if (Directory.Exists(d)) yield return d;
        }
    }

    /// <summary>Newest screenshot per class (EditorPreviews\[mod\]&lt;class&gt;.png), taken after <paramref name="since"/>.</summary>
    private static Dictionary<string, string> FindShots(List<string> classes, DateTime since)
    {
        var want = new HashSet<string>(classes, StringComparer.OrdinalIgnoreCase);
        var res = new Dictionary<string, (string Path, DateTime Time)>(StringComparer.OrdinalIgnoreCase);
        foreach (var d in ShotDirs())
            foreach (var f in Directory.EnumerateFiles(d, "*.png", SearchOption.AllDirectories))
            {
                var cls = Path.GetFileNameWithoutExtension(f);
                if (!want.Contains(cls)) continue;
                var t = File.GetLastWriteTime(f);
                if (t < since) continue;
                if (!res.TryGetValue(cls, out var cur) || t > cur.Time) res[cls] = (f, t);
            }
        return res.ToDictionary(x => x.Key, x => x.Value.Path, StringComparer.OrdinalIgnoreCase);
    }

    // ---------------------------------------------------------------- PNG → 455×256 JPG

    private object CollectPreviews(List<string> classes, string outDir, DateTime since)
    {
        var shots = FindShots(classes, since);
        Directory.CreateDirectory(outDir);
        var (prefix, rel) = AddonPathOf(outDir);
        var items = new List<object>();
        var lines = new StringBuilder();
        int ok = 0;
        foreach (var cls in classes)
        {
            if (!shots.TryGetValue(cls, out var png))
            {
                items.Add(new { name = cls, ok = false });
                continue;
            }
            var jpg = Path.Combine(outDir, cls + ".jpg");
            try
            {
                SavePreviewJpg(png, jpg);
                var game = prefix != null ? "\\" + prefix.Trim('\\') + "\\" + (rel.Length > 0 ? rel.Trim('\\') + "\\" : "") + cls + ".jpg" : null;
                if (game != null) lines.Append($"editorPreview = \"{game}\"; // {cls}\r\n");
                items.Add(new { name = cls, ok = true, jpg, png, url = LocalFiles.Url(jpg), game });
                ok++;
            }
            catch (Exception e)
            {
                Log("error", $"{cls}: {e.Message}", "EDEN");
                items.Add(new { name = cls, ok = false, error = e.Message });
            }
        }
        Log(ok == classes.Count ? "ok" : "warn", $"Превью: {ok} из {classes.Count} → {outDir}", "EDEN");
        return new { outDir, items, config = lines.ToString(), prefix, inAddon = prefix != null };
    }

    /// <summary>Center crop to 16:9 and resize to 455×256 (the size of BI editor previews), JPEG quality 90.</summary>
    private static void SavePreviewJpg(string png, string jpg)
    {
        using var src = new Bitmap(png);
        const int W = 455, H = 256;
        double target = (double)W / H;
        int cw = src.Width, ch = src.Height;
        if ((double)cw / ch > target) cw = (int)Math.Round(ch * target); else ch = (int)Math.Round(cw / target);
        var crop = new Rectangle((src.Width - cw) / 2, (src.Height - ch) / 2, cw, ch);
        using var dst = new Bitmap(W, H, PixelFormat.Format24bppRgb);
        using (var g = Graphics.FromImage(dst))
        {
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.SmoothingMode = SmoothingMode.HighQuality;
            using var ia = new ImageAttributes();
            ia.SetWrapMode(WrapMode.TileFlipXY);
            g.DrawImage(src, new Rectangle(0, 0, W, H), crop.X, crop.Y, crop.Width, crop.Height, GraphicsUnit.Pixel, ia);
        }
        var enc = ImageCodecInfo.GetImageEncoders().First(e => e.FormatID == ImageFormat.Jpeg.Guid);
        using var ps = new EncoderParameters(1);
        ps.Param[0] = new EncoderParameter(System.Drawing.Imaging.Encoder.Quality, 90L);
        var tmp = jpg + ".tmp";
        dst.Save(tmp, enc, ps);
        File.Move(tmp, jpg, true);
    }

    /// <summary>Prefix of the addon folder that contains <paramref name="dir"/> and the path inside it (null when outside any addon).</summary>
    private static (string Prefix, string Rel) AddonPathOf(string dir)
    {
        var full = Path.GetFullPath(dir);
        for (var d = full; d != null; d = Path.GetDirectoryName(d))
            if (VfsUnit.IsAddonFolder(d))
                return (PboArchive.GuessPrefix(d), Path.GetRelativePath(d, full) is var r && r != "." ? r : "");
        return (null, null);
    }
}

/// <summary>Local files the page may show (registered by the app, served as https://ach.local/file/&lt;id&gt;).</summary>
internal static class LocalFiles
{
    private static readonly Dictionary<string, string> Map = [];
    private static int _n;

    public static string Url(string path)
    {
        lock (Map)
        {
            var id = $"f{++_n}{Path.GetExtension(path).ToLowerInvariant()}";
            Map[id] = path;
            return MainForm.Host + "file/" + id;
        }
    }

    public static string Get(string id)
    {
        lock (Map) return Map.GetValueOrDefault(id);
    }
}
