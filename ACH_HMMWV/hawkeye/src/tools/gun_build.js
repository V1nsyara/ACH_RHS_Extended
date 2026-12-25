// Этап 2: орудийная установка и опоры Hawkeye поверх корпуса этапа 1 (только res 1; остальные LOD — этап 6).
// node gun_build.js <корпус этапа 1.p3d> <m119.p3d (MLOD от Dep3d)> <выход.p3d> [axes.json]
// Из RHS M119: поворотный лафет с прицелом и штурвалами (otocvez), люлька (otochlaven), ствол с казёнником (recoil),
// штурвал подъёма (handleelev, handleelevw). Своё: тумба, колонка, цилиндры подъёма, домкраты, сошники с подкосами,
// площадка с ногами, боковые подножки. Модель построена в походном положении, угол возвышения 0.
// Кинематика задана ниже и пишется в axes.json: по ней идут проверки и model.cfg (tools/deploy_cfg.js).
// Раскладывание — один источник 0..1: у каждой кости своя доля этого хода (PHASE).
// Координаты: X влево, Y вверх от земли, Z вперёд; поворот — по правилу правой руки вокруг оси, градусы.
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { misplaced } = require('../../../../_kit/lib/face_order.js');
const S = require('../../../avenger/src/tools/solids.js');
const C = require('./common.js');

const [IN, GUN, OUT, AXES = path.join(__dirname, '../models/axes.json')] = process.argv.slice(2);
if (!OUT) throw new Error('node gun_build.js <hull.p3d> <m119.p3d> <out.p3d> [axes.json]');
const MEASURE = JSON.parse(fs.readFileSync(path.join(__dirname, '../renders/stage0/measure.json'), 'utf8'));

// ---------- решения и размеры ----------
const AXIS_Z = -1.84;                                     // ось поворота орудия
const TRUN = [0, 1.90, -2.24];                            // цапфы: образец +0,2
const RECOIL = 0.2;
const CYL = { x: 0.29, low: [1.62, -1.54], up: [1.900, -1.990], body: 0.47, rod: 0.47 };   // цилиндры подъёма: [y, z]

// раскладывание: от и до какой доли общего хода движется часть
const PERIOD = 12;                                        // секунд на весь ход
const PHASE = {
  jack: [0.00, 0.20], jack_leg: [0.20, 0.35],             // балки домкратов, потом стойки
  step: [0.00, 0.15], step_plate: [0.15, 0.30],           // подножки опускаются и откидываются
  spade_yaw: [0.10, 0.35], spade: [0.35, 0.65],           // сошники: разворот стоя, потом опускание
  platform: [0.55, 0.80], platform_legs: [0.62, 0.80],    // площадка — когда сошники уже разошлись
  gun_rest: [0.85, 1.00],                                 // опора ствола откидывается последней
};
const frac = (b, p) => Math.max(0, Math.min(1, (p - b.phase[0]) / (b.phase[1] - b.phase[0])));

// ---------- жёсткие преобразования ----------
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const mv = (R, p) => R.map(r => S.dot(r, p));
const mm = (A, B) => A.map(r => [0, 1, 2].map(j => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j]));
const tp = (R) => [0, 1, 2].map(i => [R[0][i], R[1][i], R[2][i]]);
const ID = { R: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: [0, 0, 0] };
function rotm(axis, deg) {
  const [x, y, z] = S.unit(axis), a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), k = 1 - c;
  return [[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]];
}
const rot = (axis, deg, pivot) => { const R = rotm(axis, deg); return { R, t: S.sub(pivot, mv(R, pivot)) }; };
const move = (v) => ({ R: ID.R, t: v });
const apply = (T, p) => add(mv(T.R, p), T.t);
const compose = (A, B) => ({ R: mm(A.R, B.R), t: apply(A, B.t) });
const inverse = (T) => { const R = tp(T.R); return { R, t: mul(mv(R, T.t), -1) }; };

// ---------- кости раскладывания: задаются в РАЗЛОЖЕННОМ положении, модель строится в походном ----------
const bones = {};                                          // name -> { parent, kind, pivot, axis, angle | shift (в походных координатах), dep }
function bone(name, parent, spec) {
  const P = parent ? bones[parent].dep : ID, Pi = inverse(P);
  const b = { parent, ...spec, phase: PHASE[name.replace(/_[lr]$/, '')] };
  if (!b.phase) throw new Error('нет фазы для ' + name);
  if (spec.kind === 'rot') {
    b.pivot = apply(Pi, spec.pivot);
    b.axis = S.unit(mv(Pi.R, spec.axis));
    b.dep = compose(P, rot(b.axis, spec.angle, b.pivot));
  } else {
    b.shift = mv(Pi.R, spec.shift);
    b.dep = compose(P, move(b.shift));
  }
  bones[name] = b;
}

