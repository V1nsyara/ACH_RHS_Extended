using ACH.Core.Geometry;

namespace ACH.Core.Convert;

/// <summary>
/// ODOL keeps only the total mass and the centre of mass, not the per-point masses. The masses are rebuilt
/// as w_i ∝ exp(λ·(p_i − c)) with λ chosen so that the weighted centre equals c (maximum-entropy
/// distribution): all masses stay positive and the centre of mass after re-binarizing matches the original.
/// </summary>
public static class MassFit
{
    public static float[] Fit(IReadOnlyList<Vec3> pts, float total, Vec3 com, out string info)
    {
        int n = pts.Count;
        info = "";
        if (n == 0 || !(total > 0)) { info = total > 0 ? "" : "масса 0"; return total > 0 ? [] : null; }
        var m = new float[n];
        var d = new double[n, 3];
        double extent = 0;
        for (int i = 0; i < n; i++)
        {
            d[i, 0] = pts[i].X - com.X; d[i, 1] = pts[i].Y - com.Y; d[i, 2] = pts[i].Z - com.Z;
            extent = Math.Max(extent, Math.Abs(d[i, 0]) + Math.Abs(d[i, 1]) + Math.Abs(d[i, 2]));
        }
        if (extent < 1e-9) { Array.Fill(m, total / n); info = $"масса {Fmt.F(total)} кг"; return m; }

        // work in units of the extent for conditioning
        double[] lam = [0, 0, 0];
        var w = new double[n];
        double gNorm = double.MaxValue;
        for (int it = 0; it < 200; it++)
        {
            double maxE = double.MinValue;
            for (int i = 0; i < n; i++)
            {
                double e = (lam[0] * d[i, 0] + lam[1] * d[i, 1] + lam[2] * d[i, 2]) / extent;
                w[i] = e;
                if (e > maxE) maxE = e;
            }
            double s = 0;
            for (int i = 0; i < n; i++) { w[i] = Math.Exp(w[i] - maxE); s += w[i]; }
            double[] g = [0, 0, 0];
            var h = new double[3, 3];
            for (int i = 0; i < n; i++)
            {
                double wi = w[i] / s;
                for (int a = 0; a < 3; a++)
                {
                    double da = d[i, a] / extent;
                    g[a] += wi * da;
                    for (int b = 0; b < 3; b++) h[a, b] += wi * da * d[i, b] / extent;
                }
            }
            for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) h[a, b] -= g[a] * g[b];
            gNorm = Math.Sqrt(g[0] * g[0] + g[1] * g[1] + g[2] * g[2]);
            if (gNorm < 1e-9) break;
            for (int a = 0; a < 3; a++) h[a, a] += 1e-9; // degenerate (flat) point sets
            var step = Solve(h, g);
            if (step == null) break;
            // damped Newton: λ -= step, limit the step
            double sn = Math.Sqrt(step[0] * step[0] + step[1] * step[1] + step[2] * step[2]);
            double k = sn > 5 ? 5 / sn : 1;
            for (int a = 0; a < 3; a++) lam[a] -= step[a] * k;
            if (Math.Abs(lam[0]) + Math.Abs(lam[1]) + Math.Abs(lam[2]) > 500) break;
        }

        double err = gNorm * extent;
        if (err > 1e-4 || double.IsNaN(err))
        {
            Array.Fill(m, total / n);
            info = $"масса {Fmt.F(total)} кг поровну (центр масс вне точек Geometry)";
            return m;
        }
        double sum = w.Sum();
        for (int i = 0; i < n; i++) m[i] = (float)(total * w[i] / sum);
        info = $"масса {Fmt.F(total)} кг, центр масс восстановлен";
        return m;
    }

    private static double[] Solve(double[,] a, double[] b)
    {
        // 3x3 Gaussian elimination with partial pivoting
        var m = new double[3, 4];
        for (int i = 0; i < 3; i++) { for (int j = 0; j < 3; j++) m[i, j] = a[i, j]; m[i, 3] = b[i]; }
        for (int c = 0; c < 3; c++)
        {
            int p = c;
            for (int r = c + 1; r < 3; r++) if (Math.Abs(m[r, c]) > Math.Abs(m[p, c])) p = r;
            if (Math.Abs(m[p, c]) < 1e-14) return null;
            for (int j = 0; j < 4; j++) (m[c, j], m[p, j]) = (m[p, j], m[c, j]);
            for (int r = 0; r < 3; r++)
            {
                if (r == c) continue;
                double f = m[r, c] / m[c, c];
                for (int j = c; j < 4; j++) m[r, j] -= f * m[c, j];
            }
        }
        return [m[0, 3] / m[0, 0], m[1, 3] / m[1, 1], m[2, 3] / m[2, 2]];
    }
}
