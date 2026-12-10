using System.Globalization;
using System.Text;
using ACH.Core.IO;

namespace ACH.Core.Config;

/// <summary>Rapified config (config.bin, *.rvmat.bin, mission.sqm.bin, …) → text.</summary>
public static class RapConfig
{
    public static bool IsRap(byte[] d) => d.Length >= 4 && d[0] == 0 && d[1] == (byte)'r' && d[2] == (byte)'a' && d[3] == (byte)'P';

    public static bool IsRapFile(string path)
    {
        using var f = File.OpenRead(path);
        var b = new byte[4];
        return f.Read(b) == 4 && IsRap(b);
    }

    public static string Derapify(byte[] d)
    {
        if (!IsRap(d)) throw new InvalidDataException("Это не rapified-конфиг (нет сигнатуры \\0raP)");
        var r = new BinReader(d, 4);
        r.U32(); r.U32();
        int enumOffset = r.I32();
        var sb = new StringBuilder();
        if (enumOffset > 0 && enumOffset + 4 <= d.Length)
        {
            var er = new BinReader(d, enumOffset);
            int n = er.I32();
            if (n > 0 && n < 100000)
            {
                sb.Append("enum\r\n{\r\n");
                for (int i = 0; i < n; i++) sb.Append('\t').Append(er.AsciizUtf8()).Append(" = ").Append(er.I32()).Append(i < n - 1 ? ",\r\n" : "\r\n");
                sb.Append("};\r\n");
            }
        }
        r.AsciizUtf8(); // root has no parent
        Body(r, d, sb, 0);
        return sb.ToString();
    }

    private static int Compact(BinReader r)
    {
        int v = 0;
        for (int shift = 0; ; shift += 7)
        {
            int b = r.U8();
            v |= (b & 0x7F) << shift;
            if ((b & 0x80) == 0) return v;
        }
    }

    private static void Body(BinReader r, byte[] d, StringBuilder sb, int depth)
    {
        int n = Compact(r);
        string ind = new('\t', depth);
        for (int i = 0; i < n; i++)
        {
            int type = r.U8();
            switch (type)
            {
                case 0:
                {
                    string name = r.AsciizUtf8();
                    int off = r.I32();
                    var cr = new BinReader(d, off);
                    string parent = cr.AsciizUtf8();
                    sb.Append(ind).Append("class ").Append(name);
                    if (parent.Length > 0) sb.Append(": ").Append(parent);
                    int save = cr.Pos;
                    int count = Compact(cr);
                    if (count == 0) { sb.Append(" {};\r\n"); break; }
                    cr.Pos = save;
                    sb.Append("\r\n").Append(ind).Append("{\r\n");
                    Body(cr, d, sb, depth + 1);
                    sb.Append(ind).Append("};\r\n");
                    break;
                }
                case 1:
                {
                    int sub = r.U8();
                    string name = r.AsciizUtf8();
                    sb.Append(ind).Append(name).Append(" = ").Append(Scalar(r, sub)).Append(";\r\n");
                    break;
                }
                case 2:
                {
                    string name = r.AsciizUtf8();
                    sb.Append(ind).Append(name).Append("[] = ");
                    Array(r, sb, depth);
                    sb.Append(";\r\n");
                    break;
                }
                case 3:
                    sb.Append(ind).Append("class ").Append(r.AsciizUtf8()).Append(";\r\n");
                    break;
                case 4:
                    sb.Append(ind).Append("delete ").Append(r.AsciizUtf8()).Append(";\r\n");
                    break;
                case 5:
                {
                    r.U32();
                    string name = r.AsciizUtf8();
                    sb.Append(ind).Append(name).Append("[] += ");
                    Array(r, sb, depth);
                    sb.Append(";\r\n");
                    break;
                }
                default:
                    throw new InvalidDataException($"Неизвестный тип записи {type} в позиции 0x{r.Pos - 1:X}");
            }
        }
    }

    private static string Scalar(BinReader r, int sub) => sub switch
    {
        0 => Str(r.AsciizUtf8()),
        1 => F(r.F32()),
        2 => r.I32().ToString(CultureInfo.InvariantCulture),
        4 => r.AsciizUtf8(), // variable / expression
        6 => r.Bytes(8) is var b ? BitConverter.ToInt64(b).ToString(CultureInfo.InvariantCulture) : "0",
        _ => throw new InvalidDataException($"Неизвестный подтип значения {sub}"),
    };

    private static void Array(BinReader r, StringBuilder sb, int depth)
    {
        int n = Compact(r);
        var items = new List<string>(n);
        bool nested = false;
        for (int i = 0; i < n; i++)
        {
            int t = r.U8();
            if (t == 3)
            {
                var inner = new StringBuilder();
                Array(r, inner, depth + 1);
                items.Add(inner.ToString());
                nested = true;
            }
            else items.Add(Scalar(r, t == 3 ? 0 : t));
        }
        int len = items.Sum(s => s.Length + 2);
        if (!nested && len < 100) { sb.Append('{').Append(string.Join(", ", items)).Append('}'); return; }
        string ind = new('\t', depth);
        sb.Append("\r\n").Append(ind).Append("{\r\n");
        for (int i = 0; i < items.Count; i++)
            sb.Append(ind).Append('\t').Append(items[i]).Append(i < items.Count - 1 ? ",\r\n" : "\r\n");
        sb.Append(ind).Append('}');
    }

    private static string Str(string s) => "\"" + s.Replace("\"", "\"\"") + "\"";

    private static string F(float f)
    {
        if (float.IsNaN(f) || float.IsInfinity(f) || f == 0) return "0";
        string s = f.ToString("R", CultureInfo.InvariantCulture);
        if (s.Contains('E')) s = ((decimal)f).ToString(CultureInfo.InvariantCulture);
        return s;
    }
}
