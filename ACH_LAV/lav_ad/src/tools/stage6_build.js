// Этап 6: один MLOD LAV-AD = корпус этапа 3–4 (hull_build.js) + башня (res 1 — models/uv/turret.obj без изменений,
// res 2–6 и тени — OBJ из stage6_lods.py), прокси экипажа, флага и вспышки, выпуклые тела геометрии, Memory, HitPoints, масса.
// node stage6_build.js <hull.p3d> <lods_dir> <stinger|hydra> <выход.p3d> [--orig <ACH_LAV_25.p3d>]
// Координаты замеров (X влево, Y вверх, Z вперёд) -> MLOD: z с обратным знаком, порядок вершин грани сохраняется.
// Оси, кости, пределы, прокси экипажа — models/turret/axes.json (принято на этапах 2–5, здесь не меняются).
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const E = require('../../../../_kit/lib/mlod_edit.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { ranker, misplaced } = require('../../../../_kit/lib/face_order.js');

const [HULL, LODS, VARIANT, OUT] = process.argv.slice(2);
if (!OUT || !/^(stinger|hydra)$/.test(VARIANT)) throw new Error('node stage6_build.js <hull.p3d> <lods_dir> <stinger|hydra> <out.p3d> [--orig <ACH_LAV_25.p3d>]');
const ROOT = path.join(__dirname, '..', '..');
const ORIG = process.argv.includes('--orig') ? process.argv[process.argv.indexOf('--orig') + 1] : path.join(ROOT, '..', 'addons', 'ACH_LAV', 'ACH_LAV_25.p3d');
const AX = JSON.parse(fs.readFileSync(path.join(ROOT, 'models/turret/axes.json'), 'utf8'));
const MATS = JSON.parse(fs.readFileSync(path.join(ROOT, 'models/uv/materials.json'), 'utf8'));
const GEO = JSON.parse(fs.readFileSync(path.join(LODS, VARIANT, 'geo.json'), 'utf8'));
const BS = String.fromCharCode(92);
const D = ['ach_lav', 'data'].join(BS) + BS;
const TEX = D + 'ach_lav_ad_wdl_co.paa';                       // раскраска по умолчанию, как у граней корпуса (camo_ad)
const MAT = { ach_lav_ad: D + 'ach_lav_ad.rvmat', ach_lav_ad_glass: D + 'ach_lav_ad_glass.rvmat' };
const PEN = ['a3', 'data_f', 'penetration'].join(BS) + BS;
const ORDER = { own: 'ach_lav_ad', interior: 'lav_int' };
const TURRET_MASS = 12800 * (1 - 1 / 1.189);                    // доля, ушедшая вместе с башней LAV-25 на этапе 1: общая масса остаётся 12 800
const mlod = (p) => [p[0], p[1], -p[2]];
const add = (p, d) => p.map((v, k) => v + d[k]);

// ---------- OBJ ----------
function readObj(file, filter) {
  const v = [], vt = [], vn = [], objects = [];
  let cur;
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const k = line.slice(0, 2);
    if (k === 'v ') v.push(line.slice(2).trim().split(/\s+/).map(Number));
    else if (k === 'vt') vt.push(line.slice(3).trim().split(/\s+/).map(Number));
    else if (k === 'vn') vn.push(line.slice(3).trim().split(/\s+/).map(Number));
    else if (k === 'o ') {
      const full = line.slice(2).trim(), [bone, name] = full.split('|');
      cur = { full, bone, name, faces: [], keep: filter(full) };
      if (cur.keep) objects.push(cur);
    } else if (k === 'f ' && cur.keep) cur.faces.push(line.slice(2).trim().split(/\s+/).map(s => s.split('/').map(x => (x ? Number(x) - 1 : -1))));
  }
  return { v, vt, vn, objects };
}
function inVariant(full) {                                      // то же правило, что rig.in_variant этапа 2
  const part = full.split('|')[1];
  if (/(^|_)st_/.test(part)) return VARIANT === 'stinger';
  if (/(^|_)hy_|hydra/.test(part)) return VARIANT === 'hydra';
  return true;
}
function area(points, idx) {
  const p = idx.map(i => points[i]);
  let a = 0;
  for (let k = 1; k + 1 < p.length; k++) {
    const u = p[k].map((x, i) => x - p[0][i]), w = p[k + 1].map((x, i) => x - p[0][i]);
    a += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2;
  }
  return a;
}
let flatDropped = 0;
function objGeom(file, { shadow = false } = {}) {
  const O = readObj(file, inVariant);
  const g = { points: [], faces: [], pointSels: {} };
  for (const o of O.objects) {
    const mat = MATS.body[o.full];
    if (!shadow && !mat) throw new Error('нет материала для ' + o.full);
    const sels = shadow ? [o.bone] : [o.bone, 'zbytek', MATS.selection];
    const map = new Map();
    const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(mlod(O.v[i])); map.set(i, j); } return j; };
    for (const f of o.faces) {
      if (f.length > 4) throw new Error('грань с ' + f.length + ' вершинами: ' + o.full);
      const idx = f.map(c => point(c[0]));
      if (new Set(idx).size < 3 || area(g.points, idx) < 1e-8) { flatDropped++; continue; }
      g.faces.push({
        v: idx,
        uv: f.map(c => (c[1] >= 0 && O.vt[c[1]] ? [O.vt[c[1]][0], 1 - O.vt[c[1]][1]] : [0, 0])),
        n: f.map(c => { const n = c[2] >= 0 ? O.vn[c[2]] : [0, 1, 0]; return [-n[0], -n[1], n[2]]; }),   // нормали MLOD смотрят внутрь
        tex: shadow ? '' : TEX, mat: shadow ? '' : MAT[mat], sels,
      });
    }
  }
  return g;
}