// ---------- тела ----------
const box = (x0, x1, y0, y1, z0, z1, c = 0.006) => S.box(Math.min(x0, x1), Math.max(x0, x1), Math.min(y0, y1), Math.max(y0, y1), Math.min(z0, z1), Math.max(z0, z1),
  Math.min(c, Math.abs(x1 - x0) / 3, Math.abs(y1 - y0) / 3, Math.abs(z1 - z0) / 3));
const rodX = (x0, x1, y, z, r, n = 10) => S.rod(Math.min(x0, x1), Math.max(x0, x1), y, z, r, n);
const flatten = (polys) => polys.map(q => ({ ...q, n: null }));
const cylY = (x, z, r, y0, y1, n = 16, smooth = true) => { const p = S.cylinder(x, z, r, y0, y1, n); return smooth ? p : flatten(p); };
const xf = (polys, T) => polys.map(q => ({ p: q.p.map(v => apply(T, v)), n: q.n && q.n.map(v => mv(T.R, v)), out: mv(T.R, q.out) }));
const mirror = (polys) => polys.map(q => ({ p: q.p.map(v => [-v[0], v[1], v[2]]), n: q.n && q.n.map(v => [-v[0], v[1], v[2]]), out: [-q.out[0], q.out[1], q.out[2]] }));
// направление +Z тела вдоль отрезка a -> b (ось X тела остаётся горизонтальной)
function along(a, b) {
  const d = S.unit(S.sub(b, a));
  const up = Math.abs(d[1]) > 0.999 ? [0, 0, 1] : [0, 1, 0];
  const r = S.unit(S.cross(up, d)), u = S.cross(d, r);
  return { R: tp([r, u, d]), t: a };
}
const dist = (a, b) => Math.hypot(...S.sub(a, b));
const beam = (a, b, w, h, c = 0.008) => xf(box(-w / 2, w / 2, -h / 2, h / 2, 0, dist(a, b), c), along(a, b));
const tube = (a, b, r, n = 12) => xf(S.cylinder(0, 0, r, 0, dist(a, b), n), { R: mm(along(a, b).R, rotm([1, 0, 0], 90)), t: a });
// косынка: многоугольник в плоскости (z, y), толщиной x0..x1
const rib = (zy, x0, x1) => S.prism(zy, x0, x1).map(q => ({ p: q.p.map(v => [v[2], v[1], v[0]]), n: null, out: [q.out[2], q.out[1], q.out[0]] }));

// ---------- сами детали ----------
const parts = [];                                          // { bone, polys (походные координаты) }
const joints = [];                                         // шарниры без своей анимации: где касания задуманы
const put = (boneName, polys) => parts.push({ bone: boneName, polys });                                  // уже в походных
const putDep = (boneName, polys) => put(boneName, xf(polys, inverse(bones[boneName].dep)));              // из разложенных

// ===== тумба (неподвижная) =====
{
  const M = 'ach_mount', z = AXIS_Z;
  put(M, cylY(0, z, 0.40, 0.885, 0.925, 8, false));                                    // опорная плита на полу кузова
  put(M, cylY(0, z, 0.215, 0.920, 0.958, 24));
  put(M, cylY(0, z, 0.170, 0.950, 1.205, 24));                                         // колонна
  put(M, cylY(0, z, 0.250, 1.198, 1.240, 28));                                         // неподвижное кольцо погона
  for (let k = 0; k < 6; k++) {
    const T = rot([0, 1, 0], 60 * k + 30, [0, 0, z]);
    put(M, xf(rib([[z + 0.165, 0.922], [z + 0.355, 0.922], [z + 0.355, 0.952], [z + 0.165, 1.120]], -0.009, 0.009), T));
  }
  for (let k = 0; k < 8; k++) { const a = Math.PI * (k + 0.5) / 4; put(M, cylY(0.362 * Math.cos(a), z + 0.362 * Math.sin(a), 0.016, 0.920, 0.940, 6, false)); }
  for (let k = 0; k < 8; k++) { const a = Math.PI * k / 4; put(M, cylY(0.195 * Math.cos(a), z + 0.195 * Math.sin(a), 0.011, 0.954, 0.972, 6, false)); }
}

