// Этап 1: корпус Avenger из RHS M1097A2 (rhsusf_m998_2dr, MLOD от Dep3d).
// Снимает борта и скамьи кузова, оба тента, шноркели, задние антенны, панели опознавания и десантные прокси
// во всех LOD; ставит жёсткую крышу с задней стенкой, площадку с погоном и кормовой ящик.
// node hull_build.js <rhs mlod.p3d> <выход.p3d> [--box-top 1.25] [--dump грани.json] [--temp-paint]
// Свои детали идут на общий атлас с башней по раскладке models/uv/hull_uv.json (этап 4); --dump выгружает свои грани
// для развёртки, --temp-paint красит их участком краски RHS, как до этапа 4.
// Координаты в скрипте: X влево, Y вверх от земли, Z вперёд (z = -Z MLOD).
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { ranker, misplaced } = require('../../../../_kit/lib/face_order.js');
const S = require('./solids.js');
const UV = require('./hull_uv.js');

const argv = process.argv.slice(2);
const [IN, OUT] = argv;
if (!OUT) throw new Error('node hull_build.js <rhs.p3d> <out.p3d> [--box-top y]');
const arg = (n, d) => (argv.includes(n) ? +argv[argv.indexOf(n) + 1] : d);
const BOX_TOP = arg('--box-top', 1.25);                  // как у образца; низ башни над ящиком не ниже 1,307
const DUMP = argv.includes('--dump') ? argv[argv.indexOf('--dump') + 1] : null;
const LAYOUT_FILE = path.join(__dirname, '..', '..', 'models', 'uv', 'hull_uv.json');
const LAYOUT = !argv.includes('--temp-paint') && fs.existsSync(LAYOUT_FILE) ? JSON.parse(fs.readFileSync(LAYOUT_FILE, 'utf8')) : null;
const dumped = [];

const FULL = /^(res 1|View Pilot)$/, VISUAL = /^(res \d+|View Pilot)$/, SHADOW = /^Shadow/;
const DEL_PROXY = /(\\cargo\.00[2-7]|:?cargo01\.008)$/i;
// командир (правое переднее место) вперёд: на прокси RHS он входит спиной в заднюю стенку на 6,6 см (этап 5)
const COMMANDER_PROXY = /cargo01\.001$/i, COMMANDER_SHIFT = 0.08;
// выделения, грани которых снимаются целиком; двери кабины лежат в 2drcargocomplete и остаются
const DEL_SEL = ['2drcargocomplete', '2drtarp_1', '2drtarp_2', 'snorkel1', 'snorkel2', 'a2_antenna', 'antena1', 'antena2', 'a2_cip'];
const KEEP_SEL = ['door_1', 'door_2'];
const NEW = 'ach_hull', NEW_IN = 'ach_hull_in';

// ---------- новые тела ----------
function arc(cx, cy, r, a0, a1, n) {
  return Array.from({ length: n + 1 }, (_, i) => { const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; });
}
// профиль крыши слева направо: борт, скругление, свес, середина и зеркально
const roofLine = (half, side, top, mid, r, n) => [[half, side], ...arc(half - r, top - r, r, 0, 90, n), [0, mid],
  ...arc(-(half - r), top - r, r, 90, 180, n), [-half, side]];

