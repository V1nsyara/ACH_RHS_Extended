// Planar section of a LOD: intersect every face with plane <axis>=<value>, draw segments (PNG via Edge).
// usage: node section.js <p3d> <out.png> --axis y --value 1.9 [--lod "res 0"] [--range a0,a1,b0,b1] [--size 1200]
// For axis y the drawing is (x horizontal, z vertical); axis x -> (z, y); axis z -> (x, y).
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const m = require('./mlod.js');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const [file, out] = args;
const axis = opt('axis', 'y'), val = Number(opt('value', 1.9)), size = Number(opt('size', 1200));
const ai = { x: 0, y: 1, z: 2 }[axis];
const [ua, va] = axis === 'y' ? [0, 2] : axis === 'x' ? [2, 1] : [0, 1];
const M = m.read(file); const L = M.lods.find(l => l.name === opt('lod', 'res 0'));
const range = opt('range') ? opt('range').split(',').map(Number) : null;
const segs = [];
for (const f of L.faces) {
  if (!f.tex && !f.mat && L.name.startsWith('res')) continue;
  const v = f.v.slice(0, f.n).map(x => [L.points[x[0] * 3], L.points[x[0] * 3 + 1], L.points[x[0] * 3 + 2]]);
  const hits = [];
  for (let k = 0; k < v.length; k++) {
    const a = v[k], b = v[(k + 1) % v.length]; const da = a[ai] - val, db = b[ai] - val;
    if ((da < 0) !== (db < 0)) { const t = da / (da - db); hits.push(a.map((c, i) => c + (b[i] - c) * t)); }
  }
  if (hits.length >= 2) {
    const s = [[hits[0][ua], hits[0][va]], [hits[1][ua], hits[1][va]]];
    if (range && !s.every(p => p[0] >= range[0] && p[0] <= range[1] && p[1] >= range[2] && p[1] <= range[3])) continue;
    segs.push({ s, col: /glass/.test(f.tex) ? '#7ab' : /turret/.test(f.tex) ? '#e80' : '#ddd' });
  }
}
let mn = [1e9, 1e9], mx = [-1e9, -1e9];
for (const g of segs) for (const p of g.s) { mn = [Math.min(mn[0], p[0]), Math.min(mn[1], p[1])]; mx = [Math.max(mx[0], p[0]), Math.max(mx[1], p[1])]; }
if (range) { mn = [range[0], range[2]]; mx = [range[1], range[3]]; }
const pad = 0.15, w = mx[0] - mn[0] + 2 * pad, h = mx[1] - mn[1] + 2 * pad, W = size, H = Math.round(size * h / w), sc = W / w;
const X = (u) => (u - mn[0] + pad) * sc, Y = (v) => H - (v - mn[1] + pad) * sc; // up = +v
const P = [`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="100%" height="100%" fill="#2b2d28"/>`];
const names = ['x', 'y', 'z'];
for (let g = Math.ceil(mn[0] * 10) / 10; g <= mx[0]; g += 0.1) { const major = Math.abs(g * 2 - Math.round(g * 2)) < 1e-6; P.push(`<line x1="${X(g)}" y1="0" x2="${X(g)}" y2="${H}" stroke="${major ? '#996' : '#443'}" stroke-width="${major ? 1 : 0.5}"/>`); if (major) P.push(`<text x="${X(g) + 2}" y="${H - 4}" font-size="12" font-family="Arial" fill="#cc8">${names[ua]}=${+g.toFixed(1)}</text>`); }
for (let g = Math.ceil(mn[1] * 10) / 10; g <= mx[1]; g += 0.1) { const major = Math.abs(g * 2 - Math.round(g * 2)) < 1e-6; P.push(`<line x1="0" y1="${Y(g)}" x2="${W}" y2="${Y(g)}" stroke="${major ? '#699' : '#344'}" stroke-width="${major ? 1 : 0.5}"/>`); if (major) P.push(`<text x="3" y="${Y(g) - 3}" font-size="12" font-family="Arial" fill="#8cc">${names[va]}=${+g.toFixed(1)}</text>`); }
for (const g of segs) P.push(`<line x1="${X(g.s[0][0]).toFixed(1)}" y1="${Y(g.s[0][1]).toFixed(1)}" x2="${X(g.s[1][0]).toFixed(1)}" y2="${Y(g.s[1][1]).toFixed(1)}" stroke="${g.col}" stroke-width="1.3"/>`);
P.push(`<text x="10" y="22" font-size="16" font-family="Arial" fill="#fff">${path.basename(file)} · ${L.name} · section ${axis}=${val} · ${segs.length} segs</text></svg>`);
const tmp = path.resolve(out.replace(/\.png$/i, '.html'));
fs.writeFileSync(tmp, `<!doctype html><html><body style="margin:0">${P.join('')}</body></html>`);
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
cp.execFileSync(edge, ['--headless', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', `--window-size=${W},${H}`, `--screenshot=${path.resolve(out)}`, 'file:///' + tmp.replace(/\\/g, '/')], { stdio: 'ignore', timeout: 120000 });
fs.unlinkSync(tmp);
console.log(`${out}: ${segs.length} segments`);
