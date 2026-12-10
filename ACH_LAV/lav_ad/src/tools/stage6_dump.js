// Этап 6: выгрузка LOD'ов собранного MLOD (или декомпилированного ODOL) для рендеров и проверок.
// node stage6_dump.js <модель.p3d> <выход.json>
// В JSON: lods[имя] = { v: [[x,y,z]] (координаты замеров: z вперёд), groups: { имя: [[i,i,i,...]] }, points: { выделение: [[x,y,z]] } }.
// Группа грани: прокси — "proxy"; в геометрии — componentNN; в видимых LOD'ах и тенях — самая глубокая кость башни или "hull".
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const [FILE, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_dump.js <p3d> <out.json>');
// от самой глубокой к верхней: грань идёт в первую, чей выделение её содержит
const BONES = ['ad_stg1', 'ad_stg2', 'ad_stg3', 'ad_stg4', 'ad_stg5', 'ad_stg6', 'ad_stg7', 'ad_stg8',
  ...Array.from({ length: 19 }, (_, i) => 'ad_rkt' + (i + 1)), 'ad_rod', 'ad_barrels', 'ad_link', 'otochlaven', 'hatch_gunner', 'hatch_commander',
  'aerial_1', 'aerial_2', 'aerial_3', 'otocvez'];
const model = M.read(FILE), out = { lods: {} };
for (const L of model.lods) {
  const sels = M.selections(L);
  const faceGroup = new Array(L.faces.length).fill('hull');
  const geometry = /Geometry/.test(L.name);
  for (const name of geometry ? sels.map(s => s.name).filter(n => /^component\d+$/i.test(n)) : BONES) {
    const s = sels.find(x => x.name.toLowerCase() === name.toLowerCase());
    if (s) for (const f of s.faces) if (faceGroup[f] === 'hull' || geometry) faceGroup[f] = name.toLowerCase();
  }
  for (const s of sels) if (s.name.startsWith('proxy:')) for (const f of s.faces) faceGroup[f] = 'proxy';
  const groups = {};
  L.faces.forEach((f, i) => {
    const idx = f.v.slice(0, f.n).map(v => v[0]);
    (groups[faceGroup[i]] = groups[faceGroup[i]] || []).push(idx);
  });
  const v = [];
  for (let i = 0; i < L.points.length / 3; i++) v.push([L.points[i * 3], L.points[i * 3 + 1], -L.points[i * 3 + 2]]);
  const points = {};
  if (/^(Memory|HitPoints)$/.test(L.name)) for (const s of sels) points[s.name] = s.pts.map(i => v[i]);
  out.lods[L.name] = { v, groups, points, faces: L.faces.length };
}
fs.writeFileSync(OUT, JSON.stringify(out));
console.log('выгружено LOD:', Object.keys(out.lods).length, OUT);
