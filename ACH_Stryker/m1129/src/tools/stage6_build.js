// Этап 6: один MLOD машины M1129 из корпуса этапа 1, своих узлов (миномёт, крыша, боеукладка), пулемёта M240B из RHS
// и прокси экипажа. Все LOD: res 1–3, View Gunner / Pilot / Cargo, тени, Fire Geometry, Memory, HitPoints.
// Geometry, Geometry PhysX, LandContact и View-Geometry — как у корпуса (решение пользователя: Geometry как у RHS).
// node src/tools/stage6_build.js <tmp> <выход.p3d>
// Нужны <tmp>/s1/hull.p3d, <tmp>/mlod/rhsusf_m1126_m2.p3d, <tmp>/m240/mlod/m240B_vehiclepintle.p3d (prepare_tmp.sh)
// и src/models/lods (blender/lods/lods.py).
// Координаты замеров (X влево, Y вверх, Z вперёд) -> MLOD: z с обратным знаком, порядок вершин грани сохраняется.
'use strict';
const fs = require('fs'), path = require('path');
const E = require('../../../../_kit/lib/mlod_edit.js');
const { reorderLike } = require('../../../../_kit/lib/face_order.js');
const TURRET = require('./turret_home.js');

const [W, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_build.js <tmp> <out.p3d>');
const SRC = path.join(__dirname, '..');
const json = (...p) => JSON.parse(fs.readFileSync(path.join(SRC, ...p), 'utf8'));
const P = json('models', 'mortar', 'pivots.json');
const D = json('models', 'details', 'details.json');
const CREW = json('models', 'crew', 'crew.json').roles;
const MATS = json('models', 'uv', 'materials.json');

const mlod = (p) => [p[0], p[1], -p[2]];
const add = (a, b) => a.map((v, k) => v + b[k]);
const mul = (a, s) => a.map(v => v * s);
const PEN = 'a3\\data_f\\penetration\\';
const FACE_ORDER = { interior: 'stryker_interior', own: 'ach_m1129|m240' };

// кость OBJ -> кость модели. Видимое миномёта лежит в своих костях-листьях: их прячет анимация створок,
// а прокси расчёта и точки Memory остаются на otocvez / otochlaven и не схлопываются
const BONE = {
  mortar_base: null, otocvez: 'mortar_turn', otochlaven: 'mortar_gun', recoil: 'recoil', strut_low: 'strut_low', strut_up: 'strut_up',
  hatch_l: 'mortar_hatch_l', hatch_r: 'mortar_hatch_r', hinge_base: null, stowed: 'mortar_stowed',
  mg_rail: null, mg_turret: 'mg_turret', mg_gun: 'mg_gun', smoke: null, stow: null,
};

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
      const full = line.slice(2).trim(), [bone] = full.split('|');
      if (!(bone in BONE)) throw new Error('кость без правила: ' + bone);
      objects.push(cur = { bone, full, faces: [] });
    } else if (k === 'f ') cur.faces.push(line.slice(2).trim().split(' ').map(s => s.split('/').map(x => (x ? Number(x) - 1 : -1))));
  }
  const res = { v, vt, vn, objects };
  objCache.set(file, res);
  return res;
}

