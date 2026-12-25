// Этап 5: манекены экипажа Avenger в позах RHS -> OBJ в координатах замеров (X влево, Y вверх, Z вперёд).
// node crew_obj.js <anims rhsusf_hmmwv> <anims rhsusf_c_stryker> <models/turret/axes.json> <выход.obj> <выход.json>
// Объект = «man|<роль>[_kia]». Кисти сохраняются (ACH_Stryker/src/tools/pose.js выбрасывает их вместе с маркерами).
'use strict';
const fs = require('fs'), path = require('path');
const TY = path.join(__dirname, '../../../../ACH_Typhoon/src');
const M = require(path.join(TY, 'tools/mlod.js'));
const B = require(path.join(TY, 'tools/anim/bmtr.js')), F = require(path.join(TY, 'tools/anim/fk.js')), S = require(path.join(TY, 'tools/anim/skel.js'));

const [hmmwv, stryker, axesFile, outObj, outJson] = process.argv.slice(2);
if (!outJson) throw new Error('node crew_obj.js <anims hmmwv> <anims stryker> <axes.json> <men.obj> <men.json>');
const axes = JSON.parse(fs.readFileSync(axesFile, 'utf8'));

// водитель и командир: прокси RHS M1097A2 (driver.001, cargo01.001); командир сдвинут на 8 см вперёд (hull_build.js,
// COMMANDER_SHIFT), иначе спина в задней стенке кабины; tilt — наклон прокси назад, градусы
const CREW = [
  { role: 'driver', proxy: [0.707, 0.842, 0.185], tilt: 2.7, state: 'RHS_HMMWV_Driver', rtm: [hmmwv, 'HMWVW_Driver'], kia: [hmmwv, 'HMWVW_KIA_Driver'] },
  { role: 'commander', proxy: [-0.721, 0.788, 0.183], tilt: 2.3, state: 'RHS_HMMWV_Cargo', rtm: [hmmwv, 'HMWVW_Cargo'], kia: [hmmwv, 'HMWVW_KIA_Cargo'] },
  { role: 'gunner', proxy: axes.gunner_proxy, tilt: 0, state: 'RHS_Stryker_M1126_Gunner_in', rtm: [stryker, 'stryker_m1126_gunner_in'], kia: [stryker, 'stryker_m1126_tc_in_kia'] },
];

const L = M.read(path.join(TY, 'models/k4386_dshkm/anim/Male.p3d')).lods[0];
const nP = L.points.length / 3;
const tags = L.tags.filter(t => !t.name.startsWith('#') && t.data.length >= nP && S.pivot[t.name.toLowerCase()]);
const bone = new Array(nP).fill(null), prop = new Array(nP).fill(false);
for (const t of tags) {
  const n = t.name.toLowerCase();
  for (let i = 0; i < nP; i++) if (t.data[i]) { if (n === 'weapon' || n === 'launcher') prop[i] = true; else bone[i] = /^(face_|eye)/.test(n) ? 'face' : n; }
}
const skin = L.faces.map(f => f.v.slice(0, f.n).map(v => v[0])).filter(v => v.every(i => bone[i] && bone[i] !== 'face' && bone[i] !== 'camera' && !prop[i]));
const up = new Map();
const find = (a) => { while (up.get(a) !== a) { up.set(a, up.get(up.get(a))); a = up.get(a); } return a; };
for (const f of skin) { for (const i of f) if (!up.has(i)) up.set(i, i); for (const i of f.slice(1)) up.set(find(i), find(f[0])); }
const size = new Map(); for (const f of skin) size.set(find(f[0]), (size.get(find(f[0])) || 0) + 1);
const faces = skin.filter(f => { const n = size.get(find(f[0])); return n > 12 || (n >= 8 && f.every(i => /hand(ring)?$/.test(bone[i]))); });
const used = [...new Set(faces.flat())].sort((a, b) => a - b);

const lines = [], info = {};
let base = 0;
function emit(c, key, [dir, name]) {
  const r = B.read(path.join(dir, name + '.rtm'));
  const G = F.globals(r.names, r.phases[0]);
  const a = c.tilt * Math.PI / 180;
  // поза в MLOD (лицо в -Z) -> замеры; прокси наклонён назад вокруг своей поперечной оси
  const world = (q) => {
    const y = q[1], z = -q[2];
    return [q[0] + c.proxy[0], y * Math.cos(a) + z * Math.sin(a) + c.proxy[1], z * Math.cos(a) - y * Math.sin(a) + c.proxy[2]];
  };
  const pts = new Map();
  for (const i of used) {
    const p = M.pt(L, i);
    const t = G[bone[i]] || G.pelvis;
    pts.set(i, world(F.app(t, p)));
  }
  const map = new Map(used.map((i, k) => [i, base + k + 1]));
  lines.push('o man|' + key);
  for (const i of used) lines.push('v ' + pts.get(i).map(v => v.toFixed(5)).join(' '));
  for (const f of faces) lines.push('f ' + f.map(i => map.get(i)).join(' '));
  base += used.length;
  const joint = (b) => world(F.app(G[b], S.pivot[b])).map(v => +v.toFixed(3));
  const ys = [...pts.values()].map(p => p[1]);
  const feet = used.filter(i => /foot|toe/.test(bone[i])).map(i => pts.get(i)[1]);
  info[key] = {
    proxy: c.proxy, state: c.state, rtm: name + '.rtm', top: +Math.max(...ys).toFixed(3), sole: +Math.min(...feet).toFixed(3),
    pelvis: joint('pelvis'), head: joint('head'), lefthand: joint('lefthand'), righthand: joint('righthand'),
    // глаза: та же точка в позе привязки, что в m1129/src/tools/crew/rig.py
    eye: world(F.app(G.head, [-0.032, 0.742, -0.085])).map(v => +v.toFixed(3)),
  };
}
for (const c of CREW) { emit(c, c.role, c.rtm); emit(c, c.role + '_kia', c.kia); }
fs.writeFileSync(outObj, lines.join('\n') + '\n');
fs.writeFileSync(outJson, JSON.stringify(info, null, 1) + '\n');
for (const [k, i] of Object.entries(info)) console.log(k.padEnd(14), 'верх', i.top, 'ступни', i.sole, 'таз', i.pelvis.join(' '), 'глаза', i.eye.join(' '));