// ---------- прокси ----------
function proxy(g, name, o, sels = [], edge = [0, 0, 1]) {            // начало, +2 вверх, короткий катет: экипаж +Z, вспышка −X
  const b = g.points.length;
  g.points.push(o, add(o, [0, 2, 0]), add(o, edge));
  g.faces.push({ v: [b + 1, b + 2, b], uv: [[0, 0], [0, 0], [0, 0]], n: [[0, 1, 0], [0, 1, 0], [0, 1, 0]], tex: '', mat: '', sels: ['proxy:' + name, ...sels] });
}
const PX = {
  gunner: BS + 'a3' + BS + 'data_f' + BS + 'proxies' + BS + 'crew_tank01' + BS + 'gunner.001',
  commander: BS + 'a3' + BS + 'data_f' + BS + 'proxies' + BS + 'crew_tank01' + BS + 'commander.001',
  flag: BS + 'a3' + BS + 'data_f' + BS + 'proxies' + BS + 'flags' + BS + 'flag_auto.001',
  flash: BS + 'a3' + BS + 'data_f' + BS + 'proxies' + BS + 'muzzle_flash' + BS + 'mf_machinegun_cheetah.001',
};
const FLASH_AT = [AX.muzzle.beg[0], AX.muzzle.beg[1] - 0.0545 + 0.0, AX.muzzle.beg[2] + 0.03];   // на оси пучка стволов, чуть перед дульным срезом (y оси вращения 2,512)
function proxies(g, kinds) {
  if (kinds.has('gunner')) proxy(g, PX.gunner, mlod(AX.proxy.gunner), ['ad_seat_g']);
  if (kinds.has('commander')) proxy(g, PX.commander, mlod(AX.proxy.commander), ['ad_seat_c']);
  if (kinds.has('flag')) proxy(g, PX.flag, mlod(AX.flag_proxy.pos), [], [-1, 0, 0]);
  if (kinds.has('flash')) proxy(g, PX.flash, mlod(FLASH_AT), ['zasleh_cannon'], [-1, 0, 0]);
}

// ---------- исходная модель: какие прокси где были ----------
const orig = M_.read(ORIG), hullModel = M_.read(HULL);
const kinds = new Map();
for (const L of orig.lods) {
  const k = new Set();
  for (const s of M_.selections(L)) {
    if (/crew_tank01\\gunner/i.test(s.name)) k.add('gunner');
    if (/crew_tank01\\commander/i.test(s.name)) k.add('commander');
    if (/flags\\flag/i.test(s.name)) k.add('flag');
    if (/mf_machinegun_cheetah/i.test(s.name)) k.add('flash');
  }
  kinds.set(L.name, k);
}
const origByName = new Map(orig.lods.map(L => [L.name, L]));
const lodOf = (n) => { const L = hullModel.lods.find(l => l.name === n); if (!L) throw new Error('нет LOD ' + n); return L; };
const stats = {};