// ===== поворотная колонка под лафетом M119 (кость otocvez) =====
{
  const B = 'otocvez', z = AXIS_Z;
  put(B, cylY(0, z, 0.240, 1.242, 1.287, 28));                                         // подвижное кольцо
  for (let k = 0; k < 12; k++) { const a = Math.PI * k / 6; put(B, cylY(0.217 * Math.cos(a), z + 0.217 * Math.sin(a), 0.009, 1.283, 1.297, 6, false)); }
  for (const s of [1, -1]) {
    put(B, box(s * 0.258, s * 0.300, 1.283, 1.478, z - 0.200, z + 0.215, 0.008));      // щёки колонки
    put(B, rib([[z - 0.200, 1.284], [z - 0.335, 1.284], [z - 0.200, 1.440]], s * 0.268, s * 0.290));
    // нижняя проушина цилиндра подъёма на плече лафета
    for (const d of [-0.040, 0.040]) put(B, box(s * (CYL.x + d - 0.008), s * (CYL.x + d + 0.008), 1.565, 1.648, CYL.low[1] - 0.034, CYL.low[1] + 0.034, 0.004));
    put(B, rodX(s * (CYL.x - 0.052), s * (CYL.x + 0.052), CYL.low[0], CYL.low[1], 0.013));
  }
  put(B, box(-0.262, 0.262, 1.283, 1.320, z - 0.140, z + 0.140, 0.006));               // перемычка щёк
  put(B, box(-0.262, 0.262, 1.283, 1.445, z + 0.178, z + 0.215, 0.006));               // передняя стенка
}

// ===== проушины цилиндра на люльке (кость otochlaven) =====
for (const s of [1, -1]) {
  put('otochlaven', box(s * 0.232, s * 0.262, CYL.up[0] - 0.028, CYL.up[0] + 0.030, CYL.up[1] - 0.030, CYL.up[1] + 0.030, 0.004));
  put('otochlaven', rodX(s * 0.236, s * (CYL.x + 0.040), CYL.up[0], CYL.up[1], 0.013));
}

// ===== цилиндры подъёма: корпус на колонке, шток на люльке (оба борта соосны — по одной кости) =====
{
  const lo = (s) => [s * CYL.x, CYL.low[0], CYL.low[1]], up = (s) => [s * CYL.x, CYL.up[0], CYL.up[1]];
  for (const s of [1, -1]) {
    const d = S.unit(S.sub(up(s), lo(s)));
    put('cyl_body', tube(add(lo(s), mul(d, 0.012)), add(lo(s), mul(d, CYL.body)), 0.035));
    put('cyl_body', tube(add(lo(s), mul(d, CYL.body - 0.045)), add(lo(s), mul(d, CYL.body + 0.004)), 0.041));   // крышка сальника
    put('cyl_body', rodX(s * (CYL.x - 0.028), s * (CYL.x + 0.028), lo(s)[1], lo(s)[2], 0.026));                 // серьга
    put('cyl_rod', tube(add(up(s), mul(d, -0.012)), add(up(s), mul(d, -CYL.rod)), 0.022));
    put('cyl_rod', rodX(s * (CYL.x - 0.026), s * (CYL.x + 0.026), up(s)[1], up(s)[2], 0.023));
  }
}

