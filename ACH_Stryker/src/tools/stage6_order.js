// Этап 6, шаг «порядок граней» (2026-12-02): переставляет грани видимых LOD'ов (res 1–3, View Gunner, View Pilot, View Cargo)
// в порядок материалов модели RHS. Без этого окна водителя в игре чёрные (мир за стёклами не виден): подробности — face_order.js и wiki-src.md.
// node stage6_order.js <наша модель MLOD (на месте)> <MLOD RHS (Dep3d)>
'use strict';
const M = require('../../../ACH_Typhoon/src/tools/mlod.js');
const { reorderLike } = require('./face_order.js');
const [file, rhs] = process.argv.slice(2);
if (!rhs) throw new Error('node stage6_order.js <модель.p3d> <rhsusf_m1126_m2.p3d>');
const VIS = /^(res [123]|View Gunner|View Pilot|View Cargo)$/;
const ours = M.read(file), r = new Map(M.read(rhs).lods.map(l => [l.name, l]));
const lods = ours.lods.map(L => {
  if (!VIS.test(L.name)) return L;
  if (!r.has(L.name)) throw new Error('у RHS нет LOD ' + L.name);
  const n = reorderLike(L, r.get(L.name));
  console.log('порядок граней как у RHS:', L.name.padEnd(12), L.faces.length, 'граней');
  return n;
});
M.write({ version: ours.version, lods, tail: ours.tail }, file);
