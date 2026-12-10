// Этап 8 (2026-12-09, решения пользователя: «решётки разбей на 4 зоны», затем «башню тоже раздели на левую и правую»).
// Экраны и решётки делятся на 5 зон урона: нос, левый борт, правый борт, башня слева, башня справа. Кормы у «Спрута-СДМ» нет:
// две маленькие пластины у задних концов бортовых экранов отходят к своим бортам.
// Зачем: ACE Vehicle Damage считает решётку одноразовой (первый кумулятивный выстрел ломает зону, следующий проходит);
// при одной зоне на корпус один РПГ снимал защиту со всего корпуса.
// Делает (MLOD; повторный запуск ничего не меняет):
//   Fire Geometry — выделения ach_slat_front / _left / _right (тела из ach_armor) и ach_slat_turret_left / _right (тела из ach_armor_turret):
//     armorComponent зон в config.cpp;
//   HitPoints — по точке в центре каждого тела зоны, выделение с тем же именем (name зоны, как у решёток RHS: name = armorComponent)
//     и кость ach_armor / ach_armor_turret (точки ездят с башней и прячутся вместе с бронёй).
// Делёж: корпус — центр тела z < −3,0 (нос −Z) — нос, иначе x > 0 (лево +X) — левый борт, x < 0 — правый; башня — по знаку x.
// Модель уже с зонами (в том числе прежними 4) скрипт не трогает: вернуть её из _backup_stage8_pano и запустить снова.
// node src/tools/stage8_slat_zones.js <ACH_Sprut_SDM.p3d>
'use strict';
const path = require('path');
const M = require(path.resolve(__dirname, '..', '..', '..', '_kit', 'lib', 'mlod_edit.js'));

const NOSE_Z = -3.0;
const ZONES = ['ach_slat_front', 'ach_slat_left', 'ach_slat_right', 'ach_slat_turret_left', 'ach_slat_turret_right'];

function zoneOf(bone, c) {
  if (bone === 'ach_armor_turret') return c[0] > 0 ? 'ach_slat_turret_left' : 'ach_slat_turret_right';
  if (c[2] < NOSE_Z) return 'ach_slat_front';
  return c[0] > 0 ? 'ach_slat_left' : 'ach_slat_right';
}

function fix(file) {
  const m = M.read(file);
  const fg = m.lods.find(l => l.name === 'Fire Geometry');
  const hp = m.lods.find(l => l.name === 'HitPoints');
  const S = M.selections(fg);
  if (ZONES.every(z => S.find(s => s.name === z))) return [];
  if (S.some(s => s.name.startsWith('ach_slat_'))) throw new Error('зоны есть частично — сначала вернуть модель из копии');

  const comps = S.filter(s => /^component\d+$/i.test(s.name) && s.pts.length);
  const zonePts = Object.fromEntries(ZONES.map(z => [z, []]));
  const centers = Object.fromEntries(ZONES.map(z => [z, []]));
  for (const bone of ['ach_armor', 'ach_armor_turret']) {
    const own = new Set(S.find(s => s.name === bone).pts);
    for (const c of comps.filter(s => s.pts.every(p => own.has(p)))) {
      const P = c.pts.map(p => M.pt(fg, p));
      const mid = [0, 1, 2].map(k => (Math.min(...P.map(p => p[k])) + Math.max(...P.map(p => p[k]))) / 2);
      const z = zoneOf(bone, mid);
      zonePts[z].push(...c.pts);
      centers[z].push(mid);
    }
  }
  for (const z of ZONES) if (!zonePts[z].length) throw new Error('пустая зона ' + z);
  for (const z of ZONES) M.setSelectionPoints(fg, z, zonePts[z]);

  const pts = [], sels = {};
  for (const z of ZONES) {
    const bone = z.startsWith('ach_slat_turret') ? 'ach_armor_turret' : 'ach_armor';
    for (const c of centers[z]) {
      const i = pts.push(c) - 1;
      (sels[z] = sels[z] || []).push(i);
      (sels[bone] = sels[bone] || []).push(i);
    }
  }
  M.appendGeometry(hp, { points: pts, faces: [], pointSels: sels });
  M.write(m, file);
  return ZONES.map(z => `${z}: тел ${centers[z].length}, точек Fire Geometry ${zonePts[z].length}, точек HitPoints ${centers[z].length}`);
}

if (require.main === module) {
  const r = fix(process.argv[2]);
  console.log(r.length ? r.join('\n') : 'уже сделано, без изменений');
}
module.exports = { fix };
