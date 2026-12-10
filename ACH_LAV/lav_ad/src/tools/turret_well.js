// Этап 3: корпус под новой башней. Работает на сетке LOD'а из hull_build.js (_kit/lib/mlod_mesh.js).
//  1. интерьер LAV-25 под башней убирается: мелочь целиком, обшивка и перегородки — по объёму отделения;
//  2. в палубе, потолке и верху левого ската вырезается круг DECK_HOLE на оси башни (вместе с воротником LAV-25);
//  3. ставится своё замкнутое отделение (пол, борта, потолок с проёмом, передняя и задняя стенки);
//  4. по левому борту, где круг шире палубы, — воротник под погон (у LAV-25 здесь тоже был воротник);
//  5. в View Gunner спрямляется узкое ребро нижних бортов.
// Числа — в замерах (X влево, Y вверх, Z вперёд); MLOD: z = -Z.
'use strict';
const G = require('../../../../_kit/lib/mlod_mesh.js');

const AXIS = [0.126, -0.758], R = 0.890, SEG = 72;      // как turret.AXIS и turret.DECK_HOLE / RING_R[0]
const CUT_Y = [1.76, 2.135];                            // выше низа выреза на левом скате; ниже навесного на крыше
const Z_REAR = -1.652, Z_FRONT = 0.020, Z_UP = 0.135;   // стенки отделения: сзади и спереди выше полки — за кругом выреза
const FLOOR_Y = 0.817, STEP_Y = 0.915, SHELF_Y = 1.310, KNEE_Y = 1.400, TOP_Y = 2.020;
const W0 = 0.810, W1 = 0.915, W2 = 1.160, W3 = 1.200, W4 = 0.862;
const SECTION = [[W0, FLOOR_Y], [W0, STEP_Y], [W1, STEP_Y], [W1, SHELF_Y], [W2, SHELF_Y], [W3, KNEE_Y], [W4, TOP_Y]];   // борт (x, y)
const SLAB = [-1.665, 0.060];                           // куски интерьера, целиком лежащие здесь, убираются
const COLLAR = R + 0.040;                               // под погоном (наружный 0,945); ноги высунувшегося наводчика остаются внутри
const RIB = { x: [0.760, 0.916], y: [0.918, 1.302], z: [-0.700, -0.395] };   // узкое ребро нижних бортов

const INTERIOR = /lav(_hq)?_int/i;
const BODY = /lavbody(2)?(_[a-z]+)?_co/i;
const FULL = /^(res 1|View Gunner|View Cargo)$/;       // вырез и отделение; в дальних видах палуба остаётся целой
const lodName = (L) => (L.name === undefined ? '' : L.name);

const meas = (p) => [p[0], p[1], -p[2]];
const isProxy = (f) => [...f.sel].some(n => n.startsWith('proxy:'));
const isWater = (f) => /antiwater/i.test(f.tex + ' ' + f.mat);
const isBone = (f) => [...f.sel].some(n => !/^(zbytek|camo\d*|clan|clan_sign|insignia)$/i.test(n));
const verts = (M, f) => f.v.map(c => meas(M.points[c.i].p));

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

// пересекает ли многоугольник (точки в замерах) выпуклую область: все d(q) < 0
function touches(poly, planes) {
  let p = poly;
  for (const d of planes) {
    const next = [];
    for (let k = 0; k < p.length; k++) {
      const a = p[k], b = p[(k + 1) % p.length], da = d(a), db = d(b);
      if (da < -1e-5) next.push(a);
      if ((da < -1e-5) !== (db < -1e-5)) { const t = da / (da - db); next.push(a.map((v, i) => v + (b[i] - v) * t)); }
    }
    p = next;
    if (p.length < 3) return false;
  }
  return true;
}

