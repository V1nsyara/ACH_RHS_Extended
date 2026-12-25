// Связные куски LOD'а: габарит (X влево, Y вверх, Z вперёд), материалы и выделения.
// node parts.js <модель.p3d> "<LOD>" [zMax] [minFaces]
'use strict';
const M = require('../../../../_kit/lib/mlod.js');
const [file, lod, zMax = 0.3, minF = 1, yMax = -9] = process.argv.slice(2);
const L = M.read(file).lods.find(l => l.name === lod);
const sels = M.selections(L);
const nP = L.points.length / 3;
// куски: по общим позициям точек
const par = [...Array(nP).keys()];
const find = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
const byPos = new Map();
for (let i = 0; i < nP; i++) {
  const k = [0, 1, 2].map(j => Math.round(L.points[i * 3 + j] * 2000)).join();
  if (byPos.has(k)) par[find(i)] = find(byPos.get(k)); else byPos.set(k, i);
}
for (const f of L.faces) for (let k = 1; k < f.n; k++) par[find(f.v[k][0])] = find(f.v[0][0]);
const ptSel = Array.from({ length: nP }, () => []);
for (const s of sels) for (const i of s.pts) ptSel[i].push(s.name);
const comp = new Map();
L.faces.forEach((f, fi) => {
  const r = find(f.v[0][0]);
  if (!comp.has(r)) comp.set(r, { n: 0, min: [9, 9, 9], max: [-9, -9, -9], tex: new Set(), sel: new Map(), pts: new Set() });
  const c = comp.get(r); c.n++;
  c.tex.add((f.tex.split('\\').pop() || f.mat.split('\\').pop() || '-').replace(/_co\.paa|\.paa/i, ''));
  for (let k = 0; k < f.n; k++) {
    const i = f.v[k][0]; c.pts.add(i);
    const p = [L.points[i * 3], L.points[i * 3 + 1], -L.points[i * 3 + 2]];
    for (let j = 0; j < 3; j++) { c.min[j] = Math.min(c.min[j], p[j]); c.max[j] = Math.max(c.max[j], p[j]); }
  }
});
for (const c of comp.values()) for (const i of c.pts) for (const n of ptSel[i]) c.sel.set(n, (c.sel.get(n) || 0) + 1);
const list = [...comp.values()].filter(c => c.n >= +minF && c.min[2] < +zMax && c.max[1] > +yMax).sort((a, b) => b.n - a.n);
console.log(lod, 'кусков', comp.size, 'из них позади z', zMax, ':', list.length);
for (const c of list) {
  const s = [...c.sel].filter(([n]) => !['damage', 'damagehide'].includes(n))
    .map(([n, k]) => n.replace(/.*\\/, '') + (k === c.pts.size ? '' : '~' + k)).join(',');
  console.log(String(c.n).padStart(5), 'x', c.min[0].toFixed(2), c.max[0].toFixed(2), 'y', c.min[1].toFixed(2), c.max[1].toFixed(2),
    'z', c.min[2].toFixed(2), c.max[2].toFixed(2), '|', [...c.tex].join(',').slice(0, 60), '|', s);
}
