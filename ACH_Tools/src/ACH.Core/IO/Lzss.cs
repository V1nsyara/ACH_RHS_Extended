namespace ACH.Core.IO;

/// <summary>BI LZSS (ODOL before v44): 4 KB window, trailing additive checksum.</summary>
public static class Lzss
{
    public enum Checksum { Unsigned, Signed, None }

    public static byte[] Decompress(byte[] src, ref int ip, int expected, Checksum mode = Checksum.Unsigned)
    {
        var dst = new byte[expected];
        var win = new byte[4096];
        System.Array.Fill(win, (byte)' ', 0, 4078);
        int r = 4078, flags = 0, op = 0, sum = 0, left = expected;
        while (left > 0)
        {
            if (((flags >>= 1) & 0x100) == 0) flags = src[ip++] | 0xFF00;
            if ((flags & 1) != 0)
            {
                byte c = src[ip++];
                sum += mode == Checksum.Signed ? (sbyte)c : c; dst[op++] = c; left--;
                win[r] = c; r = (r + 1) & 0xFFF;
                continue;
            }
            int i = src[ip++], j = src[ip++];
            i |= (j & 0xF0) << 4;
            j = (j & 0x0F) + 2;
            if (j + 1 > left) throw new InvalidDataException("LZSS overflow");
            int p = r - i;
            for (int k = 0; k <= j; k++)
            {
                byte c = win[(p + k) & 0xFFF];
                sum += mode == Checksum.Signed ? (sbyte)c : c; dst[op++] = c; left--;
                win[r] = c; r = (r + 1) & 0xFFF;
            }
        }
        if (mode == Checksum.None) return dst;
        int check = BitConverter.ToInt32(src, ip);
        ip += 4;
        if (check != sum) throw new InvalidDataException("LZSS checksum mismatch");
        return dst;
    }
}
