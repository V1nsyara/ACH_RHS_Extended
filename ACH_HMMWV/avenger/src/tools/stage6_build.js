// Этап 6: MLOD Avenger = корпус (hull_build.js) + башня (res 1 и View Gunner — models/uv/turret.obj без изменений,
// res 2–4 и тени — OBJ из stage6_lods.py), прокси наводчика и вспышки, выпуклые тела геометрии, Memory, HitPoints.
// node stage6_build.js <hull.p3d> <lods_dir> <rhs m998_2dr mlod.p3d> <выход.p3d>
// Координаты замеров (X влево, Y вверх, Z вперёд) -> MLOD: z с обратным знаком, порядок вершин грани сохраняется.
// Оси, кости, пределы — models/turret/axes.json (приняты на этапах 2–5, здесь не меняются).
// Масса: тела башни веса не добавляют, центр масс остаётся от этапа 1 (2382 кг, как у M1097A2).
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const E = require('../../../../_kit/lib/mlod_edit.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { ranker, misplaced } = require('../../../../_kit/lib/face_order.js');

const [HULL, LODS, REF, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_build.js <hull.p3d> <lods_dir> <rhs.p3d> <out.p3d>');
const ROOT = path.join(__dirname, '..', '..');
const AX = JSON.parse(fs.readFileSync(path.join(ROOT, 'models/turret/axes.json'), 'utf8'));
const MATS = JSON.parse(fs.readFileSync(path.join(ROOT, 'models/uv/materials.json'), 'utf8'));
const GEO = JSON.parse(fs.readFileSync(path.join(LODS, 'geo.json'), 'utf8'));
const BS = String.fromCharCode(92);
const P = (...a) => a.join(BS);
const DATA = P('ach_hmmwv', 'data') + BS;
const PEN = P('a3', 'data_f', 'penetration') + BS;
const PAINT = {
  ach_hmmwv_av: { tex: DATA + 'ach_hmmwv_av_wdl_co.paa', mat: DATA + 'ach_hmmwv_av.rvmat', atlas: true },
  ach_hmmwv_av_glass: { tex: DATA + 'ach_hmmwv_av_wdl_co.paa', mat: DATA + 'ach_hmmwv_av_glass.rvmat', atlas: true },
  'rhs:m998_windows': { tex: MATS['rhs:m998_windows'].texture, mat: MATS['rhs:m998_windows'].material, atlas: false },
};
const ORDER = { own: 'ach_hmmwv', interior: 'm998_interior' };
const mlod = (p) => [p[0], p[1], -p[2]];
const add = (p, d) => p.map((v, k) => v + d[k]);

// ---------- OBJ ----------
function readObj(file) {
  const v = [], vt = [], vn = [], objects = [];
  let cur;
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const k = line.slice(0, 2);
    if (k === 'v ') v.push(line.slice(2).trim().split(/\s+/).map(Number));
    else if (k === 'vt') vt.push(line.slice(3).trim().split(/\s+/).map(Number));
    else if (k === 'vn') vn.push(line.slice(3).trim().split(/\s+/).map(Number));
    else if (k === 'o ') {
      const full = line.slice(2).trim(), [bone, name] = full.split('|');
      cur = { full, bone, name, faces: [] };
      objects.push(cur);
    } else if (k === 'f ') cur.faces.push(line.slice(2).trim().split(/\s+/).map(s => s.split('/').map(x => (x ? Number(x) - 1 : -1))));
  }
  return { v, vt, vn, objects };
}
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
function area(points, idx) {
  const p = idx.map(i => points[i]);
  let a = 0;
  for (let k = 1; k + 1 < p.length; k++) a += Math.hypot(...cross(sub(p[k], p[0]), sub(p[k + 1], p[0]))) / 2;
  return a;
}
let flatDropped = 0;
function objGeom(file, { shadow = false, shadowFlags = 0 } = {}) {
  const O = readObj(file);
  const g = { points: [], faces: [], pointSels: {} };
  for (const o of O.objects) {
    const paint = shadow ? null : PAINT[MATS.body[o.full]];
    if (!shadow && !paint) throw new Error('нет материала для ' + o.full);
    const sels = shadow ? [o.bone] : [o.bone, 'damage', ...(paint.atlas ? [MATS.selection] : [])];
    const map = new Map();
    const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(mlod(O.v[i])); map.set(i, j); } return j; };
    for (const f of o.faces) {
      if (f.length > 4) throw new Error('грань с ' + f.length + ' вершинами: ' + o.full);
      // подряд идущие совпадающие вершины выбросить: иначе «very small normal»
      const c = f.filter((q, k) => Math.hypot(...sub(O.v[q[0]], O.v[f[(k + 1) % f.length][0]])) > 1e-5);
      let idx = c.map(q => point(q[0]));
      if (new Set(idx).size < 3 || area(g.points, idx) < 1e-7) { flatDropped++; continue; }
      // Binarize считает нормаль по первым трём вершинам: если они на одной прямой, начать обход с другой
      const span = (k) => Math.hypot(...cross(sub(g.points[idx[(k + 1) % idx.length]], g.points[idx[k]]), sub(g.points[idx[(k + 2) % idx.length]], g.points[idx[k]])));
      const k = [...idx.keys()].find(i => span(i) > 2e-7);
      if (k === undefined) { flatDropped++; continue; }
      if (k) { idx = [...idx.slice(k), ...idx.slice(0, k)]; c.push(...c.splice(0, k)); }
      let n;
      if (shadow) {                                           // тени: плоская нормаль грани (внутрь)
        const q = idx.map(i => g.points[i]);
        const x = cross(sub(q[1], q[0]), sub(q[2], q[0]));
        const l = Math.hypot(...x) || 1;
        n = c.map(() => x.map(v => v / l));
      } else n = c.map(q => { const m = q[2] >= 0 ? O.vn[q[2]] : [0, 1, 0]; return [-m[0], -m[1], m[2]]; });   // нормали MLOD смотрят внутрь
      g.faces.push({
        v: idx, n, sels,
        uv: c.map(q => (!shadow && q[1] >= 0 ? [O.vt[q[1]][0], 1 - O.vt[q[1]][1]] : [0, 0])),
        tex: shadow ? '' : paint.tex, mat: shadow ? '' : paint.mat,
      });
    }
  }
  g.flags = shadowFlags;
  return g;
}

