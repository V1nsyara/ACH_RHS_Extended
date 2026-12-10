// Этап 6: один MLOD машины M1128 из корпуса с салоном (этап 5), своей башни и салона, M2 из RHS и прокси экипажа.
// node stage6_build.js <tmp> <выход.p3d>
// Нужны <tmp>/stage5/hull_int.p3d, <tmp>/m2/mlod/M2_nobelt.p3d, OBJ башни (turret, _lod2, _lod3, _shadow) и салона с развёрткой.
// Координаты замеров (X влево, Y вверх, Z вперёд) -> MLOD: z с обратным знаком, порядок вершин грани сохраняется.
'use strict';
const fs = require('fs'), path = require('path');
const E = require('../../../ACH_Typhoon/src/tools/mlod_edit.js');
const { MOVES, place } = require('./moves.js');

const [W, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_build.js <tmp> <out.p3d>');
const SRC = path.join(__dirname, '..');
const P = require(path.join(SRC, 'models/turret/pivots.json'));
const CREW = require(path.join(SRC, 'models/interior/crew.json'));
const mlod = (p) => [p[0], p[1], -p[2]];
const add = (p, d) => p.map((v, k) => v + d[k]);

const D = 'ach_stryker\\data\\';
const MAT = {
  turret: { tex: D + 'ach_st_turret_wd_co.paa', mat: D + 'ach_st_turret.rvmat', sels: ['camo_turret', 'zbytek'] },
  interior: { tex: D + 'ach_st_interior_co.paa', mat: D + 'ach_st_interior.rvmat', sels: [] },
  glass: { tex: '#(argb,8,8,3)color(0.012,0.022,0.03,1,co)', mat: D + 'ach_st_glass.rvmat', sels: ['zbytek'] },
};
const PEN = 'a3\\data_f\\penetration\\';
// крышка командира: кость hatch_commander (2026-12-02: закрывается анимацией; в модели лежит открытой)
const BONE = { otocvez: 'otocvez', otochlaven: 'otochlaven', recoil: 'recoil', cmdr_turret: 'cmdr_turret', cmdr_gun: 'cmdr_gun',
  hatch_gunner: 'hatch_gunner', hatch_commander: 'hatch_commander', korba: null };

// ---------- OBJ -> объекты ----------
const objCache = new Map();
function readObj(file) {
  if (objCache.has(file)) return objCache.get(file);
  const v = [], vt = [], vn = [], objects = [];
  let cur;
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const k = line.slice(0, 2);
    if (k === 'v ') v.push(line.slice(2).split(' ').map(Number));
    else if (k === 'vt') vt.push(line.slice(3).split(' ').map(Number));
    else if (k === 'vn') vn.push(line.slice(3).split(' ').map(Number));
    else if (k === 'o ') {
      const [bone, name] = line.slice(2).trim().split('|');
      if (!(bone in BONE)) throw new Error('кость без правила: ' + bone);
      objects.push(cur = { bone, name, faces: [] });
    } else if (k === 'f ') cur.faces.push(line.slice(2).trim().split(' ').map(s => s.split('/').map(x => (x ? Number(x) - 1 : -1))));
  }
  const res = { v, vt, vn, objects };
  objCache.set(file, res);
  return res;
}

