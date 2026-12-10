namespace ACH.Core.Geometry;

public readonly record struct Vec3(float X, float Y, float Z)
{
    public static readonly Vec3 Zero = new(0, 0, 0);
    public static Vec3 operator +(Vec3 a, Vec3 b) => new(a.X + b.X, a.Y + b.Y, a.Z + b.Z);
    public static Vec3 operator -(Vec3 a, Vec3 b) => new(a.X - b.X, a.Y - b.Y, a.Z - b.Z);
    public static Vec3 operator -(Vec3 a) => new(-a.X, -a.Y, -a.Z);
    public static Vec3 operator *(Vec3 a, float s) => new(a.X * s, a.Y * s, a.Z * s);
    public static float Dot(Vec3 a, Vec3 b) => a.X * b.X + a.Y * b.Y + a.Z * b.Z;
    public static Vec3 Cross(Vec3 a, Vec3 b) => new(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X);
    public float Length => MathF.Sqrt(X * X + Y * Y + Z * Z);
    public Vec3 Normalized() { float l = Length; return l > 0 ? new Vec3(X / l, Y / l, Z / l) : this; }
    public float DistanceTo(Vec3 b) => (this - b).Length;
    public bool Near(Vec3 b, float eps) => MathF.Abs(X - b.X) <= eps && MathF.Abs(Y - b.Y) <= eps && MathF.Abs(Z - b.Z) <= eps;
    public override string ToString() => $"[{Fmt.F(X)}, {Fmt.F(Y)}, {Fmt.F(Z)}]";
}

/// <summary>3x4 matrix as stored in ODOL: aside, up, dir columns + position.</summary>
public readonly record struct Mat4(Vec3 Aside, Vec3 Up, Vec3 Dir, Vec3 Pos);

public static class Fmt
{
    private static readonly System.Globalization.CultureInfo Inv = System.Globalization.CultureInfo.InvariantCulture;

    /// <summary>Shortest float text that round-trips through float32 (config style, no exponent for normal ranges).</summary>
    public static string F(float v)
    {
        if (v == 0) return "0";
        string s = v.ToString("R", Inv);
        if (s.Contains('E'))
        {
            // config parser understands plain decimals best
            s = ((decimal)v).ToString(Inv);
        }
        return s;
    }
}
