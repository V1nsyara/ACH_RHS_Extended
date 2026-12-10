// Planar sections of a (big) binary STL -> PNG with a metric grid.
// usage: node stl_slice.js <out.png> --plane z=8 [--plane ...] --scale 48 --origin x,y,z [--range a0,a1,b0,b1(m)] <a.stl> [b.stl]
//   scale: STL units (mm) * scale / 1000 = metres; origin: STL point that becomes 0,0,0 (e.g. turret ring centre)
//   axis z -> draws (x, y); axis y -> (x, z); axis x -> (y, z). Several planes are overlaid in different colours.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const args = process.argv.slice(2);
const out = args[0];
const opts = (k) => args.reduce((a, x, i) => (x === '--' + k ? a.concat(args[i + 1]) : a), []);
const files = args.slice(1).filter((x, i, A) => !x.startsWith('--') && !(A[i - 1] || '').startsWith('--'));
const scale = Number(opts('scale')[0] || 48) / 1000;
const origin = (opts('origin')[0] || '0,0,0').split(',').map(Number);
const planes = opts('plane').map(p => { const [a, v] = p.split('='); return { ai: 'xyz'.indexOf(a), v: Number(v), axis: a }; });
const COLORS = ['#ffd060', '#60e0ff', '#ff70a0', '#90ff90', '#c0a0ff'];
const segs = planes.map(() => []);
for (const f of files) {
  const fd = fs.openSync(f, 'r'); const head = Buffer.alloc(84); fs.readSync(fd, head, 0, 84, 0); const n = head.readUInt32LE(80);
  const CH = 200000; const buf = Buffer.alloc(CH * 50);
  for (let off = 84, left = n; left > 0;) {
    const k = Math.min(left, CH); fs.readSync(fd, buf, 0, k * 50, off);
    for (let t = 0; t < k; t++) {
      const V = [0, 1, 2].map(v => [0, 1, 2].map(a => buf.readFloatLE(t * 50 + 12 + v * 12 + a * 4)));
      planes.forEach((pl, pi) => {
        const d = V.map(p => p[pl.ai] - pl.v); if ((d[0] > 0 && d[1] > 0 && d[2] > 0) || (d[0] < 0 && d[1] < 0 && d[2] < 0)) return;
        const hits = [];
        for (let e = 0; e < 3; e++) { const a = V[e], b = V[(e + 1) % 3], da = d[e], db = d[(e + 1) % 3]; if ((da < 0) !== (db < 0)) { const s = da / (da - db); hits.push(a.map((c, i) => c + (b[i] - c) * s)); } }
        if (hits.length === 2) segs[pi].push(hits);
      });
    }
    off += k * 50; left -= k;
  }
}
const proj = (pl, p) => { const m = p.map((c, i) => (c - origin[i]) * scale); return pl.axis === 'z' ? [m[0], m[1]] : pl.axis === 'y' ? [m[0], m[2]] : [m[1], m[2]]; };
let mn = [1e9, 1e9], mx = [-1e9, -1e9];
segs.forEach((S, pi) => S.forEach(s => s.forEach(p => { const q = proj(planes[pi], p); mn = [Math.min(mn[0], q[0]), Math.min(mn[1], q[1])]; mx = [Math.max(mx[0], q[0]), Math.max(mx[1], q[1])]; })));
const rng = opts('range')[0]; if (rng) { const r = rng.split(',').map(Number); mn = [r[0], r[2]]; mx = [r[1], r[3]]; }
const pad = 0.08, W = 1300, w = mx[0] - mn[0] + 2 * pad, h = mx[1] - mn[1] + 2 * pad, H = Math.round(W * h / w), sc = W / w;
const X = (u) => (u - mn[0] + pad) * sc, Y = (v) => H - (v - mn[1] + pad) * sc;
const P = [`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="100%" height="100%" fill="#26282a"/>`];
for (let g = Math.ceil(mn[0] * 10) / 10; g <= mx[0] + 1e-9; g += 0.1) { const M = Math.abs(g * 2 - Math.round(g * 2)) < 1e-6; P.push(`<line x1="${X(g)}" y1="0" x2="${X(g)}" y2="${H}" stroke="${M ? '#776' : '#3a3a36'}"/>`); if (M) P.push(`<text x="${X(g) + 2}" y="${H - 4}" font-size="12" font-family="Arial" fill="#bb9">${+g.toFixed(1)}</text>`); }
for (let g = Math.ceil(mn[1] * 10) / 10; g <= mx[1] + 1e-9; g += 0.1) { const M = Math.abs(g * 2 - Math.round(g * 2)) < 1e-6; P.push(`<line x1="0" y1="${Y(g)}" x2="${W}" y2="${Y(g)}" stroke="${M ? '#677' : '#363a3a'}"/>`); if (M) P.push(`<text x="3" y="${Y(g) - 3}" font-size="12" font-family="Arial" fill="#9bb">${+g.toFixed(1)}</text>`); }
segs.forEach((S, pi) => { const c = COLORS[pi % COLORS.length]; let d = ''; for (const s of S) { const a = proj(planes[pi], s[0]), b = proj(planes[pi], s[1]); d += `M${X(a[0]).toFixed(1)},${Y(a[1]).toFixed(1)}L${X(b[0]).toFixed(1)},${Y(b[1]).toFixed(1)}`; } P.push(`<path d="${d}" stroke="${c}" stroke-width="1" fill="none"/>`); });
P.push(`<text x="10" y="20" font-size="15" font-family="Arial" fill="#fff">${planes.map((p, i) => `<tspan fill="${COLORS[i % 5]}">${p.axis}=${p.v}</tspan>`).join('  ')}  · scale 1:${scale * 1000} · metres from origin ${origin.join(',')}</text></svg>`);
const tmp = path.resolve(out.replace(/\.png$/i, '.html')); fs.writeFileSync(tmp, `<!doctype html><html><body style="margin:0">${P.join('')}</body></html>`);
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
cp.execFileSync(edge, ['--headless', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', `--window-size=${W},${H}`, `--screenshot=${path.resolve(out)}`, 'file:///' + tmp.replace(/\\/g, '/')], { stdio: 'ignore', timeout: 120000 });
fs.unlinkSync(tmp);
console.log(`${out}: ${segs.map((s, i) => `${planes[i].axis}=${planes[i].v}: ${s.length}`).join(', ')}; extent u ${mn[0].toFixed(3)}..${mx[0].toFixed(3)} v ${mn[1].toFixed(3)}..${mx[1].toFixed(3)} m`);
