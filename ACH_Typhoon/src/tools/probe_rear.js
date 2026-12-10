// Probe conventions and rear-module contents before cutting.
'use strict';
const m = require('./mlod.js');
const M = m.read(process.argv[2]);
const L = M.lods.find(l => l.name === 'res 0');
const P = (i) => m.pt(L, i);
const sub = (a, b) => a.map((x, k) => x - b[k]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// 1) winding/normal convention from roof faces (horizontal, y ~ 2.45, body texture)
let shown = 0;
for (const f of L.faces) {
  if (!/k4386_body/.test(f.tex)) continue;
  const v = f.v.slice(0, f.n).map(x => P(x[0]));
  if (!v.every(p => Math.abs(p[1] - 2.452) < 0.01 && p[2] > 0.3 && p[2] < 1.7 && Math.abs(p[0]) > 0.65)) continue;
  const n = cross(sub(v[1], v[0]), sub(v[2], v[0]));
  const vn = [L.normals[f.v[0][1] * 3], L.normals[f.v[0][1] * 3 + 1], L.normals[f.v[0][1] * 3 + 2]];
  console.log(`roof face n=${f.n} cross.y=${n[1].toExponential(2)} vertexNormal=${vn.map(x => x.toFixed(2))} uv=${f.v.slice(0, f.n).map(x => x[2].toFixed(3) + '/' + x[3].toFixed(3)).join(' ')} pts=${v.map(p => p.map(c => c.toFixed(2)).join(',')).join(' ')}`);
  if (++shown >= 4) break;
}
// 2) connected components in the rear-side regions, classify by height
const nP = L.points.length / 3; const par = new Int32Array(nP).map((_, i) => i);
const find = (x) => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
for (const f of L.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[a] = b; }
const comps = new Map();
L.faces.forEach((f, fi) => { const r = find(f.v[0][0]); if (!comps.has(r)) comps.set(r, { faces: [], tex: new Set() }); comps.get(r).faces.push(fi); comps.get(r).tex.add(f.tex.split('\\').pop()); });
const S = m.selections(L);
const selOf = (fi) => S.filter(s => s.name.startsWith('proxy') && s.faces.includes(fi)).map(s => s.name.split('\\').pop());
for (const [r, c] of comps) {
  const pts = new Set(); c.faces.forEach(fi => { const f = L.faces[fi]; for (let k = 0; k < f.n; k++) pts.add(f.v[k][0]); });
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; for (const p of pts) { const q = P(p); for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], q[k]); mx[k] = Math.max(mx[k], q[k]); } }
  if (mx[2] > 0.95 && mn[1] > 2.3) console.log(`above-roof comp f=${c.faces.length} x ${mn[0].toFixed(2)}..${mx[0].toFixed(2)} y ${mn[1].toFixed(2)}..${mx[1].toFixed(2)} z ${mn[2].toFixed(2)}..${mx[2].toFixed(2)} ${[...c.tex].join(',')} ${selOf(c.faces[0]).join(',')}`);
}
// 3) memory points in the rear region
const Mem = M.lods.find(l => l.name === 'Memory');
for (const s of m.selections(Mem)) { const ps = s.pts.map(p => m.pt(Mem, p)); if (ps.some(p => p[2] > 0.9 && p[1] > 1.5)) console.log(`memory ${s.name}: ${ps.map(p => p.map(c => c.toFixed(2)).join(',')).join(' | ')}`); }
// 4) Geometry / Fire Geometry components touching the rear region
for (const name of ['Geometry', 'Geometry PhysX', 'Fire Geometry', 'View Pilot']) {
  const G = M.lods.find(l => l.name === name); const out = [];
  for (const s of m.selections(G)) {
    if (!/^component/i.test(s.name) && name !== 'View Pilot') continue;
    if (name === 'View Pilot' && s.name !== 'zbytek') continue;
    const ps = s.pts.map(p => m.pt(G, p)); if (!ps.length) continue;
    const mn = [0, 1, 2].map(k => Math.min(...ps.map(p => p[k]))), mx = [0, 1, 2].map(k => Math.max(...ps.map(p => p[k])));
    if (mx[2] > 0.93 && mx[1] > 1.65 && (mx[0] > 0.58 || mn[0] < -0.58)) out.push(`${s.name}[x ${mn[0].toFixed(2)}..${mx[0].toFixed(2)} y ${mn[1].toFixed(2)}..${mx[1].toFixed(2)} z ${mn[2].toFixed(2)}..${mx[2].toFixed(2)} f=${s.faces.length}]`);
  }
  console.log(`${name}: ${out.length} touching\n  ` + out.join('\n  '));
}