// вычесть из грани выпуклую область; planes — функции от точки в замерах, внутри все < 0
let serial = 0;
function subtract(M, face, planes, id) {
  if (!touches(verts(M, face), planes)) return [face];
  const out = [];
  let cur = face;
  for (let k = 0; k < planes.length && cur; k++) {
    const [neg, pos] = G.splitFace(M, cur, (p) => planes[k](meas(p)), id + ':' + k);
    if (pos && G.area(M, pos) > 1e-9 && pos.v.some(c => planes[k](meas(M.points[c.i].p)) > 1e-5)) out.push(pos);
    cur = neg;
  }
  return out;
}

const circlePlanes = (r) => Array.from({ length: SEG }, (_, i) => {
  const a = 2 * Math.PI * (i + 0.5) / SEG, nx = Math.cos(a), nz = Math.sin(a), d = r * Math.cos(Math.PI / SEG);
  return (q) => (q[0] - AXIS[0]) * nx + (q[2] - AXIS[1]) * nz - d;
});
const CYL = [...circlePlanes(R), (q) => CUT_Y[0] - q[1], (q) => q[1] - CUT_Y[1]];
const box = (y0, y1, z0, z1) => [(q) => y0 - q[1], (q) => q[1] - y1, (q) => z0 - q[2], (q) => q[2] - z1];
const ROOM = [box(FLOOR_Y - 0.02, SHELF_Y, Z_REAR, Z_FRONT), box(SHELF_Y, CUT_Y[1], Z_REAR, Z_UP)];

// высота обшивки корпуса под точкой (x, Z)
function skinAt(M, faces, x, z) {
  let best = null;
  for (const f of faces) {
    const p = verts(M, f);
    for (let k = 1; k + 1 < p.length; k++) {
      const [a, b, c] = [p[0], p[k], p[k + 1]];
      const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
      if (Math.abs(d) < 1e-9) continue;
      const l1 = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d;
      const l2 = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d;
      const l3 = 1 - l1 - l2;
      if (l1 < -1e-6 || l2 < -1e-6 || l3 < -1e-6) continue;
      const y = l1 * a[1] + l2 * b[1] + l3 * c[1];
      if (y < 2.06 && y > 1.4 && (best === null || y > best)) best = y;
    }
  }
  return best;
}

// новая грань: точки в замерах, facing — куда она видна; normals — по точкам (иначе общая)
function addFace(M, pts, facing, tpl, sels, normals) {
  const cross = G.cross(G.sub(pts[1], pts[0]), G.sub(pts[2], pts[0]));
  const flip = cross[0] * facing[0] + cross[1] * facing[1] + cross[2] * facing[2] < 0;
  const mid = tpl.v.reduce((s, c) => [s[0] + c.uvFace[0] / tpl.v.length, s[1] + c.uvFace[1] / tpl.v.length], [0, 0]);
  const w = Object.fromEntries(sels.map(n => [n, 1]));
  const v = pts.map((q, k) => {
    const n = normals ? normals[k] : facing, l = Math.hypot(...n) || 1;
    // однородная краска из середины шаблонной грани: свои текстуры отделения — этап 4
    const uv = [mid[0] + (q[0] + q[2] * 0.37) * 0.004, mid[1] + (q[1] + q[2] * 0.21) * 0.004];
    return { i: G.addPoint(M, [q[0], q[1], -q[2]], { ...w }), n: [-n[0] / l, -n[1] / l, n[2] / l], uv: M.uvIds.map(() => uv.slice()), uvFace: uv };
  });
  if (flip) v.reverse();
  return { v, tex: tpl.tex, mat: tpl.mat, flags: tpl.flags, sel: new Set(sels) };
}

// многоугольник любой длины -> треугольники и четырёхугольники, с вырезом круга
// surf — имя поверхности для развёртки этапа 4 (hull_paint.js); при разрезах переходит на куски
function emit(M, list, pts, facing, tpl, sels, surf) {
  const parts = pts.length <= 4 ? [addFace(M, pts, facing, tpl, sels)]
    : pts.slice(2).map((_, k) => addFace(M, [pts[0], pts[k + 1], pts[k + 2]], facing, tpl, sels));
  for (const f of parts) { f.surf = surf; list.push(...subtract(M, f, CYL, 'room' + serial++)); }
}

