// Салон MGS из LOD'а модели RHS M1126: отбор граней внутри корпуса BA, опущенный задний потолок,
// без десантных скамей, с боеукладкой 105 мм и постом наводчика (копия поста командира).
// Решения пользователя 2026-11-30: 1а боеукладка вместо скамей, 3а пост наводчика.
'use strict';
const fs = require('fs'), path = require('path');
const C = require('./mgs_common.js');
const { E, toBA, squashModel } = C;

// выделения RHS, которые в салон не идут: колёса, свет, CROWS, решётки, крышки люков
const SKIP = /^(proxy:|camo_[34]$|camo_(acc|duke|fc|wc)|wheel|light|otocvez|otochlaven|obsturret|obsgun|hatch|callsign|dec_|spz|vis_optic_(crows|comperiscope)|antenna|zasleh|usti|nabojnice|magazine|ammo|feedtray|recoil|ramp_hide|.*mirror)/i;
// общие с наружной обшивкой текстуры (camo_1 / camo_2): такая грань идёт в салон, только если она внутри корпуса BA
const SHARED = /rhsusf_m1126_(hull|parts)_co/i;
// анимированные выделения салона (кости model.cfg)
const ANIMATED = /^(drivewheel|mph|rpm|prop_\d|dve_transform|bft_map_rot|vis_optic_driver\d|vis_optic_dvea)$/i;
const INSIDE_GAP = 0.025;
const HATCH = [{ x: -0.67, z: -0.76 }, { x: 0.67, z: -0.76 }];          // люки командира и наводчика (BA)
const HATCH_R = 0.30;
// объёмы в координатах BA [мин, макс]: убираемые скамьи и место под боеукладку; пост командира
const BENCH = [[0.30, 0.80, -3.05], [0.92, 1.24, -1.15]];
const RACK = { x: [0.50, 0.93], y: [0.80, 1.55], z: [-2.65, -1.55] };
const STATION = [[-0.88, 1.20, -0.50], [-0.22, 1.80, -0.02]];
const within = (p, [a, b]) => p.every((x, k) => x >= a[k] && x <= b[k]);

function hullTester(gap = INSIDE_GAP) {
  const tris = [];
  for (const o of C.loadObj(path.join(C.SRC, 'source/obj/hull.obj'))) {
    if (o.lod !== '01' || !/^(Chassis|BaseArmor)$/.test(o.mesh) || /^[LR]R?\d{3}/.test(o.bone)) continue;
    for (const f of o.faces) for (let k = 1; k + 1 < f.p.length; k++) tris.push([f.p[0], f.p[k], f.p[k + 1]]);
  }
  const CELL = 0.1;
  const grid = (a, b) => {
    const g = new Map();
    for (const t of tris) {
      const lo = [a, b].map(k => Math.floor(Math.min(t[0][k], t[1][k], t[2][k]) / CELL));
      const hi = [a, b].map(k => Math.floor(Math.max(t[0][k], t[1][k], t[2][k]) / CELL));
      for (let i = lo[0]; i <= hi[0]; i++) for (let j = lo[1]; j <= hi[1]; j++) {
        const key = i + ',' + j;
        (g.get(key) || g.set(key, []).get(key)).push(t);
      }
    }
    return g;
  };
  const gy = grid(0, 2), gx = grid(1, 2);
  const hits = (g, a, b, axis, p, dir) => (g.get(Math.floor(p[a] / CELL) + ',' + Math.floor(p[b] / CELL)) || []).some(([A, B, D]) => {
    const d = (B[b] - D[b]) * (A[a] - D[a]) + (D[a] - B[a]) * (A[b] - D[b]);
    if (Math.abs(d) < 1e-12) return false;
    const u = ((B[b] - D[b]) * (p[a] - D[a]) + (D[a] - B[a]) * (p[b] - D[b])) / d;
    const w = ((D[b] - A[b]) * (p[a] - D[a]) + (A[a] - D[a]) * (p[b] - D[b])) / d;
    if (u < 0 || w < 0 || u + w > 1) return false;
    return (u * A[axis] + w * B[axis] + (1 - u - w) * D[axis] - p[axis]) * dir > gap;
  });
  return (p) => hits(gy, 0, 2, 1, p, 1) && hits(gx, 1, 2, 0, p, 1) && hits(gx, 1, 2, 0, p, -1);
}