// грани нулевой площади (есть после фасок и в моделях RHS) Binarize помечает «very small normal»: не вклеивать
function flat(points, idx) {
  const p = idx.map(i => points[i]);
  let area = 0;
  for (let k = 1; k + 1 < p.length; k++) {
    const u = p[k].map((x, i) => x - p[0][i]), w = p[k + 1].map((x, i) => x - p[0][i]);
    area += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2;
  }
  return area < 1e-8;
}
const geom = () => ({ points: [], faces: [], pointSels: {} });
const dropped = {};
function objGeom(file, { painted = true } = {}, g = geom()) {
  const O = readObj(file);
  for (const o of O.objects) {
    const bone = BONE[o.bone];
    let tex = '', mat = '';
    if (painted) {
      mat = MATS.parts[o.full];
      if (!mat) throw new Error('нет материала для ' + o.full);
      tex = MATS.texture.wd;
    }
    const sels = [...(bone ? [bone] : []), ...(painted ? [MATS.hiddenSelection, 'zbytek'] : [])];
    const map = new Map();
    const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(mlod(O.v[i])); map.set(i, j); } return j; };
    for (const f of o.faces) {
      if (f.length > 4 || (!painted && f.length !== 3)) throw new Error('грань с ' + f.length + ' вершинами: ' + o.full);
      const idx = f.map(c => point(c[0]));
      if (new Set(idx).size < 3 || flat(g.points, idx)) { dropped[path.basename(file)] = (dropped[path.basename(file)] || 0) + 1; continue; }
      g.faces.push({
        v: idx,
        uv: f.map(c => (c[1] >= 0 ? [O.vt[c[1]][0], 1 - O.vt[c[1]][1]] : [0, 0])),
        // нормали MLOD смотрят внутрь; из OBJ (наружу, координаты замеров)
        n: f.map(c => { const n = c[2] >= 0 ? O.vn[c[2]] : [0, 1, 0]; return [-n[0], -n[1], n[2]]; }),
        tex, mat, sels,
      });
    }
  }
  return g;
}

// ---------- пулемёт M240B из RHS ----------
// посадка — details.json: x = pivot.x + p.z; y = pivot.y + (p.y - pin.y); z = pivot.z - (p.x - pin.x) в замерах;
// в MLOD это поворот на 90° вокруг вертикали (определитель +1: порядок вершин не меняется) и перенос
const GUN = E.read(path.join(W, 'm240/mlod/m240B_vehiclepintle.p3d'));
const PIV = D.mg.pivot, PIN = D.mg.gun_from_rhs.pin;
const gunPoint = (p) => [PIV[0] - p[2], PIV[1] + p[1] - PIN[1], p[0] - PIN[0] - PIV[2]];
const gunNormal = (n) => [-n[2], n[1], n[0]];
const GUN_DROP = new Set(D.mg.gun_from_rhs.drop);
const gunStats = {};
function gunGeom(lodName, { shadow = false } = {}, g = geom()) {
  const L = GUN.lods.find(l => l.name === lodName);
  if (!L) throw new Error('у пулемёта нет LOD ' + lodName);
  const sels = E.selections(L);
  const gone = new Set(), gonePts = new Set();
  for (const s of sels.filter(s => GUN_DROP.has(s.name))) { s.faces.forEach(f => gone.add(f)); if (!s.faces.length) s.pts.forEach(p => gonePts.add(p)); }
  if (sels.some(s => s.name.startsWith('proxy:'))) throw new Error('у пулемёта появились прокси: ' + lodName);
  const uv = L.tags.find(t => t.name === '#UVSet#' && t.data.length > 4);
  const map = new Map();
  const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(gunPoint(E.pt(L, i))); map.set(i, j); } return j; };
  let at = 4, n = 0;
  L.faces.forEach((f, fi) => {
    const vs = f.v.slice(0, f.n);
    const uvs = vs.map((v, k) => (uv ? [uv.data.readFloatLE(at + k * 8), uv.data.readFloatLE(at + k * 8 + 4)] : [v[2], v[3]]));
    at += f.n * 8;
    if (gone.has(fi) || vs.every(v => gonePts.has(v[0]))) return;
    const idx = vs.map(v => point(v[0]));
    if (new Set(idx).size < 3 || flat(g.points, idx)) return;
    const tris = shadow && idx.length === 4 ? [[0, 1, 2], [0, 2, 3]] : [idx.map((_, k) => k)];
    for (const t of tris) {
      g.faces.push({ v: t.map(k => idx[k]), uv: t.map(k => uvs[k]), n: t.map(k => gunNormal([0, 1, 2].map(c => L.normals[vs[k][1] * 3 + c]))),
        tex: shadow ? '' : f.tex, mat: shadow ? '' : f.mat, sels: shadow ? ['mg_gun'] : ['mg_gun', 'zbytek'] });
      n++;
    }
  });
  gunStats[(shadow ? 'тень ' : '') + lodName] = n;
  return g;
}

