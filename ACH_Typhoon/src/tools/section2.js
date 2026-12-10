// Overlay of two LOD sections (A white, B red): node section2.js <p3d> <out.png> <lodA> <lodB> <axis> <value> <range u0,u1,v0,v1>
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const m = require('./mlod.js');
const [, , file, out, la, lb, axis, valS, rangeS] = process.argv;
const val = Number(valS), ai = { x: 0, y: 1, z: 2 }[axis]; const [ua, va] = axis === 'y' ? [0, 2] : axis === 'x' ? [2, 1] : [0, 1];
const M = m.read(file); const R = rangeS.split(',').map(Number);
const segs = (L) => { const S = []; for (const f of L.faces) { if (L.name.startsWith('res') && !f.tex && !f.mat) continue; const v = f.v.slice(0, f.n).map(x => m.pt(L, x[0])); const h = [];
  for (let k = 0; k < v.length; k++) { const a = v[k], b = v[(k + 1) % v.length], da = a[ai] - val, db = b[ai] - val; if ((da < 0) !== (db < 0)) { const t = da / (da - db); h.push(a.map((c, i) => c + (b[i] - c) * t)); } }
  if (h.length >= 2) S.push([[h[0][ua], h[0][va]], [h[1][ua], h[1][va]]]); } return S; };
const A = segs(M.lods.find(l => l.name === la)), B = segs(M.lods.find(l => l.name === lb));
const W = 1400, sc = W / (R[1] - R[0]), H = Math.round((R[3] - R[2]) * sc);
const X = (u) => (u - R[0]) * sc, Y = (v) => H - (v - R[2]) * sc;
const path_ = (S) => S.map(s => `M${X(s[0][0]).toFixed(1)},${Y(s[0][1]).toFixed(1)}L${X(s[1][0]).toFixed(1)},${Y(s[1][1]).toFixed(1)}`).join('');
const grid = []; for (let g = Math.ceil(R[0] * 10) / 10; g <= R[1]; g += 0.1) grid.push(`<line x1="${X(g)}" y1="0" x2="${X(g)}" y2="${H}" stroke="#333"/>`); for (let g = Math.ceil(R[2] * 10) / 10; g <= R[3]; g += 0.1) grid.push(`<line x1="0" y1="${Y(g)}" x2="${W}" y2="${Y(g)}" stroke="#333"/>`);
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="100%" height="100%" fill="#1d1f1c"/>${grid.join('')}<path d="${path_(A)}" stroke="#eee" stroke-width="1.2" fill="none"/><path d="${path_(B)}" stroke="#ff4040" stroke-width="1.2" fill="none"/><text x="8" y="18" fill="#fff" font-family="Arial" font-size="14">${axis}=${val}: white ${la}, red ${lb} (grid 0.1 m)</text></svg>`;
const tmp = path.resolve(out.replace(/\.png$/, '.html')); fs.writeFileSync(tmp, `<!doctype html><body style="margin:0">${svg}</body>`);
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
cp.execFileSync(edge, ['--headless', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', `--window-size=${W},${H}`, `--screenshot=${path.resolve(out)}`, 'file:///' + tmp.split(String.fromCharCode(92)).join('/')], { stdio: 'ignore' }); fs.unlinkSync(tmp);
console.log(out, A.length, B.length);