// ---------- прокси (форма треугольников — как у RHS M1025 M2) ----------
function proxy(g, name, o, short, sels) {                      // начало, катет 1 м (экипаж +Z MLOD, вспышка −X), катет 2 м вверх
  const b = g.points.length;
  g.points.push(add(o, short), o, add(o, [0, 2, 0]));
  g.faces.push({ v: [b, b + 1, b + 2], uv: [[0, 0], [0, 0], [0, 0]], n: [[0, 1, 0], [0, 1, 0], [0, 1, 0]], tex: '', mat: '', sels: ['proxy:' + name, ...sels] });
}
const PX_GUNNER = BS + P('a3', 'data_f', 'proxies', 'crew_tank01', 'gunner.001');
const PX_FLASH = BS + P('rhsusf', 'addons', 'rhsusf_muzzleflash', 'models', 'muzzle_flash_rifle_m240.001');
const gunnerProxy = (g) => proxy(g, PX_GUNNER, mlod(AX.gunner_proxy), [0, 0, 1], ['otocvez']);
const flashProxy = (g) => proxy(g, PX_FLASH, mlod(AX.mg.muzzle), [-1, 0, 0], ['zasleh']);

const hull = M_.read(HULL), ref = M_.read(REF);
const refByName = new Map(ref.lods.map(L => [L.name, L]));
const lodOf = (n) => { const L = hull.lods.find(l => l.name === n); if (!L) throw new Error('нет LOD ' + n); return L; };
const stats = {};
const cloneLod = (L) => ({ ...L, points: Float32Array.from(L.points), pflags: Uint32Array.from(L.pflags), normals: Float32Array.from(L.normals),
  faces: L.faces.map(f => ({ ...f, v: f.v.map(v => v.slice()) })), tags: L.tags.map(t => ({ ...t, data: Buffer.from(t.data) })) });