// ---------- видимые LOD'ы и тени ----------
function reorder(L) {
  const ref = origByName.get(L.name), base = ranker(ref, ORDER);
  const rk = (f) => base(f) + (/_glass\.rvmat$/i.test(f.mat || '') ? 0.01 : 0);     // стёкла оптики после краски
  const m = G.fromLod(L), idx = new Map(m.faces.map((f, i) => [f, i]));
  m.faces.sort((a, b) => rk(a) - rk(b) || idx.get(a) - idx.get(b));
  const R = G.toLod(m, () => true);
  const bad = misplaced(R, ref, ORDER);
  if (bad) throw new Error(L.name + ': порядок граней нарушен, граней не на месте: ' + bad);
  return R;
}
function visual(name, turretObj, { proxiesOn = true, order = true } = {}) {
  const L = lodOf(name);
  const before = L.faces.length;
  const g = turretObj ? objGeom(turretObj) : { points: [], faces: [], pointSels: {} };
  if (proxiesOn) proxies(g, kinds.get(name) || new Set());
  E.appendGeometry(L, g);
  const R = order ? reorder(L) : L;
  stats[name] = `граней ${before} -> ${R.faces.length}, башня ${turretObj ? g.faces.length : 0}`;
  return R;
}
function shadow(name, obj) {
  const L = lodOf(name);
  const before = L.faces.length;
  const g = objGeom(obj, { shadow: true });
  proxies(g, new Set([...(kinds.get(name) || new Set())].filter(x => x === 'gunner' || x === 'commander' || x === 'flag')));
  E.appendGeometry(L, g);
  stats[name] = `граней ${before} -> ${L.faces.length}, башня ${g.faces.length}`;
  return L;
}
const T1 = path.join(ROOT, 'models/uv/turret.obj');
const lodFile = (k) => path.join(LODS, VARIANT, 'lod' + k + '.obj');
const result = new Map();
result.set('res 1', visual('res 1', T1));
for (let k = 2; k <= 6; k++) result.set('res ' + k, visual('res ' + k, lodFile(k)));
result.set('View Gunner', visual('View Gunner', T1));
result.set('View Cargo', visual('View Cargo', null, { proxiesOn: false, order: false }));
result.set('Shadow 10000', shadow('Shadow 10000', path.join(LODS, VARIANT, 'shadow0.obj')));
result.set('Shadow 10010', shadow('Shadow 10010', path.join(LODS, VARIANT, 'shadow1.obj')));

// ---------- тела геометрии ----------
const BODY_PHYSX = /^(ring|half_L|half_R|gun|optic_L|optic_R|pod_right|pod_top|mast_base|mast_tube)$/;
const PENMAT = { gun: 'armour', barrels: 'armour', link: 'armour', hatch_gunner: 'armour', hatch_commander: 'armour' };
function hullTri(points, tri, centre) {                          // порядок вершин: векторное произведение смотрит внутрь тела (правило MLOD)
  const q = tri.map(i => points[i]);
  const u = q[1].map((x, k) => x - q[0][k]), w = q[2].map((x, k) => x - q[0][k]);
  const x = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
  const out = [0, 1, 2].map(k => (q[0][k] + q[1][k] + q[2][k]) / 3 - centre[k]);
  return x[0] * out[0] + x[1] * out[1] + x[2] * out[2] > 0 ? [tri[0], tri[2], tri[1]] : tri;
}
const totalVol = GEO.reduce((s, b) => s + b.volume, 0);
function bodies(name, { physx = false, fire = false, view = false, mass = false, crew = false } = {}) {
  const L = lodOf(name);
  let next = Math.max(0, ...M_.selections(L).map(s => (/^component(\d+)$/i.exec(s.name) || [0, 0])[1] * 1)) + 1;
  const g = { points: [], faces: [], pointSels: {}, mass: [] };
  const used = [];
  for (const b of GEO) {
    if (physx && !BODY_PHYSX.test(b.name)) continue;
    const comp = 'component' + String(next++).padStart(2, '0');
    const base = g.points.length;
    const pts = b.verts.map(mlod);
    const centre = [0, 1, 2].map(k => pts.reduce((s, p) => s + p[k], 0) / pts.length);
    for (const p of pts) g.points.push(p);
    const perPoint = TURRET_MASS * (b.volume / totalVol) / pts.length;
    for (const _ of pts) g.mass.push(mass ? perPoint : 0);
    for (const tri of b.faces) {
      g.faces.push({ v: hullTri(pts, tri, centre).map(i => base + i), uv: [[0, 0], [0, 0], [0, 0]], n: null,
        tex: '', mat: fire ? PEN + (PENMAT[b.name] || 'armour') + '.rvmat' : '', sels: [comp, b.bone] });
    }
    used.push(comp + '=' + b.name);
  }
  // общая масса прежняя: корпус без своей доли, башня — телами
  if (mass) {
    const mt = L.tags.find(t => t.name === '#Mass#');
    const sum = (() => { let s = 0; for (let i = 0; i < mt.data.length; i += 4) s += mt.data.readFloatLE(i); return s; })();
    const k = (12800 - TURRET_MASS) / sum;
    for (let i = 0; i < mt.data.length; i += 4) mt.data.writeFloatLE(mt.data.readFloatLE(i) * k, i);
  }
  const kk = kinds.get(name) || new Set();
  if (crew) proxies(g, new Set([...kk].filter(x => x === 'gunner' || x === 'commander')));
  E.appendGeometry(L, g);
  stats[name] = `тел ${used.length}, граней всего ${L.faces.length}`;
  return L;
}
// кости движутся и в Geometry (как у LAV-25: отдельные тела на кости)
result.set('Geometry', bodies('Geometry', { mass: true }));
result.set('Geometry PhysX', bodies('Geometry PhysX', { physx: true }));
result.set('View Geometry', bodies('View Geometry', { view: true, crew: true }));
result.set('Fire Geometry', bodies('Fire Geometry', { fire: true, crew: true }));

