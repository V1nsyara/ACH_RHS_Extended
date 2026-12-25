// Этап 6: выгрузка LOD'ов собранного MLOD (или декомпилированного ODOL) для рендеров.
// node stage6_dump.js <модель.p3d> <выход.json>
// lods[имя] = { v (координаты замеров: z вперёд), groups: { имя: [[i,..]] }, points: { выделение: [[x,y,z]] }, faces }.
// Группа грани: прокси — "proxy"; в геометрии — componentNN; в видимых LOD'ах и тенях — кость башни или "hull".
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const [FILE, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_dump.js <p3d> <out.json>');
// от самой глубокой к верхней: грань идёт в первую, чьё выделение её содержит
const BONES = [...Array.from({ length: 8 }, (_, i) => 'av_stg' + (i + 1)), 'zasleh', 'otochlaven', 'aerial_1', 'aerial_2', 'otocvez'];
const model = M.read(FILE), out = { lods: {} };
for (const L of model.lods) {
  const sels = M.selections(L);
  const group = new Array(L.faces.length).fill('hull');
  const geometry = /Geometry/.test(L.name);
  for (const name of geometry ? sels.map(s => s.name).filter(n => /^component\d+$/i.test(n)) : BONES) {
    const s = sels.find(x => x.name.toLowerCase() === name.toLowerCase());
    if (s) for (const f of s.faces) if (group[f] === 'hull') group[f] = name.toLowerCase();
  }
  if (geometry) for (const s of sels) if (/^(otocvez|otochlaven)$/.test(s.name)) for (const f of s.faces) group[f] = 't_' + group[f];   // тела башни
  for (const s of sels) if (s.name.startsWith('proxy:')) for (const f of s.faces) group[f] = 'proxy';
  const groups = {};
  L.faces.forEach((f, i) => (groups[group[i]] = groups[group[i]] || []).push(f.v.slice(0, f.n).map(v => v[0])));
  const v = [];
  for (let i = 0; i < L.points.length / 3; i++) v.push([L.points[i * 3], L.points[i * 3 + 1], -L.points[i * 3 + 2]]);
  const points = {};
  if (/^(Memory|HitPoints)$/.test(L.name)) for (const s of sels) points[s.name] = s.pts.map(i => v[i]);
  out.lods[L.name] = { v, groups, points, faces: L.faces.length };
}
fs.writeFileSync(OUT, JSON.stringify(out));
console.log('выгружено LOD:', Object.keys(out.lods).length, OUT);
