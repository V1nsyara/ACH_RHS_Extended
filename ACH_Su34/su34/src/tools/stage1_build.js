// Этап 1: модель донора (MLOD от Dep3d) -> модель под Arma 3.
// node stage1_build.js            (из любой папки; пути считаются от расположения скрипта)
// Вход:  su34/models/donor/su34.p3d (и su34Wreck.p3d)
// Выход: addons/ACH_Su34/ACH_Su34.p3d, ACH_Su34_wreck.p3d; su34/src/stage1_points.json
// Координаты MLOD: X влево, Y вверх, нос в -Z. В коде ниже «fz» — вперёд (= -z).
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '../..');                 // ACH_Su34/su34
const ADDON = path.join(ROOT, '../addons/ACH_Su34');
const E = require(path.join(ROOT, '../../_kit/lib/mlod_edit.js'));
const gear = require('./stage5_wheels.js');
const nozzles = require('./stage6_nozzles.js');
const nose = require('./stage7_nose.js');
const pylons = require('./stage8_pylons.js');
const bevel = require('./stage9_bevel.js');
const burner = require('./stage11_afterburner.js');

const PFX = 'ACH_Su34\\data\\';
const CLEAR = '#(argb,8,8,3)color(0,0,0,0,ca)';
const RETEX = [
  [/^ca\\air3\\su34\\data\\/i, PFX],
  [/^ca\\wheeled\\data\\clear_empty\.paa$/i, CLEAR],
  [/^ca\\air\\data\\bis_klan\.paa$/i, CLEAR],
  [/^ca\\air\\data\\(empty_nzw|flare_lights_front)\.rvmat$/i, ''],
  [/^ca\\data\\penetration\\iron\.rvmat$/i, 'a3\\data_f\\penetration\\metal.rvmat'],
  [/^ca\\data\\penetration\\metalplate\.rvmat$/i, 'a3\\data_f\\penetration\\metal_plate.rvmat'],
  [/^ca\\data\\penetration\\rubber\.rvmat$/i, 'a3\\data_f\\penetration\\tyre.rvmat'],
  [/^ca\\data\\penetration\\plexiplate\.rvmat$/i, 'a3\\data_f\\penetration\\plexiglass.rvmat'],
];
const retex = (s) => { for (const [re, to] of RETEX) if (re.test(s)) return s.replace(re, to); return s; };

const PROXY_PILOT = 'proxy:\\a3\\Data_f\\proxies\\Heli_Light_02\\pilot.001';
const PROXY_GUNNER = 'proxy:\\a3\\Data_f\\proxies\\Heli_Light_02\\gunner.001';
const PROXY_PYLON = (i) => 'proxy:\\A3\\Weapons_F\\DynamicLoadout\\PylonPod_3x_Missile_AGM_02_F.' + String(i).padStart(3, '0');
const PROXY_FLAG = 'proxy:\\a3\\Air_F\\Data\\Plane_Flag_medium_inv_F.001';
const PROXY_FLASH = 'proxy:\\a3\\weapons_f\\data\\zasleh3_proxy.001';

// таз пилота в позе rhs_PAKFA_Pilot совмещён с тазом донорской позы Su34_Pilot: середина кресел x = ±0,40
const CREW = { pilot: [0.40, -0.17, 5.54], gunner: [-0.39, -0.17, 5.54] };   // [x, y, fz]

const V = {
  add: (a, b) => a.map((v, k) => v + b[k]), sub: (a, b) => a.map((v, k) => v - b[k]),
  mul: (a, s) => a.map(v => v * s), dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: (a) => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); },
};
const P = (L, i) => E.pt(L, i);
const bbox = (pts) => {
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (const p of pts) for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], p[k]); mx[k] = Math.max(mx[k], p[k]); }
  return { mn, mx, c: mn.map((v, k) => (v + mx[k]) / 2) };
};
const sel = (L, name) => E.selections(L).find(s => s.name.toLowerCase() === name.toLowerCase());

