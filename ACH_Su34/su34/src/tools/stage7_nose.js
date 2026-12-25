// Этап 7: нос по размерам образца. Вызывается из stage1_build.js после сопел.
// Обтекатель не перестраивается, а плавно деформируется: грани, развёртка и выделения донорские.
// Из образца взяты только размеры: острие обтекателя на 11,65 м вперёд (было 11,20) и на 0,34 м ниже, борт и низ
// ниже на 0,2–0,35 м, ширина в средней части больше на 0,1–0,2 м, конец штанги на 12,72 м.
// Фонарь и всё выше борта позади обтекателя не двигаются: под ними кабина и экипаж.
// Здесь «f» — вперёд (= −z MLOD).
'use strict';
const M = require('../../../../_kit/lib/mlod.js');

const JOINT = 8.25, TIP = 11.20, NEW_TIP = 11.65, PROBE = 12.69, NEW_PROBE = 12.72;
// станция f: обвод донора (низ, борт, верх), сдвиг по высоте каждого из них и множитель ширины
const T = [
  [6.30, -1.09, -.59, .70, 0, 0, 0, 1],
  [8.25, -1.195, -.76, -.07, -.21, -.19, 0, 1],
  [8.47, -1.20, -.79, -.13, -.22, -.18, -.02, 1.03],
  [9.33, -1.21, -.87, -.33, -.25, -.23, -.20, 1.11],
  [10.20, -1.18, -.93, -.58, -.28, -.30, -.30, 1.18],
  [10.72, -1.13, -.96, -.76, -.31, -.33, -.33, 1.20],
  [10.98, -1.09, -.98, -.86, -.32, -.33, -.34, 1.15],
  [11.20, -1.03, -.99, -.95, -.35, -.34, -.34, 1.12],
];
const SILL = .69;   // позади обтекателя всё выше «борт + 0,69» стоит на месте (фонарь)
const COCKPIT = /interier|su34_int|int_new|alfa_ca/i;   // кабина не двигается: приборы, их оси и стрелки остаются на местах

// точки, которые есть только на гранях кабины (общие с обшивкой переезжают вместе с обшивкой)
function cockpitOnly(L) {
  const inside = new Set(), outside = new Set();
  for (const f of L.faces) for (let k = 0; k < f.n; k++) (COCKPIT.test(f.tex) ? inside : outside).add(f.v[k][0]);
  return [...inside].filter(i => !outside.has(i));
}

const lerp = (a, b, t) => a + (b - a) * t;
function station(f) {
  if (f >= T[T.length - 1][0]) return T[T.length - 1];
  let i = 1;
  while (f > T[i][0]) i++;
  const t = (f - T[i - 1][0]) / (T[i][0] - T[i - 1][0]);
  return T[i].map((v, k) => lerp(T[i - 1][k], v, t));
}

// куда переезжает точка [x, y, z MLOD]
function map(p) {
  const [x, y, z] = p, f = -z;
  if (f <= T[0][0] || Math.abs(x) > 1.6 || y > 1.3 || y < -1.85) return p;
  const [, bot, ch, top, dBot, dCh, dTop, kx] = station(f);
  const hi = f < JOINT ? ch + SILL : top, dHi = f < JOINT ? 0 : dTop;
  const dy = y <= bot ? dBot : y <= ch ? lerp(dBot, dCh, (y - bot) / (ch - bot)) : y >= hi ? dHi : lerp(dCh, dHi, (y - ch) / (hi - ch));
  // штанга на острие тонкая: ширину не трогать, только перенести
  const probe = f > TIP;
  const nf = f <= JOINT ? f : !probe ? JOINT + (f - JOINT) * (NEW_TIP - JOINT) / (TIP - JOINT) : NEW_TIP + (f - TIP) * (NEW_PROBE - NEW_TIP) / (PROBE - TIP);
  return [probe ? x : x * kx, y + (probe ? T[T.length - 1][5] : dy), -nf];
}

