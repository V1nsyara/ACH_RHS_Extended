// Этап 1: корпус M1128 из модели RHS M1126 — убрать CROWS и лишнее, опустить заднюю крышу, вырезать погон.
// node hull_build.js <MLOD RHS rhsusf_m1126_m2.p3d (Dep3d)> <выход.p3d>
// Система MLOD RHS: X влево, Y вверх от земли, нос в -Z. «Вперёд» ниже — zf = -z.
'use strict';
const path = require('path'), fs = require('fs');
const M_ = require('../../../ACH_Typhoon/src/tools/mlod.js');
const G = require('./mlod_mesh.js');

const [IN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node hull_build.js <rhs.p3d> <out.p3d>');

// ---------- замеры этапа 0 (MEASURE.md) ----------
const ZF0 = 0.26;                         // назад от этого zf крыша опускается
const A = 1.825, B = 2.055, D = B - A;    // вырезаемая полоса бортов и величина опускания (0,23 м)
const LIM = 1.84;                         // всё, что ниже, остаётся на месте
const PLATFORM = { over: 2.14, to: 2.104 };   // возвышение командира M1126 заподлицо с крышей
const RISER = { from: 0.15, above: 1.955, below: 2.12, outer: 2.104, inner: 2.06 };   // до переноса вниз
const RING = { x: -0.005, z: 0.866, hole: 0.98, out: 1.025, top: 1.89, from: 1.78, seg: 48 };
const MASS = 18700;
const RAIL = 2.15;
const POST = { x: [0.84, 0.97], zf: [-0.22, -0.02] };   // стойка на крыше слева (этап 2)
const HIGH = 2.25;                        // выше этого в зоне переделки остались только части CROWS и поста командира
const WALL = { from: -3.15, slope: 0.17 };  // кормовая стенка наклонная: перенесённое вниз сдвигается вперёд
// полуширина корпуса по высоте (наклонный борт RHS): после опускания x сдвигается к новой линии борта
const w = (y) => 1.35 - 0.184 * (y - 1.22);
const kx = (from, to) => w(to) / w(from);
const rear = (p) => -p[2] < ZF0 + 1e-4;
const T = (p) => {                        // разрез: полоса A..B схлопывается в A, всё выше едет вниз
  const [x, y, z] = p;
  if (y <= A) return p;
  const ny = y < B ? A : y - D;
  return [x * kx(y, ny), ny, z];
};

const DEL_SEL = /^(otocvez|otochlaven|recoil|muzzleflash|smokeshell\d+|vis_optic_(d_)?crows.*|vis_optic_(d_)?comperiscope\d|hatch_commander|hatch_front|acc_duke|camo_duke|camo_4|acc_storm|crows_dir|crows_rhs|maingun|magazine|view_crows.*)$/i;
const RIGID_SEL = /^(antenna_\d|antenna_\d_\d|hatch_left|hatch_right|acc_storagebar|acc_fcans|acc_wcans)$/i;
// 2026-12-02: + dve (монитор DVE водителя, прокси rhsusf_dve в View Pilot; без него на месте монитора чёрный прямоугольник)
const KEEP_PROXY = /driver|wheel|volumelight|flag|rhsusf_dve/i;
const SKIN_TEX = /rhsusf_m1126_(hull|slat)_co/i;
const OUTSIDE = 1.2;                      // |x| дальше этого — снаружи борта
const CUPOLA = { x: -0.47, z: 0.58, r: 0.55 };   // пояс перископов командирского люка M1126
const circ = (p) => Math.hypot(p[0] - RING.x, p[2] - RING.z);

const stats = {};
const note = (lod, k, n = 1) => { (stats[lod] = stats[lod] || {})[k] = (stats[lod][k] || 0) + n; };
const proxyName = (f) => [...f.sel].find(n => n.startsWith('proxy:'));
const ptsIn = (M, f, re) => f.v.every(c => Object.keys(M.points[c.i].w).some(n => re.test(n)));
const yb = (M, fs_, k) => { let a = 1e9, b = -1e9; for (const f of fs_) for (const c of f.v) { const v = M.points[c.i].p[k]; a = Math.min(a, v); b = Math.max(b, v); } return [a, b]; };

// связные куски по совпадающим координатам
function islands(M, faces) {
  const parent = new Map();
  const find = (a) => { while (parent.get(a) !== a) { parent.set(a, parent.get(parent.get(a))); a = parent.get(a); } return a; };
  const keyOf = (i) => M.points[i].p.map(x => Math.round(x * 1e4)).join(',');
  for (const f of faces) {
    const ks = f.v.map(c => keyOf(c.i));
    for (const k of ks) if (!parent.has(k)) parent.set(k, k);
    for (const k of ks.slice(1)) parent.set(find(k), find(ks[0]));
  }
  const out = new Map();
  for (const f of faces) { const r = find(keyOf(f.v[0].i)); (out.get(r) || out.set(r, []).get(r)).push(f); }
  return [...out.values()];
}

function movePoints(M, faces, fn) {
  const ids = new Set(faces.flatMap(f => f.v.map(c => c.i)));
  for (const i of ids) M.points[i].p = fn(M.points[i].p);
}
// жёсткий перенос куска вниз на D; борт: сдвиг по x по центру куска
function rigid(M, faces) {
  const [y0, y1] = yb(M, faces, 1), c = (y0 + y1) / 2;
  const k = kx(c, c - D);
  const dz = -yb(M, faces, 2)[0] <= WALL.from ? -WALL.slope * D : 0;
  movePoints(M, faces, p => [p[0] * k, p[1] - D, p[2] + dz]);
}
// комплектации и подвижные детали переносятся целиком по своей группе выделений, иначе части разъезжаются
function rigidGroups(M, faces, name) {
  const groups = new Map();
  for (const f of faces) {
    const key = Object.keys(M.points[f.v[0].i].w).find(n => RIGID_SEL.test(n)).replace(/(antenna_\d)_\d$/, '$1').toLowerCase();
    (groups.get(key) || groups.set(key, []).get(key)).push(f);
  }
  for (const g of groups.values())
    if (-yb(M, g, 2)[1] < ZF0 && yb(M, g, 1)[1] > LIM) { rigid(M, g); note(name, 'перенесено по костям', g.length); }
}

// классификация кусков: delete | keep | rigid | cut | split
function classify(M, isl) {
  const [y0, y1] = yb(M, isl, 1), [z0, z1] = yb(M, isl, 2), [x0, x1] = yb(M, isl, 0);
  const zfMin = -z1, zfMax = -z0;
  const skin = isl.filter(f => SKIN_TEX.test(f.tex)).length > isl.length / 2;
  // стойка у погона слева: стоит на пути ствола, кормы башни и купола командира
  if (x0 > POST.x[0] && x1 < POST.x[1] && -z1 > POST.zf[0] && -z0 < POST.zf[1] && y1 > 2.15) return 'delete';
  // мелочь на крыше в круге погона
  if (!skin && y0 >= 2.0 && zfMin < ZF0 && isl.some(f => f.v.some(c => circ(M.points[c.i].p) < RING.out + 0.03))) return 'delete';
  if (!skin && y0 >= HIGH && zfMin < ZF0 && zfMax > -2.0) return 'delete';
  if (zfMin >= ZF0 || y1 <= LIM) return 'keep';
  // навешенное снаружи на борт (корзины) переносится целиком, даже если длинное
  if (!skin && (x0 > OUTSIDE || x1 < -OUTSIDE) && y0 >= 1.55 && zfMax < ZF0) return 'rigid';
  const big = zfMax - zfMin > 1.0 || (x1 - x0 > 1.0 && zfMax - zfMin > 0.5) || isl.length > 600;
  const low = y0 < 1.55 || (skin && y0 < 2.0);
  if (zfMax > ZF0 + 0.005) {
    if (big || (skin && y0 < 2.0)) return 'split';
    if (-(z0 + z1) / 2 >= ZF0) return 'keep';
  }
  return low ? 'cut' : 'rigid';
}

// ---------- видимые LOD'ы ----------
function visual(L, name) {
  const M = G.fromLod(L);
  const n0 = M.faces.length;
  M.faces = M.faces.filter(f => {
    const proxy = proxyName(f);
    if (proxy) return KEEP_PROXY.test(proxy);
    return !(ptsIn(M, f, DEL_SEL) || /galix/i.test(f.tex) || [...f.sel].some(n => /^(camo_4|camo_duke)$/i.test(n)));
  });
  note(name, 'удалено по костям', n0 - M.faces.length);
  // возвышение командира
  for (const f of M.faces) if (SKIN_TEX.test(f.tex)) for (const c of f.v) {
    const q = M.points[c.i];
    if (rear(q.p) && q.p[1] > PLATFORM.over) q.p = [q.p[0], PLATFORM.to, q.p[2]];
  }
  const proxies = M.faces.filter(proxyName);
  let rest = M.faces.filter(f => !proxyName(f));
  const done = [];
  const rig = rest.filter(f => ptsIn(M, f, RIGID_SEL));
  const rigSet = new Set(rig);
  rest = rest.filter(f => !rigSet.has(f));
  rigidGroups(M, rig, name);
  done.push(...rig);
  const cut = [], seams = [];
  for (const isl of islands(M, rest)) {
    const kind = classify(M, isl);
    note(name, kind, isl.length);
    if (kind === 'delete') continue;
    if (kind === 'keep') { done.push(...isl); continue; }
    if (kind === 'rigid') { rigid(M, isl); done.push(...isl); continue; }
    // сначала разрезы по высоте (и спереди тоже, чтобы рёбра шва совпали), потом по zf
    let parts = isl;
    for (const [id, y] of [['ya', A], ['yb', B]]) parts = parts.flatMap(f => G.splitFace(M, f, p => p[1] - y, id).filter(Boolean));
    if (kind === 'cut') { cut.push(...parts); continue; }
    for (const f of parts) {
      const [back, front] = splitZ(M, f);          // back: zf < ZF0
      if (front) done.push(front);
      if (!back) continue;
      if (front) {
        // рёбра разреза: у задней части подмена точек на плоскости копиями, спереди — исходные
        const onPlane = (c) => Math.abs(M.points[c.i].p[2] + ZF0) < 1e-4;
        back.v = back.v.map(c => (onPlane(c) ? { ...c, i: M.rearCopy.get(c.i) ?? M.rearCopy.set(c.i, G.clonePoint(M, c.i)).get(c.i), front: c.i } : c));
        for (let k = 0; k < back.v.length; k++) {
          const a = back.v[k], b = back.v[(k + 1) % back.v.length];
          if (a.front !== undefined && b.front !== undefined) seams.push({ a, b, src: back });
        }
      }
      cut.push(back);
    }
  }
  flattenRiser(M, cut);
  movePoints(M, cut, T);
  const seamFaces = [];
  for (const { a, b, src } of seams) {
    const quad = seamFace(M, a, b, src);
    if (quad) seamFaces.push(quad);
  }
  note(name, 'граней шва', seamFaces.length);
  // схлопнутые в плоскость A грани, смотрящие вверх, лежат под потолком и никому не видны, а с нижними гранями совпадают
  const buried = (f) => f.v.every(c => Math.abs(M.points[c.i].p[1] - A) < 1e-4) && -f.v.reduce((t, c) => t + c.n[1], 0) / f.v.length > 0.5
    && !f.v.every(c => circ(M.points[c.i].p) < RING.out);
  const flat = cut.filter(buried);
  note(name, 'скрытых под потолком', flat.length);
  const hidden = new Set(flat);
  M.faces = [...done, ...cut.filter(f => !hidden.has(f)), ...seamFaces].filter(f => G.area(M, f) > 1e-8);
  const paint = paintSource(M);
  cutRing(M, name);
  cleanRing(M, name);
  if (paint) collar(M, paint);
  M.faces.push(...proxies);
  return G.toLod(M);
}
// подъём крыши RHS за палубой (zf RISER..ZF0) выравнивается до высоты крыши, иначе после разреза остаётся канавка 5 см
function flattenRiser(M, cut) {
  const score = new Map();                       // наружная обшивка смотрит вверх или вперёд (нормали MLOD внутрь)
  for (const f of cut) {
    if (!SKIN_TEX.test(f.tex)) continue;
    for (const c of f.v) {
      const [x, y, z] = M.points[c.i].p;
      if (-z < RISER.from || -z > ZF0 + 1e-4 || y < RISER.above || y > RISER.below || Math.abs(x) > 1.25) continue;
      score.set(c.i, (score.get(c.i) || 0) - c.n[1] + c.n[2]);
    }
  }
  for (const [i, s] of score) { const [x, , z] = M.points[i].p; M.points[i].p = [x, s > 0 ? RISER.outer : RISER.inner, z]; }
}
function splitZ(M, f) {
  M.rearCopy = M.rearCopy || new Map();
  const [a, b] = G.splitFace(M, f, p => -p[2] - ZF0, 'z');
  return [a, b];
}
// стенка шва: от исходного ребра (передняя часть) к перенесённому; UV — развёртка грани-источника «за ребро»
function seamFace(M, a, b, src) {
  const fa = M.points[a.front].p, fb = M.points[b.front].p, ra = M.points[a.i].p, rb = M.points[b.i].p;
  const moved = Math.max(Math.hypot(...G.sub(fa, ra)), Math.hypot(...G.sub(fb, rb)));
  if (moved < 1e-3) return null;
  const ids = [a.front, b.front, b.i, a.i];
  const pts = ids.map(i => M.points[i].p);
  const n = G.cross(G.sub(pts[1], pts[0]), G.sub(pts[3], pts[0]));
  const n2 = G.cross(G.sub(pts[2], pts[1]), G.sub(pts[3], pts[1]));
  let nn = n.map((x, k) => x + n2[k]);
  const l = Math.hypot(...nn);
  if (l < 1e-7) return null;
  nn = nn.map(x => x / l);                                       // нормаль MLOD = крест обхода
  const uvAt = uvMapper(M, src);
  const v = [
    { i: ids[0], c: a, p: fa }, { i: ids[1], c: b, p: fb }, { i: ids[2], c: b, p: rb }, { i: ids[3], c: a, p: ra },
  ].map((q, k) => {
    const drop = k < 2 ? 0 : Math.hypot(...G.sub(q.p, M.points[q.c.front].p));
    const off = uvAt(drop);
    return { i: q.i, n: nn, uv: q.c.uv.map((u, s) => [u[0] + off[s][0], u[1] + off[s][1]]), uvFace: [q.c.uvFace[0] + off[0][0], q.c.uvFace[1] + off[0][1]] };
  });
  const uniq = v.filter((c, k) => v.findIndex(d => Math.hypot(...G.sub(M.points[c.i].p, M.points[d.i].p)) < 1e-5) === k);
  if (uniq.length < 3) return null;
  M.sharp.add(G.edgeKey(ids[0], ids[1]));
  return { v: uniq, tex: src.tex, mat: src.mat, flags: src.flags, sel: new Set(src.sel) };
}
// смещение UV на метр поперёк ребра: берём масштаб развёртки грани-источника
function uvMapper(M, f) {
  const c = f.v;
  const sets = c[0].uv.map((_, s) => {
    let duv = 0, d3 = 0;
    for (let k = 0; k < c.length; k++) {
      const n = (k + 1) % c.length;
      d3 += Math.hypot(...G.sub(M.points[c[k].i].p, M.points[c[n].i].p));
      duv += Math.hypot(c[k].uv[s][0] - c[n].uv[s][0], c[k].uv[s][1] - c[n].uv[s][1]);
    }
    return d3 > 1e-6 ? duv / d3 : 0;
  });
  return (m) => sets.map(k => [0, k * m]);
}

// грань крыши с самой большой площадью: её краска и масштаб развёртки идут на кольцо погона
function paintSource(M) {
  let best = null, bestA = 0;
  for (const f of M.faces) {
    if (!SKIN_TEX.test(f.tex)) continue;
    const ys = f.v.map(c => M.points[c.i].p[1]);
    if (Math.min(...ys) < A || Math.max(...ys) > 1.95 || Math.max(...ys) - Math.min(...ys) > 0.01) continue;
    if (f.v.reduce((s, c) => s + c.n[1], 0) >= 0) continue;          // нормали MLOD внутрь: у верха крыши вниз
    const a = G.area(M, f);
    if (a > bestA) { bestA = a; best = f; }
  }
  if (!best) return null;
  const cu = best.v[0].uv.map((_, s) => [0, 1].map(k => best.v.reduce((t, c) => t + c.uv[s][k], 0) / best.v.length));
  const scale = uvMapper(M, best)(1).map(o => o[1]);
  return { tex: best.tex, mat: best.mat, sel: new Set([...best.sel]), cu, scale, face: [0, 1].map(k => best.v.reduce((t, c) => t + c.uvFace[k], 0) / best.v.length) };
}

// круглый вырез в крыше и потолке: всё выше RING.from внутри многоугольника
function cutRing(M, name) {
  const planes = Array.from({ length: RING.seg }, (_, i) => {
    const a = 2 * Math.PI * (i + 0.5) / RING.seg, nx = Math.cos(a), nz = Math.sin(a), r = RING.hole * Math.cos(Math.PI / RING.seg);
    return (p) => (p[0] - RING.x) * nx + (p[2] - RING.z) * nz - r;      // >0 снаружи
  });
  let cut = 0;
  const out = [];
  for (const f of M.faces) {
    const [y0] = yb(M, [f], 1), [x0, x1] = yb(M, [f], 0), [z0, z1] = yb(M, [f], 2);
    if (y0 < RING.from || x0 > RING.x + RING.hole || x1 < RING.x - RING.hole || z0 > RING.z + RING.hole || z1 < RING.z - RING.hole) { out.push(f); continue; }
    if (planes.every(d => f.v.every(c => d(M.points[c.i].p) <= 1e-5))) { cut++; continue; }
    let inside = f;
    for (let k = 0; k < planes.length && inside; k++) {
      const [neg, pos] = G.splitFace(M, inside, planes[k], 'r' + k);
      if (pos && G.area(M, pos) > 1e-8 && pos.v.some(c => planes[k](M.points[c.i].p) > 1e-5)) out.push(pos);
      inside = neg;
    }
    if (inside) cut++;
  }
  M.faces = out;
  note(name, 'вырезано погоном', cut);
}

// остатки внутри погона: призмы командира и обрезки выше новой крыши
function cleanRing(M, name) {
  const dead = new Set();
  for (const isl of islands(M, M.faces)) {
    const [y0, y1] = yb(M, isl, 1);
    if (y0 < 1.6) continue;
    const inside = isl.every(f => f.v.every(c => circ(M.points[c.i].p) < RING.hole + 0.03));
    const [x0, x1] = yb(M, isl, 0), [z0, z1] = yb(M, isl, 2);
    const mid = circ([(x0 + x1) / 2, 0, (z0 + z1) / 2]) < RING.out;
    // мелочь выше новой крыши над погоном (в упрощённых LOD'ах выступает за вырез)
    const above = y0 >= 1.9 && mid && !isl.some(f => SKIN_TEX.test(f.tex));
    // всё, что висело на вырезанном потолке; перископы командира M1126 — по месту вокруг его люка
    const prism = isl.every(f => f.v.every(c => Math.hypot(M.points[c.i].p[0] - CUPOLA.x, M.points[c.i].p[2] - CUPOLA.z) < CUPOLA.r));
    if (above || (inside && (y1 > 1.85 || prism || (y0 >= 1.75 && isl.length <= 12)))) isl.forEach(f => dead.add(f));
  }
  M.faces = M.faces.filter(f => !dead.has(f));
  note(name, 'остатки в погоне', dead.size);
}

// кольцо погона: наружная стенка, верхняя полка и внутренняя обечайка до потолка
function collar(M, paint) {
  const N = RING.seg;
  const ring = (r, y) => Array.from({ length: N }, (_, i) => {
    const a = 2 * Math.PI * i / N;
    return G.addPoint(M, [RING.x + r * Math.cos(a), y, RING.z + r * Math.sin(a)], Object.fromEntries([...paint.sel].map(n => [n, 1])));
  });
  // [нижнее/первое кольцо, второе кольцо, направление наружу поверхности]
  const bands = [
    { r0: RING.out, y0: A + 0.02, r1: RING.out, y1: RING.top, out: (c, s) => [c, 0, s] },
    { r0: RING.out, y0: RING.top, r1: RING.hole, y1: RING.top, out: () => [0, 1, 0] },
    { r0: RING.hole, y0: RING.top, r1: RING.hole, y1: RING.from, out: (c, s) => [-c, 0, -s] },
  ];
  for (const b of bands) {
    const p0 = ring(b.r0, b.y0), p1 = ring(b.r1, b.y1);
    const width = Math.hypot(b.r1 - b.r0, b.y1 - b.y0);
    for (let i = 0; i < N; i++) {
      const j = (i + 1) % N;
      let q = [[p0[i], i, 0], [p0[j], i + 1, 0], [p1[j], i + 1, 1], [p1[i], i, 1]];
      const am = 2 * Math.PI * (i + 0.5) / N, out = b.out(Math.cos(am), Math.sin(am));
      const [P0, P1, , P3] = q.map(c => M.points[c[0]].p);
      let n = G.cross(G.sub(P1, P0), G.sub(P3, P0));
      if (n[0] * out[0] + n[1] * out[1] + n[2] * out[2] > 0) { q = q.reverse(); n = n.map(x => -x); }
      const l = Math.hypot(...n) || 1;
      const normalAt = (c) => {                                  // стенки гладкие, полка плоская
        if (out[1]) return [0, -1, 0];
        const a = 2 * Math.PI * c[1] / N, o = b.out(Math.cos(a), Math.sin(a));
        return o.map(x => -x);
      };
      const arc = 2 * Math.PI * RING.out / N;
      const v = q.map(c => {
        const du = (c[1] - i - 0.5) * arc, dv = (c[2] - 0.5) * width;
        const uv = paint.cu.map((u, s) => [u[0] + du * paint.scale[s], u[1] + dv * paint.scale[s]]);
        return { i: c[0], n: l > 0 ? normalAt(c) : n, uv, uvFace: [paint.face[0] + du * paint.scale[0], paint.face[1] + dv * paint.scale[0]] };
      });
      M.faces.push({ v, tex: paint.tex, mat: paint.mat, flags: 0, sel: new Set(paint.sel) });
    }
    for (let i = 0; i < N; i++) { const j = (i + 1) % N; M.sharp.add(G.edgeKey(p0[i], p0[j])); M.sharp.add(G.edgeKey(p1[i], p1[j])); }
  }
}

// ---------- тени: только удаление и перемещение точек (замкнутость сохраняется) ----------
function shadow(L, name) {
  const M = G.fromLod(L);
  const n0 = M.faces.length;
  M.faces = M.faces.filter(f => !ptsIn(M, f, DEL_SEL));
  note(name, 'удалено по костям', n0 - M.faces.length);
  const rig = M.faces.filter(f => ptsIn(M, f, RIGID_SEL));
  rigidGroups(M, rig, name);
  const out = [...rig];
  const rigSet = new Set(rig);
  for (const isl of islands(M, M.faces.filter(f => !rigSet.has(f)))) {
    const [y0, y1] = yb(M, isl, 1), [z0, z1] = yb(M, isl, 2), [x0, x1] = yb(M, isl, 0);
    // куски CROWS без своих выделений
    if (y0 > 2.3 && x0 > -0.95 && x1 < 0.1 && -z1 > -0.5 && -z0 < 1.35) { note(name, 'delete', isl.length); continue; }
    const kind = classify(M, isl);
    note(name, kind, isl.length);
    if (kind === 'delete') continue;
    if (kind === 'rigid') rigid(M, isl);
    if (kind === 'cut' || kind === 'split') movePoints(M, isl, p => (rear(p) ? T(p.map((x, k) => (k === 1 && x > PLATFORM.over ? PLATFORM.to : x))) : p));
    out.push(...isl);
  }
  M.faces = out;
  return G.toLod(M);
}

// ---------- тела и точки ----------
const GEO_DEL = /^(otocvez|otochlaven|maingun|magazine|crows_rhs|hit_gun|hit_turret|hit_lrf|hit_optic_crows.*|hit_optic_comperiscope.*|hatch_commander|hatch_front|cargoseat.*)$/i;
function geometry(L, name) {
  const M = G.fromLod(L);
  const comps = M.selNames.filter(n => /^component\d+$/i.test(n));
  const dropPts = new Set();
  let moved = 0, gone = 0;
  for (const c of comps) {
    const ids = M.points.map((q, i) => (q.w[c] ? i : -1)).filter(i => i >= 0);
    if (!ids.length) continue;
    const named = M.selNames.filter(n => !/^component\d+$|^proxy:/i.test(n) && ids.every(i => M.points[i].w[n]));
    if (named.some(n => GEO_DEL.test(n))) { ids.forEach(i => dropPts.add(i)); gone++; continue; }
    const ys = ids.map(i => M.points[i].p[1]), zs = ids.map(i => M.points[i].p[2]);
    const y0 = Math.min(...ys), y1 = Math.max(...ys), zfMin = -Math.max(...zs), zfMax = -Math.min(...zs);
    const centre = -zs.reduce((a, b) => a + b, 0) / zs.length;
    if (y1 <= LIM || zfMin >= ZF0 || (centre >= ZF0 && zfMax > 0.5)) continue;
    // тело поручней поста командира, выше новой крыши
    if (y0 >= RAIL && zfMax < 0.5 && zfMin > -2.0) { ids.forEach(i => dropPts.add(i)); gone++; continue; }
    if (zfMax <= ZF0 + 0.02 && y0 >= 1.55) { for (const i of ids) M.points[i].p = [M.points[i].p[0], M.points[i].p[1] - D, M.points[i].p[2]]; moved++; continue; }
    // тело пересекает полосу: всё выше новой границы прижимается к ней (у тел, не уходящих вперёд, — целиком)
    const top = y1 >= B ? y1 - D : A;
    for (const i of ids) {
      const p = M.points[i].p;
      if (p[1] > top && (zfMax <= 0.5 || rear(p))) M.points[i].p = [p[0] * (zfMax <= 0.5 ? kx(p[1], top) : 1), top, p[2]];
    }
    moved++;
  }
  M.faces = M.faces.filter(f => {
    const proxy = proxyName(f);
    if (proxy) return KEEP_PROXY.test(proxy);
    return !f.v.some(c => dropPts.has(c.i));
  });
  if (M.hasMass) {
    const used = new Set(M.faces.flatMap(f => f.v.map(c => c.i)));
    const before = M.points.reduce((s, q) => s + q.mass, 0);
    const kept = [...used].reduce((s, i) => s + M.points[i].mass, 0);
    for (const q of M.points) q.mass *= MASS / kept;
    console.log('%s: масса %d -> %d кг (после удаления тел было %d)', name, Math.round(before), MASS, Math.round(kept));
  }
  note(name, 'тел удалено', gone); note(name, 'тел изменено', moved);
  return G.toLod(M);
}
function pointLod(L, name) {
  const M = G.fromLod(L);
  const DROP = /^(otocvez|otochlaven|osaveze|osahlavne|usti hlavne|konec hlavne|nabojnice.*|ammo_belt_axis|recoil_axis|feedtray_cover_axis|view_crows.*|view_comperiscope.*|smoke\d.*|dep3d.*|cargoseat.*|gnrstick.*|hatch_commander_axis|hatch_front_axis|hit_gun|hit_turret|hit_optic_comperiscope.*|hit_optic_crows.*|hit_lrf)$/i;
  const drop = new Set();
  M.points.forEach((q, i) => { if (Object.keys(q.w).some(n => DROP.test(n))) drop.add(i); });
  let moved = 0;
  M.points.forEach((q, i) => {
    if (drop.has(i)) return;
    const [x, y, z] = q.p;
    if (rear(q.p) && y > 1.84) { q.p = [x, y - D, z]; moved++; }
  });
  M.faces = M.faces.filter(f => !f.v.some(c => drop.has(c.i)));
  M.selNames = M.selNames.filter(n => !DROP.test(n));
  note(name, 'точек удалено', drop.size); note(name, 'точек опущено', moved);
  return G.toLod(M, i => !drop.has(i));
}

// ---------- сборка ----------
const src = M_.read(IN);
const VIS = /^(res [123]|View Gunner|View Pilot|View Cargo)$/;
const lods = src.lods.map(L => {
  const name = L.name;
  if (VIS.test(name)) return visual(L, name);
  if (L.res >= 1e4 && L.res < 2e4 && L.faces.length) return shadow(L, name);
  if (L.res > 1.5e16 && L.faces.length > 100) return shadow(L, name);            // тень салона
  if (/Geometry/.test(name)) return geometry(L, name);
  if (name === 'Memory' || name === 'HitPoints') return pointLod(L, name);
  return L;
});
M_.write({ version: src.version, lods, tail: src.tail }, OUT);
for (const [k, v] of Object.entries(stats)) console.log(k, JSON.stringify(v));
for (const L of lods) console.log('%s: точек %d, граней %d', M_.lodName(L.res), L.points.length / 3, L.faces.length);
console.log('записано', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1), 'МБ');
