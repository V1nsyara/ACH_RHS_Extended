// Этап 5: салон RHS в корпусе этапа 1 — убрать всё из-под корзины башни и из кормы (скамьи, пост CROWS),
// кресло, монитор, рукоятки и экран BFT перенести в корзину (кость otocvez) на новые места.
// node interior_cut.js <hull.p3d этапа 1> <выход.p3d>
// Координаты ниже — замеров (X влево, Y вверх, Z вперёд); MLOD: z = -Z.
'use strict';
const path = require('path'), fs = require('fs');
const M_ = require('../../../ACH_Typhoon/src/tools/mlod.js');
const G = require('./mlod_mesh.js');
const S = require('./moves.js');
const { MOVES, KEEP_FACE_SEL } = S;

const [IN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node interior_cut.js <hull.p3d> <out.p3d>');

const LODS = /^(res [123]|View Gunner|View Pilot|View Cargo)$/;
const AXIS = { x: -0.005, z: -0.866 };
const ZONE = { r: 0.955, y: [0.90, 1.822] };                                     // объём, который заметает экипаж и корзина
const LEGS = { r: 1.03, x: -0.5, y: 1.75 };                                      // правее и ниже этого — ноги командира, радиус больше
const INSIDE = { x: 1.32, y: [0.76, 1.86], z: [-3.12, 0.30], sponson: [0.815, 1.19] };   // внутри корпуса
const BENCH = { x: [0.33, 0.82], y: [0.80, 1.50], z: [-3.12, -0.40] };           // скамьи: по центру куска
const RACK = { x: [0.34, 0.86], y: [0.86, 1.42], z: [-3.06, -1.95] };            // место боеукладки
const STATION_TEX = /rhsusf_m1126_crows_co|stryker_interior|r2t\(|rhsusf_bft_screen/i;
const KEEP_SEL = /^(ramp|hatch_.*|light_.*|svetlo.*)$/i;
const RAIL = { x: [0.30, 0.72], y: [0.98, 1.08], to: 0.12 };                     // поручень от водителя: обрезать у корзины
// колодец под пол корзины: пол RHS (y 0,815) и короб в нём внутри круга вырезаются, пол корзины ставится ниже
const WELL = { r: 0.84, y: [0.744, 0.93], wall: 0.76, front: -0.06, seg: 48 };

// куски RHS, которые переезжают в корзину: рамка отбора [x, y, z], перенос и поворот вокруг вертикали
const inBox = (b, box) => b.every((r, k) => r[0] >= box[k][0] - 0.012 && r[1] <= box[k][1] + 0.012);

const measure = (p) => [p[0], p[1], -p[2]];
const radius = (q) => Math.hypot(q[0] - AXIS.x, q[2] - AXIS.z);
const within = (v, r) => v >= r[0] && v <= r[1];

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

// вырез колодца: у низких граней убирается всё выше WELL.y[0] внутри многоугольника; стенки бортов не трогаются
function well(M, faces, stat) {
  const planes = Array.from({ length: WELL.seg }, (_, i) => {
    const a = 2 * Math.PI * (i + 0.5) / WELL.seg, nx = Math.cos(a), nz = Math.sin(a), r = WELL.r * Math.cos(Math.PI / WELL.seg);
    return (p) => (p[0] - AXIS.x) * nx + (-p[2] - AXIS.z) * nz - r;                  // >0 снаружи
  });
  const out = [];
  for (const f of faces) {
    const p = f.v.map(c => measure(M.points[c.i].p));
    const ys = p.map(q => q[1]), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const far = p.every(q => radius(q) > 2), side = p.every(q => Math.abs(q[0]) > WELL.wall);
    const step = p.every(q => q[2] > WELL.front);                     // ступенька пола перед колодцем
    if (far || side || step || y1 > WELL.y[1] || y1 <= WELL.y[0] + 1e-4) { out.push(f); continue; }
    let upper = f;
    if (y0 < WELL.y[0]) {
      const [low, high] = G.splitFace(M, f, q => q[1] - WELL.y[0], 'wy');
      if (low) out.push(low);
      upper = high;
    }
    let inside = upper;
    for (let k = 0; k < planes.length && inside; k++) {
      const [neg, pos] = G.splitFace(M, inside, planes[k], 'w' + k);
      if (pos && G.area(M, pos) > 1e-8 && pos.v.some(c => planes[k](M.points[c.i].p) > 1e-5)) out.push(pos);
      inside = neg;
    }
    if (inside) stat.well++;
  }
  return out;
}

// копия куска на новое место, кость otocvez
function place(M, isl, move, to) {
  const mlodTurn = (n) => measure(S.turn(move, measure(n)));
  const map = new Map();
  const point = (i) => {
    if (!map.has(i)) {
      const w = { otocvez: 1 };                                  // из прежних выделений остаются только не-кости
      for (const [name, v] of Object.entries(M.points[i].w)) if (KEEP_FACE_SEL.test(name)) w[name] = v;
      map.set(i, G.addPoint(M, measure(S.place(move, to, measure(M.points[i].p))), w, M.points[i].flags));
    }
    return map.get(i);
  };
  const faces = isl.map(f => ({ ...f, v: f.v.map(v => ({ ...v, i: point(v.i), n: mlodTurn(v.n) })),
    sel: new Set(['otocvez', ...[...f.sel].filter(n => KEEP_FACE_SEL.test(n))]) }));
  for (const key of M.sharp) {
    const [i, j] = key.split('_').map(Number);
    if (map.has(i) && map.has(j)) M.sharp.add(G.edgeKey(map.get(i), map.get(j)));
  }
  return faces;
}

const report = {};
function interior(L) {
  const M = G.fromLod(L);
  if (!M.selNames.includes('otocvez')) M.selNames.push('otocvez');
  const proxies = M.faces.filter(f => [...f.sel].some(n => n.startsWith('proxy:')));
  const set = new Set(proxies);
  const rest = M.faces.filter(f => !set.has(f));
  const kept = [], moved = [], stat = { removed: 0, moved: {}, trimmed: 0, well: 0 };
  for (const isl of islands(M, rest)) {
    const pts = isl.flatMap(f => f.v.map(c => measure(M.points[c.i].p)));
    const b = [0, 1, 2].map(k => pts.reduce((r, p) => [Math.min(r[0], p[k]), Math.max(r[1], p[k])], [1e9, -1e9]));
    const tex = (re) => isl.some(f => re.test(f.tex));
    const mv = MOVES.find(m => inBox(b, m.box) && isl.every(f => m.tex.test(f.tex)));
    if (mv) {
      // кусок экрана BFT без самого экрана (кронштейны рядом) не переносится
      if (!mv.need || tex(mv.need)) {
        for (const to of mv.to) moved.push(...place(M, isl, mv, to));
        stat.moved[mv.name] = (stat.moved[mv.name] || 0) + isl.length;
      }
      stat.removed += isl.length;
      continue;
    }
    const ids = isl.flatMap(f => f.v.map(c => c.i));
    const protectedSel = ids.some(i => Object.keys(M.points[i].w).some(n => KEEP_SEL.test(n)));
    const rail = isl.length <= 60 && within(b[0][0], RAIL.x) && within(b[0][1], RAIL.x) && within(b[1][0], RAIL.y) && within(b[1][1], RAIL.y) && b[2][0] < RAIL.to && b[2][1] > 0.5;
    if (rail) {
      for (const f of isl) {
        const [, front] = G.splitFace(M, f, p => -p[2] - RAIL.to, 'rail');          // front: Z >= to
        if (front) kept.push(front);
      }
      stat.trimmed += isl.length;
      continue;
    }
    const inside = pts.every(p => Math.abs(p[0]) <= INSIDE.x && within(p[1], INSIDE.y) && within(p[2], INSIDE.z)
      && !(Math.abs(p[0]) > INSIDE.sponson[0] && p[1] < INSIDE.sponson[1]));
    let drop = false;
    if (inside && !protectedSel) {
      const mid = b.map(r => (r[0] + r[1]) / 2);
      const zone = pts.some(p => radius(p) < (p[0] < LEGS.x && p[1] < LEGS.y ? LEGS.r : ZONE.r) && p[1] > ZONE.y[0] && p[1] < ZONE.y[1]);
      const bench = within(Math.abs(mid[0]), BENCH.x) && within(mid[1], BENCH.y) && within(mid[2], BENCH.z);
      const rack = pts.some(p => within(Math.abs(p[0]), RACK.x) && within(p[1], RACK.y) && within(p[2], RACK.z));
      drop = zone || bench || rack || tex(STATION_TEX);
    }
    if (drop) { stat.removed += isl.length; continue; }
    kept.push(...isl);
  }
  // в дальних видах колодец вырезать нельзя: там нет его стенок и дна, сквозь пол было бы видно насквозь
  M.faces = [...(/^res [23]$/.test(L.name) ? kept : well(M, kept, stat)), ...moved, ...proxies];
  // (2026-12-02 слой «разбитого стекла» periscope_destroyed на время вырезался — ошибочный след: окна были тёмными из-за порядка
  // граней, см. face_order.js; слой RHS возвращён, его прячут анимации unhide_*)
  report[L.name] = stat;
  return G.toLod(M);
}

const src = M_.read(IN);
const lods = src.lods.map(L => (LODS.test(L.name) ? interior(L) : L));
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write({ version: src.version, lods, tail: src.tail }, OUT);
for (const [k, v] of Object.entries(report)) console.log(k, JSON.stringify(v));
console.log('записано', OUT);