// ---------- прокси ----------
// начало, +2 вверх, короткий катет 1: экипаж — «назад» от лица; вспышка — -X
function proxy(g, name, o, sels, edge = [0, 0, 1]) {
  const b = g.points.length;
  g.points.push(o, add(o, [0, 2, 0]), add(o, edge));
  g.faces.push({ v: [b + 1, b + 2, b], uv: [[0, 0], [0, 0], [0, 0]], n: [[0, 1, 0], [0, 1, 0], [0, 1, 0]], tex: '', mat: '', sels: ['proxy:' + name, ...sels] });
}
const rhs = E.read(path.join(W, 'mlod/rhsusf_m1126_m2.p3d'));
const rhsLod = new Map(rhs.lods.map(l => [l.name, l]));
// пятый номер: треугольник прокси RHS «Troop Commander» точка в точку, в своей кости сиденья (анимация RHS cargoseat_1_rot)
function rhsProxy(g, name, sels) {
  const L = rhsLod.get('res 1'), s = E.selections(L).find(s => s.name === 'proxy:' + name);
  if (!s || s.faces.length !== 1) throw new Error('у RHS нет прокси ' + name);
  const f = L.faces[s.faces[0]], b = g.points.length;
  for (let k = 0; k < 3; k++) g.points.push(E.pt(L, f.v[k][0]));
  g.faces.push({ v: [b, b + 1, b + 2], uv: [[0, 0], [0, 0], [0, 0]], n: [[0, 1, 0], [0, 1, 0], [0, 1, 0]], tex: '', mat: '', sels: ['proxy:' + name, ...sels] });
}
const CREW_PROXY = { gunner: 'gunner.001', commander: 'gunner.002', loader: 'cargo01.002' };
function crewProxies(g) {
  for (const [role, name] of Object.entries(CREW_PROXY)) {
    const c = CREW[role], a = c.yaw * Math.PI / 180;
    proxy(g, name, c.proxy_mlod, [c.bone], [-Math.sin(a), 0, Math.cos(a)].map(v => Math.round(v * 1e6) / 1e6));
  }
  rhsProxy(g, 'cargo01.001', ['cargoseat_1']);
}
const FLASH = '\\rhsusf\\addons\\rhsusf_muzzleflash\\models\\muzzle_flash_rifle_m240.001';
const flashProxy = (g) => proxy(g, FLASH, mlod(D.mg.gun_beg), ['zasleh_mg'], [-1, 0, 0]);

// ---------- видимые LOD'ы ----------
const hull = E.read(path.join(W, 's1/hull.p3d'));
const hullLod = (n) => { const L = hull.lods.find(l => l.name === n); if (!L) throw new Error('нет LOD ' + n); return L; };
const clone = (L) => ({ ...L, points: Float32Array.from(L.points), pflags: Uint32Array.from(L.pflags), normals: Float32Array.from(L.normals),
  faces: L.faces.map(f => ({ ...f, v: f.v.map(v => v.slice()) })), tags: L.tags.map(t => ({ ...t, data: Buffer.from(t.data) })) });

const M = (n) => path.join(SRC, 'models', n);
const FULL = { mortar: 'uv/mortar.obj', roof: 'uv/roof.obj', stowage: 'uv/stowage.obj' };
const LOD2 = { mortar: 'lods/mortar_lod2.obj', roof: 'lods/roof_lod2.obj', stowage: 'lods/stowage_lod2.obj' };
const LOD3 = { mortar: 'lods/mortar_lod3.obj', roof: 'lods/roof_lod3.obj' };
// водителю из кабины и из люка видны крыша и пулемёт, отсек — только дальним планом: миномёт и боеукладка упрощённые
const PILOT = { mortar: LOD2.mortar, roof: FULL.roof, stowage: LOD2.stowage };