// ---------- точки Memory и HitPoints ----------
// имена LAV-25, привязанные к башне LAV-25: точки убираются, новые ставятся ниже
const OLD_MEM = ['commanderview', 'gunnerview', 'otochlaven', 'hatch_commander_axis', 'hatch_gunner_axis', 'otocvez', 'chamber_1', 'machinegun',
  'osahlavne', 'osaveze', 'muzzle_1', 'otochlavenvelitele', 'recoilhlaven_axis', 'shell_eject_pos', 'shell_eject_dir', 'kulas', 'kulas start',
  'barrel_smoke', 'dep3d_axis_zaslehrot', 'osavelitele', 'otocvelitele', 'osahlavnevelitele', 'aerial_1_axis1', 'aerial_1_axis2',
  'aerial_2_axis1', 'aerial_2_axis2'];
const OLD_HIT = ['zbran', 'otochlaven', 'otocvez', 'vez', 'osavelitele', 'otocvelitele', 'osahlavnevelitele', 'hitturretcom', 'hitguncom'];
function clearPoints(L, names) {
  const sels = M_.selections(L), want = new Set(names.map(n => n.toLowerCase()));
  const del = new Uint8Array(L.points.length / 3), keep = new Set();
  for (const s of sels) (want.has(s.name.toLowerCase()) ? s.pts.forEach(i => { del[i] = 1; }) : s.pts.forEach(i => keep.add(i)));
  const shared = [...keep].filter(i => del[i]);
  if (shared.length) throw new Error(`${L.name}: старые точки башни входят и в чужие выделения: ${shared.slice(0, 5).map(i => i + ':' + M_.pt(L, i).map(v => v.toFixed(2)).join(',')).join(' ')}`);
  E.deleteInLod(L, new Uint8Array(L.faces.length), del);
  E.dropTags(L, names.filter(n => L.tags.some(t => t.name.toLowerCase() === n.toLowerCase())).map(n => L.tags.find(t => t.name.toLowerCase() === n.toLowerCase()).name));
}
function points(name, old, list) {
  const L = lodOf(name);
  clearPoints(L, old);
  const g = { points: [], faces: [], pointSels: {} };
  for (const [p, ...sels] of list) {
    const i = g.points.length;
    g.points.push(mlod(p));
    for (const s of sels) (g.pointSels[s] = g.pointSels[s] || []).push(i);
  }
  E.appendGeometry(L, g);
  stats[name] = `точек добавлено ${list.length}`;
  return L;
}
const mem = [];
const M = (p, ...sels) => mem.push([p, ...sels]);
// Точка принадлежит одной кости — самой глубокой. Оси — родителю кости, которую они вращают (как у LAV-25).
const ax = (name, pair, bone) => pair.forEach(p => M(p, name, ...(bone ? [bone] : [])));
const yaw = AX.turret.axis;                                       // вертикаль башни
ax('osaveze', yaw);
ax('osahlavne', [AX.gun.axis[1], AX.gun.axis[0]], 'otocvez');     // направление поперёк: x убывает, как у LAV-25
M(AX.muzzle.beg, 'muzzle_1', 'otochlaven');
M(AX.muzzle.end, 'chamber_1', 'otochlaven');
M(AX.muzzle.beg, 'machinegun', 'otochlaven');
M([AX.barrels.axis[0][0], AX.barrels.axis[0][1], AX.muzzle.beg[2] + 0.03], 'dep3d_axis_zaslehrot', 'otochlaven');
ax('ad_barrels_axis', AX.barrels.axis, 'otochlaven');
ax('ad_link_axis', [AX.link.axis[1], AX.link.axis[0]], 'otocvez');
ax('ad_rod_axis', [AX.rod.axis[1], AX.rod.axis[0]], 'otochlaven');
// люки: направление оси выбрано так, чтобы положительный угол открывал (внешний край / передний край вверх)
ax('hatch_gunner_axis', AX.hatch_gunner.axis, 'otocvez');
ax('hatch_commander_axis', [AX.hatch_commander.axis[1], AX.hatch_commander.axis[0]], 'otocvez');
// места экипажа: перенос прокси в люке по источникам hatchGunner / hatchCommander
const seatAxis = (s) => [[0, 0, 0], s.translate];
function seat(name, proxyPos, tr) { ax(name, [proxyPos, add(proxyPos, tr)], 'otocvez'); }
seat('ad_seat_g_axis', AX.proxy.gunner, AX.seat_gunner.translate);
seat('ad_seat_c_axis', AX.proxy.commander, AX.seat_commander.translate);
// командир: камера на мачте
ax('osavelitele', AX.commander_turret.axis, 'otocvez');
ax('otocvelitele', [AX.commander_gun.axis[1], AX.commander_gun.axis[0]], 'otocvelitele');
ax('osahlavnevelitele', [AX.commander_gun.axis[1], AX.commander_gun.axis[0]]);
M(AX.sights.commanderview, 'commanderview', 'otochlavenvelitele');
M(AX.sights.gunnerview, 'gunnerview', 'otochlaven');
// антенны: две оси качания у основания
for (const n of ['aerial_1', 'aerial_2', 'aerial_3']) {
  const b = AX.aerials[n].base;
  ax(n + '_axis1', [add(b, [0, 0, -0.1]), add(b, [0, 0, 0.1])], 'otocvez');
  ax(n + '_axis2', [add(b, [0.1, 0, 0]), add(b, [-0.1, 0, 0])], 'otocvez');
}
// дымовые мортирки: устье и точка по направлению (на вращающейся башне)
AX.smoke_muzzles.forEach((s, i) => { M(s.pos, 'smoke' + (i + 1), 'otocvez'); M(add(s.pos, s.dir.map(v => v * 0.1)), 'smoke' + (i + 1) + '_dir', 'otocvez'); });
// пусковые: у каждой трубы точка старта (середина ракеты у устья) и точка по направлению; кости труб сами исчезают, точки сидят на качающейся люльке
const tubes = (() => {
  const O = readObj(T1, inVariant), by = {};
  for (const o of O.objects) {
    if (!/^ad_(stg|rkt)\d+$/.test(o.bone)) continue;
    const t = by[o.bone] = by[o.bone] || { lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] };
    for (const f of o.faces) for (const c of f) for (let k = 0; k < 3; k++) { t.lo[k] = Math.min(t.lo[k], O.v[c[0]][k]); t.hi[k] = Math.max(t.hi[k], O.v[c[0]][k]); }
  }
  return by;
})();
for (const [bone, t] of Object.entries(tubes)) {
  const n = /\d+$/.exec(bone)[0], kind = bone.startsWith('ad_stg') ? 'stinger' : 'hydra';
  const c = [(t.lo[0] + t.hi[0]) / 2, (t.lo[1] + t.hi[1]) / 2, t.hi[2]];
  M(c, `${kind}_${n}`, 'otochlaven');
  M(add(c, [0, 0, 0.2]), `${kind}_${n}_dir`, 'otochlaven');
}
result.set('Memory', points('Memory', OLD_MEM, mem));