function proxyFaces(L) {
  const set = new Set();
  for (const s of E.selections(L)) if (s.name.startsWith('proxy:')) for (const f of s.faces) set.add(f);
  return set;
}
function triangles(L) {
  const skip = proxyFaces(L), out = [];
  L.faces.forEach((f, i) => { if (!skip.has(i)) for (let k = 2; k < f.n; k++) out.push([P(L, f.v[0][0]), P(L, f.v[k - 1][0]), P(L, f.v[k][0])]); });
  return out;
}
// пересечения луча, параллельного оси axis, с треугольниками: значения координаты axis
function hits(tris, axis, at) {
  const [i, j] = [0, 1, 2].filter(k => k !== axis), out = [];
  for (const [a, b, c] of tris) {
    const d = (b[j] - c[j]) * (a[i] - c[i]) + (c[i] - b[i]) * (a[j] - c[j]);
    if (Math.abs(d) < 1e-9) continue;
    const u = ((b[j] - c[j]) * (at[i] - c[i]) + (c[i] - b[i]) * (at[j] - c[j])) / d;
    const v = ((c[j] - a[j]) * (at[i] - c[i]) + (a[i] - c[i]) * (at[j] - c[j])) / d;
    if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6) continue;
    out.push(u * a[axis] + v * b[axis] + (1 - u - v) * c[axis]);
  }
  return out.sort((x, y) => x - y);
}

// начало прокси — вершина прямого угла; шаблон — смещения вершин грани относительно неё
function proxyInfo(L, s) {
  const f = L.faces[s.faces[0]], pts = f.v.slice(0, f.n).map(v => P(L, v[0]));
  let best = 9, o = 0;
  for (let i = 0; i < 3; i++) {
    const a = V.norm(V.sub(pts[(i + 1) % 3], pts[i])), b = V.norm(V.sub(pts[(i + 2) % 3], pts[i]));
    const c = Math.abs(V.dot(a, b)); if (c < best) { best = c; o = i; }
  }
  return { origin: pts[o], shape: pts.map(p => V.sub(p, pts[o])) };
}

function addProxy(L, name, origin, shape, extra = []) {
  E.appendGeometry(L, { points: shape.map(s => V.add(origin, s)), faces: [{ v: [0, 1, 2], sels: [name, ...extra] }] });
}
function addPoints(L, pts) {   // {имя: [[x,y,z]]}
  const points = [], pointSels = {};
  for (const [name, list] of Object.entries(pts)) pointSels[name] = list.map(p => { points.push(p); return points.length - 1; });
  E.appendGeometry(L, { points, faces: [], pointSels });
}
// добавить в выделение грани (и их точки), создать выделение при необходимости
function selectFaces(L, name, faces) {
  const nP = L.points.length / 3, nF = L.faces.length;
  let t = L.tags.find(x => x.name === name);
  if (!t) { t = { active: 1, name, data: Buffer.alloc(nP + nF) }; L.tags.splice(L.tags.findIndex(x => x.name.startsWith('#')), 0, t); }
  for (const i of faces) { t.data[nP + i] = 1; const f = L.faces[i]; for (let k = 0; k < f.n; k++) t.data[f.v[k][0]] = 1; }
}

function components(L) {   // связные куски по совпадающим точкам
  const key = (p) => P(L, p).map(v => v.toFixed(3)).join();
  const par = new Map();
  const find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
  const skip = proxyFaces(L);
  L.faces.forEach((f, i) => {
    if (skip.has(i)) return;
    const k = f.v.slice(0, f.n).map(v => key(v[0]));
    for (const a of k) if (!par.has(a)) par.set(a, a);
    for (let j = 1; j < k.length; j++) par.set(find(k[j]), find(k[0]));
  });
  const out = new Map();
  L.faces.forEach((f, i) => { if (skip.has(i)) return; const r = find(key(f.v[0][0])); (out.get(r) || out.set(r, []).get(r)).push(i); });
  return [...out.values()].map(faces => ({ faces, ...bbox(faces.flatMap(i => L.faces[i].v.slice(0, L.faces[i].n).map(v => P(L, v[0])))) }));
}

