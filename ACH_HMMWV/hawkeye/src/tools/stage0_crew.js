// Этап 0: манекены в позах RHS (водитель и командир M1152, расчёт M119) -> OBJ в координатах замеров.
// node stage0_crew.js <задание.json> <выход.obj> <выход.json>
// Задание: [{ "role": "...", "proxy": [x, y, z], "rtm": "путь.rtm", "phase": 0, "yaw": 0 }] — прокси в системе OBJ.
// Манекен и чтение RTM — инструменты ACH_Typhoon; отбор кусков как в avenger/src/tools/crew_obj.js.
'use strict';
const fs = require('fs'), path = require('path');
const TY = path.join(__dirname, '../../../../ACH_Typhoon/src');
const M = require(path.join(TY, 'tools/mlod.js'));
const B = require(path.join(TY, 'tools/anim/bmtr.js')), F = require(path.join(TY, 'tools/anim/fk.js')), S = require(path.join(TY, 'tools/anim/skel.js'));

const [taskFile, outObj, outJson] = process.argv.slice(2);
if (!outJson) throw new Error('node stage0_crew.js <задание.json> <men.obj> <men.json>');
const CREW = JSON.parse(fs.readFileSync(taskFile, 'utf8'));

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
for (const c of CREW) {
  const r = B.read(c.rtm);
  const G = F.globals(r.names, r.phases[c.phase || 0]);
  // поза в MLOD (лицо в -Z) -> система OBJ; yaw — поворот вокруг вертикали, положительный уводит лицо влево (+X)
  const a = (c.yaw || 0) * Math.PI / 180;
  const world = q => [q[0] * Math.cos(a) - q[2] * Math.sin(a) + c.proxy[0], q[1] + c.proxy[1], -q[0] * Math.sin(a) - q[2] * Math.cos(a) + c.proxy[2]];
  const pts = new Map();
  for (const i of used) pts.set(i, world(F.app(G[bone[i]] || G.pelvis, M.pt(L, i))));
  const map = new Map(used.map((i, k) => [i, base + k + 1]));
  lines.push('o man|' + c.role);
  for (const i of used) lines.push('v ' + pts.get(i).map(v => v.toFixed(5)).join(' '));
  for (const f of faces) lines.push('f ' + f.map(i => map.get(i)).join(' '));
  base += used.length;
  const joint = b => world(F.app(G[b], S.pivot[b])).map(v => +v.toFixed(3));
  const all = [...pts.values()];
  const rng = k => [+Math.min(...all.map(p => p[k])).toFixed(3), +Math.max(...all.map(p => p[k])).toFixed(3)];
  info[c.role] = {
    proxy: c.proxy, rtm: path.basename(c.rtm), box: [rng(0), rng(1), rng(2)],
    pelvis: joint('pelvis'), head: joint('head'), lefthand: joint('lefthand'), righthand: joint('righthand'),
  };
}
fs.writeFileSync(outObj, lines.join('\n') + '\n');
fs.writeFileSync(outJson, JSON.stringify(info, null, 1) + '\n');
for (const [k, i] of Object.entries(info)) console.log(k.padEnd(14), 'x', i.box[0].join('…'), 'y', i.box[1].join('…'), 'z', i.box[2].join('…'), 'таз', i.pelvis.join(' '));
