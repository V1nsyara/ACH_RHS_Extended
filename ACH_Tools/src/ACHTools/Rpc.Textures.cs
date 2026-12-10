using ACH.Core.Bi;
using ACH.Core.Paa;

namespace ACHTools;

internal sealed partial class Rpc
{
    private PaaImage _lastPaa;
    private string _lastPaaFile;

    private void RegisterTextures()
    {
        On("paa.preview", async p =>
        {
            var file = Need(p, "file", "PAA");
            var mode = Str(p, "mode", "rgba");
            int max = Int(p, "max", 1024);
            return await Task.Run(() =>
            {
                PaaImage img;
                lock (this)
                {
                    if (_lastPaaFile != file || _lastPaa == null)
                    {
                        _lastPaa = PaaImage.Load(file);
                        _lastPaaFile = file;
                    }
                    img = _lastPaa;
                }
                var (px, w, h) = Downscale(img.Rgba, img.Width, img.Height, max);
                if (mode == "rgb") for (int i = 3; i < px.Length; i += 4) px[i] = 255;
                else if (mode == "a") for (int i = 0; i < px.Length; i += 4) { px[i] = px[i + 1] = px[i + 2] = px[i + 3]; px[i + 3] = 255; }
                string url = Previews.Put(Png.Encode(px, w, h));
                return new
                {
                    file,
                    url,
                    format = img.Format,
                    width = img.Width,
                    height = img.Height,
                    mips = img.Mips.Count,
                    lzo = img.Mips.Count > 0 && img.Mips[0].Lzo,
                    taggs = img.Taggs,
                    swizzle = img.Swizzle != null ? string.Join(",", img.Swizzle) : "",
                    alpha = img.HasAlpha,
                    avg = img.AverageColor is uint c ? $"#{c & 0xFFFFFF:X6}" : "",
                };
            });
        });

        On("tex.convert", async p =>
        {
            var files = List(p, "files");
            var outDir = Str(p, "out");
            bool force = Bool(p, "force");
            if (files.Count == 0) throw new ArgumentException("Нет файлов для конвертации");
            var tools = Settings.Current.Paths();
            int ok = 0, failed = 0, skipped = 0, done = 0;
            Log("info", $"Конвертация текстур: {files.Count} файл(ов)", "TEX");
            foreach (var f in files)
            {
                var ext = Path.GetExtension(f).ToLowerInvariant();
                bool toPng = ext is ".paa" or ".pac";
                string dst = Path.Combine(string.IsNullOrEmpty(outDir) ? Path.GetDirectoryName(f) : outDir,
                    Path.GetFileNameWithoutExtension(f) + (toPng ? ".png" : ".paa"));
                try
                {
                    if (File.Exists(dst) && !force) { skipped++; Log("warn", $"{Path.GetFileName(f)}: пропуск — {Path.GetFileName(dst)} уже есть", "TEX"); continue; }
                    Directory.CreateDirectory(Path.GetDirectoryName(dst));
                    if (toPng)
                    {
                        await Task.Run(() =>
                        {
                            var img = PaaImage.Load(f);
                            File.WriteAllBytes(dst, Png.Encode(img.Rgba, img.Width, img.Height));
                        });
                    }
                    else
                    {
                        var r = await ToolRunner.RunAsync(tools.ImageToPaa, [f, dst], timeoutMs: 300_000);
                        if (r.ExitCode != 0 || !File.Exists(dst))
                            throw new InvalidOperationException("ImageToPAA: " + (r.TimedOut ? "таймаут" : LastLines(r.Output)));
                    }
                    ok++;
                    Log("ok", $"{Path.GetFileName(f)} → {dst}", "TEX");
                }
                catch (Exception e)
                {
                    failed++;
                    Log("error", $"{Path.GetFileName(f)}: {e.Message}", "TEX");
                }
                Progress("tex", ++done, files.Count, Path.GetFileName(f));
            }
            Log(failed > 0 ? "error" : "ok", $"Готово: успешно {ok}, пропущено {skipped}, ошибок {failed}", "TEX");
            return new { ok, skipped, failed };
        });
    }

    private static string LastLines(string s, int n = 3) =>
        string.Join(" ", s.Split('\n', StringSplitOptions.RemoveEmptyEntries).Select(l => l.Trim()).Where(l => l.Length > 0).TakeLast(n));

    /// <summary>Box downscale so the longer side is at most <paramref name="max"/>.</summary>
    private static (byte[] px, int w, int h) Downscale(byte[] src, int w, int h, int max)
    {
        int f = 1;
        while (Math.Max(w, h) / f > max) f *= 2;
        if (f == 1) return ((byte[])src.Clone(), w, h);
        int nw = Math.Max(1, w / f), nh = Math.Max(1, h / f);
        var o = new byte[nw * nh * 4];
        for (int y = 0; y < nh; y++)
            for (int x = 0; x < nw; x++)
            {
                int r = 0, g = 0, b = 0, a = 0;
                for (int dy = 0; dy < f; dy++)
                    for (int dx = 0; dx < f; dx++)
                    {
                        int p = ((y * f + dy) * w + x * f + dx) * 4;
                        r += src[p]; g += src[p + 1]; b += src[p + 2]; a += src[p + 3];
                    }
                int n = f * f, q = (y * nw + x) * 4;
                o[q] = (byte)(r / n); o[q + 1] = (byte)(g / n); o[q + 2] = (byte)(b / n); o[q + 3] = (byte)(a / n);
            }
        return (o, nw, nh);
    }
}