// ===== передние выдвижные домкраты (неподвижная балка на кронштейнах перед лонжеронами) =====
const JACK = { reach: 0.75, drop: 0.49 };
for (const s of [1, -1]) {
  put('ach_mount', box(s * 0.270, s * 0.332, 0.612, 0.718, 2.215, 2.362, 0.008));      // кронштейн на лонжероне
  put('ach_mount', box(s * 0.255, s * 0.347, 0.600, 0.735, 2.228, 2.246, 0.004));
}
put('ach_mount', box(-0.950, 0.950, 0.630, 0.730, 2.345, 2.480, 0.010));               // поперечина
for (const x of [-0.60, -0.20, 0.20, 0.60]) put('ach_mount', box(x - 0.020, x + 0.020, 0.624, 0.736, 2.338, 2.487, 0.004));
for (const s of [1, -1]) {
  const side = s > 0 ? 'l' : 'r';
  bone('jack_' + side, null, { kind: 'trans', shift: [s * JACK.reach, 0, 0] });
  bone('jack_leg_' + side, 'jack_' + side, { kind: 'trans', shift: [0, -JACK.drop, 0] });
  const z = s > 0 ? [2.358, 2.407] : [2.418, 2.467];                                   // балки идут в поперечине одна за другой
  put('jack_' + side, box(s * 0.040, s * 0.975, 0.645, 0.715, z[0], z[1], 0.004));
  put('jack_' + side, box(s * 0.958, s * 1.082, 0.550, 1.120, 2.342, 2.484, 0.010));   // стакан
  put('jack_' + side, box(s * 0.948, s * 1.092, 1.112, 1.142, 2.332, 2.494, 0.006));
  put('jack_' + side, box(s * 0.950, s * 1.090, 0.546, 0.585, 2.334, 2.492, 0.004));
  put('jack_leg_' + side, box(s * 0.986, s * 1.054, 0.512, 1.095, 2.378, 2.448, 0.004));
  put('jack_leg_' + side, box(s * 0.900, s * 1.140, 0.490, 0.520, 2.296, 2.530, 0.008));   // пята
  put('jack_leg_' + side, box(s * 0.975, s * 1.065, 0.515, 0.544, 2.368, 2.458, 0.004));
}

// ===== задние сошники: поворот вилки в сторону, затем опускание балки =====
const SPADE = { len: 1.822, pitch: -11.9, stow: 88, yaw: 46.8, f: 0.62, h: 0.115, pin: [0.70, 0.477, -2.488], back: 0.057 };
for (const s of [1, -1]) {
  const side = s > 0 ? 'l' : 'r';
  const pin = [s * SPADE.pin[0], SPADE.pin[1], SPADE.pin[2]];
  const yaw = -s * SPADE.yaw;                                // левый (+x) уходит влево
  bone('spade_yaw_' + side, null, { kind: 'rot', pivot: pin, axis: [0, 1, 0], angle: yaw });
  const Y = rot([0, 1, 0], yaw, pin);
  const local = (y, z) => [pin[0], y, pin[2] + z];          // не повёрнутые координаты: от пальца назад
  const P = local(pin[1], -SPADE.back);
  bone('spade_' + side, 'spade_yaw_' + side, { kind: 'rot', pivot: apply(Y, P), axis: mv(Y.R, [1, 0, 0]), angle: -(SPADE.stow - SPADE.pitch) });
  const rad = SPADE.pitch * Math.PI / 180, dir = [0, Math.sin(rad), -Math.cos(rad)], up = [0, Math.cos(rad), Math.sin(rad)];
  const E = add(P, mul(dir, SPADE.len));
  const at = (k, h = 0) => add(add(P, mul(dir, k)), mul(up, h));
  // вилка
  const yk = [];
  yk.push(...box(pin[0] - 0.040, pin[0] + 0.040, 0.449, 0.506, pin[2] - 0.040, pin[2] + 0.020, 0.004));
  for (const d of [-0.055, 0.055]) yk.push(...box(pin[0] + d - 0.008, pin[0] + d + 0.008, 0.440, 0.514, P[2] - 0.028, pin[2] - 0.020, 0.004));
  yk.push(...rodX(pin[0] - 0.072, pin[0] + 0.072, P[1], P[2], 0.014));
  yk.push(...box(pin[0] - 0.060, pin[0] + 0.060, 0.449, 0.506, pin[2] - 0.040, pin[2] - 0.022, 0.003));
  putDep('spade_yaw_' + side, xf(yk, Y));
  // балка, опора с лемехом, проушина подкоса
  const arm = [];
  arm.push(...beam(at(0.004), at(SPADE.len - 0.06), 0.092, 0.118, 0.012));
  arm.push(...beam(at(SPADE.len - 0.22), at(SPADE.len + 0.01), 0.112, 0.140, 0.012));
  arm.push(...rodX(pin[0] - 0.075, pin[0] + 0.075, E[1], E[2], 0.018));
  arm.push(...box(pin[0] - 0.165, pin[0] + 0.165, 0.000, 0.032, E[2] - 0.170, E[2] + 0.170, 0.008));    // пята
  arm.push(...box(pin[0] - 0.150, pin[0] + 0.150, -0.120, 0.008, E[2] - 0.030, E[2] + 0.002, 0.004));   // лемех, уходит в грунт
  for (const d of [-0.068, 0.068]) arm.push(...rib([[E[2] - 0.135, 0.028], [E[2] + 0.135, 0.028], [E[2] + 0.028, E[1] + 0.028], [E[2] - 0.028, E[1] + 0.028]], pin[0] + d - 0.007, pin[0] + d + 0.007));
  const Q = at(SPADE.f * SPADE.len, SPADE.h);
  for (const d of [-0.030, 0.030]) arm.push(...rib([[Q[2] + 0.050, Q[1] - 0.065], [Q[2] - 0.050, Q[1] - 0.065], [Q[2] - 0.022, Q[1] + 0.024], [Q[2] + 0.022, Q[1] + 0.024]], pin[0] + d - 0.006, pin[0] + d + 0.006));
  arm.push(...rodX(pin[0] - 0.044, pin[0] + 0.044, Q[1], Q[2], 0.012));
  putDep('spade_' + side, xf(arm, Y));
  // подкос: корпус на проушине машины разворачивается и наклоняется вслед за пальцем на балке, шток выдвигается из корпуса
  const lug = [s * 0.73, 0.833, -2.458];
  const Qr = apply(inverse(bones['spade_' + side].dep), apply(Y, Q));       // палец на балке в походе
  const u = S.unit(S.sub(Qr, lug));
  put('brace_' + side, tube(add(lug, mul(u, 0.014)), add(lug, mul(u, 0.70)), 0.030));
  put('brace_' + side, tube(add(lug, mul(u, 0.655)), add(lug, mul(u, 0.704)), 0.035));
  put('brace_' + side, rodX(lug[0] - 0.022, lug[0] + 0.022, lug[1], lug[2], 0.024));
  put('brace_rod_' + side, tube(add(Qr, mul(u, -0.012)), add(Qr, mul(u, -0.70)), 0.019));
  put('brace_rod_' + side, rodX(Qr[0] - 0.022, Qr[0] + 0.022, Qr[1], Qr[2], 0.022));
  braceBones(side, lug, Qr);
}

