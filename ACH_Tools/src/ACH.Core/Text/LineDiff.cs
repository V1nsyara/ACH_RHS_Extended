namespace ACH.Core.Text;

/// <summary>Line diff (Myers O(ND)) with unified-style hunks.</summary>
public static class LineDiff
{
    public sealed record Line(char Op, int A, int B, string Text); // Op: ' ', '-', '+'; A/B 1-based or 0
    public sealed record Hunk(int A, int B, List<Line> Lines);

    public static string[] Split(string s) =>
        s.Replace("\r\n", "\n").Replace('\r', '\n').TrimEnd('\n').Split('\n');

    /// <summary>Hunks with <paramref name="context"/> lines around changes; null when the files differ too much (D &gt; maxD).</summary>
    public static List<Hunk> Diff(string[] a, string[] b, int context = 3, int maxD = 4000)
    {
        var ops = Script(a, b, maxD);
        if (ops == null) return null;
        var hunks = new List<Hunk>();
        int n = ops.Count;
        int i = 0;
        while (i < n)
        {
            while (i < n && ops[i].Op == ' ') i++;
            if (i >= n) break;
            int start = Math.Max(0, i - context);
            int end = i;
            // extend while the next change is within 2*context of equal lines
            while (true)
            {
                while (end < n && ops[end].Op != ' ') end++;
                int eq = end;
                while (eq < n && ops[eq].Op == ' ') eq++;
                if (eq < n && eq - end <= context * 2) { end = eq; continue; }
                end = Math.Min(n, end + context);
                break;
            }
            var lines = ops.GetRange(start, end - start);
            int a0 = lines.FirstOrDefault(l => l.A > 0)?.A ?? 0, b0 = lines.FirstOrDefault(l => l.B > 0)?.B ?? 0;
            hunks.Add(new Hunk(a0, b0, lines));
            i = end;
        }
        return hunks;
    }

    private static List<Line> Script(string[] a, string[] b, int maxD)
    {
        // common prefix / suffix first: keeps D and memory small for typical edits
        int pre = 0;
        while (pre < a.Length && pre < b.Length && a[pre] == b[pre]) pre++;
        int suf = 0;
        while (suf < a.Length - pre && suf < b.Length - pre && a[a.Length - 1 - suf] == b[b.Length - 1 - suf]) suf++;
        int N = a.Length - pre - suf, M = b.Length - pre - suf;

        var mid = new List<Line>();
        if (N > 0 || M > 0)
        {
            int max = N + M;
            int off = max + 1;
            var v = new int[2 * max + 3];
            var trace = new List<int[]>();
            int D = -1;
            for (int d = 0; d <= max; d++)
            {
                if (d > maxD) return null;
                for (int k = -d; k <= d; k += 2)
                {
                    int x = (k == -d || (k != d && v[off + k - 1] < v[off + k + 1])) ? v[off + k + 1] : v[off + k - 1] + 1;
                    int y = x - k;
                    while (x < N && y < M && a[pre + x] == b[pre + y]) { x++; y++; }
                    v[off + k] = x;
                    if (x >= N && y >= M) { D = d; break; }
                }
                var snap = new int[2 * d + 1];
                Array.Copy(v, off - d, snap, 0, 2 * d + 1);
                trace.Add(snap);
                if (D >= 0) break;
            }
            // backtrack
            int cx = N, cy = M;
            var rev = new List<Line>();
            for (int d = D; d > 0; d--)
            {
                var pv = trace[d - 1]; // indices -(d-1)..(d-1)
                int k = cx - cy;
                int P(int kk) => pv[kk + d - 1];
                int prevK = (k == -d || (k != d && P(k - 1) < P(k + 1))) ? k + 1 : k - 1;
                int prevX = P(prevK), prevY = prevX - prevK;
                while (cx > prevX && cy > prevY) { cx--; cy--; rev.Add(new Line(' ', pre + cx + 1, pre + cy + 1, a[pre + cx])); }
                if (cx == prevX) { cy--; rev.Add(new Line('+', 0, pre + cy + 1, b[pre + cy])); }
                else { cx--; rev.Add(new Line('-', pre + cx + 1, 0, a[pre + cx])); }
            }
            while (cx > 0 && cy > 0) { cx--; cy--; rev.Add(new Line(' ', pre + cx + 1, pre + cy + 1, a[pre + cx])); }
            rev.Reverse();
            mid = rev;
        }
        var all = new List<Line>(a.Length + M);
        for (int i = 0; i < pre; i++) all.Add(new Line(' ', i + 1, i + 1, a[i]));
        all.AddRange(mid);
        for (int i = 0; i < suf; i++)
        {
            int ai = a.Length - suf + i, bi = b.Length - suf + i;
            all.Add(new Line(' ', ai + 1, bi + 1, a[ai]));
        }
        return all;
    }
}