// ---------- видимые LOD'ы ----------
function reorder(L, refName) {                                 // порядок материалов как у RHS; свои стёкла — после своей краски
  const rf = refByName.get(refName), base = ranker(rf, ORDER);
  const rk = (f) => base(f) + (/ach_hmmwv_av_(glass|window)\.rvmat$/i.test(f.mat || '') ? 0.01 : 0);
  const m = G.fromLod(L), idx = new Map(m.faces.map((f, i) => [f, i]));
  m.faces.sort((a, b) => rk(a) - rk(b) || idx.get(a) - idx.get(b));
  const R = G.toLod(m, () => true);
  const bad = misplaced(R, rf, ORDER);
  if (bad) throw new Error(L.name + ': порядок граней нарушен, граней не на месте: ' + bad);
  return R;
}
function visual(L, obj, refName = L.name) {
  const before = L.faces.length;
  const g = objGeom(obj);
  const n = g.faces.length;
  gunnerProxy(g);
  flashProxy(g);
  E.appendGeometry(L, g);
  const R = reorder(L, refName);
  stats[R.name] = `граней ${before} -> ${R.faces.length}, башня ${n}`;
  return R;
}
const T1 = path.join(ROOT, 'models/uv/turret.obj');
const lodFile = (k) => path.join(LODS, 'lod' + k + '.obj');
const viewGunner = cloneLod(lodOf('res 1'));                    // наводчик видит корпус снаружи и свой салон
viewGunner.name = 'View Gunner';
viewGunner.res = 1000;
const result = new Map();
result.set('res 1', visual(lodOf('res 1'), T1));
for (let k = 2; k <= 4; k++) result.set('res ' + k, visual(lodOf('res ' + k), lodFile(k)));
const vg = visual(viewGunner, T1, 'res 1');
result.set('View Pilot', visual(lodOf('View Pilot'), lodFile(3)));

// ---------- тени ----------
function shadow(name, obj) {
  const L = lodOf(name);
  const before = L.faces.length;
  const flags = L.faces[0].flags;
  const g = objGeom(obj, { shadow: true });
  E.appendGeometry(L, g);
  for (let i = before; i < L.faces.length; i++) L.faces[i].flags = flags;
  stats[name] = `граней ${before} -> ${L.faces.length}, башня ${g.faces.length}`;
  return L;
}
result.set('Shadow 10000', shadow('Shadow 10000', path.join(LODS, 'shadow0.obj')));
result.set('Shadow 10010', shadow('Shadow 10010', path.join(LODS, 'shadow1.obj')));

// ---------- тела геометрии ----------
const HIT_SEL = (b) => (b.bone === 'otocvez' && !/^(rear|ammo)/.test(b.name) ? ['vez'] : b.bone === 'otochlaven' ? ['zbran'] : []);
function inward(points, tri, centre) {                          // порядок вершин: векторное произведение смотрит внутрь тела (правило MLOD)
  const q = tri.map(i => points[i]);
  const x = cross(sub(q[1], q[0]), sub(q[2], q[0]));
  const out = [0, 1, 2].map(k => (q[0][k] + q[1][k] + q[2][k]) / 3 - centre[k]);
  return dot(x, out) > 0 ? [tri[0], tri[2], tri[1]] : tri;
}
function bodies(name, code, { fire = false, gunner = false } = {}) {
  const L = lodOf(name);
  let next = Math.max(0, ...M_.selections(L).map(s => (/^component(\d+)$/i.exec(s.name) || [0, 0])[1] * 1)) + 1;
  const g = { points: [], faces: [], pointSels: {} };
  const used = [];
  for (const b of GEO.filter(b => b.lods.includes(code))) {
    const comp = 'component' + String(next++).padStart(2, '0');
    const base = g.points.length;
    const pts = b.verts.map(mlod);
    const centre = [0, 1, 2].map(k => pts.reduce((s, p) => s + p[k], 0) / pts.length);
    for (const p of pts) g.points.push(p);
    for (const tri of b.faces) {
      g.faces.push({ v: inward(pts, tri, centre).map(i => base + i), uv: [[0, 0], [0, 0], [0, 0]], n: null,
        tex: '', mat: fire ? PEN + b.mat + '.rvmat' : '', sels: [comp, b.bone, ...(fire ? HIT_SEL(b) : [])] });
    }
    used.push(comp + '=' + b.name);
  }
  if (gunner) gunnerProxy(g);
  E.appendGeometry(L, g);
  stats[name] = `тел ${used.length} (${used.join(' ')}), граней всего ${L.faces.length}`;
  return L;
}
result.set('Geometry', bodies('Geometry', 'G'));
result.set('Geometry PhysX', bodies('Geometry PhysX', 'P'));
result.set('View Geometry', bodies('View Geometry', 'V'));
result.set('Fire Geometry', bodies('Fire Geometry', 'F', { fire: true, gunner: true }));

