// Этап 5: манекены экипажа LAV-AD с винтовкой, оба кадра сидячей позы и поза смерти.
// node crew5_obj.js <axes.json> <папка с Vehicle_TurnOut_2idle.rtm и _2aim.rtm> <выход.obj> <выход.json>
// Объект = "<поза>|<место>|<body|rifle>". Прокси здесь не применяется: поза записана вокруг начала прокси,
// проверка и рендер ставят её сами (так перебираются положения прокси). Сетка Male.p3d игровая — выход только во временную папку.
'use strict';
const fs = require('fs'), path = require('path');
const P = require('../../../../ACH_Stryker/src/tools/pose.js');
const [axesFile, a3, out, meta] = process.argv.slice(2);
const own = path.join(__dirname, '../../../addons/ACH_LAV/anim');
const poses = {
  in: [path.join(own, 'ACH_LAV_lav25_commanderin.rtm'), 0],
  in1: [path.join(own, 'ACH_LAV_lav25_commanderin.rtm'), 1],       // второй кадр: стоя; что показывает игра — неизвестно
  kia: [path.join(own, 'ACH_LAV_stryker_cargo01_kia.rtm'), 0],     // смерть из ACH_LAV_CommanderIn
  idle: [path.join(a3, 'Vehicle_TurnOut_2idle.rtm'), 0],
  aim: [path.join(a3, 'Vehicle_TurnOut_2aim.rtm'), 0],
};
const objs = [], info = { axes: JSON.parse(fs.readFileSync(axesFile, 'utf8')), poses: {} };
for (const [name, [file, phase]] of Object.entries(poses)) {
  const m = P.mannequin(file, phase, [0, 0, 0], { weapon: name === 'idle' || name === 'aim' });
  info.poses[name] = { joints: m.joints, frames: m.frames };
  objs.push({ name: name + '|body', m });
  if (m.weapon) objs.push({ name: name + '|rifle', m: { points: m.points, faces: m.weapon } });
  const used = [...new Set(m.faces.flat())];
  const r = (k) => [Math.min(...used.map(i => m.points[i][k])), Math.max(...used.map(i => m.points[i][k]))].map(v => v.toFixed(3)).join('..');
  console.log(name.padEnd(5), 'кадров', m.frames, 'x', r(0), 'y', r(1), 'z', r(2));
  if (m.weapon) {
    const w = [...new Set(m.weapon.flat())];
    const q = (k) => [Math.min(...w.map(i => m.points[i][k])), Math.max(...w.map(i => m.points[i][k]))].map(v => v.toFixed(3)).join('..');
    console.log('      винтовка граней', m.weapon.length, 'x', q(0), 'y', q(1), 'z', q(2), '| кисти', m.joints.lefthand.map(v => v.toFixed(2)).join('/'), m.joints.righthand.map(v => v.toFixed(2)).join('/'));
  }
}
P.writeObj(out, objs);
fs.writeFileSync(meta, JSON.stringify(info, null, 1));
