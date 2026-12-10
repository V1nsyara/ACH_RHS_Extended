namespace ACHTools;

internal static class Program
{
    [STAThread]
    private static void Main()
    {
        Application.SetHighDpiMode(HighDpiMode.PerMonitorV2);
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.ThreadException += (_, e) => Fatal(e.Exception);
        AppDomain.CurrentDomain.UnhandledException += (_, e) => Fatal(e.ExceptionObject as Exception);
        Application.Run(new MainForm());
    }

    private static void Fatal(Exception e)
    {
        try
        {
            Directory.CreateDirectory(Settings.Dir);
            File.AppendAllText(Path.Combine(Settings.Dir, "crash.log"), $"{DateTime.Now:u} {e}\r\n\r\n");
        }
        catch { }
        MessageBox.Show(e?.Message ?? "Неизвестная ошибка", "ACH TOOLS — ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
    }
}
