namespace ACH.Core.IO;

/// <summary>LZO1X decompressor (safe). The compressed length is not stored: the stream ends with the EOF marker.</summary>
public static class Lzo
{
    private const int M2MaxOffset = 0x0800;

    public static byte[] Decompress(byte[] src, ref int ip, int outLen)
    {
        var o = new byte[outLen];
        int op = 0;
        int t;

        void Lit(ref int ipr, int n)
        {
            if (op + n > outLen || ipr + n > src.Length) throw new InvalidDataException("LZO: literal overrun");
            Buffer.BlockCopy(src, ipr, o, op, n);
            op += n; ipr += n;
        }
        void Copy(int mpos, int n)
        {
            if (mpos < 0 || mpos >= op) throw new InvalidDataException("LZO: lookbehind overrun");
            if (op + n > outLen) throw new InvalidDataException("LZO: output overrun");
            for (int k = 0; k < n; k++) o[op++] = o[mpos + k];
        }

        // states: 0 = top of main loop, 1 = first_literal_run, 2 = match, 3 = match_next
        int state;
        if (src[ip] > 17)
        {
            t = src[ip++] - 17;
            if (t < 4) state = 3;
            else { Lit(ref ip, t); state = 1; }
        }
        else { t = 0; state = 0; }

        for (;;)
        {
            if (state == 0)
            {
                t = src[ip++];
                if (t >= 16) { state = 2; }
                else
                {
                    if (t == 0)
                    {
                        while (src[ip] == 0) { t += 255; ip++; }
                        t += 15 + src[ip++];
                    }
                    Lit(ref ip, t + 3);
                    state = 1;
                }
            }
            if (state == 1)
            {
                t = src[ip++];
                if (t >= 16) state = 2;
                else
                {
                    int mpos = op - (1 + M2MaxOffset) - (t >> 2) - (src[ip++] << 2);
                    Copy(mpos, 3);
                    goto matchDone;
                }
            }
            if (state == 3)
            {
                Lit(ref ip, t);
                t = src[ip++];
                state = 2;
            }

            // state == 2: match
            if (t >= 64)
            {
                int mpos = op - 1 - ((t >> 2) & 7) - (src[ip++] << 3);
                Copy(mpos, (t >> 5) - 1 + 2);
            }
            else if (t >= 32)
            {
                t &= 31;
                if (t == 0)
                {
                    while (src[ip] == 0) { t += 255; ip++; }
                    t += 31 + src[ip++];
                }
                int mpos = op - 1 - ((src[ip] | (src[ip + 1] << 8)) >> 2);
                ip += 2;
                Copy(mpos, t + 2);
            }
            else if (t >= 16)
            {
                int mpos = op - ((t & 8) << 11);
                t &= 7;
                if (t == 0)
                {
                    while (src[ip] == 0) { t += 255; ip++; }
                    t += 7 + src[ip++];
                }
                mpos -= (src[ip] | (src[ip + 1] << 8)) >> 2;
                ip += 2;
                if (mpos == op)
                {
                    if (op != outLen) throw new InvalidDataException($"LZO: got {op} bytes, expected {outLen}");
                    return o;
                }
                mpos -= 0x4000;
                Copy(mpos, t + 2);
            }
            else
            {
                int mpos = op - 1 - (t >> 2) - (src[ip++] << 2);
                Copy(mpos, 2);
            }

        matchDone:
            t = src[ip - 2] & 3;
            if (t == 0) { state = 0; continue; }
            state = 3;
        }
    }
}
