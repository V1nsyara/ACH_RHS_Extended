using System.Diagnostics;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.Unicode;
using Microsoft.Web.WebView2.Core;

namespace ACHTools;

/// <summary>
/// JS → C# calls: {id, method, params} → {id, ok, result | error}. Events from C#: {event, data}.
/// Methods are split by area into partial files (Rpc.*.cs).
/// </summary>
internal sealed partial class Rpc
{
    public static readonly JsonSerializerOptions Json = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        PropertyNameCaseInsensitive = true,
        Encoder = JavaScriptEncoder.Create(UnicodeRanges.All),
        IncludeFields = true,
    };
    public static readonly JsonSerializerOptions JsonIndented = new(Json) { WriteIndented = true };

    private readonly MainForm _form;
    private readonly Dictionary<string, Func<JsonElement, Task<object>>> _methods = new(StringComparer.OrdinalIgnoreCase);

    public Rpc(MainForm form)
    {
        _form = form;
        RegisterApp();
        RegisterModels();
        RegisterPbo();
        RegisterMod();
        RegisterRefs();
        RegisterDiff();
        RegisterCfgTree();
        RegisterStringtable();
        RegisterPreviews();
        RegisterTextures();
        RegisterConfigs();
    }

    private void On(string name, Func<JsonElement, Task<object>> f) => _methods[name] = f;
    private void On(string name, Func<JsonElement, object> f) => _methods[name] = p => Task.FromResult(f(p));

    public async void OnMessage(CoreWebView2WebMessageReceivedEventArgs e)
    {
        JsonElement msg;
        try { msg = JsonDocument.Parse(e.WebMessageAsJson).RootElement; }
        catch { return; }
        var id = msg.TryGetProperty("id", out var idEl) ? idEl.Clone() : default;
        string method = msg.TryGetProperty("method", out var m) ? m.GetString() : null;
        var prm = msg.TryGetProperty("params", out var p) ? p.Clone() : default;

        // dropped files arrive as additional objects
        if (method == "files.dropped")
        {
            var paths = new List<string>();
            try
            {
                if (e.AdditionalObjects != null)
                    foreach (var o in e.AdditionalObjects)
                        if (o is CoreWebView2File f) paths.Add(f.Path);
            }
            catch { }
            _form.Post(new { id, ok = true, result = paths });
            return;
        }
        if (method == null || !_methods.TryGetValue(method, out var handler))
        {
            _form.Post(new { id, ok = false, error = "Неизвестный метод: " + method });
            return;
        }
        try
        {
            var result = await handler(prm);
            _form.Post(new { id, ok = true, result });
        }
        catch (Exception ex)
        {
            var inner = ex is AggregateException ag ? ag.InnerException ?? ex : ex;
            _form.Post(new { id, ok = false, error = inner.Message });
        }
    }

    // ---------------------------------------------------------------- events

    public void Log(string level, string text, string source = null) =>
        _form.Post(new { @event = "log", data = new { level, text, source, time = DateTime.Now.ToString("HH:mm:ss") } });

    public void Progress(string job, int done, int total, string label = null) =>
        _form.Post(new { @event = "progress", data = new { job, done, total, label } });

    // ---------------------------------------------------------------- helpers

    private static string Str(JsonElement p, string name, string def = "") =>
        p.ValueKind == JsonValueKind.Object && p.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : def;

    private static bool Bool(JsonElement p, string name, bool def = false) =>
        p.ValueKind == JsonValueKind.Object && p.TryGetProperty(name, out var v) && v.ValueKind is JsonValueKind.True or JsonValueKind.False ? v.GetBoolean() : def;

    private static int Int(JsonElement p, string name, int def = 0) =>
        p.ValueKind == JsonValueKind.Object && p.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.Number ? v.GetInt32() : def;

    private static List<string> List(JsonElement p, string name)
    {
        var l = new List<string>();
        if (p.ValueKind == JsonValueKind.Object && p.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.Array)
            foreach (var x in v.EnumerateArray()) if (x.ValueKind == JsonValueKind.String) l.Add(x.GetString());
        return l;
    }

    private static string Need(JsonElement p, string name, string what)
    {
        var s = Str(p, name);
        if (string.IsNullOrWhiteSpace(s)) throw new ArgumentException("Не указан " + what);
        return s;
    }

    public static void OpenShell(string target)
    {
        try { Process.Start(new ProcessStartInfo(target) { UseShellExecute = true }); } catch { }
    }

    private static string HumanSize(long b) => b switch
    {
        < 1024 => $"{b} Б",
        < 1024 * 1024 => $"{b / 1024.0:0.#} КБ",
        < 1024L * 1024 * 1024 => $"{b / 1048576.0:0.#} МБ",
        _ => $"{b / 1073741824.0:0.##} ГБ",
    };

    // ---------------------------------------------------------------- app, settings, dialogs, files

    private void RegisterApp()
    {
        On("app.init", _ => AppInfo());

        On("settings.save", p =>
        {
            var s = Settings.Current;
            if (p.TryGetProperty("arma3", out var a)) s.Arma3 = a.GetString() ?? "";
            if (p.TryGetProperty("arma3Tools", out var t)) s.Arma3Tools = t.GetString() ?? "";
            s.Save();
            return AppInfo();
        });

        On("ui.save", p =>
        {
            var key = Need(p, "key", "ключ");
            Settings.Current.Ui[key] = p.TryGetProperty("value", out var v) ? JsonNode.Parse(v.GetRawText()) : null;
            if (string.IsNullOrEmpty(Environment.GetEnvironmentVariable("ACH_SHOT"))) Settings.Current.Save(); // dev screenshots never persist
            return true;
        });

        On("dlg.files", p =>
        {
            using var d = new OpenFileDialog
            {
                Title = Str(p, "title", "Выбор файлов"),
                Filter = Str(p, "filter", "Все файлы|*.*"),
                Multiselect = Bool(p, "multi", true),
                InitialDirectory = ExistingDir(Str(p, "dir")),
            };
            return d.ShowDialog(_form) == DialogResult.OK ? d.FileNames : Array.Empty<string>();
        });

        On("dlg.folder", p =>
        {
            using var d = new FolderBrowserDialog
            {
                Description = Str(p, "title", "Выбор папки"),
                UseDescriptionForTitle = true,
                InitialDirectory = ExistingDir(Str(p, "dir")),
                ShowNewFolderButton = true,
            };
            return d.ShowDialog(_form) == DialogResult.OK ? d.SelectedPath : null;
        });

        On("dlg.save", p =>
        {
            using var d = new SaveFileDialog
            {
                Title = Str(p, "title", "Сохранить"),
                Filter = Str(p, "filter", "Все файлы|*.*"),
                FileName = Str(p, "name"),
                InitialDirectory = ExistingDir(Str(p, "dir")),
                OverwritePrompt = true,
            };
            return d.ShowDialog(_form) == DialogResult.OK ? d.FileName : null;
        });

        On("os.reveal", p =>
        {
            var path = Need(p, "path", "путь");
            if (File.Exists(path)) Process.Start("explorer.exe", $"/select,\"{path}\"");
            else if (Directory.Exists(path)) OpenShell(path);
            return true;
        });

        On("os.open", p => { OpenShell(Need(p, "path", "путь")); return true; });

        On("fs.expand", p => ExpandFiles(List(p, "paths"), List(p, "exts"), Bool(p, "recursive", true)));
    }

    private static string ExistingDir(string dir)
    {
        if (string.IsNullOrEmpty(dir)) return "";
        if (File.Exists(dir)) dir = Path.GetDirectoryName(dir);
        return Directory.Exists(dir) ? dir : "";
    }

    private object AppInfo()
    {
        var paths = Settings.Current.Paths();
        bool Ok(string f) => !string.IsNullOrEmpty(f) && File.Exists(f);
        return new
        {
            version = typeof(Rpc).Assembly.GetName().Version?.ToString(3),
            settings = new { Settings.Current.Arma3, Settings.Current.Arma3Tools, Settings.Current.Ui },
            paths = new
            {
                arma3 = paths.Arma3,
                arma3Tools = paths.Arma3Tools,
                arma3Ok = Ok(Path.Combine(paths.Arma3 ?? "", "arma3_x64.exe")),
                toolsOk = Directory.Exists(paths.Arma3Tools ?? ""),
                binarize = Ok(paths.Binarize),
                cfgConvert = Ok(paths.CfgConvert),
                imageToPaa = Ok(paths.ImageToPaa),
                dsSign = Ok(paths.DsSignFile),
            },
        };
    }

    /// <summary>Files from dropped/picked paths (folders expanded), filtered by extension, with a short kind tag.</summary>
    private static object ExpandFiles(List<string> paths, List<string> exts, bool recursive)
    {
        var set = new HashSet<string>(exts.Select(x => x.StartsWith('.') ? x.ToLowerInvariant() : "." + x.ToLowerInvariant()));
        var files = new List<string>();
        foreach (var p in paths)
        {
            if (File.Exists(p)) files.Add(p);
            else if (Directory.Exists(p))
                files.AddRange(Directory.EnumerateFiles(p, "*", recursive ? SearchOption.AllDirectories : SearchOption.TopDirectoryOnly));
        }
        return files
            .Where(f => set.Count == 0 || set.Contains(Path.GetExtension(f).ToLowerInvariant()))
            .Distinct(StringComparer.OrdinalIgnoreCase)
            .OrderBy(f => f, StringComparer.OrdinalIgnoreCase)
            .Take(5000)
            .Select(f =>
            {
                var fi = new FileInfo(f);
                return new { path = f, name = fi.Name, dir = fi.DirectoryName, size = fi.Length, sizeText = HumanSize(fi.Length), kind = Kind(f) };
            })
            .ToList();
    }

    private static string Kind(string f)
    {
        try
        {
            var ext = Path.GetExtension(f).ToLowerInvariant();
            using var s = File.OpenRead(f);
            var b = new byte[8];
            int n = s.Read(b);
            if (ext == ".p3d" && n >= 8)
            {
                var sig = System.Text.Encoding.ASCII.GetString(b, 0, 4);
                return sig == "ODOL" ? $"ODOL v{BitConverter.ToInt32(b, 4)}" : sig == "MLOD" ? "MLOD" : "?";
            }
            if (ext is ".paa" or ".pac" && n >= 2) return ACH.Core.Paa.PaaImage.FormatName(BitConverter.ToUInt16(b, 0));
            if (n >= 4 && b[0] == 0 && b[1] == 'r' && b[2] == 'a' && b[3] == 'P') return "RAP";
            return ext.TrimStart('.').ToUpperInvariant();
        }
        catch { return "?"; }
    }
}
