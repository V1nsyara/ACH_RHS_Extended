// List connected mesh parts of the turret (faces whose points are in otocvez) in one LOD.
// usage: node turret_parts.js <mlod.p3d> [lodName=res 0] [--json out.json]
'use strict';
const m = require('./mlod.js');
const [, , file, lodArg] = process.argv;
const M = m.read(file);
const L = M.lods.find(l => l.name === (lodArg && !lodArg.startsWith('--') ? lodArg : 'res 0'));
const S = m.selections(L);
const nP = L.points.length / 3;
const ptSel = (name) => { const s = S.find(x => x.name === name); const a = new Uint8Array(nP); if (s) s.pts.forEach(p => a[p] = 1); return a; };
const TURRET_BONES = ['otocvez','otochlaven','damagehlaven','recoil','zasleh','zasleh_1','damagevez','damageturret','mainsight','smokecap1','smokecap2','smokecap3','smokecap4','smokecap5','smokecap6'];
const inTurret = new Uint8Array(nP); for (const b of TURRET_BONES) { const a = ptSel(b); for (let i = 0; i < nP; i++) if (a[i]) inTurret[i] = 1; }
const tags = ['otocvez', 'otochlaven', 'recoil', 'zasleh', 'zasleh_1', 'mainsight', 'smokecap1', 'smokecap2', 'smokecap3', 'smokecap4', 'smokecap5', 'smokecap6', 'camo2', 'camo1'];
const tagArr = Object.fromEntries(tags.map(t => [t, ptSel(t)]));

// union-find over points of turret faces
const parent = new Int32Array(nP).map((_, i) => i);
const find = (x) => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
const faces = [];
L.faces.forEach((f, fi) => {
  const pts = f.v.slice(0, f.n).map(v => v[0]);
  if (!pts.some(p => inTurret[p])) return;
  faces.push(fi);
  for (let k = 1; k < pts.length; k++) { const a = find(pts[0]), b = find(pts[k]); if (a !== b) parent[a] = b; }
});
const parts = new Map();
for (const fi of faces) {
  const f = L.faces[fi]; const r = find(f.v[0][0]);
  if (!parts.has(r)) parts.set(r, { faces: [], pts: new Set(), tex: new Map() });
  const P = parts.get(r); P.faces.push(fi); f.v.slice(0, f.n).forEach(v => P.pts.add(v[0]));
  const t = (f.tex.split('\\').pop() || '-') + ' / ' + (f.mat.split('\\').pop() || '-'); P.tex.set(t, (P.tex.get(t) || 0) + 1);
}
const out = [];
for (const [r, P] of parts) {
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (const p of P.pts) { const c = m.pt(L, p); for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], c[k]); mx[k] = Math.max(mx[k], c[k]); } }
  const sel = tags.filter(t => [...P.pts].some(p => tagArr[t][p])).map(t => t + ':' + [...P.pts].filter(p => tagArr[t][p]).length);
  out.push({ id: r, nFaces: P.faces.length, nPts: P.pts.size, min: mn.map(x => +x.toFixed(3)), max: mx.map(x => +x.toFixed(3)), tex: [...P.tex].map(([k, v]) => `${k}×${v}`), sel, faces: P.faces });
}
out.sort((a, b) => b.nFaces - a.nFaces);
console.log(`${L.name}: turret faces ${faces.length} of ${L.faces.length}, parts ${out.length}`);
for (const p of out) console.log(`#${p.id} f=${p.nFaces} min=${p.min} max=${p.max} | ${p.sel.join(' ')} | ${p.tex.join('; ')}`);
const ji = process.argv.indexOf('--json'); if (ji > 0) require('fs').writeFileSync(process.argv[ji + 1], JSON.stringify(out));