// грани нулевой площади (есть после фасок и в M2) Binarize помечает «very small normal»: не вклеивать
function flat(points, idx) {
  const p = idx.map(i => points[i]);
  let area = 0;
  for (let k = 1; k + 1 < p.length; k++) {
    const u = p[k].map((v, i) => v - p[0][i]), w = p[k + 1].map((v, i) => v - p[0][i]);
    area += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2;
  }
  return area < 1e-8;
}
// геометрия для appendGeometry: точки свариваются внутри объекта
function geom() { return { points: [], faces: [], pointSels: {} }; }
function objGeom(file, { keep = () => true, material, extra = [] }, g = geom()) {
  const O = readObj(file);
  for (const o of O.objects) {
    if (!keep(o)) continue;
    const m = material ? material(o) : null;
    const bone = BONE[o.bone];
    const sels = [...(bone ? [bone] : []), ...(m ? m.sels : []), ...extra];
    const map = new Map();
    const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(mlod(O.v[i])); map.set(i, j); } return j; };
    for (const f of o.faces) {
      if (f.length > 4) throw new Error('грань с ' + f.length + ' вершинами: ' + o.name);
      const idx = f.map(c => point(c[0]));
      if (new Set(idx).size < 3 || flat(g.points, idx)) continue;
      g.faces.push({
        v: idx,
        uv: f.map(c => (c[1] >= 0 ? [O.vt[c[1]][0], 1 - O.vt[c[1]][1]] : [0, 0])),
        // нормали MLOD смотрят внутрь; из OBJ (наружу, координаты замеров)
        n: f.map(c => { const n = c[2] >= 0 ? O.vn[c[2]] : [0, 1, 0]; return [-n[0], -n[1], n[2]]; }),
        tex: m ? m.tex : '', mat: m ? m.mat : '', sels,
      });
    }
  }
  return g;
}

// грани LOD'а M2 (RHS) на место: перенос pivots.m2_rhs, кость пулемёта командира
const M2 = E.read(path.join(W, 'm2/mlod/M2_nobelt.p3d'));
function m2Geom(lodName, { shadow = false, sels = ['cmdr_gun', 'zbytek'] } = {}, g = geom()) {
  const L = M2.lods.find(l => l.name === lodName);
  if (!L) throw new Error('у M2 нет LOD ' + lodName);
  const off = mlod(P.m2_rhs.offset);
  const uv = L.tags.find(t => t.name === '#UVSet#' && t.data.length > 4);
  const base = g.points.length;
  for (let i = 0; i < L.points.length / 3; i++) g.points.push(add(E.pt(L, i), off));
  let at = 4;
  for (const f of L.faces) {
    const vs = f.v.slice(0, f.n);
    const uvs = vs.map((v, k) => (uv ? [uv.data.readFloatLE(at + k * 8), uv.data.readFloatLE(at + k * 8 + 4)] : [v[2], v[3]]));
    at += f.n * 8;
    if (flat(g.points, vs.map(v => base + v[0]))) continue;
    g.faces.push({ v: vs.map(v => base + v[0]), uv: uvs, n: vs.map(v => [0, 1, 2].map(k => L.normals[v[1] * 3 + k])),
      tex: shadow ? '' : f.tex, mat: shadow ? '' : f.mat, sels: shadow ? ['cmdr_gun'] : sels });
  }
  return g;
}

// прокси: начало, +2 вверх, короткий катет: экипаж +Z (назад), вспышки -X
function proxy(g, name, o, sels = [], edge = [0, 0, 1]) {
  const b = g.points.length;
  g.points.push(o, add(o, [0, 2, 0]), add(o, edge));
  g.faces.push({ v: [b + 1, b + 2, b], uv: [[0, 0], [0, 0], [0, 0]], n: [[0, 1, 0], [0, 1, 0], [0, 1, 0]], tex: '', mat: '', sels: ['proxy:' + name, ...sels] });
}
const CREW_PROXY = { gunner: 'gunner.001', commander: 'gunner.002' };
function crewProxies(g) {
  for (const [role, name] of Object.entries(CREW_PROXY)) proxy(g, name, CREW[role].proxyMlod, [CREW[role].bone || 'otocvez']);
}
const FLASH = '\\a3\\data_f\\proxies\\muzzle_flash\\mf_machinegun_m2_50.00';
function flashProxies(g) {
  proxy(g, FLASH + '1', mlod(P.coax_muzzle), ['zasleh_coax'], [-1, 0, 0]);
  proxy(g, FLASH + '2', mlod(P.m2_muzzle), ['zasleh_cmdr'], [-1, 0, 0]);
}