// Обход грани относительно хранимой (внутрь) нормали — по граням самой модели.
function windingSign(L) {
  let s = 0;
  for (const f of L.faces.slice(0, 2000)) {
    if (!f.tex) continue;
    const [a, b, c] = [0, 1, 2].map(k => P(L, f.v[k][0]));
    const n = [0, 1, 2].map(k => L.normals[f.v[0][1] * 3 + k]);
    s += Math.sign(V.dot(V.cross(V.sub(b, a), V.sub(c, a)), n));
  }
  return s >= 0 ? 1 : -1;
}

// Цифра бортового номера: сетка DIGIT.nu×nv клеток, положенная на борт лучами по X.
// side +1 левый борт, -1 правый; fz0 — край цифры, с которого её читают; y — середина.
const DIGIT = { w: 0.32, h: 0.46, gap: 0.05, lift: 0.014, nu: 4, nv: 6 };
const NUMBER = { fz: 7.13, y: -0.30 };
function addDigit(L, tris, sign, name, side, fzLeft) {
  const points = [], uvs = [];
  const dir = side > 0 ? -1 : 1;                 // слева читают от носа к хвосту, справа наоборот
  const { nu, nv } = DIGIT;
  for (let r = 0; r <= nv; r++) for (let c = 0; c <= nu; c++) {
    const u = c / nu, v = r / nv;
    const fz = fzLeft + dir * DIGIT.w * u, y = NUMBER.y + DIGIT.h * (0.5 - v);
    const xs = hits(tris, 0, [0, y, -fz]);
    const x = side > 0 ? xs[xs.length - 1] : xs[0];
    if (x === undefined) throw new Error(`${L.name}: номер мимо борта (${name})`);
    // цифры RHS нарисованы в квадрате, а клетка уже (w < h): берётся средняя полоса картинки, пропорции цифры целы
    points.push([x + side * DIGIT.lift, y, -fz]); uvs.push([0.5 + (u - 0.5) * DIGIT.w / DIGIT.h, v]);
  }
  const faces = [];
  for (let r = 0; r < nv; r++) for (let c = 0; c < nu; c++) {
    const w0 = nu + 1;
    let q = [r * w0 + c, r * w0 + c + 1, (r + 1) * w0 + c + 1, (r + 1) * w0 + c];
    let out = V.norm(V.cross(V.sub(points[q[1]], points[q[0]]), V.sub(points[q[3]], points[q[0]])));
    if (Math.sign(out[0]) !== side) out = V.mul(out, -1);
    const inward = V.mul(out, -1);
    const w = Math.sign(V.dot(V.cross(V.sub(points[q[1]], points[q[0]]), V.sub(points[q[2]], points[q[0]])), inward));
    if (w !== sign) q = [q[0], q[3], q[2], q[1]];
    faces.push({ v: q, uv: q.map(i => uvs[i]), n: q.map(() => inward), tex: CLEAR, mat: '', sels: [name] });
  }
  E.appendGeometry(L, { points, faces });
}

// ---------------------------------------------------------------------------------------------------
const M = E.read(path.join(ROOT, 'models/donor/su34.p3d'));
M.lods = M.lods.filter(l => !/^Shadow 110[23]0$/.test(l.name));           // буферы теней из декомпиляции
const lod = (n) => M.lods.find(l => l.name === n);
const R1 = lod('res 1');
const sign = windingSign(R1);
// этап 5: стойки под новую колею и тележку, новые колёса — до всех расчётов по модели
gear.moveGear(M); gear.movePoints(M); gear.rebuildWheels(M, E, sign);
nozzles.rebuildNozzles(M, E, sign);                                                   // этап 6
nose.morphNose(M);                                                                   // этап 7
pylons.rebuildPylons(M, E, sign);                                                      // этап 8
const r1Tris = triangles(R1);

