// Этап 9: правки LAV-AD по тесту 2026-12-26. Шаг vehicle.json — правит только копию модели.
//  1. десантное отделение за задней стенкой отделения башни убирается (десанта нет, видеть его неоткуда);
//  2. низ половин башни за кругом погона закрывается: полость половин открыта вниз, снаружи было видно её изнутри;
//  3. плоскость защиты от воды (antiwater) переносится за непрозрачные грани: грани, нарисованные после неё и лежащие
//     за ней, движок не показывал — дыра под пушкой.
// Замеры: X влево, Y вверх, Z вперёд; MLOD: z = -Z.
'use strict';
const E = require('../../../../_kit/lib/mlod_edit.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');

const VISUAL = /^(res [1-6]|View Gunner|View Cargo)$/;
const PLATE = /^(res [1-4]|View Gunner)$/;                      // где есть полые половины башни

// ---------- десантное отделение ----------
const REAR_WALL = 1.66;                                          // MLOD z задней стенки отделения башни (turret_well.Z_REAR)
const INTERIOR = /lav(_hq)?_int/i;
const WATER = /antiwater/i;
const isProxy = (f) => [...f.sel].some(n => n.startsWith('proxy:'));

// связные куски по совпадающим точкам
function islands(M, faces) {
  const par = new Map();
  const find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
  const key = (i) => M.points[i].p.map(x => Math.round(x * 2e3)).join(',');
  for (const f of faces) {
    const k = f.v.map(c => key(c.i));
    for (const q of k) if (!par.has(q)) par.set(q, q);
    for (const q of k.slice(1)) par.set(find(q), find(k[0]));
  }
  const out = new Map();
  for (const f of faces) { const r = find(key(f.v[0].i)); (out.get(r) || out.set(r, []).get(r)).push(f); }
  return [...out.values()];
}

function compartment(M) {
  const behind = M.faces.filter(f => !isProxy(f) && INTERIOR.test(f.tex) && f.v.every(c => M.points[c.i].p[2] > REAR_WALL));
  const drop = new Set();
  for (const isl of islands(M, behind)) {
    // ремни сумок и канистр снаружи кормы нарисованы той же текстурой салона: целиком за бортом, у самой кормы
    const p = isl.flatMap(f => f.v.map(c => M.points[c.i].p));
    if (p.every(q => Math.abs(q[0]) >= 0.98 && q[2] >= 2.55)) continue;
    for (const f of isl) drop.add(f);
  }
  M.faces = M.faces.filter(f => !drop.has(f));
  return drop.size;
}

// ---------- низ половин башни ----------
const AXIS = [0.126, -0.758], R = 0.940, SEG = 72;               // чуть внутри наружного радиуса погона 0,945
const Y = 2.167;                                                 // на 2 мм выше нижней кромки стенок половин (2,165)
// контуры половин на этой высоте (turret.py, LEFT / RIGHT), разбитые на выпуклые части; (x, Z)
const FOOT = [
  [[0.385, 0.120], [0.923, 0.120], [1.250, -0.905], [0.385, -0.860]],
  [[0.385, -0.860], [1.250, -0.905], [0.530, -1.300]],
  [[0.530, -1.300], [1.250, -0.905], [1.246, -1.495], [0.530, -1.495]],
  [[-0.070, 0.120], [-0.607, 0.120], [-0.975, -0.960], [-0.805, -1.700], [-0.070, -1.700]],
];

function clip(poly, d) {                                         // остаётся то, где d <= 0
  const out = [];
  for (let k = 0; k < poly.length; k++) {
    const a = poly[k], b = poly[(k + 1) % poly.length], da = d(a), db = d(b);
    if (da <= 0) out.push(a);
    if ((da < 0 && db > 0) || (da > 0 && db < 0)) { const t = da / (da - db); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
  }
  return out;
}
const area2 = (p) => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) / 2;

// выпуклый многоугольник минус круг погона (многоугольник из SEG граней)
function outsideRing(poly) {
  const out = [];
  let cur = poly;
  for (let i = 0; i < SEG && cur.length > 2; i++) {
    const a = 2 * Math.PI * (i + 0.5) / SEG, nx = Math.cos(a), nz = Math.sin(a), h = R * Math.cos(Math.PI / SEG);
    const d = (q) => (q[0] - AXIS[0]) * nx + (q[1] - AXIS[1]) * nz - h;     // > 0 — снаружи этой грани круга
    const part = clip(cur, (q) => -d(q));
    if (part.length > 2 && Math.abs(area2(part)) > 1e-5) out.push(part);
    cur = clip(cur, d);
  }
  return out;
}