// ---------- видимые LOD'ы ----------
const T = (n) => path.join(SRC, 'models/turret', n);
const INTERIOR = path.join(SRC, 'models/interior/interior.obj');
const turretMat = (o) => (o.name.startsWith('glass') ? MAT.glass : MAT.turret);
const interiorMat = (o) => (o.name.startsWith('glass') ? MAT.glass : MAT.interior);
const hull = E.read(path.join(W, 'stage5/hull_int.p3d'));
const hullLod = (n) => { const L = hull.lods.find(l => l.name === n); if (!L) throw new Error('нет LOD ' + n); return L; };
const clone = (L) => ({ ...L, points: Float32Array.from(L.points), pflags: Uint32Array.from(L.pflags), normals: Float32Array.from(L.normals),
  faces: L.faces.map(f => ({ ...f, v: f.v.map(v => v.slice()) })), tags: L.tags.map(t => ({ ...t, data: Buffer.from(t.data) })) });

const stats = [];
function visual(name, from, turret, interior, m2, { flashes = true, res } = {}) {
  const L = clone(hullLod(from));
  const g = objGeom(T(turret), { material: turretMat });
  if (interior) objGeom(INTERIOR, { material: interiorMat, keep: interior }, g);
  m2Geom(m2, {}, g);
  crewProxies(g);
  if (flashes) flashProxies(g);
  E.appendGeometry(L, g);
  if (res !== undefined) { L.res = res; L.name = name; }
  stats.push(`${name}: добавлено граней ${g.faces.length}, всего ${L.faces.length}`);
  return L;
}
const all = () => true;
const rim = (o) => /^(p_ceiling|p_coaming|k_pad|m_race|m_floor$)/.test(o.name);      // видно в открытый люк издалека
const lid3 = (o) => /^(p_ceiling|m_race)$/.test(o.name);                             // закрыть щель у погона
const view = {
  'res 1': visual('res 1', 'res 1', 'turret.obj', all, 'res 1'),
  'res 2': visual('res 2', 'res 2', 'turret_lod2.obj', rim, 'res 2'),
  'res 3': visual('res 3', 'res 3', 'turret_lod3.obj', lid3, 'res 3', { flashes: false }),
  // наводчику и командиру нужен весь отсек: основа вида наводчика — View Cargo (View Gunner RHS — салон стрелка CROWS)
  'View Gunner': visual('View Gunner', 'View Cargo', 'turret.obj', all, 'View Gunner', { res: hullLod('View Gunner').res }),
  'View Pilot': visual('View Pilot', 'View Pilot', 'turret.obj', all, 'res 1'),
  'View Cargo': visual('View Cargo', 'View Cargo', 'turret.obj', all, 'res 1'),
};

// ---------- тени ----------
function shadow(name) {
  const L = clone(hullLod(name));
  const g = objGeom(T('turret_shadow.obj'), {});
  m2Geom('Shadow 10000', { shadow: true }, g);
  E.appendGeometry(L, g);
  stats.push(`${name}: тень +${g.faces.length}, всего ${L.faces.length}`);
  return L;
}