function parts(level) {                                  // level: 2 подробно, 1 средне, 0 грубо
  const n = [1, 3, 5][level], c = level ? 0.012 : 0;
  const list = [];
  const add = (name, polys) => list.push({ name, polys });
  // крыша: z от задней стенки до верхней рамы лобового стекла
  add('roof', S.shell(roofLine(1.09, 1.735, 1.865, 1.878, 0.07, n), roofLine(1.055, 1.735, 1.830, 1.843, 0.035, n), -0.172, 0.790));
  // задняя стенка: верх заходит в толщину крыши
  add('wall', S.prism([[-1.06, 0.915], [1.06, 0.915], [1.06, 1.800], ...arc(1.015, 1.800, 0.045, 0, 90, n).slice(1), [0, 1.856],
    ...arc(-1.015, 1.800, 0.045, 90, 180, n).slice(0, -1), [-1.06, 1.800]], -0.170, -0.140));
  for (const s of [1, -1]) add('pillar', S.box(...[s * 1.045, s * 1.089].sort((a, b) => a - b), 1.215, 1.760, -0.171, -0.092, level === 2 ? 0.008 : 0));
  if (level) add('header', S.box(-1.05, 1.05, 1.795, 1.838, 0.750, 0.788, 0));
  // площадка с погоном под башню (низ башни 1,172; пол кузова 0,908)
  add('plinth', S.box(-0.60, 0.60, 0.905, 1.100, -2.120, -0.800, c));
  add('deck', S.box(-0.66, 0.66, 1.095, 1.135, -2.200, -0.660, c));
  add('ring', S.cylinder(0, -1.532, 0.55, 1.130, 1.170, [12, 16, 32][level]));
  // кормовой ящик за задним бортом
  add('stowage', S.box(-0.77, 0.77, 0.800, BOX_TOP, -2.845, -2.355, level ? 0.022 : 0));
  if (level === 2) add('lid', S.box(-0.778, 0.778, BOX_TOP - 0.070, BOX_TOP - 0.052, -2.853, -2.355, 0.005));
  if (level === 2) details(add);
  return list;
}
// крепёж и фурнитура новых деталей (только res 1 и View Pilot)
function details(add) {
  const box = (name, x0, x1, y0, y1, z0, z1, c = 0) => add(name, S.box(Math.min(x0, x1), Math.max(x0, x1), y0, y1, z0, z1, c));
  // шестигранная головка на поверхности, смотрящей назад (по Z) или вверх (по Y)
  const hex = (x, y, r = 0.010) => Array.from({ length: 6 }, (_, i) => { const a = Math.PI * i / 3; return [x + r * Math.cos(a), y + r * Math.sin(a)]; });
  const boltZ = (x, y, z, r) => add('bolt', S.prism(hex(x, y, r), z - 0.007, z + 0.002));
  const boltY = (x, y, z) => add('bolt', S.cylinder(x, z, 0.011, y - 0.002, y + 0.007, 6));
  // задняя стенка: два ребра жёсткости и ряды крепежа
  for (const s of [1, -1]) box('rib', s * 0.335, s * 0.375, 0.960, 1.770, -0.186, -0.166, 0.006);
  box('rib', -0.335, 0.335, 1.405, 1.440, -0.182, -0.166, 0.005);
  for (let i = 0; i <= 10; i++) { boltZ(-0.950 + 0.190 * i, 1.780, -0.170); boltZ(-0.950 + 0.190 * i, 0.975, -0.170); }
  for (const s of [1, -1]) for (let i = 1; i <= 4; i++) boltZ(s * 1.005, 0.975 + 0.161 * i, -0.170);
  // крыша: швы-накладки и рымы по углам
  for (const s of [1, -1]) {
    box('seam', s * 0.535, s * 0.565, 1.866, 1.879, -0.150, 0.765, 0.003);
    for (const z of [-0.080, 0.690]) {
      for (const d of [-0.030, 0.030]) box('eye', s * 0.915, s * 0.945, 1.855, 1.895, z + d - 0.007, z + d + 0.007);
      box('eye', s * 0.922, s * 0.938, 1.890, 1.906, z - 0.037, z + 0.037, 0.004);
    }
    for (let i = 0; i <= 4; i++) boltY(s * 1.000, 1.866, -0.100 + 0.200 * i);
  }
  // кормовой ящик: замки по задней грани, петли крышки, ручки по торцам, рёбра и крепёж
  for (const x of [-0.500, 0, 0.500]) {
    box('latch', x - 0.028, x + 0.028, BOX_TOP - 0.118, BOX_TOP - 0.068, -2.858, -2.842, 0.004);
    box('latch', x - 0.017, x + 0.017, BOX_TOP - 0.085, BOX_TOP - 0.022, -2.866, -2.850, 0.004);
    add('pin', S.rod(x - 0.033, x + 0.033, BOX_TOP - 0.078, -2.862, 0.006, 8));
  }
  for (const x of [-0.560, -0.190, 0.190, 0.560]) {          // выше 1,27 не поднимать: над ящиком ходит блок башни
    for (const [a, b] of [[-0.070, -0.024], [-0.022, 0.022], [0.024, 0.070]]) add('hinge', S.rod(x + a, x + b, BOX_TOP + 0.006, -2.366, 0.011, 10));
  }
  for (const s of [1, -1]) {
    for (const z of [-2.690, -2.510]) box('handle', s * 0.766, s * 0.808, 1.010, 1.034, z - 0.012, z + 0.012);
    box('handle', s * 0.794, s * 0.812, 1.012, 1.032, -2.712, -2.488, 0.005);
    box('rib', s * 0.235, s * 0.265, 0.845, BOX_TOP - 0.135, -2.857, -2.842, 0.005);
  }
  for (let i = 0; i <= 6; i++) boltZ(-0.690 + 0.230 * i, 0.832, -2.845);
  // настил под башню: болты по углам
  for (const s of [1, -1]) for (const z of [-0.715, -0.860, -2.000, -2.145]) boltY(s * 0.610, 1.135, z);
}
// теневые тела: чуть внутри видимых
function shadowParts() {
  const t = [];
  t.push(S.shell(roofLine(1.082, 1.742, 1.857, 1.870, 0.062, 2), roofLine(1.062, 1.742, 1.838, 1.851, 0.043, 2), -0.165, 0.783, false));
  t.push(S.box(-1.052, 1.052, 0.922, 1.840, -0.165, -0.145));
  for (const s of [1, -1]) t.push(S.box(...[s * 1.050, s * 1.083].sort((a, b) => a - b), 1.222, 1.752, -0.162, -0.098));
  t.push(S.box(-0.592, 0.592, 0.912, 1.098, -2.112, -0.808));
  t.push(S.box(-0.652, 0.652, 1.102, 1.128, -2.192, -0.668));
  t.push(S.cylinder(0, -1.532, 0.54, 1.130, 1.164, 16));
  t.push(S.box(-0.762, 0.762, 0.808, BOX_TOP - 0.008, -2.837, -2.362));
  return t;
}
// выпуклые тела столкновений: [x0,x1,y0,y1,z0,z1, масса кг]
const BODY = {
  roof: [-1.09, 1.09, 1.815, 1.875, -0.170, 0.790],
  wall: [-1.06, 1.06, 0.915, 1.830, -0.172, -0.140],
  pedestal: [-0.66, 0.66, 0.906, 1.135, -2.200, -0.660],
  ring: [-0.39, 0.39, 1.136, 1.170, -1.922, -1.142],
  stowage: [-0.775, 0.775, 0.800, BOX_TOP, -2.850, -2.356],
};
const COLLIDE = {                                        // LOD -> тела; масса только у Geometry
  'Geometry': { pedestal: 90, stowage: 45 },
  'Geometry PhysX': { stowage: 0 },
  'View Geometry': { roof: 0, wall: 0, stowage: 0, pedestal: 0 },
  'Fire Geometry': { roof: 0, wall: 0, stowage: 0, pedestal: 0, ring: 0 },
};

