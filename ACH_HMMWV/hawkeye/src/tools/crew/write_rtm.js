// Этап 5: стоячие позы наводчика и заряжающего -> RTM относительно их прокси на площадке, и дамп записанного для проверок.
// node write_rtm.js <образец.rtm RHS> <axes.json> <poses.json> <папка RTM> <дамп.json>
// poses.json — от hk_poses.py: {gunner|loader: {G: {кость: [R, t]}}} в осях орудия, пространство S (замеры с обратным Z).
// Сидят и лежат готовыми позами RHS и ванили, своих файлов для них нет.
'use strict';
const fs = require('fs'), path = require('path');
const AN = path.join(__dirname, '../../../../../ACH_Typhoon/src/tools/anim');
const B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js'));
const [TEMPLATE, AXES, POSES, OUT, DUMP] = process.argv.slice(2);
if (!DUMP) throw new Error('node write_rtm.js <образец.rtm> <axes.json> <poses.json> <папка RTM> <дамп.json>');
const { locals, write } = require(path.join(AN, 'bmtr_write.js')).writer(TEMPLATE);
const crew = JSON.parse(fs.readFileSync(AXES, 'utf8')).crew, poses = JSON.parse(fs.readFileSync(POSES, 'utf8'));
const NAME = { gunner: 'ACH_HMMWV_Hawkeye_Gunner', loader: 'ACH_HMMWV_Hawkeye_Loader' };

fs.mkdirSync(OUT, { recursive: true });
const dump = {};
for (const [who, name] of Object.entries(NAME)) {
  const c = crew[who], a = c.stand_yaw * Math.PI / 180;
  // прокси в S: курс влево положительный = поворот на -yaw вокруг Y
  const P = F.inv({ R: [[Math.cos(a), 0, -Math.sin(a)], [0, 1, 0], [Math.sin(a), 0, Math.cos(a)]], t: [c.stand[0], c.stand[1], -c.stand[2]] });
  const G = Object.fromEntries(Object.entries(poses[who].G).map(([b, [R, t]]) => { const m = F.mul(P, { R, t }); return [b, [m.R, m.t]]; }));
  const l = locals(G), file = path.join(OUT, name + '.rtm');
  write(file, [l, l], [0, 1]);
  const r = B.read(file), back = F.globals(r.names, r.phases[0]);
  dump[who] = Object.fromEntries(Object.entries(back).map(([b, m]) => [b, [m.R, m.t]]));
  let worst = 0;                                             // служебные кости оружия, камеры и лица берутся из образца
  for (const [b, [, t]] of Object.entries(G)) if (dump[who][b] && !/^(weapon|launcher|camera|face_|eye)/.test(b)) worst = Math.max(worst, Math.hypot(...t.map((x, k) => x - dump[who][b][1][k])));
  console.log(name, 'костей', r.names.length, ', расхождение файла с подбором', (worst * 1000).toFixed(1), 'мм');
}
fs.writeFileSync(DUMP, JSON.stringify(dump));