// ---------- тела ----------
const AX = [P.turret_axis[0], P.turret_axis[2]];
const boxSolid = (x, y, z) => ({ ring: [[x[0], z[0]], [x[1], z[0]], [x[1], z[1]], [x[0], z[1]]], y });
const octagon = (r, y) => ({ ring: Array.from({ length: 8 }, (_, i) => [AX[0] + r * Math.cos((i + 0.5) * Math.PI / 4), AX[1] + r * Math.sin((i + 0.5) * Math.PI / 4)]), y });
// [имя, выпуклое тело (координаты замеров), кость, выделение урона, материал пробития, в PhysX]
const BODIES = [
  ['base', octagon(0.97, [1.90, 2.06]), 'otocvez', 'hit_turret', 'armour_plate_20mm', true],
  ['trunnions', boxSolid([-0.37, 0.35], [2.065, 2.50], [-1.72, -0.62]), 'otocvez', 'hit_turret', 'armour_plate_20mm', false],
  ['sight', boxSolid([0.25, 0.63], [2.065, 2.36], [-0.60, -0.35]), 'otocvez', 'hit_turret', 'armour_plate_12mm', false],
  ['mantlet', boxSolid([-0.45, 0.45], [2.51, 2.78], [-0.60, 0.40]), 'otochlaven', 'hit_gun', 'armour_plate_20mm', true],
  ['house', boxSolid([-0.52, 0.54], [2.51, 2.82], [-2.62, -0.62]), 'otochlaven', 'hit_turret', 'armour_plate_20mm', true],
  ['barrel', boxSolid([-0.10, 0.10], [2.35, 2.55], [0.42, 3.92]), 'recoil', 'hit_gun', 'armour', false],
  ['m2', boxSolid([-0.80, -0.69], [2.37, 2.52], [-0.66, 0.83]), 'cmdr_gun', 'hit_cmdr_gun', 'armour', false],
  ['shield', boxSolid([-0.99, -0.48], [2.12, 2.58], [0.11, 0.17]), 'cmdr_turret', 'hit_cmdr_turret', 'armour_plate_12mm', false],
  ['pano', boxSolid([-0.46, -0.28], [2.83, 2.955], [-2.10, -1.93]), 'otochlaven', 'hit_turret', 'armour_plate_12mm', false],
];
// выпуклая призма: нормаль грани = крест обхода и смотрит внутрь (правило MLOD)
function prism(g, body, sels, mat) {
  const n = body.ring.length, base = g.points.length;
  for (const y of body.y) for (const [x, z] of body.ring) g.points.push(mlod([x, y, z]));
  const centre = [0, 1, 2].map(k => g.points.slice(base).reduce((s, p) => s + p[k], 0) / (2 * n));
  const faces = [];
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; faces.push([i, j, n + j, n + i]); }
  for (const c of [0, n]) for (let i = 1; i + 1 < n; i += 1) faces.push([c, c + i, c + i + 1]);
  for (let f of faces) {
    const q = f.map(i => g.points[base + i]);
    const u = q[1].map((v, k) => v - q[0][k]), v = q[2].map((v_, k) => v_ - q[0][k]);
    let x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const out = [0, 1, 2].map(k => q.reduce((s, p) => s + p[k], 0) / q.length - centre[k]);
    if (x[0] * out[0] + x[1] * out[1] + x[2] * out[2] > 0) { f = [...f].reverse(); x = x.map(a => -a); }
    const l = Math.hypot(...x) || 1;
    g.faces.push({ v: f.map(i => base + i), uv: f.map(() => [0, 0]), n: f.map(() => x.map(a => a / l)), tex: '', mat, sels });
  }
}
function bodies(name, { physx = false, fire = false, crew = false } = {}) {
  const L = clone(hullLod(name));
  let next = Math.max(0, ...E.selections(L).map(s => (/^component(\d+)$/i.exec(s.name) || [0, 0])[1] * 1)) + 1;
  const g = geom();
  for (const [, body, bone, hit, pen, inPhysx] of BODIES) {
    if (physx && !inPhysx) continue;
    const comp = 'component' + String(next++).padStart(2, '0');
    prism(g, body, [comp, bone, ...(fire ? [hit] : [])], fire ? PEN + pen + '.rvmat' : '');
  }
  if (crew) crewProxies(g);
  E.appendGeometry(L, g);
  stats.push(`${name}: тел добавлено ${next - 1}-е по номеру, граней всего ${L.faces.length}`);
  return L;
}