const stats = [];
function visual(name, from, set, gun, { flash = true, res } = {}) {
  const L = clone(hullLod(from));
  const g = geom();
  for (const file of Object.values(set)) objGeom(M(file), {}, g);
  const own = g.faces.length;
  gunGeom(gun, {}, g);
  const mg = g.faces.length - own;
  crewProxies(g);
  if (flash) flashProxy(g);
  E.appendGeometry(L, g);
  if (res !== undefined) { L.res = res; L.name = name; }
  const tris = (faces) => faces.reduce((s, f) => s + f.n - 2, 0);
  stats.push(`${name}: свои узлы ${own} граней, M240B ${mg}, всего ${L.faces.length} граней / ${tris(L.faces)} треугольников`);
  // порядок материалов как у RHS (окна водителя)
  const out = reorderLike(L, rhsLod.get(name), FACE_ORDER);
  out.name = name;
  return out;
}
const L1 = D.mg.gun_lods;
const view = {
  'res 1': visual('res 1', 'res 1', FULL, L1['res 1']),
  'res 2': visual('res 2', 'res 2', LOD2, L1['res 2']),
  'res 3': visual('res 3', 'res 3', LOD3, L1['res 3'], { flash: false }),
  // расчёту нужен весь отсек: основа вида наводчика — View Cargo (View Gunner RHS — салон стрелка CROWS)
  'View Gunner': visual('View Gunner', 'View Cargo', FULL, L1['View Gunner'], { res: hullLod('View Gunner').res }),
  'View Pilot': visual('View Pilot', 'View Pilot', PILOT, L1['View Gunner']),
  'View Cargo': visual('View Cargo', 'View Cargo', FULL, L1['View Gunner']),
};

// ---------- тени ----------
function shadow(name) {
  const L = clone(hullLod(name));
  const g = objGeom(M('lods/shadow.obj'), { painted: false });
  gunGeom('Shadow 10000', { shadow: true }, g);
  E.appendGeometry(L, g);
  stats.push(`${name}: тень +${g.faces.length}, всего ${L.faces.length}`);
  return L;
}

