// Шаг сборки vkit (vehicle.json, steps): точки узла HitTurret_Cmdr M1128 — внутрь его тела Fire Geometry (щит M2).
// Этап 6 поставил облако в 0,9 м за щитом: пуля по щиту узел не повреждала (справочник BIKI 10.1, 10.3).
// Правит только копию модели в песочнице; MLOD в addons не меняется. То же облако теперь в stage6_build.js,
// поэтому на модели, пересобранной этапом 6, шаг ничего не делает.
'use strict';
const path = require('path');
const kit = path.resolve(__dirname, '..', '..', '..', '_kit', 'lib');
const M = require(path.join(kit, 'mlod.js'));

const MODEL = 'ACH_Stryker_M1128_M2.p3d';
// тело 'shield' из stage6_build.js в координатах MLOD (z = −Z замеров)
const BOX = [[-0.99, -0.48], [2.12, 2.58], [-0.17, -0.11]];
const GRID = [];
for (const x of [-0.845, -0.615]) for (const y of [2.255, 2.445]) GRID.push([x, y, -0.14]);

function move(file) {
  if (path.basename(file) !== MODEL) return [];
  const m = M.read(file);
  const L = m.lods.find(l => l.name === 'HitPoints');
  const sel = L && M.selections(L).find(s => s.name.toLowerCase() === 'hit_cmdr_turret');
  if (!sel) throw new Error('нет выделения hit_cmdr_turret в HitPoints');
  const outside = sel.pts.some(i => M.pt(L, i).some((v, a) => v < BOX[a][0] - 1e-3 || v > BOX[a][1] + 1e-3));
  if (!outside) return [];
  if (sel.pts.length !== GRID.length) throw new Error(`в hit_cmdr_turret ${sel.pts.length} точек, ожидалось ${GRID.length}`);
  // выделения (hit_cmdr_turret, cmdr_turret) привязаны к номерам точек и не меняются
  sel.pts.forEach((i, k) => { L.points.set(GRID[k], i * 3); });
  M.write(m, file);
  return [`hit_cmdr_turret: ${sel.pts.length} точки в щит`];
}

module.exports = { move };
