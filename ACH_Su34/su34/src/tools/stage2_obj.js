// Этап 2: геометрия модели для покраски и листов.
// node stage2_obj.js <рабочая папка>
// Выход: uv.json — треугольники всех видимых LOD (UV, положение, нормаль, выделения) для карт «тексель -> точка»;
//        ext.obj — res 1 для рендера, номера отдельными материалами NUM_l1 … NUM_r2.
// Координаты в обоих файлах: X влево, Y вверх, Z вперёд (z = -z MLOD).
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '../..');
const E = require(path.join(ROOT, '../../_kit/lib/mlod_edit.js'));
const work = process.argv[2];
if (!work) throw new Error('нужна рабочая папка');
fs.mkdirSync(work, { recursive: true });
const model = E.read(path.join(ROOT, '../addons/ACH_Su34/ACH_Su34.p3d'));

const base = (t) => (!t || t.startsWith('#') ? 'none' : t.split('\\').pop().replace(/\.paa$/i, '').toLowerCase());
const round = (v) => Math.round(v * 1e5) / 1e5;

const lods = {};
for (const L of model.lods) {
  if (!/^res [1-7]$|^View (Pilot|Gunner)$/.test(L.name)) continue;
  const sels = E.selections(L);
  const skip = new Set(), num = new Map(), parts = new Map();
  for (const s of sels) {
    if (s.name.startsWith('proxy:')) for (const f of s.faces) skip.add(f);
    else if (/^number_/.test(s.name)) for (const f of s.faces) num.set(f, s.name.slice(7));
    else if (!/^camo/i.test(s.name)) for (const f of s.faces) (parts.get(f) || parts.set(f, []).get(f)).push(s.name);
  }
  const pts = [];
  for (let i = 0; i < L.points.length / 3; i++) pts.push([round(L.points[3 * i]), round(L.points[3 * i + 1]), round(-L.points[3 * i + 2])]);
  const faces = [];
  L.faces.forEach((f, i) => {
    if (skip.has(i)) return;
    const v = f.v.slice(0, f.n);
    faces.push({
      p: v.map(x => x[0]), uv: v.map(x => [round(x[2]), round(x[3])]),
      // хранимые нормали MLOD смотрят внутрь
      n: v.map(x => [-L.normals[3 * x[1]], -L.normals[3 * x[1] + 1], L.normals[3 * x[1] + 2]].map(round)),
      t: base(f.tex), num: num.get(i) || null, sel: parts.get(i) || [],
    });
  });
  lods[L.name] = { points: pts, faces };
}
fs.writeFileSync(path.join(work, 'uv.json'), JSON.stringify(lods));

const R = lods['res 1'], out = [];
for (const p of R.points) out.push(`v ${p[0]} ${p[1]} ${p[2]}`);
let vt = 0, cur;
for (const f of R.faces) {
  // ореол фары включает конфиг, а грани эмблемы клана ('none' без номера) прозрачны — на листах их нет
  if (f.t === 'car_light_flare2_ca' || (f.t === 'none' && !f.num)) continue;
  const m = f.num ? 'NUM_' + f.num : f.t;
  if (m !== cur) { cur = m; out.push('usemtl ' + m); }
  const c = f.p.map((p, k) => { out.push(`vt ${f.uv[k][0]} ${1 - f.uv[k][1]}`); return `${p + 1}/${++vt}`; });
  out.push('f ' + c.join(' '));
}
fs.writeFileSync(path.join(work, 'ext.obj'), out.join('\n'));
for (const [n, l] of Object.entries(lods)) {
  const c = {}; for (const f of l.faces) c[f.t] = (c[f.t] || 0) + 1;
  console.log(n, JSON.stringify(c));
}