// 1. прокси донора: начала пилонов, форма прокси экипажа и флага
const donorProxy = {};
for (const s of E.selections(R1)) if (s.name.startsWith('proxy:')) donorProxy[s.name.split('\\').pop().toLowerCase()] = proxyInfo(R1, s);
const need = (k) => { const v = donorProxy[k]; if (!v) throw new Error('у донора нет прокси ' + k); return v; };
// порядок = порядок пилонов в config.cpp: нечётные левые
const PYLONS = ['r73_proxy.10', 'r73_proxy.09', 'r73_proxy.08', 'r73_proxy.07', 's8_launcher_aircraft.01', 's8_launcher_aircraft.02',
  'ch29_proxy.06', 'ch29_proxy.05', 'ch29_proxy.04', 'ch29_proxy.03', 'ch29_proxy.01', 'ch29_proxy.02'].map((k, n) => {
  if (n >= 2) return pylons.POINTS[n - 2];   // этап 8: под новыми балками
  const o = need(k).origin;
  // у Arma 2 точка пилона — ось ракеты; у Arma 3 — низ балки: поднять до первой поверхности над точкой
  let h = Infinity;
  for (const dz of [-0.3, -0.1, 0, 0.1, 0.3]) for (const y of hits(r1Tris, 1, [o[0] * 0.9995, 0, o[2] + dz])) if (y > o[1] + 0.02 && y - o[1] < h) h = y - o[1];
  if (!(h < 0.4)) throw new Error('пилон без поверхности над точкой: ' + k);
  return [o[0], o[1] + h, o[2]];
});
const crewShape = need('pilot.001').shape, flag = need('flag_plane_big.001');
const pylonShape = need('ch29_proxy.01').shape;

// 2. положения по модели: колёса, сопла
const wheelNames = ['wheel_1_1', 'wheel_2_1', 'wheel_2_2', 'wheel_3_1', 'wheel_3_2'];
const WHEELS = Object.fromEntries(wheelNames.map(n => {
  const b = bbox(sel(R1, n).pts.map(i => P(R1, i)));
  return [n, { c: b.c, r: (b.mx[1] - b.mn[1]) / 2 }];
}));
const nozzle = (side) => {
  let z = -1e9;
  for (let i = 0; i < R1.points.length / 3; i++) {
    const p = P(R1, i);
    if (p[0] * side > 0.6 && p[0] * side < 1.8 && p[1] > -1.8 && p[1] < -0.2 && p[2] > z) z = p[2];
  }
  const ring = [];
  for (let i = 0; i < R1.points.length / 3; i++) {
    const p = P(R1, i);
    if (p[0] * side > 0.6 && p[0] * side < 1.8 && p[1] > -1.8 && p[1] < -0.2 && p[2] > z - 0.05) ring.push(p);
  }
  const c = bbox(ring).c; return [c[0], c[1], z];
};
const NOZZLES = [nozzle(1), nozzle(-1)];
const belly = (fz) => { const ys = hits(r1Tris, 1, [0.001, 0, -fz]); return [0, ys[0] - 0.08, -fz]; };
const gun = bbox(sel(lod('Memory'), 'machinegun').pts.map(i => P(lod('Memory'), i))).c;
// Прицельные камеры (этап 3). Вид из точки, поэтому она ниже обводов перед ней: у носа под фюзеляжем y = -1,21.
// camera — «Платан» штурмана за нишей передней стойки; pilotCam — узкая передняя станция лётчика под носом.
const camera = [0, -1.35, -2.0];
const pilotCam = [0, -1.57, -11.0];          // этап 7: нос опущен и удлинён, низ перед камерой теперь −1,38…−1,45
// Основная стойка в модели вытянута (низ колёс на 0,40 м ниже переднего). Точки колёс PhysX — в обжатом
// положении на земле; саму стойку поднимает анимация damper (model.cfg), ход тот же, что у донора.
const MAIN_STATIC = 0.40;

