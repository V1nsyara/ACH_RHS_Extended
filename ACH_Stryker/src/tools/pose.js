// Манекен в позе из RTM, в координатах замеров (X влево, Y вверх, Z вперёд).
// Как модуль: mannequin(rtm, phase, proxy) -> { points, faces, joints }.
// Из командной строки — таблица суставов относительно середины кистей (для подбора позы к рукояткам):
//   node pose.js <папка anims rhsusf_c_stryker> [имя.rtm ...]
'use strict';
const fs = require('fs'), path = require('path');
const TY = path.join(__dirname, '../../../ACH_Typhoon/src');
const M = require(path.join(TY, 'tools/mlod.js'));
const ANIM = path.join(TY, 'tools/anim');
const B = require(path.join(ANIM, 'bmtr.js')), F = require(path.join(ANIM, 'fk.js')), S = require(path.join(ANIM, 'skel.js'));
const MALE = path.join(TY, 'models/k4386_dshkm/anim/Male.p3d');

let male;
const JOINTS = { head: 'head', neck: 'neck', pelvis: 'pelvis', lefthand: 'lefthand', righthand: 'righthand',
  leftarm: 'leftarm', rightarm: 'rightarm', leftforearm: 'leftforearm', rightforearm: 'rightforearm',
  leftleg: 'leftleg', rightleg: 'rightleg', leftfoot: 'leftfoot', rightfoot: 'rightfoot', lefttoe: 'lefttoebase', righttoe: 'righttoebase' };

// в Male.p3d у костей лица — отдельные «ромбики»-маркеры: мелкие несвязанные куски убираются
function dropMarkers(faces) {
  const parent = new Map();
  const find = (a) => { while (parent.get(a) !== a) { parent.set(a, parent.get(parent.get(a))); a = parent.get(a); } return a; };
  for (const f of faces) {
    for (const i of f) if (!parent.has(i)) parent.set(i, i);
    for (const i of f.slice(1)) parent.set(find(i), find(f[0]));
  }
  const size = new Map();
  for (const f of faces) size.set(find(f[0]), (size.get(find(f[0])) || 0) + 1);
  return faces.filter(f => size.get(find(f[0])) > 12);
}