// ---------- точки ----------
// точки экранов, переехавших в корзину (камеры RenderTargets и разметка MFD): на новое место и вместе с башней
function moveScreens(L) {
  const sels = E.selections(L), nP = L.points.length / 3, done = new Set();
  const rot = new Set(sels.filter(s => s.name === 'bft_map_rot').flatMap(s => s.pts));   // своя кость, ребёнок otocvez
  const turret = new Set();
  for (const move of MOVES.filter(m => m.points)) {
    for (const s of sels.filter(s => move.points.test(s.name) || (move.points.test('bft_tl') && s.name === 'bft_map_rot'))) {
      for (const i of s.pts) {
        if (done.has(i)) continue;
        done.add(i);
        const p = E.pt(L, i), q = place(move, move.to[0], [p[0], p[1], -p[2]]);
        L.points.set(mlod(q), i * 3);
        if (!rot.has(i)) turret.add(i);
      }
    }
  }
  let tag = L.tags.find(t => t.name === 'otocvez');
  if (!tag) { tag = { active: 1, name: 'otocvez', data: Buffer.alloc(nP + L.faces.length) }; L.tags.splice(L.tags.findIndex(t => t.name.startsWith('#')), 0, tag); }
  for (const i of turret) tag.data[i] = 1;
  stats.push(`${L.name}: точек экранов перенесено ${done.size}`);
}
function points(name, list) {
  const L = clone(hullLod(name));
  if (name === 'Memory') moveScreens(L);
  const g = geom();
  for (const [p, ...sels] of list) {
    const i = g.points.length;
    g.points.push(mlod(p));
    for (const s of sels) (g.pointSels[s] = g.pointSels[s] || []).push(i);
  }
  E.appendGeometry(L, g);
  stats.push(`${name}: точек добавлено ${list.length}`);
  return L;
}
const mem = [];
const M_ = (p, ...sels) => mem.push([p, ...sels]);
const pair = (p, d, ...sels) => { M_(add(p, d), ...sels); M_(add(p, d.map(v => -v)), ...sels); };
// башня и орудие
M_(P.turret_axis, 'osaveze'); M_(add(P.turret_axis, [0, 0.6, 0]), 'osaveze');
pair(P.trunnion, [0.1, 0, 0], 'osahlavne', 'otochlaven');
M_(P.muzzle, 'usti hlavne', 'otochlaven'); M_(P.breech, 'konec hlavne', 'otochlaven');
// ось отката: две точки на расстоянии, равном ходу отката, вдоль ствола
M_(add(P.breech, [0, 0, 0]), 'osahlavne_recoil'); M_(add(P.breech, [0, 0, -P.recoil_travel]), 'osahlavne_recoil');
M_([0.0, 2.30, -0.90], 'nabojnicestart', 'otochlaven'); M_([-0.40, 2.25, -0.90], 'nabojniceend', 'otochlaven');
M_(P.coax_muzzle, 'usti hlavne2', 'otochlaven'); M_(P.coax_breech, 'konec hlavne2', 'otochlaven');
M_([0.37, 2.63, -0.60], 'nabojnicestart2', 'otochlaven'); M_([0.60, 2.57, -0.60], 'nabojniceend2', 'otochlaven');
// прицел наводчика: перед окнами наружного корпуса прицела, по взгляду вперёд
const sight = [P.gunner_sight[0], P.gunner_sight[1], -0.30];
M_(sight, 'gunnerview', 'otochlaven'); M_(add(sight, [0, 0, 1.0]), 'gunnerview_dir', 'otochlaven');
// люк и пулемёт командира
M_(P.cmdr_axis, 'cmdr_turret_axis'); M_(add(P.cmdr_axis, [0, 0.6, 0]), 'cmdr_turret_axis');
pair(P.m2_pivot, [0.1, 0, 0], 'cmdr_gun_axis');
M_(P.m2_muzzle, 'usti_cmdr', 'cmdr_gun'); M_(add(P.m2_muzzle, [0, 0, -0.9]), 'konec_cmdr', 'cmdr_gun');
M_(add(P.m2_grips, [0, 0.17, -0.2]), 'cmdr_view', 'cmdr_gun');
// 2026-12-02: ось крышки командира (поворот на 180° назад из закрытого положения: ось на 3,1 см выше петли, на нём же подъём 6,2 см)
M_([P.hatch_commander_hinge[0][0], 2.126, P.hatch_commander_hinge[0][2]], 'hatch_commander_axis'); M_([P.hatch_commander_hinge[1][0], 2.126, P.hatch_commander_hinge[1][2]], 'hatch_commander_axis');
// обзор командира изнутри (2026-12-02, решение пользователя «над козырьком, спереди»): левее щита M2 (его левый край x −0,485), над козырьком (верх 2,15), вперёд; неподвижно (otocvez)
M_([-0.40, 2.24, -0.55], 'cmdr_peri', 'otocvez'); M_([-0.40, 2.24, 0.45], 'cmdr_peri_dir', 'otocvez');
M_(add(P.m2_pivot, [-0.08, -0.03, -0.25]), 'nabojnicestart_cmdr', 'cmdr_gun'); M_(add(P.m2_pivot, [-0.33, -0.10, -0.25]), 'nabojniceend_cmdr', 'cmdr_gun');
// дымовые мортирки (на качающемся блоке)
P.smoke.forEach((s, i) => { M_(s.pos, `smoke${i + 1}`, 'otochlaven'); M_(add(s.pos, s.dir.map(v => v * 0.1)), `smoke${i + 1}_dir`, 'otochlaven'); });
// вспышки
for (const [p, n] of [[P.coax_muzzle, 'zasleh_coax'], [P.m2_muzzle, 'zasleh_cmdr']]) { M_(p, n + '_axis', n); M_(add(p, [0, 0, 0.1]), n + '_axis', n); }
// люк наводчика: порядок точек как в pivots (знак угла — этап 7, проверить в игре)
for (const p of P.hatch_gunner_hinge) M_(p, 'hatch_gunner_axis');
M_([1.60, 0.02, -0.86], 'pos gunner l'); M_([1.40, 0.02, -0.86], 'pos gunner l dir');