const MEM = {
  chamber_1: [gun], chamber_1_dir: [[gun[0], gun[1], gun[2] - 1]],
  mgun_eject_pos: [[gun[0], gun[1] - 0.15, gun[2] + 0.4]], mgun_eject_dir: [[gun[0] - 0.2, gun[1] - 1, gun[2] + 0.6]],
  exhaust1: [NOZZLES[0]], exhaust1_dir: [V.add(NOZZLES[0], [0, 0, 1])],
  exhaust2: [NOZZLES[1]], exhaust2_dir: [V.add(NOZZLES[1], [0, 0, 1])],
  pilotcamera_pos: [pilotCam], pilotcamera_dir: [V.add(pilotCam, [0, 0, -0.25])],
  pilotcamera_roth_axis: [V.add(pilotCam, [0, 0.25, 0]), V.add(pilotCam, [0, -0.25, 0])],
  pilotcamera_rotv_axis: [V.add(pilotCam, [-0.25, 0, 0]), V.add(pilotCam, [0.25, 0, 0])],
  gunnerview: [camera], gunnerview_dir: [V.add(camera, [0, 0, -0.25])],
  ach_wso_turret_axis: [V.add(camera, [0, -0.25, 0]), V.add(camera, [0, 0.25, 0])],
  ach_wso_gun_axis: [V.add(camera, [-0.25, 0, 0]), V.add(camera, [0.25, 0, 0])],
  pos_eject_l: [[CREW.pilot[0], -0.3, -CREW.pilot[2] + 0.1]], pos_eject_r: [[CREW.gunner[0], -0.3, -CREW.gunner[2] + 0.1]],
  pos_eject_canopy: [[0, 1.2, -5.6]],
  taskmarker_1_pos: [[0, 2.5, 0]],
};
for (const [n, w] of Object.entries(WHEELS)) {
  const up = n === 'wheel_1_1' ? 0 : MAIN_STATIC;
  MEM[n + '_center'] = [[w.c[0], w.c[1] + up, w.c[2]]];
  MEM[n + '_rim'] = [[w.c[0], w.c[1] + up - w.r, w.c[2]]];
}