function room(M, tpl, sels) {
  const out = [];
  const put = (pts, facing, surf) => emit(M, out, pts, facing, tpl, sels, surf);
  // стенка вдоль машины: отрезок сечения (x, y) -> (x, y), z от Z_REAR до z1; смотрит к середине
  for (const s of [1, -1]) {
    for (let i = 0; i + 1 < SECTION.length; i++) {
      const a = SECTION[i], b = SECTION[i + 1], z1 = i < 4 ? Z_FRONT : Z_UP;
      const d = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(...d);
      const n = [-d[1] / l * s, d[0] / l, 0];                            // для s=+1 сечение идёт против часовой: нормаль внутрь
      put([[a[0] * s, a[1], Z_REAR], [b[0] * s, b[1], Z_REAR], [b[0] * s, b[1], z1], [a[0] * s, a[1], z1]], n, s > 0 ? 'side_l' : 'side_r');
    }
  }
  put([[-W0, FLOOR_Y, Z_REAR], [W0, FLOOR_Y, Z_REAR], [W0, FLOOR_Y, Z_FRONT], [-W0, FLOOR_Y, Z_FRONT]], [0, 1, 0], 'floor');
  put([[-W4, TOP_Y, Z_REAR], [W4, TOP_Y, Z_REAR], [W4, TOP_Y, Z_UP], [-W4, TOP_Y, Z_UP]], [0, -1, 0], 'ceiling');
  put([[-W2, SHELF_Y, Z_FRONT], [W2, SHELF_Y, Z_FRONT], [W2, SHELF_Y, Z_UP], [-W2, SHELF_Y, Z_UP]], [0, 1, 0], 'shelf');
  const walls = (z, upper) => {
    for (const dir of [1, -1]) {                                         // стенки видны с обеих сторон
      const rear = z === Z_REAR, name = `wall_${rear ? 'rear' : 'front'}_${(rear ? dir > 0 : dir < 0) ? 'in' : 'out'}`;
      const q = (list) => put(list.map(([x, y]) => [x, y, z]), [0, 0, dir], name);
      if (!upper) {
        q([[-W0, FLOOR_Y], [W0, FLOOR_Y], [W0, STEP_Y], [-W0, STEP_Y]]);
        q([[-W1, STEP_Y], [W1, STEP_Y], [W1, SHELF_Y], [-W1, SHELF_Y]]);
      } else q([[-W2, SHELF_Y], [W2, SHELF_Y], [W3, KNEE_Y], [W4, TOP_Y], [-W4, TOP_Y], [-W3, KNEE_Y]]);
    }
  };
  walls(Z_REAR, false); walls(Z_REAR, true); walls(Z_FRONT, false); walls(Z_UP, true);
  return out;
}

// высота, с которой точка (x, z) круга выреза оказывается вне стенок отделения (там вырез открывает щель в стенке)
function leaves(x, z) {
  for (let y = CUT_Y[0]; y < TOP_Y; y += 0.002) {
    const half = y < KNEE_Y ? W2 + (W3 - W2) * (y - SHELF_Y) / (KNEE_Y - SHELF_Y) : W3 + (W4 - W3) * (y - KNEE_Y) / (TOP_Y - KNEE_Y);
    if (Math.abs(x) > half || z > Z_UP || z < Z_REAR) return y;
  }
  return TOP_Y;
}