// ---------- MLOD ----------
const model = M_.read(IN), reference = M_.read(IN);
const flip = (p) => [p[0], p[1], -p[2]];                 // замеры <-> MLOD

// знак обхода: у замкнутых тел донора объём со знаком по порядку вершин (в MLOD)
function windingSign() {
  const L = model.lods.find(l => l.name === 'Geometry');
  let v = 0;
  for (const f of L.faces) for (let k = 1; k + 1 < f.n; k++) {
    const [a, b, c] = [f.v[0], f.v[k], f.v[k + 1]].map(q => M_.pt(L, q[0]));
    v += S.dot(a, S.cross(b, c));
  }
  return Math.sign(v);
}
const SIGN = windingSign();                               // +1: обход «наружу» по правой руке
// нормали MLOD у донора смотрят внутрь: проверка на первом LOD
{
  const L = model.lods[0];
  let agree = 0, total = 0;
  for (const f of L.faces) {
    if (f.n < 3 || /^$/.test(f.tex)) continue;
    const [a, b, c] = [0, 1, 2].map(k => M_.pt(L, f.v[k][0]));
    const g = S.cross(S.sub(b, a), S.sub(c, a)).map(x => x * SIGN);
    const n = [L.normals[f.v[0][1] * 3], L.normals[f.v[0][1] * 3 + 1], L.normals[f.v[0][1] * 3 + 2]];
    if (Math.abs(S.dot(S.unit(g), n)) > 0.5) { total++; if (S.dot(g, n) < 0) agree++; }
  }
  if (agree / total < 0.95) throw new Error(`обход/нормали не сходятся: ${agree} из ${total}`);
}