// Подкос по ходу раскладывания: разворот вместе с сошником (Y), затем наклон (X) и крен (Z) вокруг проушины:
//   направление на палец = разворот · наклон · крен · направление в походе.
// Наклон и крен нелинейны, поэтому в axes.json идут таблицей; узлы прорежены так, что палец уходит не дальше 4 мм.
function braceBones(side, lug, Qr) {
  const yawB = bones['spade_yaw_' + side], armB = bones['spade_' + side];
  const yawAt = (p) => yawB.angle * frac(yawB, p);
  const q = (p) => apply(compose(rot(yawB.axis, yawAt(p), yawB.pivot), rot(armB.axis, armB.angle * frac(armB, p), armB.pivot)), Qr);
  const L0 = dist(Qr, lug), u = S.unit(S.sub(Qr, lug)), R = Math.hypot(u[0], u[1]), b0 = Math.atan2(u[1], u[0]);
  const deg = 180 / Math.PI, range = [yawB.phase[0], armB.phase[1]], samples = [];
  for (let k = 0; k <= 110; k++) {
    const p = range[0] + (range[1] - range[0]) * k / 110;
    const e = mv(rotm([0, 1, 0], -yawAt(p)), S.unit(S.sub(q(p), lug)));          // направление в повёрнутой системе
    const roll = Math.acos(Math.max(-1, Math.min(1, e[0] / R))) - b0;
    const w = mv(rotm([0, 0, 1], roll * deg), u);
    let tilt = (Math.atan2(e[2], e[1]) - Math.atan2(w[2], w[1])) * deg;
    while (tilt > 180) tilt -= 360;
    while (tilt < -180) tilt += 360;
    samples.push({ p, tilt, roll: roll * deg, len: dist(q(p), lug) - L0 });
  }
  const tip = (p, s) => add(lug, mul(mv(mm(mm(rotm([0, 1, 0], yawAt(p)), rotm([1, 0, 0], s.tilt)), rotm([0, 0, 1], s.roll)), u), L0 + s.len));
  const keep = new Set([0, samples.length - 1]);
  (function thin(i, j) {
    let worst = 0.004, at = -1;
    for (let k = i + 1; k < j; k++) {
      const a = samples[i], b = samples[j], t = (samples[k].p - a.p) / (b.p - a.p);
      const s = { tilt: a.tilt + (b.tilt - a.tilt) * t, roll: a.roll + (b.roll - a.roll) * t, len: a.len + (b.len - a.len) * t };
      const err = dist(tip(samples[k].p, s), q(samples[k].p));
      if (err > worst) { worst = err; at = k; }
    }
    if (at >= 0) { keep.add(at); thin(i, at); thin(at, j); }
  })(0, samples.length - 1);
  const nodes = [...keep].sort((a, b) => a - b).map(k => samples[k]), last = nodes[nodes.length - 1];
  const track = (k) => nodes.map(n => [n.p, n[k]]);
  const base = { phase: range, dep: ID };
  bones['brace_yaw_' + side] = { ...base, phase: yawB.phase, parent: null, kind: 'rot', pivot: lug, axis: [0, 1, 0], angle: yawB.angle };
  bones['brace_tilt_' + side] = { ...base, parent: 'brace_yaw_' + side, kind: 'rot', pivot: lug, axis: [1, 0, 0], angle: last.tilt, track: track('tilt') };
  bones['brace_' + side] = { ...base, parent: 'brace_tilt_' + side, kind: 'rot', pivot: lug, axis: [0, 0, 1], angle: last.roll, track: track('roll'),
    lengths: [L0, L0 + last.len], body: 0.70, rod: 0.70 };
  bones['brace_rod_' + side] = { ...base, parent: 'brace_' + side, kind: 'trans', shift: mul(u, last.len), track: track('len') };
  joints.push({ parent: null, pivot: lug, axis: [1, 0, 0] }, { parent: 'spade_' + side, pivot: Qr, axis: [1, 0, 0] });
}

