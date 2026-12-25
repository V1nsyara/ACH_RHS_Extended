// Этап 1: корпус Hawkeye из RHS M1152 (rhsusf_m1152, MLOD от Dep3d).
// Во всех LOD снимает тент, скамьи и груз кузова, запаску с кронштейном и поворотной рамкой, антенны с их гнёздами,
// боковые комплекты и десантные прокси; ставит заднюю балку с креплениями сошников и площадки, два сиденья в кузове
// и опору ствола на крыше кабины. Краска своих деталей временная (участок краски RHS), свой атлас — этап 4.
// node hull_build.js <rhs mlod.p3d> <выход.p3d>
// Координаты в скрипте: X влево, Y вверх от земли, Z вперёд (MLOD: z = -Z, y = Y - 1,66).
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { misplaced } = require('../../../../_kit/lib/face_order.js');
const S = require('../../../avenger/src/tools/solids.js');
const { toG, toM, isProxy, matKey, ensureSel, windingSign, paintOf, solid } = require('./common.js');

const [IN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node hull_build.js <rhs.p3d> <out.p3d>');

const FULL = /^(res [01]|View Pilot|View Cargo)$/, VISUAL = /^(res \d+|View Pilot|View Cargo)$/, SHADOW = /^Shadow/;
const COLLISION = /^(Geometry|Geometry PhysX|View Geometry|Fire Geometry)$/;
const DEL_PROXY = /\\cargo\.00[2-7]$/i;
const DEL_SEL = ['m1152_top', 'm1152_tent', 'm1152_bench', 'supply', 'sparewheel', 'iff_kit2', 'dwf_kit', 'antennas',
  'antena1', 'antena1_2', 'antena1_3', 'antena1_4', 'antena2', 'antena2_2', 'antena2_3', 'antena2_4'];
const NEW = 'ach_hull';
const REST = 'gun_rest', HINGE = require('./common.js').REST_HINGE;   // откидной верх опоры ствола и его ось (вдоль X)
const FOLDING = /^rest_(cheek|saddle)$/;

// ---------- что снимается по месту: у этих деталей своих костей нет (лежат в hull) ----------
const LOOSE = {
  carrier: (lo, hi) => lo[2] < -2.44 && hi[1] > 1.0,                                          // кронштейн запаски
  swing: (lo, hi) => lo[2] < -2.44 && hi[2] < -2.40 && lo[0] > -1.01 && hi[0] < -0.25 && hi[1] > 0.70,   // рамка и замок
  antenna: (lo, hi) => Math.abs(lo[0] + hi[0]) / 2 > 0.85 && lo[1] > 1.05 && lo[2] < -2.38 && hi[2] < -2.28,
};
// выпуклые тела столкновений над кузовом и за кормой
const DEAD_BODY = (lo, hi) => (lo[1] >= 1.20 && lo[2] <= -0.8 && hi[2] <= -0.05) || (lo[2] < -2.44 && hi[2] < -2.40);

// ---------- новые тела ----------
const hex = (x, y, r) => Array.from({ length: 6 }, (_, i) => { const a = Math.PI * i / 3; return [x + r * Math.cos(a), y + r * Math.sin(a)]; });
// level: 2 подробно, 1 средне, 0 грубо; under — есть ли в LOD бампер, под которым висят балка и её крепления
function parts(level, under) {
  const list = [];
  const add = (name, polys) => list.push({ name, polys });
  const box = (name, x0, x1, y0, y1, z0, z1, c = 0) => add(name, S.box(Math.min(x0, x1), Math.max(x0, x1), y0, y1, z0, z1, level === 2 ? c : 0));
  const n = level === 2 ? 10 : 6;
  // задняя балка под штатным бампером
  if (under) box('beam', -0.74, 0.74, 0.430, 0.530, -2.432, -2.360, 0.008);
  for (const s of [1, -1]) {
    // серьга сошника: две проушины и вертикальный палец
    if (under) {
      box('spade', s * 0.655, s * 0.745, 0.430, 0.446, -2.515, -2.425, 0.004);
      box('spade', s * 0.655, s * 0.745, 0.508, 0.524, -2.515, -2.425, 0.004);
      add('pin', S.cylinder(s * 0.70, -2.488, 0.018, 0.422, 0.532, n));
    }
    // проушины подкоса на заднем торце кузова
    for (const d of [-0.028, 0.028]) box('brace', s * 0.73 + d - 0.006, s * 0.73 + d + 0.006, 0.800, 0.866, -2.482, -2.288, 0.003);
    if (level) add('pin', S.rod(s * 0.73 - 0.042, s * 0.73 + 0.042, 0.833, -2.458, 0.012, n));
    // петли площадки
    if (level && under) {
      for (const d of [-0.024, 0.024]) box('hinge', s * 0.45 + d - 0.006, s * 0.45 + d + 0.006, 0.450, 0.520, -2.478, -2.425, 0.003);
      add('pin', S.rod(s * 0.45 - 0.038, s * 0.45 + 0.038, 0.480, -2.462, 0.010, n));
    }
    // сиденье: ящик от пола и подушка; верх 1,27 — по низу манекена в позе HMWVW_Cargo с пятками на полу
    box('locker', s * 0.710, s * 1.058, 0.902, 1.214, -0.745, -0.180, 0.012);
    box('cushion', s * 0.700, s * 1.055, 1.212, 1.270, -0.730, -0.195, 0.018);
    if (level === 2) {
      box('lid', s * 0.704, s * 1.060, 1.170, 1.186, -0.750, -0.176, 0.004);
      for (const z of [-0.600, -0.325]) box('latch', s * 0.694, s * 0.712, 1.115, 1.180, z - 0.022, z + 0.022, 0.004);
      if (under) for (const z of [-2.420, -2.372]) add('bolt', S.cylinder(s * 0.374, z, 0.011, 0.424, 0.432, 6));
    }
  }
  // опора ствола на крыше: ось M119 в походе на y 1,977 при z 0,25 (цапфы 1,90, возвышение 1°), низ ствола 1,910.
  // Верх откидной (кость gun_rest): поворот на 90° назад вокруг HINGE. Ось — на передней грани ложемента: всё откидное
  // позади неё и при откидывании только опускается, иначе передняя кромка ложемента на середине хода входит в ствол.
  box('rest_base', -0.140, 0.140, 1.838, 1.856, 0.120, 0.310, 0.004);
  add('rest_axle', S.rod(-0.116, 0.116, HINGE[1], HINGE[2], 0.007, level === 2 ? 10 : 6));
  if (level === 2) for (const s of [1, -1]) for (const z of [0.145, 0.298]) add('bolt', S.cylinder(s * 0.124, z, 0.009, 1.854, 1.863, 6));
  for (const s of [1, -1]) {
    box('rest_leg', s * 0.098, s * 0.114, 1.854, 1.884, 0.256, 0.282, 0.004);        // неподвижные стойки оси
    box('rest_cheek', s * 0.076, s * 0.096, 1.875, 1.955, 0.253, 0.270, 0.005);
  }
  box('rest_saddle', -0.095, 0.095, 1.875, 1.906, 0.253, 0.270, 0.005);
  return list;
}
// теневые тела: чуть внутри видимых
function shadowParts() {
  const t = [];                                           // балки под бампером в тени нет: в тени RHS нет и самого бампера
  for (const s of [1, -1]) {
    const x = (a, b) => [s * a, s * b].sort((p, q) => p - q);
    t.push(S.box(...x(0.718, 1.050), 0.910, 1.206, -0.737, -0.188));
    t.push(S.box(...x(0.670, 1.045), 1.218, 1.262, -0.720, -0.205));
  }
  t.push(S.box(-0.133, 0.133, 1.842, 1.852, 0.127, 0.303));
  return t;
}
// тени откидной части опоры (кость gun_rest)
function restShadow() {
  return [S.box(-0.092, -0.079, 1.878, 1.951, 0.255, 0.267), S.box(0.079, 0.092, 1.878, 1.951, 0.255, 0.267),
    S.box(-0.078, 0.078, 1.879, 1.901, 0.255, 0.267)];
}
// выпуклые тела столкновений: [x0,x1,y0,y1,z0,z1, масса кг]
const BODY = {
  beam: [-0.75, 0.75, 0.430, 0.530, -2.432, -2.360],
  seat_l: [0.70, 1.058, 0.902, 1.270, -0.745, -0.180],
  seat_r: [-1.058, -0.70, 0.902, 1.270, -0.745, -0.180],
};
const COLLIDE = {
  'Geometry': { beam: 45, seat_l: 20, seat_r: 20 },
  'View Geometry': { beam: 0, seat_l: 0, seat_r: 0 },
  'Fire Geometry': { beam: 0, seat_l: 0, seat_r: 0 },
};

// ---------- MLOD ----------
const model = M_.read(IN), reference = M_.read(IN);
const SIGN = windingSign(model);

// связные куски сетки (сварка по координатам), грани прокси не участвуют
function components(mesh) {
  const par = new Map();
  const find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
  const key = (i) => mesh.points[i].p.map(v => v.toFixed(3)).join();
  const keys = new Map();
  for (const f of mesh.faces) {
    if (isProxy(f)) continue;
    const k = f.v.map(c => key(c.i));
    for (const x of k) if (!par.has(x)) par.set(x, x);
    for (let j = 1; j < k.length; j++) par.set(find(k[j]), find(k[0]));
    keys.set(f, k[0]);
  }
  const comp = new Map();
  for (const [f, k] of keys) { const r = find(k); (comp.get(r) || comp.set(r, []).get(r)).push(f); }
  return [...comp.values()].map(faces => {
    const p = faces.flatMap(f => f.v.map(c => toG(mesh.points[c.i].p)));
    return { faces, lo: [0, 1, 2].map(k => Math.min(...p.map(q => q[k]))), hi: [0, 1, 2].map(k => Math.max(...p.map(q => q[k]))) };
  });
}

const report = {}, loose = {};
for (let li = 0; li < model.lods.length; li++) {
  const L = model.lods[li];
  if (/^(Memory|HitPoints|LandContact)$/.test(L.name) || !L.faces.length) continue;
  const mesh = G.fromLod(L);
  const nF = mesh.faces.length;
  const count = { sel: 0, place: 0, proxy: 0 };
  const del = new Set();
  const dead = (p) => mesh.selNames.some(n => DEL_SEL.includes(n.toLowerCase()) && mesh.points[p].w[n]);
  for (const f of mesh.faces) {
    if (isProxy(f)) { if ([...f.sel].some(n => DEL_PROXY.test(n))) { del.add(f); count.proxy++; } }
    else if (f.v.every(c => dead(c.i))) { del.add(f); count.sel++; }
  }
  for (const c of components(mesh)) {
    const rule = COLLISION.test(L.name) ? (DEAD_BODY(c.lo, c.hi) ? 'body' : null)
      : Object.keys(LOOSE).find(k => LOOSE[k](c.lo, c.hi));
    if (!rule) continue;
    let n = 0;
    for (const f of c.faces) if (!del.has(f)) { del.add(f); n++; }
    if (n) { count.place += n; (loose[L.name] || (loose[L.name] = [])).push(`${rule} x ${c.lo[0].toFixed(2)}…${c.hi[0].toFixed(2)} y ${c.lo[1].toFixed(2)}…${c.hi[1].toFixed(2)} z ${c.lo[2].toFixed(2)}…${c.hi[2].toFixed(2)} (${n})`); }
  }
  const mass0 = mesh.points.reduce((s, p) => s + p.mass, 0);
  // свободные точки оставляемых узлов не теряются: удаляются только точки снятых граней
  const gone = new Uint8Array(mesh.points.length), alive = new Uint8Array(mesh.points.length);
  for (const f of mesh.faces) for (const c of f.v) (del.has(f) ? gone : alive)[c.i] = 1;
  const keepLoose = new Set();
  for (let i = 0; i < mesh.points.length; i++) if (!(gone[i] && !alive[i])) keepLoose.add(i);
  mesh.faces = mesh.faces.filter(f => !del.has(f));
  let added = [];

  // в Geometry кабина и кузов — клин: крыша кабины спускается к заднему борту. Над открытым кузовом он не нужен
  if (L.name === 'Geometry') {
    let moved = 0;
    for (const p of mesh.points) { const q = toG(p.p); if (p.w.component05 && q[1] > 1.20 && q[1] < 1.26 && q[2] < -2.0) { p.p = toM([q[0], q[1], -0.17]); moved++; } }
    if (moved !== 2) throw new Error(`Geometry: у клина над кузовом ожидались 2 задние точки, нашлось ${moved}`);
    count.wedge = moved;
  }

  if (VISUAL.test(L.name)) {
    const level = FULL.test(L.name) ? 2 : L.name === 'res 2' ? 1 : 0;
    const paint = paintOf(mesh, /m1151_ext_d_co\.paa .*m1151_ext\.rvmat/i);
    if (!paint) throw new Error(L.name + ': нет краски кузова');
    ensureSel(mesh, NEW); ensureSel(mesh, REST);
    const fresh = [];
    for (const part of parts(level, /^res /.test(L.name))) {
      const r = solid(mesh, part.polys, paint, [NEW, ...paint.sel, ...(FOLDING.test(part.name) ? [REST] : [])], new Map(), SIGN);
      fresh.push(...r.faces); added = added.concat(r.added);
      count.parts = (count.parts || 0) + 1;
    }
    // порядок материалов RHS не трогается: свои грани встают сразу после последней грани того же материала
    let at = -1;
    mesh.faces.forEach((f, i) => { if (matKey(f) === paint.key) at = i; });
    mesh.faces.splice(at + 1, 0, ...fresh);
    count.paint = paint.sel.join('+');
  } else if (SHADOW.test(L.name)) {
    const like = mesh.faces[0];
    ensureSel(mesh, REST);
    for (const [polys, sels] of [...shadowParts().map(q => [q, []]), ...restShadow().map(q => [q, [REST]])]) {
      const tri = polys.flatMap(q => Array.from({ length: q.p.length - 2 }, (_, k) => ({ ...q, p: [q.p[0], q.p[k + 1], q.p[k + 2]], n: null })));
      const r = solid(mesh, tri, null, sels, new Map(), SIGN);
      for (const f of r.faces) Object.assign(f, { flags: like.flags, tex: like.tex, mat: like.mat });
      mesh.faces.push(...r.faces); added = added.concat(r.added);
    }
  } else if (COLLIDE[L.name]) {
    const plate = paintOf(mesh, /metal_plate/i);
    let num = Math.max(0, ...mesh.selNames.map(n => +(/^component(\d+)$/i.exec(n) || [0, 0])[1]));
    for (const [name, kg] of Object.entries(COLLIDE[L.name])) {
      const comp = 'component' + String(++num).padStart(2, '0');
      ensureSel(mesh, comp);
      const r = solid(mesh, S.box(...BODY[name]), L.name === 'Fire Geometry' ? plate : null, [comp], new Map(), SIGN);
      for (const i of r.added) mesh.points[i].mass = kg / r.added.length;
      mesh.faces.push(...r.faces); added = added.concat(r.added);
    }
  }
  for (const i of added) keepLoose.add(i);

  if (mesh.hasMass) {
    // общая масса донора сохраняется (орудие встанет на этапе 6): новые тела берут свою долю, остальное масштабируется
    const used = new Set(mesh.faces.flatMap(f => f.v.map(c => c.i)));
    const live = (i) => used.has(i) || keepLoose.has(i);
    const fresh = new Set(added);
    const com = (list) => { let m = 0; const s = [0, 0, 0]; for (const i of list) { const p = mesh.points[i]; m += p.mass; toG(p.p).forEach((v, k) => { s[k] += v * p.mass; }); } return { m, c: s.map(v => v / m) }; };
    const kgNew = mesh.points.reduce((s, p, i) => s + (fresh.has(i) ? p.mass : 0), 0);
    const kgOld = mesh.points.reduce((s, p, i) => s + (!fresh.has(i) && live(i) ? p.mass : 0), 0);
    const k = (mass0 - kgNew) / kgOld;
    mesh.points.forEach((p, i) => { if (!fresh.has(i)) p.mass *= k; });
    const after = com([...mesh.points.keys()].filter(live));
    const ref = G.fromLod(reference.lods[li]);
    const before = [0, 0, 0];
    for (const p of ref.points) toG(p.p).forEach((v, a) => { before[a] += v * p.mass / mass0; });
    count.mass = `${mass0.toFixed(0)} -> ${after.m.toFixed(0)} кг (точки донора x${k.toFixed(3)}); центр Y,Z ${before[1].toFixed(2)},${before[2].toFixed(2)} -> ${after.c[1].toFixed(2)},${after.c[2].toFixed(2)}`;
  }

  model.lods[li] = G.toLod(mesh, i => keepLoose.has(i));
  report[L.name] = { ...count, faces: `${nF} -> ${model.lods[li].faces.length}` };
}
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write(model, OUT);
const ORDER = { keepRuns: true };
const wrong = model.lods.map((L, i) => (VISUAL.test(L.name) ? [L.name, misplaced(L, reference.lods[i], ORDER)] : null)).filter(x => x && x[1]);
console.log('порядок материалов против донора:', wrong.length ? JSON.stringify(wrong) : 'без нарушений');
for (const [k, v] of Object.entries(report)) console.log(k.padEnd(16), JSON.stringify(v));
if (process.env.HULL_LOOSE) for (const [k, v] of Object.entries(loose)) console.log(`\n== ${k}: снято по месту\n` + v.join('\n'));