// стенка проёма изнутри: цилиндр по кругу выреза от стенок и потолка отделения до погона
function shaft(M, tpl, sels) {
  const corner = (k) => { const a = 2 * Math.PI * k / SEG; return [AXIS[0] + (R - 0.003) * Math.cos(a), AXIS[1] + (R - 0.003) * Math.sin(a)]; };
  const out = [], PARTS = 3, top = 2.0545;
  for (let k = 0; k < SEG; k++) {
    const a = corner(k), b = corner((k + 1) % SEG);
    const at = (t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    const normal = (t) => { const p = at(t); return [AXIS[0] - p[0], 0, AXIS[1] - p[1]]; };
    const low = (t) => leaves(...at(t)) - 0.008;
    for (let i = 0; i < PARTS; i++) {
      const t0 = i / PARTS, t1 = (i + 1) / PARTS, p = at(t0), q = at(t1);
      const pts = [[p[0], low(t0), p[1]], [q[0], low(t1), q[1]], [q[0], top, q[1]], [p[0], top, p[1]]];
      const ns = [normal(t0), normal(t1), normal(t1), normal(t0)];
      out.push(Object.assign(addFace(M, pts, ns[0], tpl, sels, ns), { surf: 'shaft' }));
    }
  }
  return out;
}

// воротник: где круг выреза шире палубы, закрыть щель от ската до низа погона
function collar(M, skin, outerTpl, sels) {
  const at = (k, r, y) => { const a = 2 * Math.PI * k / SEG; return [AXIS[0] + r * Math.cos(a), y, AXIS[1] + r * Math.sin(a)]; };
  const h = Array.from({ length: SEG }, (_, k) => { const p = at(k, COLLAR, 0); return skinAt(M, skin, p[0], p[2]); });
  const out = [];
  let segments = 0, deepest = 2.05;
  for (let k = 0; k < SEG; k++) {
    const j = (k + 1) % SEG;
    if (h[k] === null || h[j] === null || Math.min(h[k], h[j]) > 2.044) continue;
    segments++;
    const y0 = Math.min(h[k], 2.05) - 0.012, y1 = Math.min(h[j], 2.05) - 0.012, top = 2.0515;
    deepest = Math.min(deepest, y0, y1);
    const nk = at(k, 1, 0), nj = at(j, 1, 0);
    const rad = (p) => [p[0] - AXIS[0], 0, p[2] - AXIS[1]];
    const pts = [at(k, COLLAR, y0), at(j, COLLAR, y1), at(j, COLLAR, top), at(k, COLLAR, top)];
    const ns = [nk, nj, nj, nk].map(rad);
    out.push(Object.assign(addFace(M, pts, ns[0], outerTpl, sels, ns), { surf: 'collar' }));
  }
  return { faces: out, segments, deepest };
}

// ребро: всё, что лежит в этих двух объёмах, убирается из обшивки View Gunner; изнутри его место занимает борт отделения
function trimRib(M) {
  const out = [];
  let n = 0;
  for (const f of M.faces) {
    if (!(!isProxy(f) && !isWater(f) && !isBone(f) && BODY.test(f.tex))) { out.push(f); continue; }
    let parts = [f];
    for (const s of [1, -1]) {
      const planes = [(q) => RIB.x[0] - q[0] * s, (q) => q[0] * s - RIB.x[1], ...box(RIB.y[0], RIB.y[1], RIB.z[0], RIB.z[1])];
      parts = parts.flatMap(q => subtract(M, q, planes, 'rib' + s));
    }
    if (parts.length !== 1 || parts[0] !== f) n++;
    out.push(...parts);
  }
  M.faces = out;
  return n;
}

// L — исходный LOD (имя); mesh меняется на месте. Возвращает сводку или null.
function apply(M, L) {
  const full = FULL.test(lodName(L)), far = /^res [2-6]$/.test(lodName(L));
  if (!full && !far) return null;
  const report = {};
  const eligible = (f) => !isProxy(f) && !isWater(f) && !isBone(f);
  // обшивка и шаблоны — до любых разрезов
  const skin = M.faces.filter(f => eligible(f) && BODY.test(f.tex)
    && verts(M, f).every(p => Math.hypot(p[0] - AXIS[0], p[2] - AXIS[1]) > 0.0) && verts(M, f).some(p => p[1] > 1.5 && p[1] < 2.06));
  const byArea = (list) => list.sort((a, b) => G.area(M, b) - G.area(M, a))[0];
  const innerTpl = byArea(M.faces.filter(f => eligible(f) && /lav_int_0/i.test(f.tex)));
  const outerTpl = byArea(M.faces.filter(f => /lavbody_[a-z]*_co/i.test(f.tex) && eligible(f)
    && verts(M, f).every(p => p[1] > 1.3 && p[1] < 2.06 && p[0] > 0.7)));
  // 1. интерьер под башней: куски, целиком лежащие в поперечном слое отделения
  const drop = new Set();
  let removed = 0;
  for (const isl of islands(M, M.faces.filter(f => eligible(f) && INTERIOR.test(f.tex)))) {
    const p = isl.flatMap(f => verts(M, f));
    const z = [Math.min(...p.map(q => q[2])), Math.max(...p.map(q => q[2]))];
    const y = [Math.min(...p.map(q => q[1])), Math.max(...p.map(q => q[1]))];
    const x = Math.max(...p.map(q => Math.abs(q[0])));
    if (z[0] >= SLAB[0] && z[1] <= SLAB[1] && y[0] > 0.7 && y[1] < 2.13 && x < 1.3) for (const f of isl) { drop.add(f); removed++; }
  }
  M.faces = M.faces.filter(f => !drop.has(f));
  report.removed = removed;
  if (!full) return report;                                             // в дальних видах обшивка и палуба остаются
  // обшивка и перегородки, выходящие за слой, режутся по объёму отделения
  const next = [];
  let cutRoom = 0;
  for (const f of M.faces) {
    if (!eligible(f) || !INTERIOR.test(f.tex) || !verts(M, f).every(p => Math.abs(p[0]) < 1.32 && p[1] > 0.7 && p[1] < 2.14)) { next.push(f); continue; }
    let parts = [f];
    ROOM.forEach((planes, i) => { parts = parts.flatMap(q => subtract(M, q, planes, 'box' + i)); });
    if (parts.length !== 1 || parts[0] !== f) cutRoom++;
    next.push(...parts);
  }
  M.faces = next;
  report.cutRoom = cutRoom;
  // 2. круг под погон: палуба, воротник LAV-25, верх левого ската
  const cut = [];
  let cutDeck = 0;
  for (const f of M.faces) {
    const p = verts(M, f);
    if (!eligible(f) || p.some(q => q[1] > CUT_Y[1] + 1e-4) || p.every(q => q[1] < CUT_Y[0])) { cut.push(f); continue; }
    const parts = subtract(M, f, CYL, 'ring');
    if (parts.length !== 1 || parts[0] !== f) cutDeck++;
    cut.push(...parts);
  }
  M.faces = cut;
  report.cutDeck = cutDeck;
  // 3. подрезка ребра (до своих стенок: они на том же x)
  if (lodName(L) === 'View Gunner') report.rib = trimRib(M);
  // 4. отделение и воротник
  const sels = ['zbytek'].filter(n => M.selNames.includes(n));
  const paint = ['zbytek', 'camo1'].filter(n => M.selNames.includes(n));
  if (!innerTpl) throw new Error(lodName(L) + ': нет грани обшивки lav_int_0 для шаблона');
  const inside = room(M, innerTpl, sels);
  M.faces.push(...inside);
  report.room = inside.length;
  if (!outerTpl) throw new Error(lodName(L) + ': нет грани краски на левом скате для шаблона');
  const c = collar(M, skin, outerTpl, paint);
  const rim = shaft(M, innerTpl, sels);
  M.faces.push(...rim);
  report.shaft = rim.length;
  M.faces.push(...c.faces);
  report.collar = `${c.segments} из ${SEG}, низ ${c.deepest.toFixed(3)}`;
  return report;
}

module.exports = { apply, AXIS, R, COLLAR, SECTION };