// ===== откидной верх опоры ствола (детали и выделение — этап 1) =====
bone('gun_rest', null, { kind: 'rot', pivot: C.REST_HINGE, axis: [1, 0, 0], angle: -90 });

// ===== задняя площадка на петлях этапа 1, с откидными ногами =====
// Ось площадки вынесена кронштейном на 9 см за петли этапа 1: всё, что в разложенном положении выше оси,
// в сложенном уходит на столько же вперёд от неё, и без выноса настил входил бы в задний бампер.
{
  const lugZ = -2.462, lugY = 0.480, hinge = [0, 0.500, -2.550], legZ = -3.440, legY = 0.480;
  for (const s of [1, -1]) {
    const x = (a, b) => [s * a, s * b];
    put('ach_mount', box(...x(0.433, 0.467), 0.466, 0.496, lugZ - 0.018, lugZ + 0.016, 0.003));   // втулка на пальце этапа 1
    put('ach_mount', box(...x(0.438, 0.462), 0.468, 0.514, hinge[2] - 0.016, lugZ - 0.012, 0.004));
    put('ach_mount', rodX(s * 0.418, s * 0.482, hinge[1], hinge[2], 0.012));
  }
  bone('platform', null, { kind: 'rot', pivot: hinge, axis: [1, 0, 0], angle: -90 });
  bone('platform_legs', 'platform', { kind: 'rot', pivot: [0, legY, legZ], axis: [1, 0, 0], angle: 90 });
  const deck = [];
  for (const s of [1, -1]) {
    const x = (a, b) => [s * a, s * b];
    for (const d of [-0.020, 0.020]) deck.push(...box(...x(0.450 + d - 0.006, 0.450 + d + 0.006), 0.484, 0.532, -2.585, -2.534, 0.003));   // проушины на оси
    deck.push(...box(...x(0.135, 0.640), 0.528, 0.556, -3.490, -2.570, 0.006));          // настил (в середине проём под фаркоп)
    deck.push(...box(...x(0.135, 0.160), 0.550, 0.574, -3.490, -2.570, 0.004));
    deck.push(...box(...x(0.615, 0.640), 0.550, 0.574, -3.490, -2.570, 0.004));
    for (let z = -2.68; z > -3.43; z -= 0.14) deck.push(...box(...x(0.170, 0.605), 0.552, 0.564, z - 0.018, z + 0.018, 0.003));
    for (const d of [-0.037, 0.037]) deck.push(...box(...x(0.560 + d - 0.007, 0.560 + d + 0.007), 0.462, 0.532, legZ - 0.026, legZ + 0.026, 0.003));   // проушины ног
  }
  for (const s of [1, -1]) deck.push(...rodX(s * 0.135, s * 0.640, 0.520, -2.600, 0.018));   // передняя разрезана: на ходу поворота её задел бы фаркоп
  for (const z of [-3.020, -3.470]) deck.push(...rodX(-0.640, 0.640, 0.520, z, 0.018));
  putDep('platform', deck);
  const legs = [];
  for (const s of [1, -1]) {
    legs.push(...tube([s * 0.56, legY, legZ], [s * 0.56, 0.028, legZ], 0.021));
    legs.push(...box(s * 0.485, s * 0.635, 0.000, 0.032, legZ - 0.044, legZ + 0.044, 0.008));   // пята: в сложенном прячется под настил
    legs.push(...rodX(s * 0.516, s * 0.604, legY, legZ, 0.020));
  }
  putDep('platform_legs', legs);
}

