// Этап 5: боеукладка (14 выстрелов в трёх открытых стеллажах) и прокси наводчика и заряжающего на своих костях.
// Кладётся поверх модели с краской этапа 4 (только res 1; остальные LOD — этап 6). Прежние грани не меняются.
//   node ammo_build.js dump  <модель этапа 4.p3d> <выход own.json>                       тела для развёртки (stage4_unwrap.py)
//   node ammo_build.js build <модель этапа 4.p3d> <донор.p3d> <own_uv.json> <axes.json> <выход.p3d>
// Выстрел: гильза — по RHS rhs_casing_105mm_m14b1.p3d (длина 0,345, ⌀0,098, закраина ⌀0,105), снаряд выступает на 0,42
// (настоящий M1: 0,79 целиком при гильзе 0,37). Координаты: X влево, Y вверх от земли, Z вперёд.
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { misplaced } = require('../../../../_kit/lib/face_order.js');
const S = require('../../../avenger/src/tools/solids.js');
const C = require('./common.js');
const { faceData } = require('./paint_parts.js');
const { ORDER, OWN, DONOR_KEY } = require('./paint_build.js');

const SPEC = { sel: 'camo_hk_ammo', tex: 'ach_hmmwv\\data\\ach_hmmwv_hk_ammo_wdl_co.paa', mat: 'ach_hmmwv\\data\\ach_hmmwv_hk_ammo.rvmat' };
const BONE = 'ach_ammo';                                    // выделение, не кость: стеллажи неподвижны
const ROUND = { length: 0.765, r: 0.0525 };

// ---------- тела ----------
const parts = [];                                           // { cls, polys }
const put = (cls, polys) => parts.push({ cls, polys });
const box = (x0, x1, y0, y1, z0, z1, c = 0.004) => S.box(Math.min(x0, x1), Math.max(x0, x1), Math.min(y0, y1), Math.max(y0, y1), Math.min(z0, z1), Math.max(z0, z1),
  Math.min(c, Math.abs(x1 - x0) / 3, Math.abs(y1 - y0) / 3, Math.abs(z1 - z0) / 3));

// тело вращения: профиль [[вдоль оси, радиус]...]; at — донце, d — куда смотрит нос (единичный, по оси X или Z)
function lathe(profile, at, d, n = 14) {
  const u = [0, 1, 0], w = S.cross(d, u);
  const pt = (s, r, k) => { const a = 2 * Math.PI * (k + 0.5) / n; return [0, 1, 2].map(i => at[i] + d[i] * s + (u[i] * Math.cos(a) + w[i] * Math.sin(a)) * r); };
  const dir = (k, ns, nr) => { const a = 2 * Math.PI * (k + 0.5) / n; return S.unit([0, 1, 2].map(i => d[i] * ns + (u[i] * Math.cos(a) + w[i] * Math.sin(a)) * nr)); };
  const polys = [], N = profile.map((_, i) => i + 1 < profile.length ? S.unit([-(profile[i + 1][1] - profile[i][1]), profile[i + 1][0] - profile[i][0], 0]) : null);
  const smooth = (i, j) => (N[j] && N[i] && N[i][0] * N[j][0] + N[i][1] * N[j][1] > 0.75 ? N[j] : N[i]);          // гладко, кроме резких переломов
  for (let i = 0; i + 1 < profile.length; i++) {
    const [a, b] = [profile[i], profile[i + 1]];
    const na = i ? smooth(i, i - 1) : N[i], nb = N[i + 1] ? smooth(i, i + 1) : N[i];
    const va = S.unit([na[0] + N[i][0], na[1] + N[i][1], 0]), vb = S.unit([nb[0] + N[i][0], nb[1] + N[i][1], 0]);
    for (let k = 0; k < n; k++) {
      const j = (k + 1) % n;
      polys.push({ p: [pt(a[0], a[1], k), pt(a[0], a[1], j), pt(b[0], b[1], j), pt(b[0], b[1], k)], out: dir(k + 0.5, N[i][0], N[i][1]),
        n: [dir(k, va[0], va[1]), dir(j, va[0], va[1]), dir(j, vb[0], vb[1]), dir(k, vb[0], vb[1])] });
    }
  }
  for (const [q, s] of [[profile[0], -1], [profile[profile.length - 1], 1]]) {
    const ring = Array.from({ length: n }, (_, k) => pt(q[0], q[1], k));
    for (let i = 1; i + 1 < n; i++) polys.push({ p: [ring[0], ring[i], ring[i + 1]], out: d.map(x => x * s) });
  }
  return polys;
}
const rounds = [];
function round(at, d) {
  rounds.push({ at, d });
  put('case', lathe([[0, 0.0510], [0.002, ROUND.r], [0.009, ROUND.r], [0.011, 0.0492], [0.345, 0.0488]], at, d));
  put('shell', lathe([[0.330, 0.0470], [0.352, 0.0470], [0.353, 0.0484], [0.366, 0.0484], [0.367, 0.0474], [0.530, 0.0474], [0.585, 0.0440], [0.640, 0.0365], [0.690, 0.0265], [0.700, 0.0240]], at, d));
  put('fuze', lathe([[0.692, 0.0235], [0.722, 0.0215], [0.726, 0.0175], [0.758, 0.0095], [0.765, 0.0060]], at, d));
}

