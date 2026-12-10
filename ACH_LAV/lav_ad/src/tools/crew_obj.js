// Манекены экипажа LAV-AD в координатах замеров на прокси из models/turret/axes.json.
// node crew_obj.js <axes.json> <папка с Vehicle_TurnOut_2idle.rtm и _2aim.rtm> <выход.obj>
// Ванильные RTM достать во временную папку:
//   hemtt utils pbo extract "<Arma 3>/Heli/Addons/cargoposes_f_heli.pbo" "anim\Vehicle_TurnOut_2idle.rtm" <tmp>/a3/Vehicle_TurnOut_2idle.rtm
// Объект = "<поза>|<место>". Сетка Male.p3d игровая, поэтому выход — только во временную папку.
'use strict';
const fs = require('fs'), path = require('path');
const P = require('../../../../ACH_Stryker/src/tools/pose.js');
const [axesFile, a3, out] = process.argv.slice(2);
const axes = JSON.parse(fs.readFileSync(axesFile, 'utf8'));
const own = path.join(__dirname, '../../../addons/ACH_LAV/anim');
const poses = {
  in: path.join(own, 'ACH_LAV_lav25_commanderin.rtm'),
  idle: path.join(a3, 'Vehicle_TurnOut_2idle.rtm'),
  aim: path.join(a3, 'Vehicle_TurnOut_2aim.rtm'),
};
const objs = [];
for (const [pose, file] of Object.entries(poses))
  for (const [role, p] of Object.entries(pose === 'in' ? axes.proxy : axes.proxy_out)) {
    const m = P.mannequin(file, 0, p);
    const used = [...new Set(m.faces.flat())];
    const r = (k) => [Math.min(...used.map(i => m.points[i][k])), Math.max(...used.map(i => m.points[i][k]))].map(v => v.toFixed(3)).join('..');
    console.log(pose.padEnd(5), role.padEnd(10), 'x', r(0), 'y', r(1), 'z', r(2), '| голова', m.joints.head.map(v => v.toFixed(3)).join(' '));
    objs.push({ name: pose + '|' + role, m });
  }
P.writeObj(out, objs);
