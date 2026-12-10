// Связные куски LOD'а, задевающие объём проёма: грани, габариты, замкнутость, общие выделения.
// node islands.js <model.p3d> <LOD> [x y0 y1 z0 z1]
'use strict';
const path = require('path');
const M_ = require('../../../../ACH_Typhoon/src/tools/mlod.js');
const [file, lodName, ...a] = process.argv.slice(2);
const [X, Y0, Y1, Z0, Z1] = a.length ? a.map(Number) : [0.84, 0.82, 2.3, -3.05, -1.21];
const L = M_.read(file).lods.find(l => l.name === lodName);
const P = (i) => { const p = M_.pt(L, i); return [p[0], p[1], -p[2]]; };
const key = (i) => M_.pt(L, i).map(x => Math.round(x * 1e4)).join(',');
const parent = new Map();
const find = (k) => { while (parent.get(k) !== k) { parent.set(k, parent.get(parent.get(k))); k = parent.get(k); } return k; };
for (const f of L.faces) {
  const ks = Array.from({ length: f.n }, (_, k) => key(f.v[k][0]));
  for (const k of ks) if (!parent.has(k)) parent.set(k, k);
  for (const k of ks.slice(1)) parent.set(find(k), find(ks[0]));
}
const isl = new Map();
L.faces.forEach((f, i) => { const r = find(key(f.v[0][0])); (isl.get(r) || isl.set(r, []).get(r)).push(i); });
const sels = M_.selections(L);
const rows = [];
for (const fs of isl.values()) {
  const ids = [...new Set(fs.flatMap(i => Array.from({ length: L.faces[i].n }, (_, k) => L.faces[i].v[k][0])))];
  const b = [0, 1, 2].map(k => ids.reduce((r, i) => { const v = P(i)[k]; return [Math.min(r[0], v), Math.max(r[1], v)]; }, [1e9, -1e9]));
  if (!(b[0][0] < X && b[0][1] > -X && b[1][0] < Y1 && b[1][1] > Y0 && b[2][0] < Z1 && b[2][1] > Z0)) continue;
  const e = new Map();
  for (const i of fs) { const f = L.faces[i]; for (let k = 0; k < f.n; k++) { const p = key(f.v[k][0]), q = key(f.v[(k + 1) % f.n][0]); if (p === q) continue; const id = p < q ? p + '|' + q : q + '|' + p; e.set(id, (e.get(id) || 0) + (p < q ? 1 : -1)); } }
  const open = [...e.values()].filter(v => v).length;
  const set = new Set(ids);
  const names = sels.filter(s => !/^component|^proxy:/i.test(s.name) && ids.every(i => s.pts.includes(i))).map(s => s.name);
  const tex = [...new Set(fs.map(i => path.win32.basename(L.faces[i].tex || '-')))].slice(0, 2).join(',');
  rows.push([fs.length, ['x', 'y', 'z'].map((n, k) => `${n} ${b[k][0].toFixed(2)}..${b[k][1].toFixed(2)}`).join(' ') + ` open=${open} [${tex}] ${names.slice(0, 4).join(' ')}`]);
}
rows.sort((p, q) => q[0] - p[0]).slice(0, Number(process.env.N) || 40).forEach(r => console.log(String(r[0]).padStart(5), r[1]));
console.log('кусков', rows.length);
