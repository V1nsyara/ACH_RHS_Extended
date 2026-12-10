// Дымовые мортирки СДМ: трубы RHS с колпачками с кормы донора, переставленные на передние скулы по местам и
// наклону образца (решение пользователя 2026-12-05). Координаты расчёта — MLOD (X влево, Y вверх, нос в -Z).
// node mortars.js <папка prepare.sh> <выход.obj> <выход.json>   (OBJ в координатах замеров: z -> -z)
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');
const { islands, describe } = require('./remove.js');

// дульный срез трубы образца (x, y, z вперёд) и направление; номер smokeN сохраняет порядок донора справа налево
const MOUTH = {
  1: [-1.100, 2.070, 0.940], 2: [-0.965, 2.065, 1.140], 3: [-0.835, 2.060, 1.345],
  4: [0.835, 2.060, 1.345], 5: [0.965, 2.065, 1.140], 6: [1.100, 2.070, 0.940],
};
const AIM = [0, 0.145, 0.155];                  // 43° над горизонтом, вперёд
const DONOR_X = { 1: -0.505, 2: -0.385, 3: -0.275, 4: 0.275, 5: 0.385, 6: 0.505 };
const SKIP = new Set([67, 72, 109, 104]);       // стенки, опоры и основания кормовой кассеты

const norm = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
const flip = (p) => [p[0], p[1], -p[2]];

// куски донорской трубы k в LOD'е
function tubeParts(L, k) {
  const out = [];
  for (const faces of islands(L)) {
    const d = describe(L, faces), b = d.box;
    if (b.mn[0] < DONOR_X[k] - 0.056 || b.mx[0] > DONOR_X[k] + 0.056) continue;
    if (b.mn[1] < 2.10 || b.mx[1] > 2.45 || b.mn[2] < 0.93 || b.mx[2] > 1.22) continue;
    if (SKIP.has(faces.length) || b.mx[0] - b.mn[0] < 0.008 && faces.length <= 8) continue;
    out.push(d);
  }
  return out;
}

// преобразование донорской трубы в новое место: поворот вокруг X и перенос (колпачок встаёт на дульный срез)
function placement(L, k) {
  const parts = tubeParts(L, k);
  const cap = parts.find((p) => p.has('smokecap' + k)), body = parts.filter((p) => p !== cap).sort((a, b) => b.faces.length - a.faces.length)[0];
  if (!cap || !body) throw new Error(`${L.name}: труба smoke${k}: колпачок или тело не найдены`);
  const P = body.pts.map((i) => m.pt(L, i)), c = [0, 1, 2].map((j) => P.reduce((s, p) => s + p[j], 0) / P.length);
  const C = [0, 1, 2].map((j) => (cap.box.mn[j] + cap.box.mx[j]) / 2);
  // ось трубы — в плоскости YZ (у донора рысканья нет)
  let syy = 0, szz = 0, syz = 0;
  for (const p of P) { const y = p[1] - c[1], z = p[2] - c[2]; syy += y * y; szz += z * z; syz += y * z; }
  const th = 0.5 * Math.atan2(2 * syz, syy - szz);
  let axis = [0, Math.cos(th), Math.sin(th)];
  if (axis[1] * (C[1] - c[1]) + axis[2] * (C[2] - c[2]) < 0) axis = axis.map((x) => -x);
  const aim = norm(flip(AIM));
  const angle = Math.atan2(axis[1] * aim[2] - axis[2] * aim[1], axis[1] * aim[1] + axis[2] * aim[2]);  // поворот вокруг +X
  const target = flip(MOUTH[k]);
  const rot = (v) => [v[0], v[1] * Math.cos(angle) - v[2] * Math.sin(angle), v[1] * Math.sin(angle) + v[2] * Math.cos(angle)];
  const move = (p) => { const r = rot([p[0] - C[0], p[1] - C[1], p[2] - C[2]]); return [r[0] + target[0], r[1] + target[1], r[2] + target[2]]; };
  const along = parts.flatMap((p) => p.pts).map((i) => { const p = m.pt(L, i); return (p[1] - C[1]) * axis[1] + (p[2] - C[2]) * axis[2]; });
  const radius = Math.max(...P.map((p) => { const y = p[1] - c[1], z = p[2] - c[2]; const a = y * axis[1] + z * axis[2]; return Math.hypot(p[0] - c[0], y - a * axis[1], z - a * axis[2]); }));
  return { parts, move, rot, angle, axis: aim, mouth: target, length: -Math.min(...along), radius };
}

function exportObj(donor, objFile, jsonFile) {
  const L = donor.lods.find((l) => l.name === 'res 1');
  const lines = [], info = {}, textures = {};
  let nv = 0, nn = 0, nt = 0, mtl = '';
  for (let k = 1; k <= 6; k++) {
    const T = placement(L, k);
    for (const p of T.parts) {
      const cap = p.has('smokecap' + k);
      lines.push(`o ${cap ? 'smokecap' + k : 'otocvez'}|rhs_tube${k}_${p.faces.length}_${nv}`);
      const map = new Map();
      for (const i of p.pts) { map.set(i, ++nv); const q = T.move(m.pt(L, i)); lines.push(`v ${q[0].toFixed(5)} ${q[1].toFixed(5)} ${(-q[2]).toFixed(5)}`); }
      for (const f of p.faces) {
        const face = L.faces[f], c = [];
        const key = face.tex ? path.win32.basename(face.tex).replace(/[^\w]+/g, '_') : 'none';   // развёртка RHS — для рендеров с текстурами
        textures[key] = face.tex;
        if (key !== mtl) { mtl = key; lines.push('usemtl ' + key); }
        for (let j = 0; j < face.n; j++) {
          const [pi, ni] = face.v[j];
          const n = T.rot([L.normals[ni * 3], L.normals[ni * 3 + 1], L.normals[ni * 3 + 2]]);
          lines.push(`vn ${(-n[0]).toFixed(4)} ${(-n[1]).toFixed(4)} ${n[2].toFixed(4)}`);   // нормали MLOD внутрь
          const [, , u, v] = face.v[j];
          lines.push(`vt ${u.toFixed(6)} ${(1 - v).toFixed(6)}`);
          c.push(`${map.get(pi)}/${++nt}/${++nn}`);
        }
        lines.push('f ' + c.join(' '));
      }
    }
    info[k] = { mouth: flip(T.mouth), axis: flip(T.axis), length: T.length, radius: T.radius, turn: T.angle * 180 / Math.PI, pieces: T.parts.length, faces: T.parts.reduce((s, p) => s + p.faces.length, 0) };
  }
  fs.mkdirSync(path.dirname(path.resolve(objFile)), { recursive: true });
  fs.writeFileSync(objFile, lines.join('\n') + '\n');
  fs.writeFileSync(objFile.replace(/\.obj$/i, '.textures.json'), JSON.stringify(textures, null, 1));
  fs.writeFileSync(jsonFile, JSON.stringify(info, null, 1));
  return info;
}

if (require.main === module) {
  const [work, obj, json] = process.argv.slice(2);
  if (!json) throw new Error('node mortars.js <папка prepare.sh> <выход.obj> <выход.json>');
  const info = exportObj(m.read(path.join(work, 'mlod', 'rhs_sprut.p3d')), obj, json);
  for (const [k, v] of Object.entries(info)) console.log(`smoke${k}: кусков ${v.pieces}, граней ${v.faces}, длина ${v.length.toFixed(3)}, радиус ${v.radius.toFixed(3)}, поворот ${v.turn.toFixed(1)}°`);
}

module.exports = { placement, tubeParts, exportObj, MOUTH, AIM };