// ---------- броня (Fire Geometry) ----------
// выпуклое шестигранное или призматическое тело из двух одинаково обойдённых оснований; нормаль MLOD смотрит внутрь
function prism(g, a, b, sels, mat) {
  const n = a.length, base = g.points.length;
  for (const p of [...a, ...b]) g.points.push(mlod(p));
  const centre = [0, 1, 2].map(k => g.points.slice(base).reduce((s, p) => s + p[k], 0) / (2 * n));
  const faces = [];
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; faces.push([i, j, n + j, n + i]); }
  for (const c of [0, n]) for (let i = 1; i + 1 < n; i++) faces.push([c, c + i, c + i + 1]);
  for (let f of faces) {
    const q = f.map(i => g.points[base + i]);
    const u = q[1].map((v, k) => v - q[0][k]), v = q[2].map((x, k) => x - q[0][k]);
    let x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const out = [0, 1, 2].map(k => q.reduce((s, p) => s + p[k], 0) / q.length - centre[k]);
    if (x[0] * out[0] + x[1] * out[1] + x[2] * out[2] > 0) { f = [...f].reverse(); x = x.map(c => -c); }
    const l = Math.hypot(...x) || 1;
    g.faces.push({ v: f.map(i => base + i), uv: f.map(() => [0, 0]), n: f.map(() => x.map(c => c / l)), tex: '', mat: PEN + mat + '.rvmat', sels });
  }
}
const box = (x, y, z) => [
  [[x[0], y[0], z[0]], [x[1], y[0], z[0]], [x[1], y[0], z[1]], [x[0], y[0], z[1]]],
  [[x[0], y[1], z[0]], [x[1], y[1], z[0]], [x[1], y[1], z[1]], [x[0], y[1], z[1]]],
];
const AXIS = [P.turret_axis.a[0], P.turret_axis.a[2]];
const octagon = (r, y) => y.map(h => Array.from({ length: 8 }, (_, i) => [AXIS[0] + r * Math.cos((i + 0.5) * Math.PI / 4), h, AXIS[1] + r * Math.sin((i + 0.5) * Math.PI / 4)]));
// точка в осях ствола при возвышении el (ствол назад): u влево, s вдоль ствола от цапф, t поперёк вверх-вперёд
const A = (el, u, s, t) => {
  const a = el * Math.PI / 180, c = Math.cos(a), n = Math.sin(a), T = P.trunnion;
  return [T[0] + u, T[1] + n * s + c * t, T[2] - c * s + n * t];
};
const along = (el, u, s, t) => s.map(k => [A(el, u[0], k, t[0]), A(el, u[1], k, t[0]), A(el, u[1], k, t[1]), A(el, u[0], k, t[1])]);
const [EL, STOW] = [P.rest.elevation, P.elevation_stowed];
const mx = D.mg.turret_axis.a[0], mz = D.mg.turret_axis.a[2];
const pv = (x, y, z) => box(...[x, y, z].map((r, k) => r.map(v => v + PIV[k])));
const mt = (x, y, z) => box(x.map(v => v + mx), y, z.map(v => v + mz));
// [основания, выделения, материал]
const hatch = (side) => box([side * 0.002, side * 0.906].sort((a, b) => a - b), [2.131, 2.161], [-3.11, -1.12]);
const BODIES = [
  [octagon(0.54, [0.815, 0.972]), [], 'armour_plate_12mm'],                                                     // опора на полу
  [octagon(0.68, [0.976, 1.043]), ['mortar_turn', 'hit_turret'], 'armour_plate_12mm'],                           // круг
  [box([-0.205, 0.150], [1.045, 1.440], [-2.300, -1.600]), ['mortar_turn', 'hit_turret'], 'armour_plate_12mm'],  // щёки лафета
  [along(EL, [-0.130, 0.130], [-0.185, 0.480], [-0.100, 0.150]), ['mortar_gun', 'hit_gun'], 'armour_plate_20mm'],// казённик и люлька
  [along(EL, [-0.102, 0.122], [-0.160, 0.290], [0.152, 0.345]), ['mortar_gun', 'hit_gun'], 'armour_plate_12mm'], // коробка и прицел
  [along(EL, [-0.078, 0.078], [0.482, 1.060], [-0.078, 0.078]), ['recoil', 'hit_gun'], 'armour_plate_20mm'],     // ствол
  [along(EL, [-0.108, 0.108], [1.062, 1.230], [-0.108, 0.108]), ['recoil', 'hit_gun'], 'armour_plate_20mm'],     // дульный раструб
  [octagon(0.68, [0.976, 1.043]), ['mortar_stowed', 'hit_turret'], 'armour_plate_12mm'],                         // походная копия
  [box([-0.205, 0.150], [1.045, 1.440], [-2.300, -1.600]), ['mortar_stowed', 'hit_turret'], 'armour_plate_12mm'],
  [along(STOW, [-0.130, 0.130], [-0.185, 1.230], [-0.100, 0.150]), ['mortar_stowed', 'hit_gun'], 'armour_plate_20mm'],
  [hatch(1), ['mortar_hatch_l'], 'armour'],                                                                      // створки — как крышки люков RHS
  [hatch(-1), ['mortar_hatch_r'], 'armour'],
  [pv([-0.035, 0.035], [-0.050, 0.115], [-0.665, 0.185]), ['mg_gun', 'hit_cmdr_gun'], 'armour_plate_12mm'],      // M240B: коробка и приклад
  [pv([-0.016, 0.016], [0.030, 0.080], [0.186, 0.585]), ['mg_gun', 'hit_cmdr_gun'], 'armour_plate_12mm'],        // M240B: ствол
  [pv([0.061, 0.195], [-0.165, -0.012], [-0.206, -0.014]), ['mg_gun', 'hit_cmdr_gun'], 'armour_plate_12mm'],     // короб с лентой
  [mt([-0.050, 0.050], [2.343, 2.526], [0.365, 0.522]), ['mg_turret', 'hit_cmdr_turret'], 'armour_plate_12mm'],  // поворотная коробка
  [mt([-0.022, 0.022], [2.447, 2.488], [0.524, 0.894]), ['mg_turret', 'hit_cmdr_turret'], 'armour_plate_12mm'],  // рука
  [mt([-0.056, 0.056], [2.385, 2.760], [0.896, 0.964]), ['mg_turret', 'hit_cmdr_turret'], 'armour_plate_12mm'],  // передняя стойка и вилка
  [box([0.955, 1.200], [2.100, 2.235], [-0.080, 0.150]), [], 'armour_plate_12mm'],                              // дымовые блоки
  [box([-1.210, -0.965], [2.100, 2.235], [-0.080, 0.150]), [], 'armour_plate_12mm'],
];
function armour(name) {
  const L = clone(hullLod(name));
  let next = Math.max(0, ...E.selections(L).map(s => (/^component(\d+)$/i.exec(s.name) || [0, 0])[1] * 1)) + 1;
  const g = geom();
  const first = next;
  for (const [[a, b], sels, mat] of BODIES) prism(g, a, b, ['component' + String(next++).padStart(2, '0'), ...sels], mat);
  crewProxies(g);
  E.appendGeometry(L, g);
  stats.push(`${name}: тел добавлено ${next - first} (component${first}…${next - 1}), прокси экипажа 4, всего граней ${L.faces.length}`);
  return L;
}

