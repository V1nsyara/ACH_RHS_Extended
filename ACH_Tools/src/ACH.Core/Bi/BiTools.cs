using System.Diagnostics;
using System.Text;
using System.Text.RegularExpressions;
using Microsoft.Win32;

namespace ACH.Core.Bi;

/// <summary>Where Arma 3 and Arma 3 Tools are installed. Found through Steam, can be overridden in settings.</summary>
public sealed class ToolPaths
{
    public string Arma3 = "";
    public string Arma3Tools = "";

    public string Binarize => Combine(Arma3Tools, "Binarize", "binarize_x64.exe");
    public string BinarizeDir => Combine(Arma3Tools, "Binarize");
    public string CfgConvert => Combine(Arma3Tools, "CfgConvert", "CfgConvert.exe");
    public string ImageToPaa => Combine(Arma3Tools, "ImageToPAA", "ImageToPAA.exe");
    public string DsSignFile => Combine(Arma3Tools, "DSSignFile", "DSSignFile.exe");
    public string DsCreateKey => Combine(Arma3Tools, "DSSignFile", "DSCreateKey.exe");

    private static string Combine(string root, params string[] parts) =>
        string.IsNullOrEmpty(root) ? "" : Path.Combine([root, .. parts]);

    public static ToolPaths Detect()
    {
        var p = new ToolPaths();
        foreach (var lib in SteamLibraries())
        {
            if (p.Arma3.Length == 0) p.Arma3 = AppDir(lib, 107410) ?? "";
            if (p.Arma3Tools.Length == 0) p.Arma3Tools = AppDir(lib, 233800) ?? "";
        }
        return p;
    }

    /// <summary>Steam library folders from the registry and libraryfolders.vdf.</summary>
    public static List<string> SteamLibraries()
    {
        var libs = new List<string>();
        string steam = null;
        try
        {
            steam = Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath", null) as string
                    ?? Registry.GetValue(@"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath", null) as string;
        }
        catch { }
        if (string.IsNullOrEmpty(steam)) return libs;
        steam = steam.Replace('/', '\\');
        libs.Add(steam);
        var vdf = Path.Combine(steam, "steamapps", "libraryfolders.vdf");
        if (File.Exists(vdf))
            foreach (Match m in Regex.Matches(File.ReadAllText(vdf), "\"path\"\\s+\"([^\"]+)\""))
            {
                var path = m.Groups[1].Value.Replace(@"\\", @"\");
                if (!libs.Contains(path, StringComparer.OrdinalIgnoreCase)) libs.Add(path);
            }
        return libs;
    }

    private static string AppDir(string lib, int appId)
    {
        var acf = Path.Combine(lib, "steamapps", $"appmanifest_{appId}.acf");
        if (!File.Exists(acf)) return null;
        var m = Regex.Match(File.ReadAllText(acf), "\"installdir\"\\s+\"([^\"]+)\"");
        if (!m.Success) return null;
        var dir = Path.Combine(lib, "steamapps", "common", m.Groups[1].Value);
        return Directory.Exists(dir) ? dir : null;
    }
}

public sealed record ToolResult(int ExitCode, string Output, bool TimedOut);

/// <summary>Runs BI command-line tools hidden, with a timeout, collecting stdout + stderr.</summary>
public static class ToolRunner
{
    public static async Task<ToolResult> RunAsync(string exe, IEnumerable<string> args, string workDir = null,
        int timeoutMs = 600_000, Action<string> onLine = null, CancellationToken ct = default)
    {
        if (string.IsNullOrEmpty(exe) || !File.Exists(exe))
            throw new FileNotFoundException("Не найдена утилита Arma 3 Tools: " + (string.IsNullOrEmpty(exe) ? "(путь не задан)" : exe));
        var psi = new ProcessStartInfo(exe)
        {
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            WorkingDirectory = workDir ?? Path.GetDirectoryName(exe),
            StandardOutputEncoding = Encoding.UTF8,
            StandardErrorEncoding = Encoding.UTF8,
        };
        foreach (var a in args) psi.ArgumentList.Add(a);
        using var p = new Process { StartInfo = psi };
        var sb = new StringBuilder();
        void Line(string s)
        {
            if (s == null) return;
            lock (sb) sb.AppendLine(s);
            onLine?.Invoke(s);
        }
        p.OutputDataReceived += (_, e) => Line(e.Data);
        p.ErrorDataReceived += (_, e) => Line(e.Data);
        p.Start();
        p.BeginOutputReadLine();
        p.BeginErrorReadLine();
        using var cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        cts.CancelAfter(timeoutMs);
        bool timedOut = false;
        try { await p.WaitForExitAsync(cts.Token); }
        catch (OperationCanceledException)
        {
            timedOut = !ct.IsCancellationRequested;
            try { p.Kill(true); } catch { }
            if (!timedOut) throw;
        }
        lock (sb) return new ToolResult(timedOut ? -1 : p.ExitCode, sb.ToString(), timedOut);
    }
}
