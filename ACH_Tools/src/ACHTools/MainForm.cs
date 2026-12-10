using System.Reflection;
using System.Runtime.InteropServices;
using System.Text.Json;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace ACHTools;

/// <summary>Window with a WebView2 that shows the embedded HTML UI and talks to <see cref="Rpc"/>.</summary>
internal sealed class MainForm : Form
{
    public const string Host = "https://ach.local/";
    private readonly WebView2 _web = new() { Dock = DockStyle.Fill, DefaultBackgroundColor = System.Drawing.Color.FromArgb(10, 10, 10) };
    private readonly Rpc _rpc;
    private static readonly Assembly Asm = typeof(MainForm).Assembly;
    private static readonly Dictionary<string, string> Resources =
        Asm.GetManifestResourceNames().ToDictionary(n => n.Replace('\\', '/').ToLowerInvariant(), n => n);

    public MainForm()
    {
        Text = "ACH TOOLS";
        BackColor = System.Drawing.Color.FromArgb(10, 10, 10);
        StartPosition = FormStartPosition.CenterScreen;
        MinimumSize = new System.Drawing.Size(1100, 720);
        var wa = Screen.PrimaryScreen?.WorkingArea ?? new System.Drawing.Rectangle(0, 0, 1600, 1000);
        Size = new System.Drawing.Size(Math.Min(1600, wa.Width - 80), Math.Min(1000, wa.Height - 60));
        try { Icon = System.Drawing.Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        Controls.Add(_web);
        _rpc = new Rpc(this);
        Load += async (_, _) => await InitWebAsync();
        if (Environment.GetEnvironmentVariable("ACH_SHOT") is { Length: > 0 })
        {
            // dev screenshot mode: render off-screen at a fixed size, don't touch saved settings
            StartPosition = FormStartPosition.Manual;
            ShowInTaskbar = false;
            Bounds = new System.Drawing.Rectangle(-4000, -4000, 1600, 1000);
            return;
        }
        Settings.Current.RestoreWindow(this);
        FormClosing += (_, _) => Settings.Current.SaveWindow(this);
    }

    protected override void OnHandleCreated(EventArgs e)
    {
        base.OnHandleCreated(e);
        // dark title bar (Windows 10 2004+ / 11) and caption colour on Windows 11
        int on = 1;
        _ = DwmSetWindowAttribute(Handle, 20, ref on, 4);
        int caption = 0x00111111;
        _ = DwmSetWindowAttribute(Handle, 35, ref caption, 4);
    }

    [DllImport("dwmapi.dll")]
    private static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int value, int size);

    private async Task InitWebAsync()
    {
        var dataDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "ACHTools", "WebView2");
        CoreWebView2Environment env;
        try
        {
            env = await CoreWebView2Environment.CreateAsync(null, dataDir);
            await _web.EnsureCoreWebView2Async(env);
        }
        catch (Exception ex)
        {
            MessageBox.Show(this, "Не удалось запустить WebView2 Runtime.\n\nУстановите Microsoft Edge WebView2 Runtime и запустите программу снова.\n\n" + ex.Message,
                "ACH TOOLS", MessageBoxButtons.OK, MessageBoxIcon.Error);
            Close();
            return;
        }
        var core = _web.CoreWebView2;
        bool dev = Environment.GetEnvironmentVariable("ACH_DEVTOOLS") == "1";
        core.Settings.AreDevToolsEnabled = dev;
        core.Settings.AreDefaultContextMenusEnabled = dev;
        core.Settings.IsZoomControlEnabled = false;
        core.Settings.IsStatusBarEnabled = false;
        core.Settings.AreBrowserAcceleratorKeysEnabled = dev;
        core.Settings.IsPasswordAutosaveEnabled = false;
        core.Settings.IsGeneralAutofillEnabled = false;

