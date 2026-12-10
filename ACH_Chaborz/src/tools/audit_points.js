// Точки выброса гильз ДШКМ (проверка 2026-12-09, AUDIT_2026-12-09.md): оружие RHS ждёт machinegun_eject_pos / _dir.
// Шаг vehicle.json, только копии моделей.
'use strict';
const E = require('../../../_kit/lib/mlod_edit.js');

function effects(file) {
  const M = E.read(file), mem = M.lods.find(l => l.name === 'Memory');
  if (!mem || !/DShKM/i.test(file)) return [];
  const find = (n) => E.selections(mem).find(s => s.name.toLowerCase() === n.toLowerCase());
  const muzzle = find('usti hlavne');
  if (!muzzle || find('machinegun_eject_pos')) return [];
  const pi = muzzle.pts[0], [x, y, z] = E.pt(mem, pi);
  const bones = E.selections(mem).filter(s => /^(otocvez|otochlaven)$/i.test(s.name) && s.pts.includes(pi)).map(s => s.name);
  // казённая часть: ствол в модели смотрит на −Z, затвор примерно на 1,05 м позади дульного среза, гильзы вниз
  for (const [name, p] of [['machinegun_eject_pos', [x, y - 0.06, z + 1.05]], ['machinegun_eject_dir', [x, y - 0.4, z + 1.05]]])
    E.appendGeometry(mem, { points: [p], faces: [], pointSels: Object.fromEntries([name, ...bones].map(n => [n, [0]])) });
  E.write(M, file);
  return ['machinegun_eject_pos/dir'];
}

module.exports = { effects };
