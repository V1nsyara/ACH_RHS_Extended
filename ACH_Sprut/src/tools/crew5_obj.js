// Этап 5: манекены экипажа «Спрута» во всех позах донора, разобранные на части (голова, руки, кисти, торс, ноги) и винтовка.
// node crew5_obj.js <папка с RTM> <выход.obj> <выход.json>
// Объект = "<поза>|<часть>". Начало координат — начало прокси (оно ставится при проверке и в рендере). Лицо манекена — +Z (вперёд).
// Сетка Male.p3d игровая: выход только во временную папку.
'use strict';
const fs = require('fs'), path = require('path');
const P = require('../../../ACH_Stryker/src/tools/pose.js');
const [dir, out, meta] = process.argv.slice(2);
if (!meta) throw new Error('node crew5_obj.js <папка с RTM> <выход.obj> <выход.json>');

// поза: [rtm, кадр, место]. «in» — закрытый люк (RTM состояний донора), «out_t» — высунувшийся с оружием машины (ванильные mbt2 / driver_apcwheeled2_out),
// «out_r» — высунувшийся с личным оружием (RHS: rhs_vehicle_turnout_1 / _sprut_1, у них PrimaryWeapon = Idle_Unarmed)
const POSES = {
  gun_in: ['rhs_sprut_gunner', 0, 'gunner'],
  cmd_in: ['rhs_sprut_commander', 0, 'commander'],
  drv_in: ['T72_driver', 0, 'driver'],
  gun_out_t: ['mbt2_slot2a', 0, 'gunner'],
  gun_out_r: ['bmd4_commander_out', 0, 'gunner'],
  cmd_out_t: ['mbt2_slot2b', 0, 'commander'],
  cmd_out_r: ['2s25_commander_out', 0, 'commander'],
  drv_out: ['driver_apcwheeled2_out', 0, 'driver'],
};
const objs = [], info = { poses: {} };
for (const [name, [rtm, phase, role]] of Object.entries(POSES)) {
  const m = P.mannequin(path.join(dir, rtm + '.rtm'), phase, [0, 0, 0], { weapon: true, parts: true });
  // грань — к части по вершине с наивысшей важностью: head > hand > arm > leg > torso
  const rank = { head: 5, hand: 4, arm: 3, leg: 2, torso: 1 };
  const byPart = {};
  for (const f of m.faces) {
    const p = f.map(i => m.part[i]).sort((a, b) => rank[b] - rank[a])[0];
    (byPart[p] = byPart[p] || []).push(f);
  }
  for (const [p, faces] of Object.entries(byPart)) objs.push({ name: `${name}|${p}`, m: { points: m.points, faces } });
  if (m.weapon && m.weapon.length) objs.push({ name: `${name}|rifle`, m: { points: m.points, faces: m.weapon } });
  const used = [...new Set(m.faces.flat())];
  const r = (k) => [Math.min(...used.map(i => m.points[i][k])), Math.max(...used.map(i => m.points[i][k]))].map(v => +v.toFixed(3));
  info.poses[name] = { rtm, phase, role, frames: m.frames, joints: m.joints, eyes: m.eyes || null, x: r(0), y: r(1), z: r(2), rifle: (m.weapon || []).length, parts: Object.fromEntries(Object.entries(byPart).map(([k, v]) => [k, v.length])) };
  console.log(name.padEnd(10), rtm.padEnd(26), 'кадров', String(m.frames).padStart(3), 'x', r(0).join('..'), 'y', r(1).join('..'), 'z', r(2).join('..'), '| глаза', m.eyes ? m.eyes.map(v => v.toFixed(2)).join('/') : '—', '| винтовка', (m.weapon || []).length);
}
P.writeObj(out, objs);
fs.writeFileSync(meta, JSON.stringify(info, null, 1));