// нормаль при деформации: обратная транспонированная матрица производных, по разностям рядом с точкой
function normalAt(p, n) {
  const h = 1e-3;
  const J = [0, 1, 2].map(k => {
    const a = p.slice(), b = p.slice();
    a[k] -= h; b[k] += h;
    const A = map(a), B = map(b);
    return [0, 1, 2].map(i => (B[i] - A[i]) / (2 * h));
  });   // J[k] — образ оси k
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const cof = [cross(J[1], J[2]), cross(J[2], J[0]), cross(J[0], J[1])];   // столбцы J^-T (с точностью до det > 0)
  const out = [0, 1, 2].map(i => n[0] * cof[0][i] + n[1] * cof[1][i] + n[2] * cof[2][i]);
  const l = Math.hypot(...out) || 1;
  return out.map(v => v / l);
}

// ближайшее к деформации аффинное преобразование по точкам тела (наименьшие квадраты)
function affine(pts) {
  const rows = pts.map(p => [...p, 1]), to = pts.map(map);
  const C = [0, 1, 2].map(axis => {
    const A = [0, 1, 2, 3].map(i => [0, 1, 2, 3].map(j => rows.reduce((t, r) => t + r[i] * r[j], 0)).concat(rows.reduce((t, r, k) => t + r[i] * to[k][axis], 0)));
    for (let i = 0; i < 4; i++) {
      let m = i;
      for (let r = i + 1; r < 4; r++) if (Math.abs(A[r][i]) > Math.abs(A[m][i])) m = r;
      [A[i], A[m]] = [A[m], A[i]];
      if (Math.abs(A[i][i]) < 1e-9) throw new Error('плоское тело коллизии');
      for (let r = 0; r < 4; r++) if (r !== i) { const k = A[r][i] / A[i][i]; A[r] = A[r].map((v, c) => v - k * A[i][c]); }
    }
    return A.map((r, i) => r[4] / r[i]);
  });
  return (p) => C.map(c => c[0] * p[0] + c[1] * p[1] + c[2] * p[2] + c[3]);
}

// тела коллизии остаются выпуклыми: каждое componentNN переносится целиком одним аффинным преобразованием
function moveBodies(L) {
  for (const s of M.selections(L).filter(x => /^component\d+$/i.test(x.name))) {
    const pts = s.pts.map(i => M.pt(L, i));
    if (!pts.some(p => map(p).some((v, k) => Math.abs(v - p[k]) > 1e-4))) continue;
    const T2 = affine(pts);
    s.pts.forEach((i, j) => L.points.set(T2(pts[j]), i * 3));
  }
}

function morphNose(model) {
  for (const L of model.lods) {
    if (/Geometry/.test(L.name)) { moveBodies(L); continue; }
    if (L.name === 'Memory') continue;   // в носу у Memory только точки приборов и МФД
    if (L.res > 1.5e16 && L.res < 2.5e16) continue;   // теневые объёмы кабины
    const keep = new Set(M.selections(L).filter(s => /^(gear|wheel|hatch|proxy)/i.test(s.name)).flatMap(s => s.pts).concat(cockpitOnly(L)));
    const moved = new Map();   // точка -> старое положение
    for (let i = 0; i < L.points.length / 3; i++) {
      if (keep.has(i)) continue;
      const p = M.pt(L, i), q = map(p);
      if (q !== p) { moved.set(i, p); L.points.set(q, i * 3); }
    }
    if (!moved.size) continue;
    const added = [], made = new Map();
    const base = L.normals.length / 3;
    for (const f of L.faces) for (let k = 0; k < f.n; k++) {
      const [pi, ni] = f.v[k];
      const old = moved.get(pi);
      if (!old || ni >= base) continue;
      const key = pi + ':' + ni;
      if (!made.has(key)) {
        made.set(key, base + added.length);
        added.push(normalAt(old, [L.normals[ni * 3], L.normals[ni * 3 + 1], L.normals[ni * 3 + 2]]));
      }
      f.v[k] = [pi, made.get(key), f.v[k][2], f.v[k][3]];
    }
    const normals = new Float32Array((base + added.length) * 3);
    normals.set(L.normals);
    added.forEach((n, i) => normals.set(n, (base + i) * 3));
    L.normals = normals;
  }
}

module.exports = { morphNose };
