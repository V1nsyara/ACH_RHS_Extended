// Копия модели без деталей, которые не должны ограничивать углы орудия, — для blender/stage0_measure.py.
// node clearance_copy.js <корпус.p3d> <выход.p3d> [регулярное выражение по выделениям]
// По умолчанию убираются антенны (гнутся) и диффузор выхлопа (в конфиге скрыт переключателем RHS).
'use strict';
const M = require('../../../ACH_Typhoon/src/tools/mlod.js');
const G = require('./mlod_mesh.js');
const [IN, OUT, pattern = '^(antenna_|acc_exhaustdiffuser)'] = process.argv.slice(2);
const re = new RegExp(pattern, 'i');
const m = M.read(IN);
const lods = m.lods.map(L => {
  if (L.name !== 'res 1') return L;
  const E = G.fromLod(L);
  const n = E.faces.length;
  E.faces = E.faces.filter(f => !f.v.every(c => Object.keys(E.points[c.i].w).some(k => re.test(k))));
  console.log('убрано граней', n - E.faces.length);
  return G.toLod(E);
});
M.write({ version: m.version, lods, tail: m.tail }, OUT);
