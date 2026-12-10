// Недостающие точки и плафоны (проверка 2026-12-09, AUDIT_2026-12-09.md). Шаги vehicle.json, только копии моделей.
//  exhaust  — K-4386, БМ-30-Д, ДШКМ, 2С41: конфиг (унаследованные Exhausts) ждёт exhaust_pos / exhaust_dir, их не было.
//             Трубы в модели нет: точка поставлена как у К-53949 — справа за передним колесом, под кромкой борта.
//  effects  — точки эффектов оружия RHS: ДШКМ — выброс гильз, 2А72 — вторая пара дульного эффекта.
//  reverse  — плафоны заднего хода: выделения reverse_light в видимых LOD'ах не было, фонарь не светился.
'use strict';
const E = require('../../../_kit/lib/mlod_edit.js');

const lower = (s) => s.toLowerCase();
const find = (L, n) => E.selections(L).find(s => lower(s.name) === lower(n));
const memory = (M) => M.lods.find(l => l.name === 'Memory');
// кости, на которых висит точка (только они: оси и прочие выделения точек не копируются)
const bonesAt = (L, pi) => E.selections(L).filter(s => /^(otocvez|otochlaven|recoil)$/i.test(s.name) && s.pts.includes(pi)).map(s => s.name);
function addPoint(L, name, p, bones) {
  E.appendGeometry(L, { points: [p], faces: [], pointSels: Object.fromEntries([name, ...bones].map(n => [n, [0]])) });
}

function exhaust(file) {
  const M = E.read(file), mem = memory(M);
  // есть свои точки (К-53949 — exhaust_pos, Урал — exhaust), колёса и прочее без дыма двигателя — не трогать
  if (!mem || find(mem, 'exhaust_pos') || find(mem, 'exhaust') || !find(mem, 'engine_smoke')) return [];
  addPoint(mem, 'exhaust_pos', [-1.05, 0.55, -1.75], []);
  addPoint(mem, 'exhaust_dir', [-1.65, 0.40, -1.75], []);
  E.write(M, file);
  return ['exhaust_pos, exhaust_dir'];
}

function effects(file) {
  const M = E.read(file), mem = memory(M);
  if (!mem) return [];
  const added = [];
  const muzzle = find(mem, 'usti hlavne');
  if (/DShKM/i.test(file) && muzzle && !find(mem, 'machinegun_eject_pos')) {
    // казённая часть ДШКМ: на 1,07 м позади дульного среза, гильзы вниз
    const [x, y, z] = E.pt(mem, muzzle.pts[0]), bones = bonesAt(mem, muzzle.pts[0]);
    addPoint(mem, 'machinegun_eject_pos', [x - 0.08, y - 0.05, z + 1.07], bones);
    addPoint(mem, 'machinegun_eject_dir', [x - 0.08, y - 0.42, z + 1.07], bones);
    added.push('machinegun_eject_pos/dir');
  }
  const end = find(mem, 'gun_end');
  if (/BM30D/i.test(file) && muzzle && end && !find(mem, 'usti hlavne3')) {
    const bones = bonesAt(mem, muzzle.pts[0]);
    addPoint(mem, 'Usti hlavne3', E.pt(mem, muzzle.pts[0]), bones);
    addPoint(mem, 'Konec hlavne3', E.pt(mem, end.pts[0]), bones);
    added.push('Usti/Konec hlavne3');
  }
  if (added.length) E.write(M, file);
  return added;
}

// две светящиеся накладки поверх задних фонарей, в кости reverse_light (model.cfg прячет их вне задней передачи)
function reverse(file) {
  const M = E.read(file), mem = memory(M);
  const lamps = mem ? ['reverse_light_1_pos', 'reverse_light_2_pos'].map(n => find(mem, n)) : [];
  if (lamps.some(x => !x)) return [];
  const done = [];
  for (const L of M.lods.filter(l => /^(res |View )/.test(l.name))) {
    if (find(L, 'reverse_light')?.faces.length) continue;
    const tail = find(L, 'zadni svetlo'), glow = find(L, 'l svetlo');
    if (!tail?.faces.length || !glow) continue;
    const flare = glow.faces.map(i => L.faces[i]).find(f => /flare/i.test(f.tex));
    if (!flare) continue;
    // обход вершин берётся у грани самого фонаря (она смотрит назад, +Z)
    const ref = L.faces[tail.faces[0]], P = [0, 1, 2].map(k => E.pt(L, ref.v[k][0]));
    const turn = Math.sign((P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0]));
    const z = Math.max(...tail.pts.map(i => E.pt(L, i)[2])) + 0.006;
    for (const lamp of lamps) {
      const [x, y] = E.pt(mem, lamp.pts[0]), h = 0.055;
      let q = [[x - h, y - h], [x + h, y - h], [x + h, y + h], [x - h, y + h]];   // против часовой в плоскости XY
      if (turn < 0) q = q.reverse();
      const n = [0, 0, -1];   // хранимые нормали MLOD смотрят внутрь
      E.appendGeometry(L, {
        points: q.map(([px, py]) => [px, py, z]),
        faces: [{ v: [0, 1, 2, 3], uv: [[0.35, 0.65], [0.65, 0.65], [0.65, 0.35], [0.35, 0.35]], n: [n, n, n, n], tex: flare.tex, mat: flare.mat, sels: ['reverse_light'] }],
      });
    }
    done.push(L.name);
  }
  if (done.length) E.write(M, file);
  return done;
}

module.exports = { exhaust, effects, reverse };