// ===== боковые подножки над задними колёсами =====
const STEP = { lift: 0.34, hinge: [1.190, 0.485] };
for (const s of [1, -1]) {
  const side = s > 0 ? 'l' : 'r', x = (a, b) => [s * a, s * b];
  bone('step_' + side, null, { kind: 'trans', shift: [0, -STEP.lift, 0] });
  bone('step_plate_' + side, 'step_' + side, { kind: 'rot', pivot: [s * STEP.hinge[0], STEP.hinge[1], -1.590], axis: [0, 0, 1], angle: -s * 90 });
  const posts = [], plate = [];
  for (const zc of [-2.140, -1.040]) {
    put('ach_mount', box(...x(1.082, 1.146), 0.840, 1.180, zc - 0.034, zc + 0.034, 0.006));   // направляющая на борту
    posts.push(...box(...x(1.140, 1.172), 0.466, 0.920, zc - 0.022, zc + 0.022, 0.004));
    posts.push(...box(...x(1.150, 1.180), 0.466, 0.503, zc - 0.022, zc + 0.022, 0.003));
    posts.push(...rodZ(s * STEP.hinge[0], STEP.hinge[1], zc - 0.030, zc + 0.030, 0.014));
  }
  putDep('step_' + side, posts);
  plate.push(...box(...x(1.188, 1.500), 0.470, 0.500, -2.168, -1.012, 0.008));
  plate.push(...box(...x(1.476, 1.500), 0.492, 0.518, -2.168, -1.012, 0.004));
  for (let z = -2.09; z < -1.05; z += 0.13) plate.push(...box(...x(1.215, 1.465), 0.496, 0.508, z - 0.016, z + 0.016, 0.003));
  putDep('step_plate_' + side, plate);
}
// палец вдоль Z
function rodZ(x, y, z0, z1, r, n = 10) {
  return S.cylinder(0, 0, r, z0, z1, n).map(q => ({ p: q.p.map(v => [x + v[0], y + v[2], v[1]]), n: q.n && q.n.map(v => [v[0], v[2], v[1]]), out: [q.out[0], q.out[2], q.out[1]] }));
}

// ---------- наводка: оси и углы цилиндров по возвышению ----------
const elevT = (e) => rot([1, 0, 0], -e, TRUN);
const signed = (a, b) => Math.atan2(S.cross(a, b)[0], a[1] * b[1] + a[2] * b[2]) * 180 / Math.PI;   // поворот вокруг X
const low = [0, CYL.low[0], CYL.low[1]], up0 = [0, CYL.up[0], CYL.up[1]];
const cylTable = [];
for (let e = -5; e <= 72; e++) {
  const up = apply(elevT(e), up0);
  cylTable.push({ e, length: +dist(up, low).toFixed(4), body: +signed(S.sub(up0, low), S.sub(up, low)).toFixed(3),
    rod: +signed(S.sub(low, up0), mv(tp(elevT(e).R), S.sub(low, up))).toFixed(3) });
}
const lens = cylTable.map(r => r.length);
const axes = {
  note: 'Походные координаты: X влево, Y вверх от земли, Z вперёд, м; градусы по правилу правой руки. Модель — походное положение, возвышение 0.',
  gun: {
    otocvez: { parent: null, kind: 'rot', pivot: [0, 0, AXIS_Z], axis: [0, 1, 0], range: [-45, 45] },
    otochlaven: { parent: 'otocvez', kind: 'rot', pivot: TRUN, axis: [1, 0, 0], perElevationDegree: -1, range: [-5, 72], travel: 1 },
    recoil: { parent: 'otochlaven', kind: 'trans', shift: [0, 0, -RECOIL] },
    cyl_body: { parent: 'otocvez', kind: 'rot', pivot: low, axis: [1, 0, 0], body: CYL.body },
    cyl_rod: { parent: 'otochlaven', kind: 'rot', pivot: up0, axis: [1, 0, 0], rod: CYL.rod },
  },
  cylinder: { length: [Math.min(...lens), Math.max(...lens)], table: cylTable },
  period: PERIOD,
  joints,
  crew: require('./crew/places.js'),                      // этап 5: прокси наводчика и заряжающего
  deploy: Object.fromEntries(Object.entries(bones).map(([k, b]) => {
    const { dep, ...o } = b;
    return [k, o];
  })),
};
fs.mkdirSync(path.dirname(path.resolve(AXES)), { recursive: true });
fs.writeFileSync(AXES, JSON.stringify(axes, (k, v) => (typeof v === 'number' ? +v.toFixed(5) : v), 1));

