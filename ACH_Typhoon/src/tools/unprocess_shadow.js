// Undo Binarize's shadow-volume processing in a decompiled shadow LOD: drop zero-area faces (the edge quads Binarize
// inserts for extrusion), weld coincident points, report closedness / components / bones.
// usage: node unprocess_shadow.js <decompiled mlod.p3d> <lodName> [--out lod.json]
'use strict';
const fs = require('fs');
const m = require('./mlod.js');
const [, , file, lodName] = process.argv;
const M = m.read(file); const L = M.lods.find(l => l.name === lodName);
const nP = L.points.length / 3; const P = (i) => m.pt(L, i);
const sub = (a, b) => a.map((x, k) => x - b[k]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// weld
const key = (p) => p.map(x => Math.round(x * 2e4)).join(',');
const rep = new Int32Array(nP); const map = new Map(); const uniq = [];
for (let i = 0; i < nP; i++) { const k = key(P(i)); if (!map.has(k)) { map.set(k, uniq.length); uniq.push(i); } rep[i] = map.get(k); }
// faces: triangulate, drop degenerate
const tris = [];
for (const f of L.faces) {
  const v = f.v.slice(0, f.n).map(x => rep[x[0]]);
  for (let k = 1; k + 1 < v.length; k++) {
    const t = [v[0], v[k], v[k + 1]]; if (new Set(t).size < 3) continue;
    const a = cross(sub(P(uniq[t[1]]), P(uniq[t[0]])), sub(P(uniq[t[2]]), P(uniq[t[0]]))); if (Math.hypot(...a) < 1e-9) continue;
    tris.push(t);
  }
}
// remove exact duplicate / opposite duplicate triangles
const seen = new Map(); const keep = [];
for (const t of tris) { const k = [...t].sort((a, b) => a - b).join('_'); if (seen.has(k)) { seen.set(k, seen.get(k) + 1); continue; } seen.set(k, 1); keep.push(t); }
// closedness
const E = new Map(); for (const t of keep) for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3]; const kk = a < b ? `${a}_${b}` : `${b}_${a}`; const e = E.get(kk) || [0, 0]; e[a < b ? 0 : 1]++; E.set(kk, e); }
let open = 0, nonman = 0, flip = 0; for (const e of E.values()) { const t = e[0] + e[1]; if (t === 1) open++; else if (t > 2) nonman++; else if (e[0] !== 1) flip++; }
// components
const par = new Int32Array(uniq.length).map((_, i) => i); const find = (x) => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
for (const t of keep) { par[find(t[0])] = find(t[1]); par[find(t[1])] = find(t[2]); }
const comps = new Set(keep.map(t => find(t[0])));
const sels = m.selections(L).map(s => `${s.name}(${s.pts.length})`);
console.log(`${lodName}: ${nP} pts -> ${uniq.length} welded, ${L.faces.length} faces -> ${keep.length} triangles; components ${comps.size}; open ${open}, nonManifold ${nonman}, sameDir ${flip}\nselections: ${sels.join(' ')}`);
const oi = process.argv.indexOf('--out');
if (oi > 0) fs.writeFileSync(process.argv[oi + 1], JSON.stringify({ points: uniq.map(i => P(i)), srcIndex: uniq, tris: keep }));