// ===== передний стеллаж: поперёк кузова перед тумбой, на полу; 2 ряда по 3, носами влево =====
{
  const Y0 = 0.886, zs = [-1.240, -1.110, -0.980], ys = [0.975, 1.105], X = 0.3825;
  for (const y of ys) for (const z of zs) round([-X, y, z], [1, 0, 0]);
  for (const z of [-1.290, -0.930]) put('paint', box(-0.455, 0.455, Y0, Y0 + 0.030, z - 0.022, z + 0.022));       // полозья
  for (const x of [-0.215, 0.215]) {
    put('paint', box(x - 0.007, x + 0.007, Y0 + 0.022, 1.172, -1.314, -0.906, 0.003));                          // гребёнки, выстрелы проходят насквозь
    put('paint', box(x - 0.024, x + 0.024, 1.160, 1.172, -1.318, -0.902, 0.003));                               // прижимная планка
    put('paint', box(x - 0.018, x + 0.018, 1.040, 1.176, -0.906, -0.894, 0.003));                               // защёлка планки
  }
  put('paint', box(-0.415, -0.403, Y0 + 0.022, 1.160, -1.314, -0.906, 0.003));                                  // упор донцев
  put('paint', box(0.398, 0.410, Y0 + 0.022, 1.160, -1.314, -0.906, 0.003));                                    // щиток у взрывателей
  for (const z of [-1.306, -0.914]) put('paint', box(-0.410, 0.405, 1.128, 1.150, z - 0.007, z + 0.007, 0.003));  // продольные связи
}
// ===== стеллажи на колёсных арках: вдоль борта, 2 × 2, донцами назад — к заряжающему =====
for (const s of [1, -1]) {
  const Y0 = 1.216, xs = [0.812, 0.942], ys = [1.301, 1.431], Z = -1.648;
  for (const y of ys) for (const x of xs) round([s * x, y, Z], [0, 0, 1]);
  for (const x of [0.752, 1.002]) put('paint', box(s * (x - 0.018), s * (x + 0.018), Y0, Y0 + 0.022, -1.640, -0.872));
  for (const z of [-1.480, -1.050]) {
    put('paint', box(s * 0.737, s * 1.017, Y0 + 0.016, 1.497, z - 0.007, z + 0.007, 0.003));
    put('paint', box(s * 0.733, s * 1.021, 1.487, 1.499, z - 0.022, z + 0.022, 0.003));
    put('paint', box(s * 0.727, s * 0.739, 1.377, 1.503, z - 0.018, z + 0.018, 0.003));
  }
  put('paint', box(s * 0.737, s * 1.017, Y0 + 0.016, 1.487, -0.872, -0.860, 0.003));                            // щиток у взрывателей
  for (const x of xs) put('paint', box(s * (x - 0.014), s * (x + 0.014), Y0 + 0.016, 1.493, -1.660, -1.651, 0.003));   // откидные запоры донцев
  put('paint', box(s * 0.737, s * 1.017, 1.475, 1.495, -1.660, -1.644, 0.003));
  put('paint', box(s * 0.737, s * 1.017, Y0 + 0.010, Y0 + 0.030, -1.660, -1.644, 0.003));
  for (const x of [0.743, 1.011]) put('paint', box(s * (x - 0.006), s * (x + 0.006), 1.467, 1.487, -1.650, -0.866, 0.003));
}

