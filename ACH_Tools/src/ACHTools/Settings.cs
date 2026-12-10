using System.Text.Json;
using System.Text.Json.Nodes;
using ACH.Core.Bi;

namespace ACHTools;

/// <summary>User settings in %APPDATA%\ACHTools\settings.json. Paths are auto-detected when empty.</summary>
internal sealed class Settings
{
    public static readonly string Dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "ACHTools");
    private static readonly string FilePath = Path.Combine(Dir, "settings.json");

    public static Settings Current { get; } = Load();

    public string Arma3 { get; set; } = "";
    public string Arma3Tools { get; set; } = "";
    public int[] Window { get; set; }
    public bool Maximized { get; set; }
    /// <summary>Free-form UI state per view (options, last folders), owned by the page.</summary>
    public JsonObject Ui { get; set; } = [];

    public ToolPaths Paths()
    {
        var p = new ToolPaths { Arma3 = Arma3, Arma3Tools = Arma3Tools };
        if (p.Arma3.Length == 0 || p.Arma3Tools.Length == 0)
        {
            var d = ToolPaths.Detect();
            if (p.Arma3.Length == 0) p.Arma3 = d.Arma3;
            if (p.Arma3Tools.Length == 0) p.Arma3Tools = d.Arma3Tools;
        }
        return p;
    }

    private static Settings Load()
    {
        try
        {
            if (File.Exists(FilePath))
                return JsonSerializer.Deserialize<Settings>(File.ReadAllText(FilePath), Rpc.Json) ?? new Settings();
        }
        catch { }
        return new Settings();
    }

    public void Save()
    {
        try
        {
            Directory.CreateDirectory(Dir);
            var tmp = FilePath + ".tmp";
            File.WriteAllText(tmp, JsonSerializer.Serialize(this, Rpc.JsonIndented));
            File.Move(tmp, FilePath, true);
        }
        catch { }
    }

    public void RestoreWindow(Form f)
    {
        if (Window is { Length: 4 })
        {
            var r = new System.Drawing.Rectangle(Window[0], Window[1], Window[2], Window[3]);
            if (Screen.AllScreens.Any(s => s.WorkingArea.IntersectsWith(r)))
            {
                f.StartPosition = FormStartPosition.Manual;
                f.Bounds = r;
            }
        }
        if (Maximized) f.WindowState = FormWindowState.Maximized;
    }

    public void SaveWindow(Form f)
    {
        Maximized = f.WindowState == FormWindowState.Maximized;
        var b = f.WindowState == FormWindowState.Normal ? f.Bounds : f.RestoreBounds;
        Window = [b.X, b.Y, b.Width, b.Height];
        Save();
    }
}
