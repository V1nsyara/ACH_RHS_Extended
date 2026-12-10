// Quick orthographic flat-shaded render of one MLOD LOD to PNG (SVG -> headless Edge).
// usage: node render.js <p3d> <out.png> [--lod "res 0"] [--view iso|left|top|front|back|isoback] [--size 1600] [--box x0,y0,z0,x1,y1,z1]
//        [--hl regex]   faces whose texture matches regex are drawn in orange (default k4386_turret)
// Model convention here: front = -Z, left = +X, up = +Y.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const m = require('./mlod.js');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const [file, out] = args;
const lodName = opt('lod', 'res 0'), view = opt('view', 'iso'), size = Number(opt('size', 1600));
const hl = new RegExp(opt('hl', 'k4386_turret'), 'i');
const box = opt('box') ? opt('box').split(',').map(Number) : null;
const M = m.read(file);
const L = M.lods.find(l => l.name === lodName);
if (!L) throw new Error('no LOD ' + lodName);

const deg = Math.PI / 180;
const VIEWS = { // yaw around Y (0 = looking from front, i.e. from -Z towards +Z), pitch down
  front: [0, 0], back: [180, 0], left: [90, 0], right: [-90, 0], top: [0, 89.9], iso: [50, 28], isoback: [140, 28], isoright: [-50, 28], bottom: [0, -89.9], lowfront: [180, -25],
};
const [yaw, pitch] = VIEWS[view].map(v => v * deg);
// camera basis: look direction d, right r, up u
const d = [Math.sin(yaw) * Math.cos(pitch) * -1, -Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
const d0 = [-Math.sin(yaw), 0, Math.cos(yaw)]; // horizontal look dir; camera sits at -d0 side
const look = [d0[0] * Math.cos(pitch), -Math.sin(pitch), d0[2] * Math.cos(pitch)];
const right = [Math.cos(yaw), 0, Math.sin(yaw)];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const up = cross(right, look).map(x => -x);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const light = (() => { const v = [0.4, 0.8, -0.45]; const l = Math.hypot(...v); return v.map(x => x / l); })();

const P = (i) => [L.points[i * 3], L.points[i * 3 + 1], L.points[i * 3 + 2]];
const polys = [];
for (const f of L.faces) {
  if (!f.tex && !f.mat && !args.includes('--notex')) continue; // proxies (use --notex for geometry LODs)
  if (/r2t|clear_empty|car_light_flare/.test(f.tex)) continue;
  const v = f.v.slice(0, f.n).map(x => P(x[0]));
  if (box && !v.every(p => p[0] >= box[0] && p[1] >= box[1] && p[2] >= box[2] && p[0] <= box[3] && p[1] <= box[4] && p[2] <= box[5])) continue;
  const n = cross(v[1].map((x, k) => x - v[0][k]), v[2].map((x, k) => x - v[0][k])); const nl = Math.hypot(...n) || 1;
  const nn = n.map(x => x / nl);
  const shade = 0.35 + 0.65 * Math.abs(dot(nn, light));
  const base = hl.test(f.tex + f.mat) ? [230, 120, 40] : /glass/i.test(f.tex) ? [120, 160, 190] : /mmm_k4386_body|mmm_kamaz_wheel/i.test(f.tex) ? [150, 155, 135] : [110, 110, 110];
  const col = base.map(c => Math.round(c * shade));
  const scr = v.map(p => [dot(p, right), -dot(p, up)]);
  const depth = v.reduce((s, p) => s + dot(p, look), 0) / v.length;
  polys.push({ scr, depth, col });
}
// wheels are proxies; mark their positions? (skipped)
polys.sort((a, b) => b.depth - a.depth);
let mn = [1e9, 1e9], mx = [-1e9, -1e9];
for (const p of polys) for (const s of p.scr) { mn = [Math.min(mn[0], s[0]), Math.min(mn[1], s[1])]; mx = [Math.max(mx[0], s[0]), Math.max(mx[1], s[1])]; }
const pad = 0.05 * Math.max(mx[0] - mn[0], mx[1] - mn[1]);
const w = mx[0] - mn[0] + 2 * pad, h = mx[1] - mn[1] + 2 * pad;
const W = size, H = Math.round(size * h / w);
const sc = W / w;
const parts = [`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><rect width="100%" height="100%" fill="#3E403A"/>`];
for (const p of polys) {
  const pts = p.scr.map(s => `${((s[0] - mn[0] + pad) * sc).toFixed(1)},${((s[1] - mn[1] + pad) * sc).toFixed(1)}`).join(' ');
  const c = `rgb(${p.col.join(',')})`;
  parts.push(`<polygon points="${pts}" fill="${c}" stroke="${c}" stroke-width="0.4"/>`);
}
if (args.includes('--grid') && (view === 'left' || view === 'right' || view === 'top')) {
  // vertical lines every 0.25 m along model Z (labelled), horizontal along Y (side) / X (top)
  const toX = (sx) => (sx - mn[0] + pad) * sc, toY = (sy) => (sy - mn[1] + pad) * sc;
  for (let z = -4; z <= 3.001; z += 0.25) {
    const sx = dot([0, 0, z], right); const x = toX(sx); if (x < 0 || x > W) continue;
    const major = Math.abs(z - Math.round(z)) < 1e-6 || Math.abs(z * 2 - Math.round(z * 2)) < 1e-6;
    parts.push(`<line x1="${x}" y1="0" x2="${x}" y2="${H}" stroke="${major ? '#e0e060' : '#808040'}" stroke-width="${major ? 1 : 0.5}" opacity="0.7"/>`);
    if (major) parts.push(`<text x="${x + 2}" y="${H - 6}" font-family="Arial" font-size="13" fill="#e0e060">z=${z}</text>`);
  }
  for (let v = -2; v <= 4.001; v += 0.25) {
    const sy = view === 'top' ? -dot([v, 0, 0], up) : -dot([0, v, 0], up); const y = toY(sy); if (y < 0 || y > H) continue;
    const major = Math.abs(v * 2 - Math.round(v * 2)) < 1e-6;
    parts.push(`<line x1="0" y1="${y}" x2="${W}" y2="${y}" stroke="${major ? '#60e0e0' : '#408080'}" stroke-width="${major ? 1 : 0.5}" opacity="0.6"/>`);
    if (major) parts.push(`<text x="4" y="${y - 3}" font-family="Arial" font-size="13" fill="#60e0e0">${view === 'top' ? 'x' : 'y'}=${v}</text>`);
  }
}
parts.push(`<text x="12" y="28" font-family="Segoe UI,Arial" font-size="20" fill="#ddd">${path.basename(file)} · ${lodName} · ${view}${box ? ' · box' : ''} · ${polys.length} faces</text></svg>`);
const tmp = path.resolve(out.replace(/\.png$/i, '.html'));
fs.writeFileSync(tmp, `<!doctype html><html><body style="margin:0;background:#3E403A">${parts.join('')}</body></html>`);
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
cp.execFileSync(edge, ['--headless', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', `--window-size=${W},${H}`, `--screenshot=${path.resolve(out)}`, 'file:///' + tmp.replace(/\\/g, '/')], { stdio: 'ignore', timeout: 180000 });
fs.unlinkSync(tmp);
console.log(`${out}: ${polys.length} faces, ${W}x${H}`);