// ---------- точки Memory и HitPoints ----------
function points(name, list) {
  const L = lodOf(name);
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
// Точка принадлежит одной кости — самой глубокой. Оси — родителю кости, которую они вращают.
const ax = (name, pair, bone) => pair.forEach(p => M(p, name, ...(bone ? [bone] : [])));
ax('osaveze', AX.turret.axis);
ax('osahlavne', [AX.gun.axis[1], AX.gun.axis[0]], 'otocvez');   // направление поперёк: x убывает, как у LAV
M(AX.mg.muzzle, 'usti hlavne', 'otochlaven');
M(AX.mg.breech, 'konec hlavne', 'otochlaven');
M(AX.mg.muzzle, 'machinegun', 'otochlaven');
M(add(AX.mg.breech, [0.06, 0.08, 0]), 'shell_eject_pos', 'otochlaven');
M(add(AX.mg.breech, [-0.20, 0.08, 0]), 'shell_eject_dir', 'otochlaven');
ax('zaslehrot_axis', [AX.mg.muzzle, add(AX.mg.muzzle, [0, 0, 0.2])], 'otochlaven');
M(AX.sights.gunnerview, 'gunnerview', 'otochlaven');
M(AX.sights.gunnerview_dir, 'gunnerview_dir', 'otochlaven');
M([1.75, 0.013, -1.5], 'pos_gunner');                           // вход наводчика — слева, у его двери
M([1.45, 0.013, -1.5], 'pos_gunner_dir');
// антенны: две оси качания у основания, как antena1_x / antena1_y у RHS
for (const n of ['aerial_1', 'aerial_2']) {
  const b = AX.aerials[n].base;
  ax(n + '_x', [add(b, [-0.015, 0, 0]), add(b, [0.015, 0, 0])], 'otocvez');
  ax(n + '_y', [add(b, [0, 0, 0.015]), add(b, [0, 0, -0.015])], 'otocvez');
}
// пусковые: у каждой трубы точка старта (середина ракеты у устья) и точка по направлению; сидят на качающейся люльке
const O1 = readObj(T1);
const tubes = {};
for (const o of O1.objects) {
  if (!/^av_stg\d+$/.test(o.bone)) continue;
  const t = tubes[o.bone] = tubes[o.bone] || { lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] };
  for (const f of o.faces) for (const c of f) for (let k = 0; k < 3; k++) { t.lo[k] = Math.min(t.lo[k], O1.v[c[0]][k]); t.hi[k] = Math.max(t.hi[k], O1.v[c[0]][k]); }
}
if (Object.keys(tubes).length !== 8) throw new Error('труб не 8: ' + Object.keys(tubes).join(' '));
let first;
for (let n = 1; n <= 8; n++) {
  const t = tubes['av_stg' + n];
  const c = [(t.lo[0] + t.hi[0]) / 2, (t.lo[1] + t.hi[1]) / 2, t.hi[2]];
  M(c, 'stinger_' + n, 'otochlaven');
  M(add(c, [0, 0, 0.2]), 'stinger_' + n + '_dir', 'otochlaven');
  first = first || c;
}
M(add(first, [0, 0, 0.2]), 'spice rakety', 'otochlaven');        // имена по умолчанию у NewTurret
M(first, 'konec rakety', 'otochlaven');
const memory = lodOf('Memory');
E.dropTags(memory, ['otocvez']);                                // у RHS так названы точки осей снятых антенн: иначе они крутились бы с башней
result.set('Memory', points('Memory', mem));

const hit = [];
for (const x of [-0.56, 0.56]) for (const y of [1.55, 2.0, 2.45]) for (const z of [-1.8, -1.3, -0.8]) hit.push([[x, y, z], 'vez', 'otocvez']);
for (const x of [-0.885, 0.885]) for (const z of [-2.1, -1.5, -0.9]) hit.push([[x, 2.535, z], 'zbran', 'otochlaven']);
hit.push([[-0.93, 2.12, -1.8], 'zbran', 'otochlaven'], [[0.87, 2.07, -1.75], 'zbran', 'otochlaven']);
result.set('HitPoints', points('HitPoints', hit));

// ---------- сборка ----------
const lods = [];
for (const L of hull.lods) {
  if (L.name === 'View Pilot') lods.push(vg);
  lods.push(result.get(L.name) || L);
}
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write({ ...hull, lods }, OUT);
for (const [k, v] of Object.entries(stats)) console.log(k.padEnd(16), v);
console.log('плоских граней отброшено', flatDropped);
console.log('записано', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1), 'МБ');