let tester;
const cache = new Map();
// Грани салона из LOD'а RHS (имя LOD) в координатах модели: [{ p, n, uv, tex, mat, sels }]
function interior(rhs, lodName) {
  if (cache.has(lodName)) return cache.get(lodName);
  tester = tester || hullTester();
  const L = rhs.lods.find(l => l.name === lodName);
  const skip = new Uint8Array(L.faces.length), anim = new Array(L.faces.length);
  for (const s of E.selections(L)) {
    if (SKIP.test(s.name)) for (const f of s.faces) skip[f] = 1;
    if (ANIMATED.test(s.name)) for (const f of s.faces) (anim[f] = anim[f] || []).push(s.name.toLowerCase());
  }
  const faces = [], stat = { kept: 0, skipped: 0, outside: 0, hatch: 0, bench: 0, station: 0 };
  L.faces.forEach((f, i) => {
    if (skip[i] || !f.tex) { stat.skipped++; return; }
    const vs = f.v.slice(0, f.n);
    const raw = vs.map(v => E.pt(L, v[0]));
    const pre = [0, 1, 2].map(k => raw.reduce((s, p) => s + toBA(p)[k], 0) / raw.length);   // центр до опускания
    const p = raw.map(squashModel);
    const c = [0, 1, 2].map(k => p.reduce((s, q) => s + toBA(q)[k], 0) / p.length);
    if (Math.abs(c[0]) > 1.22 || c[1] > 2.13 || c[1] < 0.62) { stat.outside++; return; }
    // выше 1,75 м проверяется любая грань: колпаки перископов RHS иначе торчат из крыши MGS
    if ((SHARED.test(f.tex) || c[1] > 1.75) && !tester(c)) { stat.outside++; return; }
    if (c[1] > 1.78 && HATCH.some(h => Math.hypot(c[0] - h.x, c[2] - h.z) < HATCH_R)) { stat.hatch++; return; }
    const mirrored = [Math.abs(pre[0]), pre[1], pre[2]];
    const bench = within(mirrored, BENCH);
    const rack = within(mirrored, [[RACK.x[0], RACK.y[0], RACK.z[0]], [RACK.x[1] + 0.1, RACK.y[1], RACK.z[1]]]);
    if (bench || rack) { stat.bench++; return; }
    const face = { p, n: vs.map(v => [0, 1, 2].map(k => L.normals[v[1] * 3 + k])), uv: vs.map(v => [v[2], v[3]]),
      tex: f.tex, mat: f.mat, sels: anim[i] || [] };
    faces.push(face);
    stat.kept++;
    if (within(pre, STATION) && !anim[i]) {                  // пост наводчика: зеркальная копия по X, обход обратный
      const idx = [...face.p.keys()].reverse();
      faces.push({ p: idx.map(k => [-face.p[k][0], face.p[k][1], face.p[k][2]]),
        n: idx.map(k => [-face.n[k][0], face.n[k][1], face.n[k][2]]), uv: idx.map(k => face.uv[k]), tex: f.tex, mat: f.mat, sels: [] });
      stat.station++;
    }
  });
  const res = { faces, stat };
  cache.set(lodName, res);
  return res;
}

// боеукладка: по 6 выстрелов 105 мм с каждого борта в стойке (координаты модели из BA)
const RACK_MAT = 'ACH_Stryker\\data\\ach_st_rack.rvmat';
const RACK_TEX = {
  frame: '#(argb,8,8,3)color(0.16,0.18,0.14,1,CO)',
  brass: '#(argb,8,8,3)color(0.42,0.30,0.09,1,CO)',
  shot: '#(argb,8,8,3)color(0.05,0.055,0.05,1,CO)',
};
function racks(L, seg = 10) {
  const zBA = { case0: -2.58, case1: -1.98, tip: -1.62 };      // дно гильзы, начало снаряда, носик (координаты BA)
  const z = (v) => C.fromBA([0, 0, v])[2];
  for (const side of [1, -1]) {
    for (const col of [0.62, 0.79]) for (const row of [0.94, 1.12, 1.30]) {
      const y = row - C.SHIFT.y;
      C.addTubeZ(L, side * col, y, z(zBA.case0), 0.068, z(zBA.case0 + 0.025), 0.068, seg, RACK_TEX.brass, RACK_MAT, ['interior_rack']);
      C.addTubeZ(L, side * col, y, z(zBA.case0 + 0.025), 0.062, z(zBA.case1), 0.057, seg, RACK_TEX.brass, RACK_MAT, ['interior_rack']);
      C.addTubeZ(L, side * col, y, z(zBA.case1), 0.050, z(zBA.tip), 0.012, seg, RACK_TEX.shot, RACK_MAT, ['interior_rack']);
    }
    const xr = [side * 0.53, side * 0.89].sort((a, b) => a - b);
    const bar = (y0, y1, z0, z1, x0 = xr[0], x1 = xr[1]) =>
      C.addBox(L, [x0, y0 - C.SHIFT.y, Math.min(z(z0), z(z1))], [x1, y1 - C.SHIFT.y, Math.max(z(z0), z(z1))], RACK_TEX.frame, RACK_MAT, ['interior_rack']);
    for (const zz of [-2.45, -2.05]) {                       // две поперечные рамы
      for (const yy of [0.85, 1.025, 1.205, 1.385]) bar(yy, yy + 0.015, zz, zz + 0.03);
      for (const x of [0.53, 0.70, 0.875]) { const [a, b] = [side * x, side * (x + 0.015)].sort((p, q) => p - q); bar(0.85, 1.40, zz, zz + 0.03, a, b); }
    }
    bar(0.80, 0.85, -2.65, -1.55);                           // основание стойки
  }
}

module.exports = { interior, racks, RACK_MAT, HATCH, hullTester };
