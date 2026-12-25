// Камера наводчика 2С41 «Дрок» (2026-12-17). Жалоба после теста: при подъёме ствола «появляется полоса, которая закрывает камеру наводки».
// Причина (лучи из камеры на углах 0…85°): точка gunnerview в кости ствола otochlaven, в 16 см от оси подъёма axis_gun и прямо
// в плоскости передней стенки неподвижного кожуха башни (z −0,98 при стенке −0,97). При подъёме камера проходит сквозь кромки окна
// в стенке (15–25°, 50–55°: лист в 2 см перед камерой закрывает весь кадр) и упирается в крышу кожуха (60° — полоса 23 % кадра, 85° — весь).
// Исправление: новая точка ach_gunnerview_fwd — та же, вынесенная вперёд вдоль ствола на FWD (за кожух), в той же кости otochlaven;
// config.cpp: memoryPointGunnerOptics = "ach_gunnerview_fwd". Расчёт: 0…85° с шагом 1° ничего ближе 0,5 м; в кадре только край ствола
// слева (~4 %), на малых углах — фары кабины. Шаг vehicle.json, только копии моделей.
'use strict';
const E = require('../../../_kit/lib/mlod_edit.js');

const FWD = 0.14;   // м вперёд (−Z при нулевом возвышении)
const NAME = 'ach_gunnerview_fwd';

function gunnerView(file) {
  if (!/2S41/i.test(file)) return [];
  const M = E.read(file), mem = M.lods.find(l => l.name === 'Memory');
  const sels = E.selections(mem), find = (n) => sels.find(s => s.name.toLowerCase() === n.toLowerCase());
  const src = find('gunnerview');
  if (!src || find(NAME)) return [];
  const pi = src.pts[0], [x, y, z] = E.pt(mem, pi);
  // кости точки: только otochlaven / otocvez (оси и прочие выделения не копируются)
  const bones = sels.filter(s => /^(otocvez|otochlaven)$/i.test(s.name) && s.pts.includes(pi)).map(s => s.name);
  if (!bones.some(b => /otochlaven/i.test(b))) throw new Error('gunnerview не в кости otochlaven — расчёт выноса недействителен');
  E.appendGeometry(mem, { points: [[x, y, z - FWD]], faces: [], pointSels: Object.fromEntries([NAME, ...bones].map(n => [n, [0]])) });
  E.write(M, file);
  return [`${NAME} (${x.toFixed(3)}, ${y.toFixed(3)}, ${(z - FWD).toFixed(3)}) в ${bones.join(', ')}`];
}

module.exports = { gunnerView };
