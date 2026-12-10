// Исправления авторской геометрии по разбору предупреждений vkit (2026-12-04, README «Предупреждения vkit»).
// Шаги сборки (vehicle.json, steps): правят только копии моделей, MLOD в addons не меняются.
// Любой шаг выключается удалением его строки в vehicle.json.
'use strict';
const path = require('path');
const M = require('../../../_kit/lib/mlod.js');
const F = require('../../../_kit/lib/fix.js');

const lod = (model, name) => model.lods.find(l => l.name === name);
const isUral = (file) => /U63095/i.test(path.basename(file));

// K4386, 2С41, БМ-30-Д, ДШКМ: два бруска нижней передней брони под одним именем component20 (так у оригинала MMM).
function splitFrontArmor(file) {
  const model = M.read(file), L = lod(model, 'Fire Geometry');
  if (!L) return [];
  const made = F.splitIslands(L, 'component20');
  if (!made.length) return [];
  M.write(model, file);
  return [`component20 -> component20 + ${made.join(' + ')}`];
}

// Урал: два проёма спереди в Shadow 10110 и щели без площади в обоих теневых объёмах (так у модели lemfy).
function closeUralShadows(file) {
  if (!isUral(file)) return [];
  const model = M.read(file), done = [];
  for (const L of model.lods.filter(l => /^Shadow/.test(l.name))) {
    const r = F.closeHoles(L);
    if (r.faces) done.push(`${L.name}: проёмов ${r.holes}, щелей ${r.tJunctions}`);
  }
  if (done.length) M.write(model, file);
  return done;
}

// Урал: капот и кабина одним невыпуклым телом -> два выпуклых по стыку капота и кабины (z = -2,197).
function splitUralCab(file) {
  if (!isUral(file)) return [];
  const model = M.read(file), done = [];
  for (const [name, body] of [['Geometry', 'component08'], ['Geometry PhysX', 'component02']]) {
    const r = F.splitConvex(lod(model, name), body, 2, -2.197);
    const [before, parts] = r.volumes;
    // объём не должен измениться: разрез только убирает клин, который добавляла выпуклая оболочка
    if (Math.abs(parts[0] + parts[1] - before) > 0.02 * before) throw new Error(`${name}: объём изменился ${before.toFixed(2)} -> ${(parts[0] + parts[1]).toFixed(2)} м³`);
    done.push(`${name}: ${body} -> ${body} + ${r.name} (${before.toFixed(2)} = ${parts.map(v => v.toFixed(2)).join(' + ')} м³)`);
  }
  M.write(model, file);
  return done;
}

module.exports = { splitFrontArmor, closeUralShadows, splitUralCab };
