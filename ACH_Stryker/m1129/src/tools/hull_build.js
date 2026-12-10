// Этап 1: корпус M1129 из модели RHS M1126 — убрать CROWS, задние крышные люки, планки и десант,
// вырезать в корме проём под миномёт, поставить рамку, открыть проём в тенях и броне.
// node hull_build.js <MLOD RHS rhsusf_m1126_m2.p3d (Dep3d)> <выход.p3d>
// MLOD: X влево, Y вверх от земли, нос в -Z. В замерах ниже Z — вперёд (Z = -z).
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../ACH_Typhoon/src/tools/mlod.js');
const G = require('../../../src/tools/mlod_mesh.js');
const { reorderLike } = require('../../../src/tools/face_order.js');
const C = require('./convex.js');

const [IN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node hull_build.js <rhs.p3d> <out.p3d>');

// ---------- замеры этапа 0 (MEASURE.md) ----------
const OPEN = { x: 0.84, z: [-3.05, -1.21], round: 0.14 };     // round — длина касательных скругления угла    // назад на 4 см дальше образца: там край задних люков RHS
const CUT_Y = 1.90;                                            // всё выше в пределах проёма вырезается
const RIM = { out: 0.045, top: 2.128, base: 2.095, down: 2.035 };  // рамка проёма
const CROWS = { x: [-0.95, 0.10], z: [-0.50, 1.35], y: 2.30 };     // куски CROWS без своих выделений
const PEDESTAL = { x: [-0.86, -0.04], z: [-0.36, 0.33], y: [2.07, 2.33] };  // тумба CROWS на крыше
const PERI4 = { x: [-0.56, -0.33], z: [-0.34, -0.23], y: [2.17, 2.29] };     // передний (4-й) перископ командира внутри объёма тумбы: остаётся (найдено на этапе 6)
const BARS = [[-1.36, -1.17], [-2.26, -2.16], [-2.50, -2.30]];                  // поперечные планки кормовой крыши
const SHADOW_FLOOR = 0.80;                                      // дно колодца в теневом объёме (пол салона 0,815)
const BENCH = { x: [0.33, 0.95], y: [0.80, 1.55], z: [-3.12, -0.40], edge: 0.78, rear: -1.30 };   // скамьи: по центру куска; edge — дальше от оси только чужие детали у борта
// за BENCH.rear всё удаляется, кроме этого: задние кронштейны оставленных спинок и задняя стойка правой скамьи переезжают вперёд вместе с торцом
const BENCH_MOVE = [
  { x: [-0.77, -0.72], z: [-1.43, -1.35], by: -1.30 + 1.479 },     // кронштейны правой передней спинки
  { x: [0.72, 0.77], z: [-1.97, -1.90], by: -1.30 + 2.023 },       // кронштейны левой средней спинки
  { x: [-0.43, -0.38], z: [-1.44, -1.40], by: -1.30 + 1.431 },     // стойка правой скамьи
];
const BENCH_LEG = { x: [-0.43, -0.38], by: -1.30 + 1.431 };       // её же связь укорачивается на тот же ход
const HINGE = { y: [1.90, 2.00], z: [-3.08, -3.03] };           // петли задних люков, повисающие у кромки проёма
const SLOTBOX = { x: [0.79, 1.32], y: [1.245, 1.665], z: [-2.395, -1.565] };   // этап 3: ящики с прорезью на обеих бортовых полках — на их месте тубусы с минами

const DEL_SEL = /^(otocvez|otochlaven|recoil|muzzleflash|smokeshell\d+|vis_optic_(d_)?crows.*|camo_4|crows_dir|crows_rhs|maingun|magazine|view_crows.*|acc_storm|hatch_left|hatch_right|antenna_1(_\d)?)$/i;   // antenna_1 — правая средняя антенна: стояла в ходу створки
const KEEP_PROXY = /driver|wheel|volumelight|flag|rhsusf_dve/i;      // десант и стрелок CROWS добавляются на этапе 5
const SKIN_TEX = /rhsusf_m1126_(hull|slat)_co/i;

const m = (p) => [p[0], p[1], -p[2]];                           // MLOD <-> замеры
const stats = {};
const note = (lod, k, n = 1) => { (stats[lod] = stats[lod] || {})[k] = (stats[lod][k] || 0) + n; };
const proxyName = (f) => [...f.sel].find(n => n.startsWith('proxy:'));
const ptsIn = (M, f, re) => f.v.every(c => Object.keys(M.points[c.i].w).some(n => re.test(n)));
const box = (M, faces) => {
  const b = [[1e9, -1e9], [1e9, -1e9], [1e9, -1e9]];
  for (const f of faces) for (const c of f.v) m(M.points[c.i].p).forEach((v, k) => { b[k][0] = Math.min(b[k][0], v); b[k][1] = Math.max(b[k][1], v); });
  return b;
};
const within = (r, to) => r[0] >= to[0] && r[1] <= to[1];

// многоугольник проёма в плане, против часовой (x, Z); grow — раздвинуть наружу
// Углы скруглены (2026-12-04): дуга Безье из steps отрезков; середина дуги там же, где была середина прежней фаски 7 см.
function outline(grow = 0, steps = 8) {
  const X = OPEN.x + grow, z0 = OPEN.z[0] - grow, z1 = OPEN.z[1] + grow, T = OPEN.round + grow * 0.414;
  const arc = (a, p, b) => Array.from({ length: steps + 1 }, (_, k) => {
    const t = k / steps;
    return [0, 1].map(j => a[j] * (1 - t) ** 2 + p[j] * 2 * t * (1 - t) + b[j] * t * t);
  });
  return [...arc([X - T, z0], [X, z0], [X, z0 + T]), ...arc([X, z1 - T], [X, z1], [X - T, z1]),
    ...arc([-X + T, z1], [-X, z1], [-X, z1 - T]), ...arc([-X, z0 + T], [-X, z0], [-X + T, z0])];
}
// плоскости сторон: d(p) > 0 снаружи; p — точка MLOD
function sidePlanes(poly) {
  return poly.map((a, i) => {
    const b = poly[(i + 1) % poly.length], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
    const nx = dz / l, nz = -dx / l;
    return (p) => (p[0] - a[0]) * nx + (-p[2] - a[1]) * nz;
  });
}
const PLANES = sidePlanes(outline());
const insidePlan = (q, gap = 0) => PLANES.every(d => d([q[0], 0, -q[2]]) < gap);

function islands(M, faces) {
  const parent = new Map();
  const find = (a) => { while (parent.get(a) !== a) { parent.set(a, parent.get(parent.get(a))); a = parent.get(a); } return a; };
  const keyOf = (i) => M.points[i].p.map(x => Math.round(x * 1e4)).join(',');
  for (const f of faces) {
    const ks = f.v.map(c => keyOf(c.i));
    for (const k of ks) if (!parent.has(k)) parent.set(k, k);
    for (const k of ks.slice(1)) parent.set(find(k), find(ks[0]));
  }
  const out = new Map();
  for (const f of faces) { const r = find(keyOf(f.v[0].i)); (out.get(r) || out.set(r, []).get(r)).push(f); }
  return [...out.values()];
}

// вырез призмы проёма: у граней выше CUT_Y убирается всё внутри многоугольника
function cutPrism(M, faces, planes = PLANES, floor = CUT_Y) {
  const out = [];
  let cut = 0;
  for (const f of faces) {
    const p = f.v.map(c => M.points[c.i].p);
    const high = Math.max(...p.map(q => q[1]));
    if (high <= floor + 1e-4 || planes.some(d => p.every(q => d(q) >= -1e-5))) { out.push(f); continue; }
    let upper = f;
    if (Math.min(...p.map(q => q[1])) < floor) {
      const [low, hi] = G.splitFace(M, f, q => q[1] - floor, 'cy' + floor);
      if (low) out.push(low);
      upper = hi;
    }
    let inside = upper;
    for (let k = 0; k < planes.length && inside; k++) {
      const [neg, pos] = G.splitFace(M, inside, planes[k], 'o' + k + '_' + floor);
      if (pos && G.area(M, pos) > 1e-8 && pos.v.some(c => planes[k](M.points[c.i].p) > 1e-5)) out.push(pos);
      inside = neg;
    }
    if (inside) cut++;
  }
  return { faces: out, cut };
}

// ---------- видимые LOD'ы ----------
// что делать с куском: null — оставить (и, возможно, разрезать), строка — удалить целиком по этой причине
function verdict(M, isl) {
  const b = box(M, isl), [x, y, z] = b;
  const skin = isl.filter(f => SKIN_TEX.test(f.tex)).length > isl.length / 2;
  if (y[0] > CROWS.y && within(x, CROWS.x) && within(z, CROWS.z)) return 'остатки CROWS';
  if (within(x, PERI4.x) && within(z, PERI4.z) && within(y, PERI4.y)) return null;
  if (within(x, PEDESTAL.x) && within(z, PEDESTAL.z) && within(y, PEDESTAL.y)) return 'тумба CROWS';
  if (y[0] >= 2.05 && z[1] - z[0] < 0.2 && x[1] - x[0] > 0.5 && BARS.some(r => within(z, r))) return 'планка крыши';
  // мелочь на крыше, заходящая в проём серединой
  const mid = [(x[0] + x[1]) / 2, 0, (z[0] + z[1]) / 2];
  if (!skin && y[0] >= 2.0 && insidePlan(mid) && x[1] - x[0] < 1.2 && z[1] - z[0] < 1.2) return 'мелочь на крыше в проёме';
  return null;
}
// укоротить длинную деталь с торца: из самого длинного пролёта по Z вынимается слой толщиной delta, всё позади него
// переезжает вперёд — скруглённый торец и плотность текстуры сохраняются
function shorten(M, isl, delta, id) {
  const zOf = (i) => -M.points[i].p[2];
  const zs = [...new Set(isl.flatMap(f => f.v.map(c => +zOf(c.i).toFixed(4))))].sort((p, q) => p - q);
  let a = zs[0], b = zs[1];
  for (let k = 2; k < zs.length; k++) if (zs[k] - zs[k - 1] > b - a) { a = zs[k - 1]; b = zs[k]; }
  for (const i of new Set(isl.flatMap(f => f.v.map(c => c.i)))) {              // кольца на краях пролёта у RHS чуть косые (до 2 мм)
    const p = M.points[i].p, end = [a, b].find(e => Math.abs(-p[2] - e) < 0.004);
    if (end !== undefined) M.points[i].p = [p[0], p[1], -end];
  }
  const from = a + 0.001, to = from + delta;
  if (to > b - 0.001) throw new Error('shorten: пролёт ' + a + '…' + b + ' короче хода ' + delta.toFixed(3));
  const tail = [], rest = [];
  for (const f of isl) {
    const [behind] = G.splitFace(M, f, q => -q[2] - from, id + 'a');
    const [, ahead] = G.splitFace(M, f, q => -q[2] - to, id + 'b');
    if (behind) tail.push(behind);
    if (ahead) rest.push(ahead);
  }
  for (const i of new Set(tail.flatMap(f => f.v.map(c => c.i)))) { const p = M.points[i].p; M.points[i].p = [p[0], p[1], p[2] - delta]; }
  // сечения на обеих плоскостях должны совпасть: иначе на стыке будет ступенька
  const section = (faces) => {
    const q = faces.flatMap(f => f.v.map(c => M.points[c.i].p)).filter(p => Math.abs(-p[2] - to) < 2e-4);
    return [0, 1].flatMap(k => [Math.min(...q.map(p => p[k])), Math.max(...q.map(p => p[k]))]);
  };
  const s1 = section(tail), s2 = section(rest);
  const step = Math.max(...s1.map((v, k) => Math.abs(v - s2[k])));
  if (step > 0.02) throw new Error('shorten: ступенька на стыке ' + step.toFixed(4) + ' м');     // у RHS в res 2 сужение до 1,6 см
  const key = (i) => M.points[i].p.map(x => Math.round(x * 2e3)).join(',');
  const seam = new Map(rest.flatMap(f => f.v.map(c => [key(c.i), c.i])));      // сварить совпавшие точки стыка
  for (const f of tail) f.v = f.v.map(c => (seam.has(key(c.i)) ? { ...c, i: seam.get(key(c.i)) } : c));
  return [...tail, ...rest];
}
function copyPiece(M, isl, move) {
  const map = new Map();
  const point = (i) => { if (!map.has(i)) { const j = G.clonePoint(M, i); M.points[j].p = move(M.points[j].p); map.set(i, j); } return map.get(i); };
  const out = isl.map(f => ({ ...f, v: f.v.map(c => ({ ...c, i: point(c.i) })), sel: new Set(f.sel) }));
  for (const f of isl) f.v.forEach((c, k) => { const n = f.v[(k + 1) % f.v.length]; if (M.sharp.has(G.edgeKey(c.i, n.i))) M.sharp.add(G.edgeKey(map.get(c.i), map.get(n.i))); });
  return out;
}
// скамьи десанта: за BENCH.rear их не остаётся (там круг миномёта); передние укорачиваются до законченных коротких мест
function benches(M, faces, name) {
  const kept = [], leg = {};
  let k = 0;
  for (const isl of islands(M, faces)) {
    const b = box(M, isl), [x, y, z] = b;
    const mid = b.map(r => (r[0] + r[1]) / 2);
    const bench = isl.length < 600 && x[1] - x[0] < 0.75 && Math.max(-x[0], x[1]) < BENCH.edge && Math.abs(mid[0]) > BENCH.x[0]
      && mid[1] > BENCH.y[0] && mid[1] < BENCH.y[1] && mid[2] > BENCH.z[0] && mid[2] < BENCH.z[1];
    // у левой скамьи сзади стоял рундук: вместо него — копия ближней стойки и связи
    if (within(x, [0.38, 0.43]) && within(z, [-1.00, -0.96])) leg.post = isl;
    if (within(x, [0.38, 0.43]) && within(z, [-0.98, -0.55]) && z[1] - z[0] > 0.3) leg.brace = isl;
    if (!bench || z[0] >= BENCH.rear - 0.005) { kept.push(...isl); continue; }
    if (z[1] <= BENCH.rear + 0.01) {
      const mv = BENCH_MOVE.find(r => within(x, r.x) && within(z, r.z));
      if (!mv) { note(name, 'скамьи кормы', isl.length); continue; }
      for (const i of new Set(isl.flatMap(f => f.v.map(c => c.i)))) { const p = M.points[i].p; M.points[i].p = [p[0], p[1], p[2] - mv.by]; }
      note(name, 'стойки и кронштейны переставлены', isl.length);
      kept.push(...isl);
      continue;
    }
    const out = shorten(M, isl, within(x, BENCH_LEG.x) ? BENCH_LEG.by : BENCH.rear - z[0], 'bn' + (k++));
    note(name, 'скамьи укорочены', out.length);
    kept.push(...out);
  }
  if (leg.post && leg.brace) {
    const [, , pz] = box(M, leg.post), [, , bz] = box(M, leg.brace);
    const step = pz[0] - BENCH.rear;                                    // ход копии назад
    kept.push(...copyPiece(M, leg.post, p => [p[0], p[1] < 0.9 ? 0.811 : p[1], p[2] + step]));
    kept.push(...copyPiece(M, leg.brace, p => [p[0], p[1], -p[2] < (bz[0] + bz[1]) / 2 ? -(pz[0] - step + 0.023) : -(pz[0] + 0.002)]));
    note(name, 'стойка левой скамьи добавлена', leg.post.length + leg.brace.length);
  }
  return kept;
}
function visual(L, name) {
  const M = G.fromLod(L);
  const n0 = M.faces.length;
  M.faces = M.faces.filter(f => {
    const proxy = proxyName(f);
    if (proxy) return KEEP_PROXY.test(proxy);
    return !(ptsIn(M, f, DEL_SEL) || /galix|m1126_crows/i.test(f.tex) || [...f.sel].some(n => /^camo_4$/i.test(n)));
  });
  note(name, 'удалено по выделениям', n0 - M.faces.length);
  // по граням, а не по кускам: в res 2 ящик сварен с соседними деталями борта; res 3 — цельный дальний корпус, не трогается
  if (name !== 'res 3') {
    const n1 = M.faces.length;
    M.faces = M.faces.filter(f => proxyName(f) || !SKIN_TEX.test(f.tex) || !f.v.every(c => {      // acc_co в той же зоне — навеска снаружи борта
      const q = m(M.points[c.i].p);
      return within([Math.abs(q[0]), Math.abs(q[0])], SLOTBOX.x) && within([q[1], q[1]], SLOTBOX.y) && within([q[2], q[2]], SLOTBOX.z);
    }));
    note(name, 'ящики с прорезью', n1 - M.faces.length);
  }
  const proxies = M.faces.filter(proxyName);
  const kept = [];
  for (const isl of islands(M, M.faces.filter(f => !proxyName(f)))) {
    const why = verdict(M, isl);
    if (why) { note(name, why, isl.length); continue; }
    kept.push(...isl);
  }
  const paint = paintSource(M, kept);
  const r = cutPrism(M, benches(M, kept, name));
  note(name, 'вырезано проёмом', r.cut);
  M.faces = r.faces.filter(f => G.area(M, f) > 1e-8);
  // обрезки петель задних люков, повисающие за кромкой проёма
  const hinge = new Set(islands(M, M.faces).filter(isl => { const [, y, z] = box(M, isl); return isl.length <= 32 && within(z, HINGE.z) && within(y, HINGE.y); }).flat());
  M.faces = M.faces.filter(f => !hinge.has(f));
  if (hinge.size) note(name, 'обрезки петель', hinge.size);
  if (paint) rim(M, paint, /^res [23]$/.test(name));
  else note(name, 'БЕЗ РАМКИ', 1);
  M.faces.push(...proxies);
  return G.toLod(M);
}

// Развёртка рамки (этап 4): чистые вертикальные полосы краски на атласах RHS 4096² — ровный цвет во всех трёх
// окрасках, плоская нормаль, без запечённого затенения и швов. Прежняя развёртка (от центра грани крыши) уходила на
// соседние острова: на рамке были участки разного тона. x, y, w, h — пиксели атласа; длинная сторона по v.
const FRAME_PATCH = [
  { tex: /rhsusf_m1126_slat_co/i, x: 2459, y: 2589, w: 26, h: 480 },   // кормовая крыша в res 1 и View Cargo
  { tex: /rhsusf_m1126_hull_co/i, x: 785, y: 2722, w: 26, h: 224 },    // там, где slat у проёма нет: res 2, res 3, View Gunner, View Pilot
];
const RHS_PPM = 268;                                                    // плотность краски крыши RHS, пикс/м

// самая большая грань наружной крыши за люком на нужном атласе: её материал и выделения идут на рамку
function paintSource(M, faces) {
  for (const patch of FRAME_PATCH) {
    let best = null, bestA = 0;
    for (const f of faces) {
      if (!patch.tex.test(f.tex)) continue;
      const q = f.v.map(c => m(M.points[c.i].p));
      const ys = q.map(p => p[1]);
      if (Math.min(...ys) < 2.075 || Math.max(...ys) > 2.115 || q.some(p => p[2] > -0.9 || p[2] < -3.4)) continue;
      if (f.v.reduce((s, c) => s + c.n[1], 0) >= 0) continue;           // нормали MLOD внутрь: у верха крыши вниз
      const a = G.area(M, f);
      if (a > bestA) { bestA = a; best = f; }
    }
    if (!best) continue;
    // прочие наборы UV — как у грани крыши
    const cu = best.v[0].uv.map((_, s) => [0, 1].map(k => best.v.reduce((t, c) => t + c.uv[s][k], 0) / best.v.length));
    return { tex: best.tex, mat: best.mat, sel: new Set([...best.sel]), cu, patch };
  }
  return null;
}

// рамка проёма: наружная стенка, верхняя полка и внутренняя стенка, закрывающая толщину крыши с потолком
function rim(M, paint, far) {
  const inner = outline(0), outer = outline(RIM.out), N = inner.length;
  const bands = [
    { a: outer, ya: RIM.base, b: outer, yb: RIM.top, out: (n) => [n[0], 0, n[1]] },
    { a: outer, ya: RIM.top, b: inner, yb: RIM.top, out: () => [0, 1, 0] },
    { a: inner, ya: RIM.top, b: inner, yb: far ? RIM.base - 0.02 : RIM.down, out: (n) => [-n[0], 0, -n[1]] },
  ];
  const w = Object.fromEntries([...paint.sel].map(n => [n, 1]));
  const seg = inner.map((A, i) => { const B = inner[(i + 1) % N], len = Math.hypot(B[0] - A[0], B[1] - A[1]);
    return { len, side: [(B[1] - A[1]) / len, -(B[0] - A[0]) / len] }; });           // наружу в плане (x, Z)
  // развёртка: каждая сторона ложится по центру чистой полосы, короткие отрезки дуги — одной непрерывной лентой
  const run = [];
  for (let i = 0; i < N; i++) {
    if (run[i]) continue;
    const group = [i];
    if (seg[i].len < 0.3) {
      for (let k = (i - 1 + N) % N; seg[k].len < 0.3 && !run[k] && !group.includes(k); k = (k - 1 + N) % N) group.unshift(k);
      for (let k = (i + 1) % N; seg[k].len < 0.3 && !run[k] && !group.includes(k); k = (k + 1) % N) group.push(k);
    }
    const total = group.reduce((t, k) => t + seg[k].len, 0);
    let at = -total / 2;
    for (const k of group) { run[k] = at; at += seg[k].len; }
  }
  // масштаб: родной для краски RHS, а где полоса короче или уже рамки — ужат до её размеров (с полем 3 пикселя)
  const { patch } = paint;
  const reach = Math.max(...seg.map((s, i) => Math.max(Math.abs(run[i]), Math.abs(run[i] + s.len))));
  const widest = Math.max(RIM.out, RIM.top - RIM.base, RIM.top - (far ? RIM.base - 0.02 : RIM.down));
  const along = Math.min(RHS_PPM, (patch.h / 2 - 3) / reach);
  const across = Math.min(RHS_PPM, (patch.w - 6) / widest);
  const frameUv = (du, dv) => [(patch.x + patch.w / 2 + dv * across) / 4096, (patch.y + patch.h / 2 + du * along) / 4096];
  const SOFT = Math.cos(40 * Math.PI / 180);
  for (const band of bands) {
    const pa = band.a.map(q => G.addPoint(M, m([q[0], band.ya, q[1]]), { ...w }));
    const pb = band.b.map(q => G.addPoint(M, m([q[0], band.yb, q[1]]), { ...w }));
    const quads = seg.map(({ len, side }, i) => {
      const j = (i + 1) % N;
      const want = m(band.out(side));                                       // наружу поверхности, в MLOD
      const q = [[pa[i], i, 0, 0], [pa[j], i, 1, 0], [pb[j], i, 1, 1], [pb[i], i, 0, 1]];     // точка, отрезок, конец, пояс
      const P = q.map(c => M.points[c[0]].p);
      let n = G.cross(G.sub(P[1], P[0]), G.sub(P[3], P[0]));
      const flip = n[0] * want[0] + n[1] * want[1] + n[2] * want[2] > 0;
      if (flip) n = n.map(x => -x);                                          // нормаль MLOD внутрь
      const l = Math.hypot(...n) || 1;
      return { q: flip ? q.reverse() : q, n: n.map(x => x / l) };
    });
    // нормаль в вершине: общая с соседним отрезком, если излом меньше 40 градусов (дуга гладкая)
    const soft = (i, k) => quads[i].n.reduce((t, x, c) => t + x * quads[k].n[c], 0) > SOFT;
    const normalAt = (i, end) => {
      const k = (i + (end ? 1 : -1) + N) % N;
      if (!soft(i, k)) return quads[i].n;
      const s = quads[i].n.map((x, c) => x + quads[k].n[c]), l = Math.hypot(...s) || 1;
      return s.map(x => x / l);
    };
    for (let i = 0; i < N; i++) {
      const { len } = seg[i];
      const v = quads[i].q.map(c => {
        const du = run[i] + c[2] * len;
        const width = Math.hypot(M.points[pa[i]].p[0] - M.points[pb[i]].p[0], band.yb - band.ya, M.points[pa[i]].p[2] - M.points[pb[i]].p[2]);
        const dv = (c[3] - 0.5) * width;
        const uv0 = frameUv(du, dv);
        return { i: c[0], n: normalAt(i, c[2]), uv: paint.cu.map((u, s) => (s === 0 ? uv0 : u.slice())), uvFace: uv0.slice() };
      });
      M.faces.push({ v, tex: paint.tex, mat: paint.mat, flags: 0, sel: new Set(paint.sel) });
      const j = (i + 1) % N;
      M.sharp.add(G.edgeKey(pa[i], pa[j])); M.sharp.add(G.edgeKey(pb[i], pb[j]));
      if (!soft(i, (i - 1 + N) % N)) M.sharp.add(G.edgeKey(pa[i], pb[i]));
    }
  }
}

// ---------- тени: колодец в замкнутом объёме ----------
function shadow(L, name) {
  const M = G.fromLod(L);
  const n0 = M.faces.length;
  M.faces = M.faces.filter(f => !ptsIn(M, f, DEL_SEL));
  note(name, 'удалено по выделениям', n0 - M.faces.length);
  const planes = sidePlanes(outline(0, 3));                       // тени — дуга грубее
  const out = [];
  for (const isl of islands(M, M.faces)) {
    const b = box(M, isl);
    const roof = b[1][1] > CUT_Y && b[0][0] < -OPEN.x && b[0][1] > OPEN.x && b[2][0] < OPEN.z[0] && b[2][1] > OPEN.z[1];
    if (!roof) { out.push(...isl); continue; }
    out.push(...C.well(M, isl, planes, CUT_Y, SHADOW_FLOOR));
    note(name, 'колодец прорезан', 1);
  }
  M.faces = out;
  return G.toLod(M);
}

// ---------- тела и броня ----------
const GEO_DEL = /^(otocvez|otochlaven|maingun|magazine|crows_rhs|hit_gun|hit_turret|hit_lrf|hit_optic_crows.*|hatch_left|hatch_right|cargoseat_[23])$/i;
function geometry(L, name) {
  const M = G.fromLod(L);
  const comps = M.selNames.filter(n => /^component\d+$/i.test(n));
  const dropPts = new Set(), extra = [];
  let gone = 0, cut = 0;
  let next = Math.max(0, ...comps.map(n => +n.slice(9))) + 1;
  const massBefore = M.points.reduce((s, q) => s + q.mass, 0);
  for (const c of comps) {
    const ids = M.points.map((q, i) => (q.w[c] ? i : -1)).filter(i => i >= 0);
    if (!ids.length) continue;
    const named = M.selNames.filter(n => !/^component\d+$|^proxy:/i.test(n) && ids.every(i => M.points[i].w[n]));
    if (named.some(n => GEO_DEL.test(n))) { ids.forEach(i => dropPts.add(i)); gone++; continue; }
    if (name !== 'Fire Geometry') continue;
    const set = new Set(ids);
    const faces = M.faces.filter(f => f.v.every(v => set.has(v.i)));
    const b = box(M, faces);
    // только тонкие плиты крыши, перекрывающие проём
    const roof = b[1][0] >= 2.0 && b[0][0] < OPEN.x - 0.01 && b[0][1] > -OPEN.x + 0.01 && b[2][0] < OPEN.z[1] - 0.01 && b[2][1] > OPEN.z[0] + 0.01;
    if (!roof) continue;
    const solid = C.fromFaces(M, faces);
    const parts = [
      [C.plane([-1, 0, 0], -OPEN.x)],                                                     // x >= X
      [C.plane([1, 0, 0], -OPEN.x)],                                                      // x <= -X
      [C.plane([1, 0, 0], OPEN.x), C.plane([-1, 0, 0], OPEN.x), C.plane([0, 0, -1], -OPEN.z[1])],  // впереди проёма: Z >= -1,21
      [C.plane([1, 0, 0], OPEN.x), C.plane([-1, 0, 0], OPEN.x), C.plane([0, 0, 1], OPEN.z[0])],    // позади проёма: Z <= -3,05
    ];
    M.srcCentre = M.srcCentre || new Map();
    M.srcCentre.set(faces[0], [0, 1, 2].map(k => ids.reduce((t, i) => t + M.points[i].p[k], 0) / ids.length));
    for (const extraPlanes of parts) {
      const piece = C.clip(solid, extraPlanes);
      if (!piece) continue;
      extra.push({ piece, name: 'component' + String(next++).padStart(2, '0'), named, src: faces[0] });
      cut++;
    }
    ids.forEach(i => dropPts.add(i));
    gone++;
  }
  M.faces = M.faces.filter(f => {
    const proxy = proxyName(f);
    if (proxy) return KEEP_PROXY.test(proxy);
    return !f.v.some(c => dropPts.has(c.i));
  });
  for (const e of extra) {
    M.selNames.push(e.name);
    C.emit(M, e.piece, { sel: [e.name, ...e.named], tex: e.src.tex, mat: e.src.mat, flags: e.src.flags, uvSrc: e.src });
  }
  if (M.hasMass) {
    const used = new Set(M.faces.flatMap(f => f.v.map(c => c.i)));
    const kept = [...used].reduce((s, i) => s + M.points[i].mass, 0);
    for (const q of M.points) q.mass *= massBefore / kept;                // миномёт заменяет CROWS: полная масса как у RHS
    console.log('%s: масса %d кг сохранена (без удалённых тел было бы %d)', name, Math.round(massBefore), Math.round(kept));
  }
  note(name, 'тел удалено', gone); note(name, 'плит нарезано', cut);
  return G.toLod(M);
}
function pointLod(L, name) {
  const M = G.fromLod(L);
  const DROP = /^(otocvez|otochlaven|osaveze|osahlavne|usti hlavne|konec hlavne|nabojnice.*|ammo_belt_axis|recoil_axis|feedtray_cover_axis|view_crows.*|smoke\d.*|dep3d.*|cargoseat_[23].*|gnrstick.*|hatch_left_axis|hatch_right_axis|hit_gun|hit_turret|hit_optic_crows.*|hit_lrf)$/i;
  const drop = new Set();
  M.points.forEach((q, i) => { if (Object.keys(q.w).some(n => DROP.test(n))) drop.add(i); });
  M.faces = M.faces.filter(f => !f.v.some(c => drop.has(c.i)));
  M.selNames = M.selNames.filter(n => !DROP.test(n));
  note(name, 'точек удалено', drop.size);
  return G.toLod(M, i => !drop.has(i));
}

// ---------- сборка ----------
const src = M_.read(IN);
const VIS = /^(res [123]|View Gunner|View Pilot|View Cargo)$/;
const rhs = new Map(src.lods.map(l => [l.name, l]));
const lods = src.lods.map(L => {
  const name = L.name;
  if (VIS.test(name)) return reorderLike(visual(L, name), rhs.get(name));     // порядок материалов как у RHS (окна водителя)
  if (L.res >= 1e4 && L.res < 2e4 && L.faces.length) return shadow(L, name);
  if (L.res > 1.5e16 && L.faces.length > 100) return shadow(L, name);          // тень салона
  if (/Geometry/.test(name)) return geometry(L, name);
  if (name === 'Memory' || name === 'HitPoints') return pointLod(L, name);
  return L;
});
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write({ version: src.version, lods, tail: src.tail }, OUT);
for (const [k, v] of Object.entries(stats)) console.log(k, JSON.stringify(v));
for (const L of lods) console.log('%s: точек %d, граней %d', M_.lodName(L.res), L.points.length / 3, L.faces.length);
console.log('записано', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1), 'МБ');