        core.AddWebResourceRequestedFilter(Host + "*", CoreWebView2WebResourceContext.All);
        core.WebResourceRequested += OnResource;
        core.NavigationStarting += (_, e) =>
        {
            if (e.Uri.StartsWith(Host, StringComparison.OrdinalIgnoreCase)) return;
            e.Cancel = true;
            if (e.Uri.StartsWith("http", StringComparison.OrdinalIgnoreCase)) Rpc.OpenShell(e.Uri);
        };
        core.NewWindowRequested += (_, e) => { e.Handled = true; if (e.Uri.StartsWith("http")) Rpc.OpenShell(e.Uri); };
        core.WebMessageReceived += (_, e) => _rpc.OnMessage(e);
        var shot = Environment.GetEnvironmentVariable("ACH_SHOT"); // dev: "<out.png>|<js to run>" → capture and exit
        if (!string.IsNullOrEmpty(shot))
        {
            core.NavigationCompleted += async (_, _) =>
            {
                var parts = shot.Split('|', 2);
                await Task.Delay(800);
                if (parts.Length > 1) await core.ExecuteScriptAsync(parts[1]);
                await Task.Delay(int.TryParse(Environment.GetEnvironmentVariable("ACH_SHOT_WAIT"), out var w) ? w : 2500);
                using (var fs = File.Create(parts[0])) await core.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png, fs);
                Close();
            };
        }
        core.Navigate(Host + "index.html");
    }

    private void OnResource(object sender, CoreWebView2WebResourceRequestedEventArgs e)
    {
        var uri = new Uri(e.Request.Uri);
        string path = Uri.UnescapeDataString(uri.AbsolutePath).TrimStart('/');
        byte[] data = null;
        string mime = "application/octet-stream";
        if (path.StartsWith("preview/", StringComparison.OrdinalIgnoreCase))
        {
            data = Previews.Get(path["preview/".Length..]);
            mime = "image/png";
        }
        else if (path.StartsWith("file/", StringComparison.OrdinalIgnoreCase) && LocalFiles.Get(path["file/".Length..]) is { } lf && File.Exists(lf))
        {
            data = File.ReadAllBytes(lf);
            mime = Path.GetExtension(lf).ToLowerInvariant() switch { ".jpg" or ".jpeg" => "image/jpeg", ".png" => "image/png", _ => mime };
        }
        else if (path.Equals("font/aldrich.woff2", StringComparison.OrdinalIgnoreCase))
        {
            data = AldrichFont.Value;
            mime = "font/woff2";
        }
        else if (Resources.TryGetValue("ui/" + path.ToLowerInvariant(), out var res))
        {
            using var s = Asm.GetManifestResourceStream(res);
            using var ms = new MemoryStream();
            s.CopyTo(ms);
            data = ms.ToArray();
            mime = Path.GetExtension(path).ToLowerInvariant() switch
            {
                ".html" => "text/html; charset=utf-8",
                ".css" => "text/css; charset=utf-8",
                ".js" => "text/javascript; charset=utf-8",
                ".svg" => "image/svg+xml",
                ".png" => "image/png",
                ".json" => "application/json; charset=utf-8",
                _ => mime,
            };
        }
        var env = _web.CoreWebView2.Environment;
        e.Response = data == null
            ? env.CreateWebResourceResponse(null, 404, "Not Found", "")
            : env.CreateWebResourceResponse(new MemoryStream(data), 200, "OK", $"Content-Type: {mime}\r\nCache-Control: no-store");
    }

    /// <summary>Aldrich from the same base64 file the addon uses (ACH_Common\data\Server\Aldrich-base64.txt).</summary>
    private static readonly Lazy<byte[]> AldrichFont = new(() =>
    {
        if (!Resources.TryGetValue("ui/aldrich-base64.txt", out var res)) return null;
        using var s = Asm.GetManifestResourceStream(res);
        using var r = new StreamReader(s);
        var b64 = new string(r.ReadToEnd().Where(c => !char.IsWhiteSpace(c)).ToArray());
        int comma = b64.IndexOf(',');
        if (b64.StartsWith("data:", StringComparison.OrdinalIgnoreCase) && comma > 0) b64 = b64[(comma + 1)..];
        try { return Convert.FromBase64String(b64); } catch { return null; }
    });

    /// <summary>Sends an event to the page (any thread).</summary>
    public void Post(object message)
    {
        string json = JsonSerializer.Serialize(message, Rpc.Json);
        if (InvokeRequired) BeginInvoke(() => PostNow(json));
        else PostNow(json);
    }

    private void PostNow(string json)
    {
        if (IsDisposed || _web.CoreWebView2 == null) return;
        try { _web.CoreWebView2.PostWebMessageAsJson(json); } catch (InvalidOperationException) { }
    }
}

/// <summary>PNG previews served at https://ach.local/preview/&lt;id&gt;.png (last few only).</summary>
internal static class Previews
{
    private static readonly Dictionary<string, byte[]> Map = [];
    private static readonly Queue<string> Order = new();
    private static int _n;

    public static string Put(byte[] png)
    {
        lock (Map)
        {
            string id = $"p{++_n}.png";
            Map[id] = png;
            Order.Enqueue(id);
            while (Order.Count > 6) Map.Remove(Order.Dequeue());
            return MainForm.Host + "preview/" + id;
        }
    }

    public static byte[] Get(string id)
    {
        lock (Map) return Map.GetValueOrDefault(id);
    }
}