// ---------- в сетку ----------
function add(mesh, sign) {
  C.ensureSel(mesh, BONE); C.ensureSel(mesh, SPEC.sel);
  const paint = { tex: SPEC.tex, mat: SPEC.mat, flags: 0, uv: [0, 0] };
  return parts.map(p => C.solid(mesh, p.polys, paint, [BONE, SPEC.sel, 'zbytek'], new Map(), sign).faces);
}
// прокси экипажа: начало, +2 вверх, короткий катет 1 «назад от лица» (как у RHS cargo01.001)
function proxy(mesh, name, at, yaw, bone) {
  const o = C.toM(at), a = yaw * Math.PI / 180, sel = 'proxy:' + name;
  if (mesh.selNames.includes(sel)) throw new Error('прокси уже есть: ' + name);
  C.ensureSel(mesh, sel); C.ensureSel(mesh, bone);
  const pts = [o, [o[0], o[1] + 2, o[2]], [o[0] - Math.sin(a), o[1], o[2] + Math.cos(a)]];
  const v = pts.map(p => ({ i: G.addPoint(mesh, p, { [sel]: 1, [bone]: 1 }), n: [0, 1, 0], uv: mesh.uvIds.map(() => [0, 0]), uvFace: [0, 0] }));
  return { v, tex: '', mat: '', flags: 0, sel: new Set([sel, bone]) };
}

if (require.main === module) {
  const [mode, IN, ...rest] = process.argv.slice(2);
  const model = M_.read(IN), li = model.lods.findIndex(l => l.name === 'res 1'), mesh = G.fromLod(model.lods[li]);
  const before = mesh.faces.length;
  if (mode === 'dump') {
    const faces = add(mesh, C.windingSign(model));
    fs.writeFileSync(rest[0], JSON.stringify({ rounds, bodies: faces.map((fs_, id) => {
      const pts = fs_.flatMap(f => f.v.map(c => C.toG(mesh.points[c.i].p)));
      const lim = (fn) => [0, 1, 2].map(k => fn(...pts.map(p => p[k])));
      return { id, bone: BONE, cls: parts[id].cls, lo: lim(Math.min), hi: lim(Math.max), faces: fs_.map(f => faceData(mesh, f)) };
    }) }));
    console.log('боеукладка: выстрелов', rounds.length, ', тел', faces.length, ', граней', faces.flat().length);
  } else if (mode === 'build') {
    const [DONOR, UV, AXES, OUT] = rest;
    const layout = JSON.parse(fs.readFileSync(UV, 'utf8')), A = JSON.parse(fs.readFileSync(AXES, 'utf8'));
    const faces = add(mesh, C.windingSign(model));
    if (layout.bodies.length !== faces.length) throw new Error('развёртка от другой боеукладки: пересобрать');
    faces.forEach((fs_, id) => fs_.forEach((f, i) => f.v.forEach((c, j) => {
      if (layout.bodies[id].uv[i].length !== f.v.length) throw new Error(`тело ${id}, грань ${i}: другое число вершин`);
      const uv = [layout.bodies[id].uv[i][j][0], 1 - layout.bodies[id].uv[i][j][1]];
      c.uvFace = uv.slice(); c.uv = mesh.uvIds.map(() => uv.slice());
    })));
    let at = -1;                                             // сразу за своими деталями этапа 4: место краски кузова в порядке RHS
    mesh.faces.forEach((f, i) => { if (f.tex === OWN.tex) at = i; });
    if (at < 0) throw new Error('в модели нет краски этапа 4');
    mesh.faces.splice(at + 1, 0, ...faces.flat());
    let last = -1;                                           // рядом с прокси экипажа RHS: порядок секций не меняется
    mesh.faces.forEach((f, i) => { if (f.sel.has('proxy:cargo01.001')) last = i; });
    if (last < 0) throw new Error('нет прокси командира RHS');
    mesh.faces.splice(last + 1, 0, ...Object.entries(A.crew).filter(([, c]) => c.bench).map(([who, c]) => proxy(mesh, c.proxy, c.bench, c.bench_yaw, 'crew_' + who)));
    model.lods[li] = G.toLod(mesh, () => true);
    fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
    M_.write(model, OUT);
    const order = { ...ORDER, alias: { ...ORDER.alias, 'ach_hmmwv_hk_ammo_wdl_co.paa|ach_hmmwv_hk_ammo.rvmat': DONOR_KEY } };
    const ref = M_.read(DONOR).lods.find(l => l.name === 'res 1');
    console.log(`res 1: ${before} -> ${model.lods[li].faces.length} граней; порядок материалов против донора: ${misplaced(model.lods[li], ref, order) || 'без нарушений'}`);
  } else throw new Error('node ammo_build.js dump|build ...');
}
module.exports = { SPEC, BONE, ROUND };
