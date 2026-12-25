// Этап 6: полная модель Hawkeye. Берётся модель этапа 5 (готов только res 1) и из неё собираются остальные LOD:
//   res 0, res 1, View Gunner, View Cargo — свои детали без упрощения; res 2 — без фасок и мелочи; res 3 и View Pilot — грубо
//   (задняя стенка кабины M1152 глухая, орудия водитель не видит);
//   тени — замкнутые тела на 5 мм внутрь видимых; Geometry, PhysX, View и Fire Geometry — выпуклые тела; Memory; HitPoints.
// Орудие в каждом LOD — из соответствующего LOD M119. Краска одна: UV упрощённых граней продолжают развёртку этапов 4–5.
// node mlod_build.js <модель этапа 5.p3d> <донор m1152.p3d> <донор m119.p3d> <выход.p3d> [axes.json]
// Координаты в скрипте: X влево, Y вверх от земли, Z вперёд (замеры); модель — поход, возвышение 0.
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const E = require('../../../../_kit/lib/mlod_edit.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const F = require('../../../../_kit/lib/fix.js');
const { misplaced } = require('../../../../_kit/lib/face_order.js');
const { hullTriangles } = require('../../../../_kit/lib/steps.js');
const S = require('../../../avenger/src/tools/solids.js');
const C = require('./common.js');
const B = require('./lod_bodies.js');
const { ORDER, OWN, GUN, DONOR_KEY } = require('./paint_build.js');
const AMMO = require('./ammo_build.js').SPEC;

const [IN, DONOR, M119, OUT, AXES = path.join(__dirname, '../models/axes.json')] = process.argv.slice(2);
if (!OUT) throw new Error('node mlod_build.js <этап 5.p3d> <m1152.p3d> <m119.p3d> <выход.p3d> [axes.json]');
const A = JSON.parse(fs.readFileSync(AXES, 'utf8'));
const TRUN = A.gun.otochlaven.pivot;
const SHIFT = S.sub(TRUN, JSON.parse(fs.readFileSync(path.join(__dirname, '../renders/stage0/measure.json'), 'utf8')).gun.m119_trunnion);
const model = M_.read(IN), donor = M_.read(DONOR), gun = M_.read(M119);
const lod = (m, n) => { const L = m.lods.find(l => l.name === n); if (!L) throw new Error('нет LOD ' + n); return L; };
const SIGN = C.windingSign(model);
const PEN = 'a3\\data_f\\penetration\\';
const FLASH = 'muzzleflash';
const stats = {};
const isOwn = (f) => f.tex === OWN.tex || f.tex === AMMO.tex;
const isGun = (f) => f.tex === GUN.tex;
const m119 = (p) => C.toM([p[0] + SHIFT[0], p[1] + SHIFT[1], -p[2] + SHIFT[2]]);     // MLOD M119 -> MLOD Hawkeye
const extent = (P) => [0, 1, 2].map(k => [Math.min(...P.map(p => p[k])), Math.max(...P.map(p => p[k]))]);

// Узлы M119, самый глубокий первым. Штурвал подъёма неподвижен: на нём рука наводчика (этап 5), крутящаяся ручка прошла бы сквозь неё.
const NODE = { recoil: 'recoil', otochlaven: 'otochlaven', handleelev: 'otocvez', handleelevw: 'otocvez', otocvez: 'otocvez' };
const nodeOf = (mesh, f) => { const n = Object.keys(NODE).find(k => f.v.every(c => mesh.points[c.i].w[k])); return n ? NODE[n] : null; };
// перенос граней: у точек остаются только названные выделения (кость — одна)
function carry(to, from, faces, { sels, pos = (p) => p.slice(), look = {}, faceSel }) {
  const map = new Map(), out = [];
  for (const f of faces) {
    const s = typeof sels === 'function' ? sels(f) : sels;
    for (const n of s) C.ensureSel(to, n);
    const v = f.v.map((c) => {
      let i = map.get(c.i);
      if (i === undefined) { i = G.addPoint(to, pos(from.points[c.i].p), {}, from.points[c.i].flags); map.set(c.i, i); }
      for (const n of s) to.points[i].w[n] = 1;
      return { i, n: c.n.slice(), uv: to.uvIds.map(() => c.uvFace.slice()), uvFace: c.uvFace.slice() };
    });
    out.push({ v, tex: f.tex, mat: f.mat, flags: f.flags, ...look, sel: new Set(faceSel || s) });
  }
  return out;
}
// тело из lod_bodies.js -> грани
function place(to, o, sels, look) {
  for (const n of sels) C.ensureSel(to, n);
  const ids = o.P.map(p => G.addPoint(to, p.slice(), Object.fromEntries(sels.map(n => [n, 1]))));
  return o.F.map(f => ({ v: f.v.map((k, j) => ({ i: ids[k], n: f.n[j].slice(), uv: to.uvIds.map(() => f.uv[j].slice()), uvFace: f.uv[j].slice() })), flags: 0, ...look, sel: new Set(sels) }));
}

// ---------- запас res 1: свои тела, орудие, прокси расчёта ----------
const R1 = G.fromLod(lod(model, 'res 1'));
const bodies = B.bodiesOf(R1, R1.faces.filter(isOwn));
const g1 = R1.faces.filter(isGun);
const CREW = ['proxy:' + A.crew.gunner.proxy, 'proxy:' + A.crew.loader.proxy];
const crew = CREW.map(n => R1.faces.filter(f => f.sel.has(n)));
if (crew.some(c => c.length !== 1)) throw new Error('в res 1 нет прокси расчёта этапа 5');
const G119 = Object.fromEntries(['res 1', 'res 2', 'res 3'].map(n => [n, G.fromLod(lod(gun, n))]));
const flashFace = G119['res 1'].faces.find(f => [...f.sel].some(n => /^proxy:.*muzzle_flash/i.test(n)));
const flashSel = [...flashFace.sel].find(n => n.startsWith('proxy:'));

// ---------- видимые LOD ----------
const donorRes = (n) => lod(donor, n === 'View Gunner' ? 'res 1' : n);
const PLAN = {                                              // LOD -> [упрощение своих тел, LOD M119, видно ли снизу]
  'res 0': [0, 'res 1', true], 'res 1': [0, 'res 1', true], 'res 2': [1, 'res 2', true], 'res 3': [2, 'res 3', true],
  'View Pilot': [2, 'res 3', false], 'View Cargo': [0, 'res 1', false],
};
// Лист на верху задней колёсной арки (|x| 0.70…1.05, z −1.17…−2.08, y 1.217). У RHS в res 2 и res 3 при упрощении один его угол ушёл
// на 1 см вниз, под соседний лист, и нормали в этих вершинах перевернулись: лист чёрный. Раньше его закрывала скамья. Берётся лист из res 1.
const archTop = (mesh) => mesh.faces.filter(f => B.isArchTop(mesh, f, C.matKey(f) === DONOR_KEY));
function fixArch(mesh, name) {
  const old = archTop(mesh), good = archTop(R1);
  if (good.length !== 4) throw new Error('лист арки в res 1: граней ' + good.length);   // верх и низ с двух сторон
  if (!old.some(f => f.v.some(c => Math.abs(c.n[1]) < 0.9 || c.n[1] * f.v[0].n[1] < 0))) return;
  const at = mesh.faces.indexOf(old[0]);
  const add = carry(mesh, R1, good, { sels: [...good[0].sel].filter(n => mesh.selNames.includes(n)) });
  mesh.faces.splice(at, 0, ...add);
  mesh.faces = mesh.faces.filter(f => !old.includes(f));
  arch.push(`${name} (${old.length} граней на ${add.length})`);
}
const arch = [];
const orderOf = { ...ORDER, alias: { ...ORDER.alias, 'ach_hmmwv_hk_ammo_wdl_co.paa|ach_hmmwv_hk_ammo.rvmat': DONOR_KEY } };
function visual(name) {
  const [level, src, under] = PLAN[name];
  const mesh = G.fromLod(lod(model, name)), before = mesh.faces.length;
  // прежние свои детали: временная краска этапа 1, в res 1 — ещё орудие и боеукладка
  const old = (f) => isOwn(f) || isGun(f) || (!C.isProxy(f) && f.v.every(c => mesh.points[c.i].w.ach_hull)) || CREW.some(n => f.sel.has(n));
  const gone = new Set(mesh.faces.filter(old).flatMap(f => f.v.map(c => c.i)));
  mesh.faces = mesh.faces.filter(f => !old(f));
  for (const f of mesh.faces) for (const c of f.v) if (gone.has(c.i)) throw new Error(name + ': точка своей детали общая с кузовом');
  fixArch(mesh, name);
  const own = [];
  for (const b of bodies) {
    // под бампером в видах из кабины нет и самого бампера
    if (!under && b.sels.includes('ach_hull') && b.hi[1] + C.GY < 0.56) continue;
    const o = level ? B.simplify(b, level) : null;
    if (level && !o) continue;
    if (o) own.push(...place(mesh, o, b.sels, { tex: b.tex, mat: b.mat }));
    else own.push(...place(mesh, { P: [...b.pts.values()], F: (() => { const at = new Map([...b.pts.keys()].map((i, k) => [i, k])); return b.faces.map(f => ({ v: f.v.map(c => at.get(c.i)), n: f.v.map(c => c.n), uv: f.v.map(c => c.uv) })); })() }, b.sels, { tex: b.tex, mat: b.mat }));
  }
  // своя краска, потом орудие и боеукладка: порядок секций этапа 5
  const ammo = own.filter(f => f.tex === AMMO.tex), rest = own.filter(f => f.tex !== AMMO.tex);
  const M = src === 'res 1' ? R1 : G119[src];
  const from = src === 'res 1' ? g1 : M.faces.filter(f => !C.isProxy(f) && nodeOf(M, f));
  const barrel = carry(mesh, M, from, { sels: (f) => [nodeOf(M, f), GUN.sel, 'zbytek'], pos: src === 'res 1' ? undefined : m119, look: { tex: GUN.tex, mat: GUN.mat } });
  let at = -1;
  mesh.faces.forEach((f, i) => { if (C.matKey(f) === DONOR_KEY) at = i; });
  if (at < 0) throw new Error(name + ': нет краски кузова RHS');
  mesh.faces.splice(at + 1, 0, ...rest, ...ammo, ...barrel);
  // прокси: рядом с прокси RHS
  const px = crew.flatMap((c) => carry(mesh, R1, c, { sels: [...c[0].sel] }));
  px.push(...carry(mesh, G119['res 1'], [flashFace], { sels: [flashSel, FLASH], pos: m119 }));
  let last = -1;
  mesh.faces.forEach((f, i) => { if (C.isProxy(f)) last = i; });
  mesh.faces.splice(last + 1, 0, ...px);
  // точки снятых деталей не нужны, свободных точек в видимых LOD нет
  const out = G.toLod(mesh);
  const bad = misplaced(out, donorRes(name), orderOf);
  if (bad) throw new Error(`${name}: порядок материалов против донора нарушен: ${bad}`);
  model.lods[model.lods.indexOf(lod(model, name))] = out;
  const tri = (l) => l.reduce((s, f) => s + f.v.length - 2, 0);
  stats[name] = `граней ${before} -> ${out.faces.length}; точек ${out.points.length / 3}; треугольников: свои ${tri(rest)}, боеукладка ${tri(ammo)}, орудие ${tri(barrel)}`;
}
Object.keys(PLAN).forEach(visual);
stats['верх арки'] = 'лист из res 1 в ' + (arch.join(', ') || 'нигде');
// расчёт у орудия видит машину снаружи: вид наводчика — копия res 1
{
  const L = lod(model, 'res 1');
  model.lods.splice(model.lods.indexOf(lod(model, 'View Pilot')), 0, { ...L, name: 'View Gunner', res: 1000 });
  stats['View Gunner'] = 'копия res 1';
}

// ---------- тень ----------
{
  const name = 'Shadow 10000', mesh = G.fromLod(lod(model, name)), like = mesh.faces[0], before = mesh.faces.length, look = { tex: like.tex, mat: like.mat, flags: like.flags };
  const flat = (f, P) => { const n = S.unit(S.cross(S.sub(P[f[1]], P[f[0]]), S.sub(P[f[2]], P[f[0]]))); return f.map(() => n); };
  let n = 0;
  for (const b of bodies) {
    if (b.sels.includes('ach_hull')) continue;             // тени корпусных деталей поставлены на этапе 1
    const o = B.inset(b, 0.005);
    if (!o) continue;
    const tri = o.F.flatMap(f => Array.from({ length: f.v.length - 2 }, (_, k) => [f.v[0], f.v[k + 1], f.v[k + 2]]));
    mesh.faces.push(...place(mesh, { P: o.P, F: tri.map(v => ({ v, n: flat(v, o.P), uv: v.map(() => [0, 0]) })) }, b.sels.filter(s => !/^camo|^zbytek$|^ach_/.test(s)), look));
    n++;
  }
  const M = G.fromLod(lod(gun, name));
  const donorFaces = M.faces.filter(f => nodeOf(M, f));
  mesh.faces.push(...carry(mesh, M, donorFaces, { sels: (f) => [nodeOf(M, f)], pos: m119, look }));
  // Задний борт: у RHS его в тени нет, там его закрывал тент. Плоскости листа борта z −2,260 и −2,283, внутрь на 5 мм.
  const gate = C.solid(mesh, S.box(-0.685, 0.681, 0.892, 1.206, -2.278, -2.265), { ...look, uv: [0, 0] }, [], new Map(), SIGN).faces;
  mesh.faces.push(...gate.flatMap(f => [[0, 1, 2], [0, 2, 3]].map(t => ({ ...f, v: t.map(k => f.v[k]), sel: new Set(f.sel) }))));
  const L = G.toLod(mesh);
  F.closeHoles(L);                                          // у тени ствола M119 после декомпиляции не хватает нескольких граней
  model.lods[model.lods.indexOf(lod(model, name))] = L;
  stats[name] = `граней ${before} -> ${L.faces.length}: своих тел ${n}, из M119 ${donorFaces.length} граней`;
}

// ---------- выпуклые тела ----------
// Свои — оболочки тех же деталей: pick отбирает тела по выделению и месту. hit — выделение зоны урона.
const has = (sel, test = () => true) => (b) => b.sels.includes(sel) && !(sel === 'ach_mount' && b.sels.includes('ach_hull')) && test(b.g);
const SOLID = [];
const add = (name, bone, mat, kg, pick, lods = 'GVF', hit) => SOLID.push({ name, bone, mat, kg, pick, lods, hit });
const big = (b) => Math.max(...[0, 1, 2].map(k => b.hi[k] - b.lo[k])) > 0.06;
for (const b of bodies) b.g = extent([b.lo, b.hi].map(C.toG));   // габарит в замерах: [[x0,x1],[y0,y1],[z0,z1]]
const mid = (g, k) => (g[k][0] + g[k][1]) / 2, wide = (g, k) => g[k][1] - g[k][0];
add('plate', null, 'metal_plate', 35, has('ach_mount', g => wide(g, 0) > 0.7 && g[1][1] < 0.93 && g[2][1] < 0), 'VF');
add('column', null, 'armour_plate_12mm', 90, has('ach_mount', g => wide(g, 0) > 0.3 && wide(g, 0) < 0.52 && g[1][0] > 0.91 && g[2][1] < 0), 'GVFP', 'vez');
add('front_beam', null, 'metal_plate', 50, has('ach_mount', g => wide(g, 0) > 1.5), 'GVFP');
add('carriage', 'otocvez', 'metal_plate', 110, has('otocvez', g => g[1][1] < 1.50), 'GVF', 'vez');
for (const [s, side] of [[1, 'l'], [-1, 'r']]) {
  const at = (sel, t) => has(sel, g => Math.sign(mid(g, 0)) === s && (!t || t(g)));
  add('cyl_body_' + side, 'cyl_body', 'metal_plate', 8, at('cyl_body'), 'VF', 'zbran');
  add('cyl_rod_' + side, 'cyl_rod', 'metal_plate', 6, at('cyl_rod'), 'VF', 'zbran');
  add('jack_' + side, 'jack_' + side, 'metal_plate', 25, at('jack_' + side, g => wide(g, 0) < 0.3), 'GVF');
  add('jack_arm_' + side, 'jack_' + side, 'metal_plate', 10, at('jack_' + side, g => wide(g, 0) > 0.3), 'VF');
  add('jack_leg_' + side, 'jack_leg_' + side, 'metal_plate', 6, at('jack_leg_' + side, g => wide(g, 0) < 0.1), 'GVF');
  add('jack_foot_' + side, 'jack_leg_' + side, 'metal_plate', 6, at('jack_leg_' + side, g => wide(g, 0) > 0.2), 'GVF');
  add('spade_yaw_' + side, 'spade_yaw_' + side, 'metal_plate', 5, at('spade_yaw_' + side), 'VF');
  add('spade_' + side, 'spade_' + side, 'metal_plate', 25, at('spade_' + side, g => wide(g, 1) > 0.5 || (wide(g, 1) > 0.2 && wide(g, 0) < 0.13 && wide(g, 0) > 0.1)), 'GVF');
  add('spade_foot_' + side, 'spade_' + side, 'metal_plate', 12, at('spade_' + side, g => wide(g, 0) > 0.25), 'GVF');
  add('brace_' + side, 'brace_' + side, 'metal_plate', 4, at('brace_' + side), 'VF');
  add('brace_rod_' + side, 'brace_rod_' + side, 'metal_plate', 3, at('brace_rod_' + side), 'VF');
  add('platform_' + side, 'platform', 'metal_plate', 25, at('platform', g => g[0][0] * g[0][1] > 0 && wide(g, 1) > 0.5), 'GVF');
  add('platform_leg_' + side, 'platform_legs', 'metal_plate', 5, at('platform_legs'), 'VF');
  for (const [q, t] of [['front', g => mid(g, 2) > -1.59], ['rear', g => mid(g, 2) <= -1.59]]) add(`step_${q}_${side}`, 'step_' + side, 'metal_plate', 3, at('step_' + side, t), 'VF');
  add('step_plate_' + side, 'step_plate_' + side, 'metal_plate', 12, at('step_plate_' + side), 'GVF');
  add('ammo_' + side, null, 'metal', 85, at('ach_ammo', g => Math.abs(mid(g, 0)) > 0.6 && g[1][0] > 1.19), 'GVF', 'munice');
}
add('ammo_front', null, 'metal', 125, has('ach_ammo', g => g[1][1] < 1.18 && g[2][1] > -1.33), 'GVF', 'munice');
// тела M119: [часть имени LOD донора, масса всего узла]
const GUN_KG = { otocvez: 130, otochlaven: 480 };
const HIT = { otocvez: 'vez', otochlaven: 'zbran', recoil: 'zbran' };
// PhysX: на чём лежит перевёрнутая машина и чем она упирается. Опоры — только сложенные и неподвижные: в разложенном виде
// машина на них физически не стоит. Прочее из списка с буквой P. [x0,x1,y0,y1,z0,z1]
const PHYSX = {
  gun: ['otochlaven', [-0.24, 0.24, 1.62, 2.24, -2.80, -0.72]],
  barrel: ['otochlaven', [-0.10, 0.10, 1.84, 2.04, -0.72, 1.03]],
  stowed_rear: [null, [-0.80, 0.80, 0.55, 1.60, -2.72, -2.42]],
};
const report = [];
function collide(name, code) {
  const mesh = G.fromLod(lod(model, name)), before = mesh.faces.length;
  // имена тел без граней (у RHS M1152 в Fire Geometry — одна забытая точка component109) не нужны
  for (const n of mesh.selNames.filter(q => /^component\d+$/i.test(q))) if (!mesh.faces.some(f => f.v.every(c => mesh.points[c.i].w[n]))) for (const p of mesh.points) delete p.w[n];
  const donorMass = mesh.points.reduce((s, p) => s + p.mass, 0);
  let num = Math.max(0, ...mesh.selNames.map(n => +(/^component(\d+)$/i.exec(n) || [0, 0])[1]));
  const fire = code === 'F', mats = code === 'F' || code === 'V', fresh = [], used = [];
  const comp = () => 'component' + String(++num).padStart(2, '0');
  const mass = (pts, kg) => { for (const i of pts) { mesh.points[i].mass = kg / pts.length; fresh.push(i); } };
  const put = (polys, sels, mat, kg) => {
    const paint = { tex: '', mat: mat ? PEN + mat + '.rvmat' : '', flags: 0, uv: [0, 0] };
    for (const n of sels) C.ensureSel(mesh, n);
    const r = C.solid(mesh, polys, paint, sels, new Map(), SIGN);
    mesh.faces.push(...r.faces);
    mass(r.added, kg);
  };
  for (const b of SOLID.filter(b => b.lods.includes(code))) {
    const P = bodies.filter(q => big(q) && b.pick(q)).flatMap(q => B.rough(q).map(C.toG));
    if (P.length < 4) throw new Error('нет деталей для тела ' + b.name);
    const c = comp();
    put(hullTriangles(P).map(t => ({ p: t.v.map(i => P[i]), out: t.n })), [c, ...(b.bone ? [b.bone] : []), ...(fire && b.hit ? [b.hit] : [])], mats ? b.mat : '', b.kg);
    used.push(c + '=' + b.name);
    if (code === 'F') report.push({ name: b.name, bone: b.bone, box: extent(P).map(r => r.map(x => +x.toFixed(3))) });
  }
  if (code === 'P') for (const [n, [bone, q]] of Object.entries(PHYSX)) { const c = comp(); put(S.box(...q), [c, ...(bone ? [bone] : [])], '', 0); used.push(c + '=' + n); }
  else {
    const M = G.fromLod(lod(gun, code === 'G' ? 'Geometry' : 'Fire Geometry'));
    const vol = {};
    const list = M.selNames.filter(n => /^component/i.test(n)).map((n) => {
      const faces = M.faces.filter(f => f.sel.has(n)), node = faces.length && nodeOf(M, faces[0]);
      return faces.length && faces.every(f => nodeOf(M, f) === node) && node ? { n, faces, node } : null;
    }).filter(Boolean);
    for (const q of list) { const e = extent(q.faces.flatMap(f => f.v.map(c => M.points[c.i].p))); q.vol = e.reduce((s, r) => s * (r[1] - r[0]), 1); vol[q.node] = (vol[q.node] || 0) + q.vol; }
    for (const q of list) {
      const c = comp(), sels = [c, q.node, ...(fire ? [HIT[q.node]] : [])], n0 = mesh.points.length;
      mesh.faces.push(...carry(mesh, M, q.faces, { sels, pos: m119, look: { tex: '', ...(mats ? {} : { mat: '' }) } }));
      mass(Array.from({ length: mesh.points.length - n0 }, (_, i) => n0 + i), (GUN_KG[q.node] || 0) * q.vol / vol[q.node]);
      used.push(c + '=M119:' + q.node);
    }
  }
  if (fire) for (const c of crew) mesh.faces.push(...carry(mesh, R1, c, { sels: [...c[0].sel] }));
  let note = '';
  if (mesh.hasMass) {
    // Масса и продольное место центра масс — как у RHS: подвеска работает так же. Свои веса умножаются на одно число.
    const ref = G.fromLod(lod(donor, name)).points, own = new Set(fresh);
    const com = (P) => { let m = 0; const s = [0, 0, 0]; for (const p of P) { m += p.mass; C.toG(p.p).forEach((v, k) => { s[k] += v * p.mass; }); } return { m, c: s.map(v => v / m) }; };
    const want = com(ref), hull = com(mesh.points.filter((_, i) => !own.has(i))), mine = com(fresh.map(i => mesh.points[i]));
    const kg = want.m * (want.c[2] - hull.c[2]) / (mine.c[2] - hull.c[2]);
    if (!(kg > 300 && kg < mine.m * 1.05)) throw new Error('масса орудия и опор вне разумного: ' + kg);
    mesh.points.forEach((p, i) => { p.mass *= own.has(i) ? kg / mine.m : (want.m - kg) / hull.m; });
    const got = com(mesh.points);
    stats.mass = { total: +got.m.toFixed(1), gun: +kg.toFixed(0), listed: +mine.m.toFixed(0), com: got.c.map(x => +x.toFixed(3)), rhs: want.c.map(x => +x.toFixed(3)), hull: hull.c.map(x => +x.toFixed(3)) };
    note = `; масса ${donorMass.toFixed(0)} -> ${got.m.toFixed(0)}, из них орудие и опоры ${kg.toFixed(0)} (по списку ${mine.m.toFixed(0)}); центр Y,Z корпус ${hull.c[1].toFixed(2)},${hull.c[2].toFixed(2)} -> ${got.c[1].toFixed(2)},${got.c[2].toFixed(2)} (RHS ${want.c[1].toFixed(2)},${want.c[2].toFixed(2)})`;
  }
  model.lods[model.lods.indexOf(lod(model, name))] = G.toLod(mesh, () => true);
  stats[name] = `граней ${before} -> ${mesh.faces.length}; тел добавлено ${used.length}${note}`;
  if (process.env.HK_BODIES) console.log(name, used.join(' '));
}
collide('Geometry', 'G');
collide('Geometry PhysX', 'P');
collide('View Geometry', 'V');
collide('Fire Geometry', 'F');

// ---------- точки ----------
const mean = (P) => [0, 1, 2].map(k => P.reduce((s, p) => s + p[k], 0) / P.length);
function points(name, list) {
  const mesh = G.fromLod(lod(model, name)), before = mesh.points.length;
  for (const [p, ...sels] of list) { for (const n of sels) C.ensureSel(mesh, n); G.addPoint(mesh, C.toM(p), Object.fromEntries(sels.map(n => [n, 1]))); }
  model.lods[model.lods.indexOf(lod(model, name))] = G.toLod(mesh, () => true);
  stats[name] = `точек ${before} -> ${mesh.points.length}`;
}
{
  const L = lod(gun, 'Memory'), sel = new Map(M_.selections(L).map(s => [s.name.toLowerCase(), s.pts.map(i => C.toG(m119(M_.pt(L, i))))]));
  const from = (n) => { const p = sel.get(n); if (!p || p.length !== 1) throw new Error('M119 Memory: ' + n); return p[0]; };
  const have = new Set(M_.selections(lod(model, 'Memory')).map(s => s.name.toLowerCase()));
  const list = [];
  const at = (p, name, ...bone) => { if (have.has(name.toLowerCase())) throw new Error('точка уже есть: ' + name); list.push([p, name, ...bone]); };
  const bore = from('usti hlavne')[1];
  at(from('usti hlavne'), 'usti hlavne', 'otochlaven');
  at([0, bore, from('konec hlavne')[2]], 'konec hlavne', 'otochlaven');
  at(from('gunnerview'), 'gunnerview');                    // выделение и есть кость: крутит её источник camElev
  for (const n of ['ejector_pos', 'ejector_dir', 'nabojnicestart', 'nabojniceend']) at(from(n), n, 'otochlaven');
  // вход расчёта: у кормовых углов, между подножкой и сошником — свободно и в походе, и в разложенном виде
  for (const [who, s] of [['gunner', 1], ['loader', -1]]) { at([s * 1.62, 0.02, -2.50], 'pos_' + who); at([s * 1.10, 0.02, -2.50], 'pos_' + who + '_dir'); }
  points('Memory', list);
}
{
  const hit = [];
  for (const z of [-2.68, -1.9, -1.0, 0.8]) hit.push([[0, TRUN[1] + 0.03, z], 'zbran', 'otochlaven']);
  for (const s of [1, -1]) { hit.push([[s * 0.20, 1.91, -2.0], 'zbran', 'otochlaven'], [[s * 0.28, 1.38, -1.84], 'vez', 'otocvez'], [[s * 0.31, 1.80, -1.90], 'vez', 'otocvez']); }
  hit.push([[0, 1.08, -1.84], 'vez']);
  for (const s of [1, -1]) for (const y of [1.30, 1.43]) for (const z of [-1.50, -1.05]) hit.push([[s * 0.877, y, z], 'munice']);
  for (const x of [-0.25, 0.25]) for (const y of [0.97, 1.11]) hit.push([[x, y, -1.11], 'munice']);
  points('HitPoints', hit);
}

// ---------- запись ----------
// пустой теневой буфер от декомпиляции в сборку не идёт (wiki 04)
model.lods = model.lods.filter(L => !(L.res >= 11000 && L.res < 12000));
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write(model, OUT);
fs.writeFileSync(OUT.replace(/\.p3d$/i, '') + '.report.json', JSON.stringify({ stats, bodies: report }, null, 1));
for (const [k, v] of Object.entries(stats)) if (typeof v === 'string') console.log(k.padEnd(16), v);
console.log('записано', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1), 'МБ');