// ---------- точки ----------
function points(name, list, drop) {
  let L = clone(hullLod(name));
  if (drop) {
    const dead = new Set(E.selections(L).filter(s => drop.test(s.name)).flatMap(s => s.pts));
    E.deleteInLod(L, new Uint8Array(L.faces.length), Uint8Array.from({ length: L.points.length / 3 }, (_, i) => (dead.has(i) ? 1 : 0)));
    L.tags = L.tags.filter(t => t.name.startsWith('#') || !drop.test(t.name));
    stats.push(`${name}: точек убрано ${dead.size}`);
  }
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
const pt = (p, ...sels) => mem.push([p, ...sels]);
const axis = (a, b, ...sels) => { pt(a, ...sels); pt(b, ...sels); };       // порядок точек задаёт направление вращения
// миномёт
axis(P.turret_axis.a, P.turret_axis.b, 'osaveze');
axis(P.trunnion_axis.a, P.trunnion_axis.b, 'osahlavne', 'otocvez');
pt(P.gun_beg, 'usti hlavne', 'otochlaven'); pt(P.gun_end, 'konec hlavne', 'otochlaven');
// откат: вторая точка на ход отката ближе к казённику (translation, offset1 = 1)
const barrelDir = A(EL, 0, 1, 0).map((v, k) => v - P.trunnion[k]);
const rA = A(EL, 0, 0.50, 0);
axis(rA, add(rA, mul(barrelDir, -P.recoil_travel)), 'osahlavne_recoil', 'otochlaven');
axis(P.strut_low_axis.a, P.strut_low_axis.b, 'mortar_strut_low_axis', 'otocvez');
axis(P.strut_up_axis.a, P.strut_up_axis.b, 'mortar_strut_up_axis', 'otochlaven');
// створки раскрываются поворотом по правилу правой руки вокруг направления от первой точки ко второй (MLOD)
axis(P.hatch_l_axis.b, P.hatch_l_axis.a, 'mortar_hatch_l_axis');
axis(P.hatch_r_axis.a, P.hatch_r_axis.b, 'mortar_hatch_r_axis');
// обзор наводчика: правее ствола над прицелом, горизонтально по курсу ствола; возвышение камеры — источник camElev
const CAM = [-0.35, 2.35, -1.80];
pt(CAM, 'gunnerview', 'gunnerview_bone'); pt(add(CAM, [0, 0, -1.0]), 'gunnerview_dir', 'gunnerview_bone');
axis(add(CAM, [0.1, 0, 0]), add(CAM, [-0.1, 0, 0]), 'gunnerview_axis', 'otocvez');
// M240B командира
axis(D.mg.turret_axis.a, D.mg.turret_axis.b, 'mg_turret_axis');
axis(D.mg.gun_axis.a, D.mg.gun_axis.b, 'mg_gun_axis', 'mg_turret');
pt(D.mg.gun_beg, 'usti_mg', 'mg_gun'); pt(D.mg.gun_end, 'konec_mg', 'mg_gun');
pt(add(PIV, [-0.060, 0.030, 0.0]), 'nabojnicestart_mg', 'mg_gun'); pt(add(PIV, [-0.200, -0.040, 0.0]), 'nabojniceend_mg', 'mg_gun');
pt(D.mg.sight_eye, 'mg_view', 'mg_gun'); pt(add(D.mg.sight_eye, [0, 0, 0.5]), 'mg_view_dir', 'mg_gun');
axis(D.mg.gun_beg, add(D.mg.gun_beg, [0, 0, 0.1]), 'zasleh_mg_axis', 'mg_gun');
// дымовые мортирки: 1–4 левые (изнутри наружу), 5–8 правые
D.smoke.forEach((s, i) => { pt(s.muzzle, `smoke${i + 1}`); pt(add(s.muzzle, mul(s.dir, 0.1)), `smoke${i + 1}_dir`); });
// звук и действия створок
pt([0.0, 2.16, -2.11], 'mortar_hatches');

const hit = [];
for (const x of [-0.40, 0, 0.40]) for (const z of [-2.20, -1.90, -1.60]) hit.push([[x, 1.01, z], 'hit_turret', 'otocvez']);
for (const s of [-0.10, 0.20, 0.45, 0.75, 1.00, 1.18]) hit.push([A(EL, 0, s, 0), 'hit_gun', 'otochlaven']);
for (const r of [0.44, 0.65, 0.85, 0.93]) hit.push([[mx, r < 0.5 ? 2.44 : 2.467, mz + r], 'hit_cmdr_turret', 'mg_turret']);
for (const z of [-0.45, -0.20, 0.0, 0.30, 0.50]) hit.push([add(PIV, [0, 0.050, z]), 'hit_cmdr_gun', 'mg_gun']);

const salon = hull.lods.find(l => l.res > 1.5e16 && l.faces.length > 100 && !/^Shadow/.test(l.name)).name;
const special = {
  'Shadow 10000': shadow('Shadow 10000'),
  [salon]: shadow(salon),
  'Fire Geometry': armour('Fire Geometry'),
  'Memory': points('Memory', mem, /^antenna_1_\d_axis$/i),
  'HitPoints': points('HitPoints', hit),
};

// ---------- сборка ----------
// Shadow 11010 / 11020 — теневые буферы, которые Dep3d выписал из ODOL; Binarize строит их сам из объёмов, иначе дубли
const lods = hull.lods.map(L => view[L.name] || special[L.name] || L).filter(L => !/^Shadow 110[12]0$/.test(L.name));
// всё выше собрано в походном положении (ствол назад); в модели ноль круга смотрит вперёд (turret_home.js)
for (const L of lods) { const n = TURRET.rotate(L); if (n) stats.push(`${L.name}: на круге повёрнуто на ${TURRET.HOME}° точек ${n}`); }
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
E.write({ version: hull.version, lods, tail: hull.tail }, OUT);
for (const s of stats) console.log(s);
console.log('M240B граней по LOD:', JSON.stringify(gunStats));
console.log('отброшено граней нулевой площади:', JSON.stringify(dropped));
console.log('материалы M240B:', [...new Set(GUN.lods[0].faces.map(f => f.tex + ' | ' + f.mat))].join(' ; '));
for (const L of lods) console.log('%s: точек %d, граней %d, выделений %d', L.name, L.points.length / 3, L.faces.length,
  L.tags.filter(t => !t.name.startsWith('#')).length);
console.log('записано', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1), 'МБ');