// 3. видимые LOD'ы, кабина, тени, коллизии: прокси и выделения
const isVis = (L) => /^res [1-7]$/.test(L.name);
const isCockpit = (L) => L.name === 'View Pilot' || L.name === 'View Gunner';
for (const L of M.lods) {
  const prox = E.selections(L).filter(s => s.name.startsWith('proxy:'));
  if (L.name !== 'Wreck' && prox.length) {
    const dF = new Uint8Array(L.faces.length), dP = new Uint8Array(L.points.length / 3);
    for (const s of prox) { for (const f of s.faces) dF[f] = 1; for (const p of s.pts) dP[p] = 1; }
    E.deleteInLod(L, dF, dP);
    E.dropTags(L, prox.map(s => s.name));
  }
  for (const f of L.faces) { f.tex = retex(f.tex); f.mat = retex(f.mat); }

  const vis = isVis(L), cockpit = isCockpit(L), shadow = L.name === 'Shadow 10000', fire = L.name === 'Fire Geometry';

  if ((vis && L.res < 6.5) || cockpit) {                      // фонарь: всё остекление
    const glass = L.faces.map((f, i) => (/su34_skla/i.test(f.mat) ? i : -1)).filter(i => i >= 0);
    if (glass.length) {
      selectFaces(L, 'canopy', glass);
      // остекление донора лежит в кости damagehide; вершина может быть только в одной кости
      const hide = sel(L, 'damagehide');
      if (hide) for (const i of sel(L, 'canopy').pts) hide.tag.data[i] = 0;
    }
  }
  if (cockpit || vis) {                                       // кресла: мелкие куски в зоне кресел
    const seats = components(L).filter(c => -c.mx[2] > 4.9 && -c.mn[2] < 5.95 && c.faces.length < 1000
      && (cockpit || (c.mn[1] > -0.6 && (c.mn[0] > 0 || c.mx[0] < 0))));   // снаружи в той же зоне стойка шасси и козырёк
    selectFaces(L, 'seat_l', seats.filter(c => c.c[0] > 0).flatMap(c => c.faces));
    selectFaces(L, 'seat_r', seats.filter(c => c.c[0] < 0).flatMap(c => c.faces));
  }
  if (vis && L.res < 4.5) {                                   // бортовой номер, по две цифры на борт
    const tris = triangles(L);
    for (const [side, tag] of [[1, 'l'], [-1, 'r']]) {
      const total = DIGIT.w * 2 + DIGIT.gap;
      const start = side > 0 ? NUMBER.fz : NUMBER.fz - total;   // край у первой цифры
      addDigit(L, tris, sign, `number_${tag}1`, side, start);
      addDigit(L, tris, sign, `number_${tag}2`, side, start + (side > 0 ? -1 : 1) * (DIGIT.w + DIGIT.gap));
    }
  }

  if ((vis && L.res < 6.5) || cockpit || shadow || fire) {
    addProxy(L, PROXY_PILOT, [CREW.pilot[0], CREW.pilot[1], -CREW.pilot[2]], crewShape);
    addProxy(L, PROXY_GUNNER, [CREW.gunner[0], CREW.gunner[1], -CREW.gunner[2]], crewShape);
  }
  if (vis || cockpit || shadow || fire || ['Geometry', 'View Geometry', 'Memory'].includes(L.name))
    PYLONS.forEach((o, i) => addProxy(L, PROXY_PYLON(i + 1), o, pylonShape));
  if (vis) addProxy(L, PROXY_FLAG, flag.origin, flag.shape);
  if (vis && L.res < 3.5) addProxy(L, PROXY_FLASH, gun, [[0, 0, 0], [-1, 0, 0], [0, 2, 0]], ['zasleh']);
  if (L.name === 'Wreck') {
    const s = prox[0];
    s.tag.name = 'proxy:\\ACH_Su34\\ACH_Su34_wreck.001';
  }
}

// 4. Memory
addPoints(lod('Memory'), MEM);
// кости камер: выделение кости = точки, которые она двигает (ось — в родительской кости)
{
  const m = lod('Memory');
  const nP = m.points.length / 3;
  const idx = (n) => sel(m, n).pts;
  const bone = (name, list) => {
    const data = Buffer.alloc(nP + m.faces.length);
    for (const n of list) for (const i of idx(n)) data[i] = 1;
    m.tags.splice(m.tags.findIndex(x => x.name.startsWith('#')), 0, { active: 1, name, data });
  };
  bone('pilotcamera_h', ['pilotcamera_rotv_axis']);
  bone('pilotcamera_v', ['pilotcamera_pos', 'pilotcamera_dir']);
  bone('ach_wso_turret', ['ach_wso_gun_axis']);
  bone('ach_wso_gun', ['gunnerview', 'gunnerview_dir']);
}

// 5. HitPoints и одноимённые выделения в Fire Geometry
const fire = lod('Fire Geometry');
const HIT = {
  hithull: [1, 5, 9, 11, 19, 20], hitengine: [7, 10, 21], hitengine2: [8, 13, 22], hitfuel: [2], hitfuel2: [6],
  hitavionics: [23, 40], hitlaileron: [14], hitraileron: [12], hitlcelevator: [15], hitrelevator: [18],
  hitlcrudder: [16], hitrrudder: [17], hitglass1: [43, 44], hitglass2: [47, 48], hitglass3: [41, 42, 45, 46],
};
const hpts = {};
for (const [name, comps] of Object.entries(HIT)) {
  hpts[name] = [];
  for (const n of comps) {
    const s = sel(fire, 'component' + String(n).padStart(2, '0'));
    if (!s || !s.faces.length) throw new Error('нет тела component' + n);
    hpts[name].push(bbox(s.pts.map(i => P(fire, i))).c);
    selectFaces(fire, name, s.faces);
  }
}
const lights = { light_l: 'light_1_1_source', light_r: 'light_1_2_source' };
for (const [n, src] of Object.entries(lights)) hpts[n] = [bbox(sel(lod('Memory'), src).pts.map(i => P(lod('Memory'), i))).c];
const HP = {
  major: R1.major, minor: R1.minor, flags: R1.flags, points: new Float32Array(0), pflags: new Uint32Array(0),
  normals: new Float32Array(0), faces: [], tags: [{ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) }], res: Math.fround(5e15), name: 'HitPoints',
};
addPoints(HP, hpts);
M.lods.splice(M.lods.indexOf(lod('Memory')) + 1, 0, HP);