// phase: номер кадра (отрицательный — с конца); proxy — начало прокси в координатах замеров, лицом вперёд.
// opts.weapon: вернуть ещё грани винтовки манекена (weapon), по умолчанию она выброшена
function mannequin(rtm, phase = 0, proxy = [0, 0, 0], opts = {}) {
  male = male || M.read(MALE).lods[0];
  const r = B.read(rtm);
  const n = r.phases.length;
  const G = F.globals(r.names, r.phases[((phase % n) + n) % n]);
  // кости лица в RTM есть, а в скелете без родителя: вести за головой, иначе они висят над манекеном
  for (const b of Object.keys(G)) if (/^(face_|eye)/.test(b)) G[b] = G.head;
  const nP = male.points.length / 3;
  const tags = male.tags.filter(t => !t.name.startsWith('#') && G[t.name.toLowerCase()] && t.data.length >= nP);
  const weighted = new Uint8Array(nP), points = [];
  const world = (q) => [q[0] + proxy[0], q[1] + proxy[1], -q[2] + proxy[2]];     // поза в MLOD: лицо в -Z
  for (let i = 0; i < nP; i++) {
    const p = M.pt(male, i);
    let acc = [0, 0, 0], ws = 0;
    for (const t of tags) {
      const w = t.data[i]; if (!w) continue;
      const wf = w === 1 ? 1 : w / 255, q = F.app(G[t.name.toLowerCase()], p);
      acc = acc.map((v, k) => v + q[k] * wf); ws += wf;
    }
    weighted[i] = ws ? 1 : 0;
    points.push(world(ws ? acc.map(v => v / ws) : p));
  }
  // в Male.p3d есть оружие и пусковая на спине: убрать
  const prop = new Uint8Array(nP);
  for (const t of male.tags) if (/^(weapon|launcher)$/i.test(t.name)) for (let i = 0; i < nP; i++) if (t.data[i]) prop[i] = 1;
  const faces = dropMarkers(male.faces.filter(f => f.v.slice(0, f.n).every(v => weighted[v[0]] && !prop[v[0]]))
    .map(f => f.v.slice(0, f.n).map(v => v[0])));
  const joints = {};
  for (const [k, b] of Object.entries(JOINTS)) if (G[b] && S.pivot[b]) joints[k] = world(F.app(G[b], S.pivot[b]));
  const res = { points, faces, joints, frames: n };
  if (opts.parts) {                      // класс каждой вершины по кости с наибольшим весом: head / arm / hand / torso / leg
    const cls = (nm) => /^(head|neck|face|eye|jaw|cheek|nose|lip|ear|zig|tongue|chin|forehead|brow|camera|corr|headcutscene)/.test(nm) ? 'head'
      : /hand/.test(nm) ? 'hand' : /arm|shoulder/.test(nm) ? 'arm' : /leg|foot|toe/.test(nm) ? 'leg' : 'torso';
    res.part = [];
    const eye = [];
    for (let i = 0; i < nP; i++) {
      let best = '', bw = 0;
      for (const t of tags) { const w = t.data[i]; if (w > bw) { bw = w; best = t.name.toLowerCase(); } }
      res.part.push(cls(best));
      if (/^eye(left|right)$/.test(best)) eye.push(points[i]);
    }
    // середина глаз (кости eyeleft / eyeright), если у них есть вершины: точка камеры от первого лица
    if (eye.length) res.eyes = [0, 1, 2].map(k => eye.reduce((s, p) => s + p[k], 0) / eye.length);
  }
  if (opts.weapon) {
    const gun = new Uint8Array(nP);
    for (const t of male.tags) if (/^weapon$/i.test(t.name)) for (let i = 0; i < nP; i++) if (t.data[i]) gun[i] = 1;
    res.weapon = male.faces.filter(f => f.v.slice(0, f.n).every(v => weighted[v[0]] && gun[v[0]])).map(f => f.v.slice(0, f.n).map(v => v[0]));
  }
  return res;
}

// OBJ из нескольких манекенов: objects = [{ name, m }]
function writeObj(file, objects) {
  const out = [];
  let base = 0;
  for (const { name, m } of objects) {
    const used = [...new Set(m.faces.flat())].sort((a, b) => a - b), map = new Map(used.map((i, k) => [i, base + k + 1]));
    out.push('o ' + name);
    for (const i of used) out.push('v ' + m.points[i].map(x => x.toFixed(5)).join(' '));
    for (const f of m.faces) out.push('f ' + f.map(i => map.get(i)).join(' '));
    base += used.length;
  }
  fs.mkdirSync(path.dirname(path.resolve(file)), { recursive: true });
  fs.writeFileSync(file, out.join('\n') + '\n');
}

module.exports = { mannequin, writeObj };

if (require.main === module) {
  const [dir, ...files] = process.argv.slice(2);
  for (const f of files) {
    const m = mannequin(path.join(dir, f));
    const j = m.joints, mid = j.lefthand.map((v, k) => (v + j.righthand[k]) / 2);
    const used = new Set(m.faces.flat());
    const ys = [...used].map(i => m.points[i][1]);
    console.log('\n%s  кадров %d  середина кистей от прокси [%s]  высота %s..%s', f, m.frames, mid.map(v => v.toFixed(3)).join(' '),
      Math.min(...ys).toFixed(3), Math.max(...ys).toFixed(3));
    console.log('  относительно кистей:', ['head', 'pelvis', 'leftarm', 'rightarm', 'leftforearm', 'rightforearm', 'leftfoot', 'rightfoot']
      .map(k => `${k} ${j[k].map((v, i) => (v - mid[i]).toFixed(2)).join('/')}`).join('; '));
    console.log('  между кистями %s', Math.hypot(...j.lefthand.map((v, k) => v - j.righthand[k])).toFixed(3));
  }
}
