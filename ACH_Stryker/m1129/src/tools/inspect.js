// Разведка MLOD в зоне переделки: выделения и куски выше/внутри заданного объёма (координаты замеров: X влево, Y вверх, Z вперёд).
// node inspect.js <model.p3d> <LOD> [y0 y1 z0 z1]
'use strict';
const M_ = require('../../../../ACH_Typhoon/src/tools/mlod.js');
const [file, lodName, y0 = '1.9', y1 = '4', z0 = '-3.6', z1 = '0.1'] = process.argv.slice(2);
const L = M_.read(file).lods.find(l => l.name === lodName);
if (!L) throw new Error('нет LOD ' + lodName);
const P = (i) => { const p = M_.pt(L, i); return [p[0], p[1], -p[2]]; };
const box = (ids) => [0, 1, 2].map(k => ids.reduce((r, i) => { const v = P(i)[k]; return [Math.min(r[0], v), Math.max(r[1], v)]; }, [1e9, -1e9]));
const fmt = (b) => ['x', 'y', 'z'].map((n, k) => `${n} ${b[k][0].toFixed(2)}..${b[k][1].toFixed(2)}`).join('  ');
const sels = M_.selections(L);
const inZone = (b) => b[1][1] > +y0 && b[1][0] < +y1 && b[2][1] > +z0 && b[2][0] < +z1;
console.log('--- выделения в зоне');
for (const s of sels) {
  if (!s.pts.length) continue;
  const b = box(s.pts);
  if (inZone(b)) console.log(s.name.padEnd(34), 'граней', String(s.faces.length).padStart(5), 'точек', String(s.pts.length).padStart(5), fmt(b));
}
if (!L.faces.length) process.exit();
// связные куски целиком в зоне
const parent = new Map();
const find = (a) => { while (parent.get(a) !== a) { parent.set(a, parent.get(parent.get(a))); a = parent.get(a); } return a; };
const key = (i) => M_.pt(L, i).map(x => Math.round(x * 1e4)).join(',');
for (const f of L.faces) {
  const ks = Array.from({ length: f.n }, (_, k) => key(f.v[k][0]));
  for (const k of ks) if (!parent.has(k)) parent.set(k, k);
  for (const k of ks.slice(1)) parent.set(find(k), find(ks[0]));
}
const isl = new Map();
L.faces.forEach((f, i) => { const r = find(key(f.v[0][0])); (isl.get(r) || isl.set(r, []).get(r)).push(i); });
const owner = new Map();
for (const s of sels) for (const f of s.faces) (owner.get(f) || owner.set(f, new Set()).get(f)).add(s.name);
const ptSel = new Map();
for (const s of sels) for (const p of s.pts) (ptSel.get(p) || ptSel.set(p, new Set()).get(p)).add(s.name);
console.log('--- куски (от 8 граней)');
const list = [];
for (const fs of isl.values()) {
  const ids = fs.flatMap(i => Array.from({ length: L.faces[i].n }, (_, k) => L.faces[i].v[k][0]));
  const b = box(ids);
  if (!inZone(b) || fs.length < 8) continue;
  const tex = [...new Set(fs.map(i => L.faces[i].tex.split('\\').pop().replace(/^rhsusf_|_co\.paa$/g, '')))].slice(0, 3).join(',');
  const names = [...new Set(ids.flatMap(i => [...(ptSel.get(i) || [])]))].filter(n => !/^component/i.test(n)).slice(0, 5).join(' ');
  list.push({ n: fs.length, s: `${String(fs.length).padStart(5)} ${fmt(b)}  [${tex}] ${names}` });
}
list.sort((a, b) => b.n - a.n).slice(0, 70).forEach(r => console.log(r.s));
console.log('всего кусков в зоне', list.length);