const hit = [];
const cloud = (sels, x, y, z, n) => {
  for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++)
    hit.push([[x, y, z].map((r, a) => r[0] + (r[1] - r[0]) * ([i, j, k][a] + 0.5) / n[a]), ...sels]);
};
cloud(['vez', 'otocvez'], [-0.80, 1.10], [2.25, 2.95], [-1.45, -0.15], [3, 2, 4]);
cloud(['zbran', 'otochlaven'], [0.05, 0.30], [2.45, 2.65], [-1.40, 0.40], [1, 1, 6]);
cloud(['hitturretcom', 'otocvelitele'], [-0.62, -0.58], [3.88, 3.92], [-1.68, -1.64], [1, 1, 2]);
cloud(['hitguncom', 'otochlavenvelitele'], [-0.62, -0.58], [3.90, 3.96], [-1.68, -1.64], [1, 1, 2]);
result.set('HitPoints', points('HitPoints', OLD_HIT, hit));

// ---------- сборка ----------
const lods = hullModel.lods.map(L => result.get(L.name) || L);
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write({ ...hullModel, lods }, OUT);
for (const [k, v] of Object.entries(stats)) console.log(k.padEnd(16), v);
console.log('плоских граней отброшено', flatDropped);
console.log('записано', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1), 'МБ');
