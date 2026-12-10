// ODOL helpers: LZO1X decompression and compressed-array reading (v64+ compression flag).
'use strict';
function lzo1x(src, ip, outLen) {
  const out = Buffer.alloc(outLen); let op = 0;
  const copyMatch = (mpos, n) => { for (let k = 0; k < n; k++) out[op++] = out[mpos + k]; };
  const copyLit = (n) => { src.copy(out, op, ip, ip + n); op += n; ip += n; };
  let t = src[ip++]; let state = 'loop';
  if (t > 17) { copyLit(t - 17); t = src[ip++]; state = t < 16 ? 'm1lit' : 'match'; }
  for (;;) {
    if (state === 'loop') {
      t = src[ip++];
      if (t >= 16) { state = 'match'; continue; }
      if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 15 + src[ip++]; }
      copyLit(t + 3); t = src[ip++];
      if (t >= 16) { state = 'match'; continue; }
      state = 'm1lit';
    }
    if (state === 'm1lit') { const mpos = op - (1 + 0x0800) - (t >> 2) - (src[ip++] << 2); copyMatch(mpos, 3); }
    else if (t >= 64) { const mpos = op - 1 - ((t >> 2) & 7) - (src[ip++] << 3); copyMatch(mpos, (t >> 5) + 1); }
    else if (t >= 32) { t &= 31; if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 31 + src[ip++]; }
      const mpos = op - 1 - ((src[ip] | (src[ip + 1] << 8)) >> 2); ip += 2; copyMatch(mpos, t + 2); }
    else if (t >= 16) { let mpos = op - ((t & 8) << 11); t &= 7; if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 7 + src[ip++]; }
      mpos -= (src[ip] | (src[ip + 1] << 8)) >> 2; ip += 2; if (mpos === op) return { out, ip }; mpos -= 0x4000; copyMatch(mpos, t + 2); }
    else { const mpos = op - 1 - (t >> 2) - (src[ip++] << 2); copyMatch(mpos, 2); }
    t = src[ip - 2] & 3;
    if (t === 0) { state = 'loop'; continue; }
    copyLit(t); t = src[ip++]; state = 'match';
  }
}
// reader over a buffer
function reader(b, o) {
  const r = {
    o,
    u32() { const v = b.readUInt32LE(r.o); r.o += 4; return v; },
    i32() { const v = b.readInt32LE(r.o); r.o += 4; return v; },
    asciiz() { const e = b.indexOf(0, r.o); const s = b.toString('latin1', r.o, e); r.o = e + 1; return s; },
    compressed(size) { if (size === 0) return Buffer.alloc(0); const flag = b[r.o]; r.o += 1;
      if (!flag) { const d = b.subarray(r.o, r.o + size); r.o += size; return d; }
      const x = lzo1x(b, r.o, size); r.o = x.ip; return x.out; },
    array(elem) { const n = r.u32(); return { n, data: r.compressed(n * elem) }; },
    intArray(elem = 4) { const { n, data } = r.array(elem); const a = new Int32Array(n); for (let i = 0; i < n; i++) a[i] = elem === 4 ? data.readInt32LE(i * 4) : data.readUInt16LE(i * 2); return a; },
  };
  return r;
}
module.exports = { lzo1x, reader };