// 6. Geometry PhysX: корпус без колёс (колёса даёт PhysX), без прокси и без основных стоек (component21, 22):
// они в 0,13 м от земли и цепляют её при обжатии; у МиГ-29 RHS и Plane_Fighter_02 стоек в этом LOD нет
const geo = lod('Geometry');
const wheelComps = new Set();
for (const n of ['component17', 'component18', 'component19', 'component21', 'component22']) for (const f of sel(geo, n).faces) wheelComps.add(f);
const prox = proxyFaces(geo);
const phx = E.copyLod(geo, (i) => !wheelComps.has(i) && !prox.has(i));
E.dropTags(phx, ['#Mass#', ...E.selections(phx).filter(s => !s.pts.length || s.name.startsWith('proxy:')).map(s => s.name)]);
phx.res = Math.fround(4e13); phx.name = 'Geometry PhysX';
M.lods.splice(M.lods.indexOf(geo) + 1, 0, phx);

fs.mkdirSync(ADDON, { recursive: true });
console.log('фаски', JSON.stringify(bevel.bevelParts(M, E, sign)));                    // этап 9
console.log('форсаж', JSON.stringify(burner.addAfterburner(M, E)));                   // этап 11
E.write(M, path.join(ADDON, 'ACH_Su34.p3d'));

// 7. обломки: та же замена путей
const W = E.read(path.join(ROOT, 'models/donor/su34Wreck.p3d'));
W.lods = W.lods.filter(l => !/^Shadow 110[23]0$/.test(l.name));
for (const L of W.lods) {
  const wp = E.selections(L).filter(s => s.name.startsWith('proxy:'));
  if (wp.length) {
    const dF = new Uint8Array(L.faces.length), dP = new Uint8Array(L.points.length / 3);
    for (const s of wp) { for (const f of s.faces) dF[f] = 1; for (const p of s.pts) dP[p] = 1; }
    E.deleteInLod(L, dF, dP); E.dropTags(L, wp.map(s => s.name));
  }
  for (const f of L.faces) { f.tex = retex(f.tex); f.mat = retex(f.mat); }
}
E.write(W, path.join(ADDON, 'ACH_Su34_wreck.p3d'));

const round = (o) => JSON.parse(JSON.stringify(o, (k, v) => (typeof v === 'number' ? +v.toFixed(3) : v)));
fs.writeFileSync(path.join(__dirname, '../stage1_points.json'), JSON.stringify(round({ pylons: PYLONS, crew: CREW, wheels: WHEELS, memory: MEM, hitpoints: hpts }), null, 1));
console.log('пилоны [x, y, z MLOD]:'); PYLONS.forEach((p, i) => console.log(' ', i + 1, p.map(v => v.toFixed(2)).join(' ')));
console.log('сопла', NOZZLES.map(n => n.map(v => v.toFixed(2)).join(' ')).join(' | '));
console.log('колёса', Object.entries(WHEELS).map(([n, w]) => `${n} r=${w.r.toFixed(2)}`).join(', '));
for (const L of M.lods) console.log(L.name.padEnd(20), 'граней', L.faces.length, 'точек', L.points.length / 3);
