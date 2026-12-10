// Экипаж M1128: прокси и позы RHS в новой компоновке. Пишет manекены для проверок и рендеров.
// node crew.js <папка anims rhsusf_c_stryker> <выход: men_in.obj, men_out.obj> [src/models/interior/crew.json]
// Координаты замеров (X влево, Y вверх, Z вперёд). Прокси в MLOD: (x, y, -z), лицом вперёд.
'use strict';
const fs = require('fs'), path = require('path');
const P = require('./pose.js');
const pivots = require('../models/turret/pivots.json');

// кисти пулемётчика M1127 от прокси (node pose.js ... stryker_m1127_m2_gunner.rtm): прокси = рукоятки M2 минус это
const HANDS = [-1.2965, 1.368, 0.05];
const COMMANDER = pivots.m2_grips.map((v, k) => +(v - HANDS[k]).toFixed(3));
const CREW = [
  { role: 'driver', proxy: [0.438, 1.041, 1.741], bone: '', in: ['driver_in', 0, 'RHS_Stryker_M1126_Driver_in'], out: ['driver_out', 0, 'RHS_Stryker_M1126_Driver_out'] },
  // поза ACH_Stryker_Gunner_In (rtm_gunner.js, 2026-12-04): оператор CROWS RHS с опущенным на 47 мм корпусом и ступнями на полу корзины.
  // Прокси: правое запястье (прокси + −0,263; −0,542; 0,265) в 9 см позади центра рукоятки (0,291; 1,31; −0,72); голова под потолком 1,85
  { role: 'gunner', proxy: [0.545, 1.800, -1.072], bone: 'otocvez', in: ['ACH_Stryker_Gunner_In', 0, 'ACH_Stryker_Gunner_In'], out: ['gunner_turnout', -1, 'ACH_Stryker_Gunner_Out'] },
  // командир: внутри (люк закрыт) — сидит на площадке, поза ACH_Stryker_Cmdr_In (rtm_cmdr.js); снаружи — стоящая поза M2 RHS (2026-12-02)
  { role: 'commander', proxy: COMMANDER, bone: 'cmdr_turret', in: ['ACH_Stryker_Cmdr_In', 0, 'ACH_Stryker_Cmdr_In'], out: ['m1127_m2_gunner', 0, 'ACH_Stryker_Cmdr_Out'] },
];

const [dir, out, json] = process.argv.slice(2);
if (!out) throw new Error('node crew.js <anims> <выход> [crew.json]');
const info = {};
for (const state of ['in', 'out']) {
  P.writeObj(path.join(out, `men_${state}.obj`), CREW.map(c => {
    const [rtm, phase, action] = c[state];
    const own = rtm.startsWith('ACH_');
    const file = rtm.startsWith('m') ? rtm : 'm1126_' + rtm;
    const m = P.mannequin(own ? path.join(__dirname, '../../addons/ACH_Stryker/anim', rtm + '.rtm') : path.join(dir, `stryker_${file}.rtm`), phase, c.proxy);
    info[c.role] = info[c.role] || { proxy: c.proxy, proxyMlod: [c.proxy[0], c.proxy[1], +(-c.proxy[2]).toFixed(3)], bone: c.bone };
    info[c.role][state] = { action, rtm: `stryker_${file}.rtm`, frame: phase,
      ...Object.fromEntries(['head', 'pelvis', 'lefthand', 'righthand', 'lefttoe'].map(k => [k, m.joints[k].map(v => +v.toFixed(3))])) };
    return { name: c.role, m };
  }));
}
if (json) fs.writeFileSync(json, JSON.stringify(info, null, 1) + '\n');
for (const [r, i] of Object.entries(info)) console.log(r.padEnd(10), 'прокси', i.proxy.join(' '), '| голова', i.in.head.join(' '), '/', i.out.head.join(' '));