// развёртка: плоская проекция крыши той же половины (та же краска, меняется вместе с окраской машины)
function roofMap(M, side) {
  let best = null, size = 0;
  for (const f of M.faces) {
    if (!f.sel.has('otocvez') || !/ach_lav_ad_[a-z]+_co/i.test(f.tex) || /glass/i.test(f.mat)) continue;
    const p = f.v.map(c => M.points[c.i].p);
    if (!p.every(q => Math.abs(q[1] - 2.655) < 0.002 && q[0] * side > 0)) continue;
    const s = G.area(M, f);
    if (s > size) { size = s; best = f; }
  }
  if (!best) throw new Error('нет грани крыши башни для развёртки');
  const q = best.v.map(c => ({ x: M.points[c.i].p[0], z: -M.points[c.i].p[2], uv: c.uvFace }));
  const [a, b] = [q[0], q[1]];
  let c = q[2];
  const det = (p) => (b.x - a.x) * (p.z - a.z) - (p.x - a.x) * (b.z - a.z);
  for (const p of q.slice(2)) if (Math.abs(det(p)) > Math.abs(det(c))) c = p;
  const D = det(c);
  const map = (x, z) => [0, 1].map(k => {
    const du = ((b.uv[k] - a.uv[k]) * (c.z - a.z) - (c.uv[k] - a.uv[k]) * (b.z - a.z)) / D;
    const dv = ((c.uv[k] - a.uv[k]) * (b.x - a.x) - (b.uv[k] - a.uv[k]) * (c.x - a.x)) / D;
    return a.uv[k] + du * (x - a.x) + dv * (z - a.z);
  });
  return { map, tex: best.tex, mat: best.mat };
}

function plate(M) {
  const roof = { 1: roofMap(M, 1), '-1': roofMap(M, -1) };
  const points = [], faces = [];
  for (const foot of FOOT) for (const part of outsideRing(foot)) {
    const side = part.reduce((s, q) => s + q[0], 0) > 0 ? 1 : -1;
    const { map, tex, mat } = roof[side];
    for (let k = 1; k + 1 < part.length; k++) {
      const tri = [part[0], part[k], part[k + 1]];
      if (Math.abs(area2(tri)) < 1e-6) continue;
      for (const up of [-1, 1]) {                                // низ виден снаружи, верх — из полости половины
        // обход: векторное произведение в замерах смотрит в видимую сторону; по Y это знак -area2 в (x, Z)
        const t = Math.sign(-area2(tri)) === up ? tri : [tri[0], tri[2], tri[1]];
        const base = points.length;
        for (const [x, z] of t) points.push([x, Y, -z]);
        faces.push({ v: [base, base + 1, base + 2], uv: t.map(([x, z]) => map(x, z)), n: t.map(() => [0, -up, 0]),
          tex, mat, sels: ['zbytek', 'camo_ad', 'otocvez', 'ach_turret_floor'] });
      }
    }
  }
  return { points, faces };
}

// ---------- antiwater ----------
function waterLast(M) {
  const water = M.faces.filter(f => WATER.test(f.tex + ' ' + f.mat));
  if (!water.length) return 0;
  const rest = M.faces.filter(f => !WATER.test(f.tex + ' ' + f.mat));
  let last = -1;
  rest.forEach((f, i) => { if (/ach_lav_ad_/i.test(f.tex)) last = i; });
  if (last < 0) return 0;
  rest.splice(last + 1, 0, ...water);
  M.faces = rest;
  return water.length;
}

function fixes(file) {
  if (!/ACH_LAV_AD_Stinger/i.test(file)) return [];
  const { reorderLike } = require('../../../../_kit/lib/face_order.js');
  const MLOD = require('../../../../_kit/lib/mlod.js');
  const path = require('path'), fs = require('fs');
  const root = path.join(__dirname, '..', '..', '..');
  const order = JSON.parse(fs.readFileSync(path.join(root, 'vehicle.json'), 'utf8')).faceOrder;
  const ref = MLOD.read(path.join(root, order.reference['ACH_LAV_AD_Stinger.p3d']));
  const model = E.read(file), done = [];
  for (let i = 0; i < model.lods.length; i++) {
    const name = model.lods[i].name;
    if (!name || !VISUAL.test(name)) continue;
    if (E.selections(model.lods[i]).some(s => s.name === 'ach_turret_floor')) continue;   // уже правлено
    let M = G.fromLod(model.lods[i]);
    const removed = compartment(M);
    let L = G.toLod(M), added = 0;
    if (PLATE.test(name)) {
      const g = plate(G.fromLod(L));
      E.appendGeometry(L, g);
      added = g.faces.length;
      const r = ref.lods.find(l => l.name === name);
      if (!r) throw new Error('нет LOD ' + name + ' в эталоне');
      L = reorderLike(L, r, order);                                 // пластина — к своим материалам, раньше стёкол
    }
    M = G.fromLod(L);
    const water = waterLast(M);
    model.lods[i] = G.toLod(M);
    done.push(`${name}: отсек -${removed}, низ башни +${added}, antiwater ${water}`);
  }
  if (done.length) E.write(model, file);
  return done;
}
module.exports = { fixes };