const hit = [];
const cloud = (sels, x, y, z, n) => {
  for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++)
    hit.push([[x, y, z].map((r, a) => r[0] + (r[1] - r[0]) * ([i, j, k][a] + 0.5) / n[a]), ...sels]);
};
cloud(['hit_turret', 'otocvez'], [-0.70, 0.70], [1.92, 2.04], [-1.55, -0.20], [3, 1, 3]);
cloud(['hit_gun', 'otochlaven'], [-0.15, 0.15], [2.37, 2.54], [-0.50, 1.50], [2, 2, 5]);
cloud(['hit_cmdr_turret', 'cmdr_turret'], [-0.96, -0.50], [2.16, 2.54], [0.14, 0.14], [2, 2, 1]); // внутри щита (тело 'shield')
cloud(['hit_cmdr_gun', 'cmdr_gun'], [-0.78, -0.70], [2.40, 2.50], [-0.60, 0.50], [1, 2, 4]);

const special = {
  'Shadow 10000': shadow('Shadow 10000'),
  [hull.lods.find(l => l.res > 1.5e16 && l.faces.length > 100).name]: shadow(hull.lods.find(l => l.res > 1.5e16 && l.faces.length > 100).name),
  'Geometry': bodies('Geometry'),
  'Geometry PhysX': bodies('Geometry PhysX', { physx: true }),
  'Fire Geometry': bodies('Fire Geometry', { fire: true, crew: true }),
  'Memory': points('Memory', mem),
  'HitPoints': points('HitPoints', hit),
};

// ---------- сборка ----------
// Shadow 11010 / 11020 — теневые буферы, которые Dep3d выписал из ODOL; Binarize строит их сам из объёмов, иначе дубли
const lods = hull.lods.map(L => view[L.name] || special[L.name] || L).filter(L => !/^Shadow 110[12]0$/.test(L.name));
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
E.write({ version: hull.version, lods, tail: hull.tail }, OUT);
for (const s of stats) console.log(s);
for (const L of lods) console.log('%s: точек %d, граней %d, выделений %d', L.name, L.points.length / 3, L.faces.length,
  L.tags.filter(t => !t.name.startsWith('#')).length);
console.log('записано', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1), 'МБ');