// образец материала: самая большая грань с подходящей текстурой; UV новых граней — пятно вокруг её центра
function paintOf(mesh, ...res) {
  for (const re of res) {
    const f = mesh.faces.filter(q => re.test(q.tex + ' ' + q.mat)).sort((a, b) => G.area(mesh, b) - G.area(mesh, a))[0];
    if (f) return { tex: f.tex, mat: f.mat, flags: f.flags, uv: f.v.reduce((s, c) => [s[0] + c.uvFace[0] / f.v.length, s[1] + c.uvFace[1] / f.v.length], [0, 0]) };
  }
  return null;
}

// добавить тело в LOD: многоугольники из solids.js (система замеров)
// own = { part, level }: деталь видимого LOD — её грани получают карту общего атласа
function addSolid(mesh, polys, paint, paintIn, sels, weld, own) {
  const added = [];
  const point = (p) => {
    const k = p.map(x => Math.round(x * 1e4)).join();
    let i = weld.get(k);
    if (i === undefined) { i = G.addPoint(mesh, flip(p), {}); weld.set(k, i); added.push(i); }
    return i;
  };
  for (const q of polys) {
    let pts = q.p.map(flip), ns = q.n ? q.n.map(flip) : null;
    const out = flip(q.out);
    const g = S.cross(S.sub(pts[1], pts[0]), S.sub(pts[2], pts[0])).map(x => x * SIGN);
    if (Math.hypot(...g) < 1e-9) continue;
    const face = S.unit(S.dot(g, out) < 0 ? g.map(x => -x) : g);
    let src = q.p.map((_, i) => i);
    if (S.dot(g, out) < 0) src.reverse();
    const use = q.in && paintIn ? paintIn : paint;
    const ax = face.map(Math.abs).indexOf(Math.max(...face.map(Math.abs)));
    let atlas = null;
    if (own) {
      const outM = flip(face), ptsM = src.map(i => q.p[i]), ch = UV.chart(own.part, outM, !!q.in, ptsM);
      if (DUMP) dumped.push({ key: ch.key, level: own.level, lod: own.lod, pts: ptsM, n: src.map(i => (q.n ? q.n[i] : outM)), ab: ch.ab });
      if (LAYOUT) atlas = UV.uvOf(LAYOUT, ch.key, ch.ab);
    }
    const v = src.map((i, corner) => {
      const p = pts[i];
      const n = (ns ? ns[i] : face).map(x => -x);                 // внутрь
      const [a, b] = [0, 1, 2].filter(k => k !== ax);
      const uv = atlas ? atlas[corner] : use ? [use.uv[0] + p[a] * 0.004, use.uv[1] + p[b] * 0.004] : [0, 0];
      return { i: point(q.p[i]), n, uv: mesh.uvIds.map(() => uv.slice()), uvFace: uv };
    });
    const sel = new Set(sels(q));
    if (atlas) sel.add(UV.SELECTION);
    for (const c of v) for (const s of sel) mesh.points[c.i].w[s] = 1;
    mesh.faces.push({ v, tex: atlas ? UV.TEX : use ? use.tex : '', mat: atlas ? UV.MAT : use ? use.mat : '', flags: use ? use.flags : 0, sel });
  }
  return added;
}
const ensureSel = (mesh, name) => { if (!mesh.selNames.includes(name)) mesh.selNames.push(name); };

