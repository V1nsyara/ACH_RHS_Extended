// Этап 12: стекло ИЛС и посадка лётчика. node stage12_hud_points.js
// ИЛС стоит по оси самолёта (иначе врут метки), поэтому в рамку его ставит не сдвиг картинки, а посадка:
// лётчик ниже на 3,8 см (ось проходит через середину стекла), ближе к рамке на 4 см (картинка влезает между
// стойками) и правее на 0,9 см. Стекло — относительно глаза так же, как у МиГ-29СМ RHS.
// Замер в игре 2026-12-26 (посадка за штурвал, самолёт на земле), оси игры (x вправо, y вперёд, z вверх):
//   МиГ-29СМ: глаз 0.001 4.4285 0.6382; HUD_top_left -0.07 4.8702 0.7124; HUD_bottom_left z 0.5745
//   значит стекло 0,14 x 0,138 м в 0,442 м перед глазом, верх на 0,074 выше, низ на 0,064 ниже
//   Су-34 с прокси лётчика как в доноре: глаз в осях MLOD (x влево, y вверх, -z вперёд) 0.4045 0.4030 -5.680
// Ставит абсолютные положения: повторный запуск ничего не меняет. После stage1_build.js запускать снова.
'use strict';
const path = require('path');
const M = require(path.join(__dirname, '../../../../_kit/lib/mlod.js'));
const FILE = path.join(__dirname, '../../../addons/ACH_Su34/ACH_Su34.p3d');

const DONOR = { eye: [0.4045, 0.4030, -5.680], proxy: [0.4, -0.17, -5.54] };
const SHIFT = [-0.0094, -0.038, -0.040];
const add = (a, b) => a.map((v, k) => +(v + b[k]).toFixed(4));
const eye = add(DONOR.eye, SHIFT), seat = add(DONOR.proxy, SHIFT);
const POINTS = { 'hud lh': add(eye, [0.07, 0.0744, -0.442]), 'hud ph': add(eye, [-0.07, 0.0744, -0.442]), 'hud ld': add(eye, [0.07, -0.0637, -0.442]) };

const model = M.read(FILE);
const indices = (lod, tag) => [...Array(lod.points.length / 3).keys()].filter((i) => tag.data[i]);
const get = (lod, i) => [0, 1, 2].map((k) => +lod.points[i * 3 + k].toFixed(4));
const set = (lod, i, xyz) => xyz.forEach((v, k) => { lod.points[i * 3 + k] = v; });

const memory = model.lods.find((l) => l.name === 'Memory');
for (const [name, xyz] of Object.entries(POINTS)) {
  const tag = memory.tags.find((t) => t.name.toLowerCase() === name);
  if (!tag) throw new Error('нет точки ' + name);
  const idx = indices(memory, tag);
  if (idx.length !== 1) throw new Error(`${name}: точек ${idx.length}, ожидалась одна`);
  console.log(name, get(memory, idx[0]).join(' '), '->', xyz.join(' '));
  set(memory, idx[0], xyz);
}

// прокси лётчика (pilot.001) во всех LOD: треугольник "начало, вперёд +z, вверх +y"
let seats = 0;
for (const lod of model.lods) {
  for (const tag of lod.tags.filter((t) => /^proxy:.*\\pilot\.001$/i.test(t.name))) {
    const idx = indices(lod, tag);
    if (idx.length !== 3) throw new Error(`${lod.name}: в прокси лётчика точек ${idx.length}`);
    const up = idx.reduce((a, b) => (get(lod, b)[1] > get(lod, a)[1] ? b : a));
    const fwd = idx.filter((i) => i !== up).reduce((a, b) => (get(lod, b)[2] > get(lod, a)[2] ? b : a));
    set(lod, idx.find((i) => i !== up && i !== fwd), seat);
    set(lod, up, add(seat, [0, 2, 0]));
    set(lod, fwd, add(seat, [0, 0, 1]));
    seats++;
  }
}
if (!seats) throw new Error('прокси лётчика не найден');
console.log(`прокси лётчика: ${seats} LOD, начало ${seat.join(' ')}`);
M.write(model, FILE);