// ---------- в MLOD ----------
const model = M_.read(IN), reference = M_.read(IN), gun = M_.read(GUN);
const li = model.lods.findIndex(l => l.name === 'res 1');
const mesh = G.fromLod(model.lods[li]);
const SIGN = C.windingSign(model);
const paint = C.paintOf(mesh, /m1151_ext_d_co\.paa .*m1151_ext\.rvmat/i);
if (!paint) throw new Error('нет краски кузова');

const fresh = [];
for (const part of parts) {
  C.ensureSel(mesh, part.bone);
  fresh.push(...C.solid(mesh, part.polys, paint, [part.bone, ...paint.sel], new Map(), SIGN).faces);
}

// узлы M119: грань переносится, если все её точки в выделении узла
const DONOR = ['otocvez', 'otochlaven', 'recoil', 'handleelev', 'handleelevw'];
const g = G.fromLod(gun.lods.find(l => l.name === 'res 1'));
const shift = S.sub(TRUN, MEASURE.gun.m119_trunnion);
const gp = (p) => add([p[0], p[1], -p[2]], shift);       // m119 стоит на нуле: замеры = (x, y, -z)
const map = new Map(), donor = [], taken = {};
for (const f of g.faces) {
  if (C.isProxy(f)) continue;
  const node = DONOR.find(n => f.v.every(c => g.points[c.i].w[n]));
  if (!node) continue;
  taken[node] = (taken[node] || 0) + 1;
  C.ensureSel(mesh, node);
  const v = f.v.map(c => {
    let i = map.get(c.i);
    if (i === undefined) {
      i = G.addPoint(mesh, C.toM(gp(g.points[c.i].p)), { [node]: g.points[c.i].w[node] }, g.points[c.i].flags);
      map.set(c.i, i);
    }
    // MLOD обеих моделей отражён одинаково: нормали и обход переносятся как есть
    return { i, n: c.n.slice(), uv: mesh.uvIds.map((_, k) => (c.uv[k] || c.uv[0] || c.uvFace).slice()), uvFace: c.uvFace.slice() };
  });
  donor.push({ v, tex: f.tex, mat: f.mat, flags: f.flags, sel: new Set() });
}
for (const n of DONOR) if (!taken[n]) throw new Error('M119: нет граней узла ' + n);

// порядок материалов RHS не трогается: свои и орудийные грани — после последней грани краски кузова
let at = -1;
mesh.faces.forEach((f, i) => { if (C.matKey(f) === paint.key) at = i; });
mesh.faces.splice(at + 1, 0, ...fresh, ...donor);

const nBefore = model.lods[li].faces.length;
model.lods[li] = G.toLod(mesh, () => true);
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write(model, OUT);

// порядок донора проверяется без граней M119 (их материала у M1152 нет)
const gunKeys = new Set(donor.map(C.matKey));
const rest = G.fromLod(model.lods[li]);
rest.faces = rest.faces.filter(f => !gunKeys.has(C.matKey(f)));
console.log('порядок материалов против донора:', misplaced(G.toLod(rest, () => true), reference.lods[li], { keepRuns: true }) || 'без нарушений');
console.log('res 1:', nBefore, '->', model.lods[li].faces.length, 'граней; своих тел', parts.length, '; из M119', JSON.stringify(taken));
console.log('цилиндр подъёма: длина', axes.cylinder.length.map(x => x.toFixed(3)).join('..'), 'при корпусе и штоке по', CYL.body);
for (const s of ['l', 'r']) console.log('подкос', s, 'длина поход/разложен', bones['brace_' + s].lengths.map(x => x.toFixed(3)).join(' / '));