const ORDER = { own: 'ach_hmmwv', interior: 'm998_interior' };  // свой атлас непрозрачный: сразу за салоном, до стёкол
const report = {};
let massBefore = 0, massAfter = 0;
for (let li = 0; li < model.lods.length; li++) {
  const L = model.lods[li];
  if (/^(Memory|HitPoints|LandContact)$/.test(L.name)) continue;
  const sels = M_.selections(L);
  const nP = L.points.length / 3, nF = L.faces.length;
  // нос MLOD — в -Z
  for (const s of sels) if (s.name.startsWith('proxy:') && COMMANDER_PROXY.test(s.name)) for (const i of s.pts) L.points[i * 3 + 2] -= COMMANDER_SHIFT;
  const set = (names) => { const u = new Uint8Array(nP); for (const s of sels) if (names.includes(s.name.toLowerCase())) for (const i of s.pts) u[i] = 1; return u; };
  const del = set(DEL_SEL), keep = set(KEEP_SEL);
  const delF = new Uint8Array(nF);
  const count = { sel: 0, comp: 0, proxy: 0 };
  for (const s of sels) if (s.name.startsWith('proxy:') && DEL_PROXY.test(s.name)) for (const f of s.faces) if (!delF[f]) { delF[f] = 1; count.proxy++; }
  L.faces.forEach((f, i) => {
    if (delF[i]) return;
    const pts = f.v.slice(0, f.n).map(v => v[0]);
    if (pts.every(p => del[p]) && !pts.every(p => keep[p])) { delF[i] = 1; count.sel++; }
  });
  // тени: стойки бортов и скамьи в донорских тенях без имён — отбор по связным кускам позади кабины
  if (SHADOW.test(L.name)) {
    const par = [...Array(nP).keys()];
    const find = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
    for (const f of L.faces) for (let k = 1; k < f.n; k++) par[find(f.v[k][0])] = find(f.v[0][0]);
    const comp = new Map();
    L.faces.forEach((f, i) => { const r = find(f.v[0][0]); (comp.get(r) || comp.set(r, []).get(r)).push(i); });
    for (const faces of comp.values()) {
      const p = faces.flatMap(i => L.faces[i].v.slice(0, L.faces[i].n).map(v => flip(M_.pt(L, v[0]))));
      const lo = [0, 1, 2].map(k => Math.min(...p.map(q => q[k]))), hi = [0, 1, 2].map(k => Math.max(...p.map(q => q[k])));
      const wheel = lo[1] < 0.6;
      if (!wheel && hi[2] < -0.14 && (hi[1] > 1.25 || lo[1] >= 1.18)) for (const i of faces) if (!delF[i]) { delF[i] = 1; count.comp++; }
    }
  }
  // столкновения: ящик тента кузова
  if (/^Geometry( PhysX)?$/.test(L.name)) {
    for (const s of sels) if (/^component/i.test(s.name)) {
      const p = s.pts.map(i => flip(M_.pt(L, i)));
      if (p.length && Math.min(...p.map(q => q[1])) > 1.2 && Math.max(...p.map(q => q[2])) < 0 && Math.max(...p.map(q => Math.abs(q[0]))) > 1) {
        for (const f of s.faces) if (!delF[f]) { delF[f] = 1; count.comp++; }
      }
    }
  }

  const mesh = G.fromLod(L);
  const mass0 = mesh.points.reduce((s, p) => s + p.mass, 0);
  // свободные точки оставляемых узлов не теряются: удаляются только точки снятых граней
  const dead = new Uint8Array(nP), alive = new Uint8Array(nP);
  L.faces.forEach((f, i) => { for (let k = 0; k < f.n; k++) (delF[i] ? dead : alive)[f.v[k][0]] = 1; });
  const keepLoose = new Set();
  for (let i = 0; i < nP; i++) if (!(dead[i] && !alive[i])) keepLoose.add(i);
  mesh.faces = mesh.faces.filter((f, i) => !delF[i]);
  // лишних имён пустых прокси не оставляем
  const weld = new Map();
  let added = [];

  // крыша кабины в столкновениях выше: верх прежнего тела поднимается до новой крыши
  if (/^Geometry( PhysX)?$/.test(L.name)) {
    for (const p of mesh.points) { const q = flip(p.p); if (q[1] > 1.78 && q[1] < 1.83 && q[2] > -0.2 && q[2] < 0.85) p.p[1] = 1.870; }
  }

  if (VISUAL.test(L.name)) {
    const level = FULL.test(L.name) ? 2 : L.name === 'res 2' ? 1 : 0;
    const paint = paintOf(mesh, /m998_exterior(_[a-z])?_co/i, /m998_mainbody(_[a-z])?_co/i);
    const inner = paintOf(mesh, /m998_interior(_[a-z])?_co/i) || paint;
    if (!paint) throw new Error(L.name + ': нет краски корпуса');
    ensureSel(mesh, NEW); ensureSel(mesh, NEW_IN);
    if (LAYOUT) ensureSel(mesh, UV.SELECTION);
    const seen = {};                                        // ключ детали: имя и номер среди одноимённых
    for (const part of parts(level)) {
      const own = { part: part.name + '#' + (seen[part.name] = (seen[part.name] || 0) + 1), level, lod: L.name };
      added = added.concat(addSolid(mesh, part.polys, paint, inner, (q) => (q.in ? [NEW_IN] : [NEW]), new Map(), own));
      count.parts = (count.parts || 0) + 1;
    }
  } else if (SHADOW.test(L.name)) {
    for (const polys of shadowParts()) {
      // теневые тела — треугольниками
      const tri = polys.flatMap(q => Array.from({ length: q.p.length - 2 }, (_, k) => ({ ...q, p: [q.p[0], q.p[k + 1], q.p[k + 2]], n: null })));
      const before = mesh.faces.length;
      added = added.concat(addSolid(mesh, tri, null, null, () => [], new Map()));
      const flags = mesh.faces[0].flags, tex = mesh.faces[0].tex, mat = mesh.faces[0].mat;
      for (let i = before; i < mesh.faces.length; i++) Object.assign(mesh.faces[i], { flags, tex, mat });
    }
  } else if (COLLIDE[L.name]) {
    const plate = paintOf(mesh, /metal_plate/i);
    let num = Math.max(0, ...mesh.selNames.map(n => +(/^component(\d+)$/i.exec(n) || [0, 0])[1]));
    for (const [name, kg] of Object.entries(COLLIDE[L.name])) {
      const comp = 'component' + String(++num).padStart(2, '0');
      ensureSel(mesh, comp);
      if (L.name === 'Fire Geometry') ensureSel(mesh, 'vehicle');
      const sel = L.name === 'Fire Geometry' ? [comp, 'vehicle'] : [comp];
      const pts = addSolid(mesh, S.box(...BODY[name]), L.name === 'Fire Geometry' ? plate : null, null, () => sel, new Map(weld));
      for (const i of pts) mesh.points[i].mass = kg / pts.length;
      added = added.concat(pts);
    }
  }
  for (const i of added) keepLoose.add(i);

  if (mesh.hasMass) {
    // общая масса донора сохраняется: новые тела берут свою долю, остальное масштабируется
    const used = new Set(mesh.faces.flatMap(f => f.v.map(c => c.i)));
    const live = (i) => used.has(i) || keepLoose.has(i);
    const fresh = new Set(added);
    const kgNew = mesh.points.reduce((s, p, i) => s + (fresh.has(i) ? p.mass : 0), 0);
    const kgOld = mesh.points.reduce((s, p, i) => s + (!fresh.has(i) && live(i) ? p.mass : 0), 0);
    const k = (mass0 - kgNew) / kgOld;
    mesh.points.forEach((p, i) => { if (!fresh.has(i)) p.mass *= k; });
    massBefore = mass0;
    massAfter = mesh.points.reduce((s, p, i) => s + (live(i) ? p.mass : 0), 0);
    count.mass = `${mass0.toFixed(0)} -> ${massAfter.toFixed(0)} (донорские точки x${k.toFixed(3)})`;
  }

  if (VISUAL.test(L.name)) {
    const rank = ranker(reference.lods[li], ORDER);         // порядок материалов как у донора (иначе окна чёрные)
    const idx = new Map(mesh.faces.map((f, i) => [f, i]));
    mesh.faces.sort((a, b) => rank(a) - rank(b) || idx.get(a) - idx.get(b));
  }
  model.lods[li] = G.toLod(mesh, i => keepLoose.has(i));
  report[L.name] = { ...count, faces: `${nF} -> ${model.lods[li].faces.length}` };
}
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write(model, OUT);
const wrong = model.lods.map((L, i) => (VISUAL.test(L.name) ? [L.name, misplaced(L, reference.lods[i], ORDER)] : null)).filter(x => x && x[1]);
if (DUMP) fs.writeFileSync(DUMP, JSON.stringify({ faces: dumped }));
console.log('краска своих деталей:', LAYOUT ? 'свой атлас' : 'временная (участок краски RHS)');
console.log('порядок граней против донора:', wrong.length ? JSON.stringify(wrong) : 'без нарушений');
for (const [k, v] of Object.entries(report)) console.log(k.padEnd(16), JSON.stringify(v));
