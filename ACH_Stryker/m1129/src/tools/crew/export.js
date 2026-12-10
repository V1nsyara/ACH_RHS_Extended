// Данные манекена и исходных поз для подбора поз экипажа (poses.py).
// node export.js <папка anims rhsusf_c_stryker> <папка с ванильными vt2idle.rtm, vt2aim.rtm> <выход data.json>
'use strict';
const fs = require('fs'), path = require('path');
const TY = path.join(__dirname, '../../../../../ACH_Typhoon/src');
const M = require(path.join(TY, 'tools/mlod.js'));
const B = require(path.join(TY, 'tools/anim/bmtr.js')), F = require(path.join(TY, 'tools/anim/fk.js')), S = require(path.join(TY, 'tools/anim/skel.js'));

const [rhs, van, out] = process.argv.slice(2);
if (!out) throw new Error('node export.js <anims RHS> <ванильные rtm> <data.json>');

const L = M.read(path.join(TY, 'models/k4386_dshkm/anim/Male.p3d')).lods[0];
const nP = L.points.length / 3;
const REF = {
  m240: ['stryker_m1134_m240_gunner', rhs], tc_in: ['stryker_m1126_tc_in', rhs], tc_in_kia: ['stryker_m1126_tc_in_kia', rhs],
  tc_out: ['stryker_m1126_tc_turnout', rhs], tc_in_tr: ['stryker_m1126_tc_turnin', rhs],
  cmd_in: ['stryker_m1126_gunner_in', rhs], cmd_in_kia: ['stryker_m1126_gunner_in_kia', rhs], drv: ['stryker_m1126_driver_in', rhs],
  vt2idle: ['vt2idle', van], vt2aim: ['vt2aim', van],
};
const refs = {};
for (const [k, [name, dir]] of Object.entries(REF)) {
  const file = path.join(dir, name + '.rtm');
  const r = B.read(file);
  refs[k] = { file: file.replace(/\\/g, '/'), names: r.names.map(n => n.toLowerCase()), times: r.times,
    frames: r.phases.map(ph => { const G = F.globals(r.names, ph); return r.names.map(n => G[n.toLowerCase()]); }) };
}

// кость каждой точки манекена (веса в Male.p3d — по одной кости на точку)
const tags = L.tags.filter(t => !t.name.startsWith('#') && t.data.length >= nP && (S.pivot[t.name.toLowerCase()]));
const bone = new Array(nP).fill(null), prop = new Array(nP).fill(false);
for (const t of tags) {
  const n = t.name.toLowerCase();
  for (let i = 0; i < nP; i++) if (t.data[i]) { if (n === 'weapon' || n === 'launcher') prop[i] = true; else bone[i] = /^(face_|eye)/.test(n) ? 'face' : n; }
}
const skin = L.faces.map(f => f.v.slice(0, f.n).map(v => v[0])).filter(v => v.every(i => bone[i] && bone[i] !== 'face' && bone[i] !== 'camera' && !prop[i]));
// мелкие несвязанные куски — маркеры костей (по 1 и 5 граней) и лица; сами кисти у Male.p3d тоже мелкие куски по 9–11 граней
// (в ACH_Stryker/src/tools/pose.js они выбрасываются вместе с маркерами — здесь остаются)
const up = new Map();
const find = (a) => { while (up.get(a) !== a) { up.set(a, up.get(up.get(a))); a = up.get(a); } return a; };
for (const f of skin) { for (const i of f) if (!up.has(i)) up.set(i, i); for (const i of f.slice(1)) up.set(find(i), find(f[0])); }
const size = new Map(); for (const f of skin) size.set(find(f[0]), (size.get(find(f[0])) || 0) + 1);
const faces = skin.filter(f => { const n = size.get(find(f[0])); return n > 12 || (n >= 8 && f.every(i => /hand(ring)?$/.test(bone[i]))); });
fs.writeFileSync(out, JSON.stringify({ parent: S.parent, pivot: S.pivot, points: Array.from({ length: nP }, (_, i) => M.pt(L, i)), bone, faces, refs }));
console.log('точек', nP, 'граней', faces.length, 'поз', Object.keys(refs).join(' '));
