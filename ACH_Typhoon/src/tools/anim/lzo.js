// LZO1X decompression (minilzo lzo1x_decompress logic). returns {out, used}
function lzo1x(src, start, outLen) {
  const out = Buffer.alloc(outLen); let ip = start, op = 0, t = 0, mp = 0, state = 'loop';
  const lit = (n) => { for (let i = 0; i < n; i++) out[op++] = src[ip++]; };
  const cpm = (from, n) => { for (let i = 0; i < n; i++) out[op++] = out[from + i]; };
  if (src[ip] > 17) { t = src[ip++] - 17; if (t < 4) state = 'match_next'; else { lit(t); state = 'first_literal_run'; } }
  for (;;) {
    if (state === 'loop') {
      t = src[ip++];
      if (t >= 16) { state = 'match'; continue; }
      if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 15 + src[ip++]; }
      lit(t + 3); state = 'first_literal_run';
    }
    if (state === 'first_literal_run') {
      t = src[ip++];
      if (t >= 16) { state = 'match'; continue; }
      mp = op - (1 + 0x0800) - (t >> 2) - (src[ip++] << 2); cpm(mp, 3); state = 'match_done';
    }
    if (state === 'match') {
      if (t >= 64) { mp = op - 1 - ((t >> 2) & 7) - (src[ip++] << 3); t = (t >> 5) - 1; cpm(mp, t + 2); }
      else if (t >= 32) { t &= 31; if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 31 + src[ip++]; }
        mp = op - 1 - ((src[ip] >> 2) + (src[ip + 1] << 6)); ip += 2; cpm(mp, t + 2); }
      else if (t >= 16) { mp = op - ((t & 8) << 11); t &= 7; if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 7 + src[ip++]; }
        mp -= (src[ip] >> 2) + (src[ip + 1] << 6); ip += 2; if (mp === op) return { out, used: ip - start }; mp -= 0x4000; cpm(mp, t + 2); }
      else { mp = op - 1 - (t >> 2) - (src[ip++] << 2); cpm(mp, 2); }
      state = 'match_done';
    }
    if (state === 'match_done') { t = src[ip - 2] & 3; if (t === 0) { state = 'loop'; continue; } state = 'match_next'; }
    if (state === 'match_next') { lit(t); t = src[ip++]; state = 'match'; }
  }
}
module.exports = { lzo1x };
