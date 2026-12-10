using System.Globalization;
using System.Text;
using ACH.Core.IO;

namespace ACH.Core.Config;

public enum RapKind : byte { Class = 0, Value = 1, Array = 2, Extern = 3, Delete = 4, ArrayAppend = 5 }

/// <summary>One entry of a class body. Classes keep only the offset of their body (read on demand).</summary>
public sealed class RapEntry
{
    public RapKind Kind;
    public string Name = "";
    public int Body;        // class: offset of "base\0 + entries"
    public object Value;    // value: string | float | int | long | RapExpr; array: object[]
}

/// <summary>Unquoted value (variable / expression in rap subtype 4).</summary>
public sealed record RapExpr(string Text);

/// <summary>Random-access reader of a rapified config: class bodies are parsed only when asked for.</summary>
public sealed class RapFile
{
    public readonly byte[] Data;
    public readonly int Root;

    private RapFile(byte[] d, int root) { Data = d; Root = root; }

    public static RapFile Parse(byte[] d)
    {
        if (!RapConfig.IsRap(d)) throw new InvalidDataException("Это не rapified-конфиг (нет сигнатуры \\0raP)");
        var r = new BinReader(d, 4);
        r.U32(); r.U32(); r.I32();
        r.AsciizUtf8(); // root's (empty) parent
        return new RapFile(d, r.Pos);
    }

    /// <summary>Base class name of the class whose body is at <paramref name="body"/>.</summary>
    public string BaseOf(int body) => new BinReader(Data, body).AsciizUtf8();

    /// <summary>Entries of the root (offset = <see cref="Root"/>, no base name) or of a class body.</summary>
    public List<RapEntry> Entries(int body)
    {
        var r = new BinReader(Data, body);
        if (body != Root) r.AsciizUtf8();
        int n = Compact(r);
        var list = new List<RapEntry>(n);
        for (int i = 0; i < n; i++)
        {
            var kind = (RapKind)r.U8();
            var e = new RapEntry { Kind = kind };
            switch (kind)
            {
                case RapKind.Class:
                    e.Name = r.AsciizUtf8();
                    e.Body = r.I32();
                    break;
                case RapKind.Value:
                {
                    int sub = r.U8();
                    e.Name = r.AsciizUtf8();
                    e.Value = Scalar(r, sub);
                    break;
                }
                case RapKind.Array:
                    e.Name = r.AsciizUtf8();
                    e.Value = Array(r);
                    break;
                case RapKind.Extern:
                case RapKind.Delete:
                    e.Name = r.AsciizUtf8();
                    break;
                case RapKind.ArrayAppend:
                    r.U32();
                    e.Name = r.AsciizUtf8();
                    e.Value = Array(r);
                    break;
                default:
                    throw new InvalidDataException($"Неизвестный тип записи {(int)kind} в 0x{r.Pos - 1:X}");
            }
            list.Add(e);
        }
        return list;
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

    private static object Scalar(BinReader r, int sub) => sub switch
    {
        0 => r.AsciizUtf8(),
        1 => r.F32(),
        2 => r.I32(),
        4 => new RapExpr(r.AsciizUtf8()),
        6 => BitConverter.ToInt64(r.Bytes(8)),
        _ => throw new InvalidDataException($"Неизвестный подтип значения {sub}"),
    };

    private static object[] Array(BinReader r)
    {
        int n = Compact(r);
        var a = new object[n];
        for (int i = 0; i < n; i++)
        {
            int t = r.U8();
            a[i] = t == 3 ? Array(r) : Scalar(r, t);
        }
        return a;
    }

    // ---------------------------------------------------------------- text form of values

    public static string Show(object v) => v switch
    {
        string s => "\"" + s.Replace("\"", "\"\"") + "\"",
        float f => F(f),
        int i => i.ToString(CultureInfo.InvariantCulture),
        long l => l.ToString(CultureInfo.InvariantCulture),
        RapExpr e => e.Text,
        object[] a => "{" + string.Join(", ", a.Select(Show)) + "}",
        _ => "",
    };

    private static string F(float f)
    {
        if (float.IsNaN(f) || float.IsInfinity(f) || f == 0) return "0";
        string s = f.ToString("R", CultureInfo.InvariantCulture);
        if (s.Contains('E')) s = ((decimal)f).ToString(CultureInfo.InvariantCulture);
        return s;
    }

    /// <summary>All strings inside a value (recursing into arrays).</summary>
    public static IEnumerable<string> Strings(object v)
    {
        if (v is string s) yield return s;
        else if (v is object[] a) foreach (var x in a) foreach (var y in Strings(x)) yield return y;
    }
}
