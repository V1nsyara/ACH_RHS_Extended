const fs = require('fs'); const { lzo1x } = require('./lzo.js');
function half(u) { const s = u >> 15 ? -1 : 1, e = (u >> 10) & 31, m = u & 1023; if (e === 0) return s * m * 2 ** -24; return s * (1 + m / 1024) * 2 ** (e - 15); }
function read(file) {
  const b = fs.readFileSync(file); let o = 4; const u32 = () => { const v = b.readUInt32LE(o); o += 4; return v; }; const f32 = () => { const v = b.readFloatLE(o); o += 4; return v; };
  const version = u32(); o++; const disp = [f32(), f32(), f32()]; const nPh = u32(); u32(); const nB = u32(), nB2 = u32();
  const names = []; for (let i = 0; i < nB2; i++) { let e = o; while (b[e]) e++; names.push(b.toString('latin1', o, e)); o = e + 1; }
  u32(); u32();
  const arr = (elem) => { const n = u32(); const flag = b[o++]; let d; if (flag) { const r = lzo1x(b, o, n * elem); d = r.out; o += r.used; } else { d = b.slice(o, o + n * elem); o += n * elem; } return { n, d }; };
  let a = arr(4); const times = []; for (let i = 0; i < a.n; i++) times.push(a.d.readFloatLE(i * 4));
  const phases = []; for (let p = 0; p < nPh; p++) { a = arr(14); const tr = [];
    for (let i = 0; i < a.n; i++) { const q = i * 14; tr.push({ q: [0,1,2,3].map(k => a.d.readInt16LE(q + 2*k) / 16384), t: [0,1,2].map(k => half(a.d.readUInt16LE(q + 8 + 2*k))), raw: a.d.slice(q, q + 14) }); } phases.push(tr); }
  if (o !== b.length) throw new Error('trailing ' + (b.length - o));
  return { names, phases, times, disp };
}
module.exports = { read, half };
if (require.main === module) { const r = read(process.argv[2]); const re = new RegExp(process.argv[3] || '.');
  r.names.forEach((nm, i) => { if (!re.test(nm)) return; const a = r.phases[0][i]; const ang = 2 * Math.acos(Math.min(1, Math.abs(a.q[3]))) * 180 / Math.PI;
    console.log(nm.padEnd(16), a.q.map(x => x.toFixed(3)).join(' '), ' ang', ang.toFixed(0).padStart(3), '|', a.t.map(x => x.toFixed(3)).join(' ')); }); }
