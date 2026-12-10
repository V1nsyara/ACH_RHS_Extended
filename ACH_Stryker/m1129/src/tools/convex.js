// Выпуклые тела (броня) и колодец в замкнутом теневом объёме.
// Плоскости — в координатах замеров (X влево, Y вверх, Z вперёд): тело = точки с n·q <= d. MLOD: z = -Z.
'use strict';
const G = require('../../../src/tools/mlod_mesh.js');

const m = (p) => [p[0], p[1], -p[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const plane = (n, d) => ({ n, d });
const mean = (pts) => [0, 1, 2].map(k => pts.reduce((t, p) => t + p[k], 0) / pts.length);

function fromFaces(M, faces) {
  const all = faces.flatMap(f => f.v.map(c => m(M.points[c.i].p)));
  const c = mean(all), out = [];
  for (const f of faces) {
    const p = f.v.map(v => m(M.points[v.i].p));
    let n = G.cross(G.sub(p[1], p[0]), G.sub(p[2], p[0]));
    const l = Math.hypot(...n);
    if (l < 1e-9) continue;
    n = n.map(x => x / l);
    if (dot(n, G.sub(c, p[0])) > 0) n = n.map(x => -x);
    const d = dot(n, p[0]);
    if (!out.some(q => dot(q.n, n) > 0.9999 && Math.abs(q.d - d) < 1e-3)) out.push(plane(n, d));
  }
  return out;
}

function det(a, b, c) { return dot(a, G.cross(b, c)); }

// пересечение тела с полупространствами; null, если ничего не осталось
function clip(solid, extra) {
  const P = [...solid, ...extra];
  const pts = [];
  for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) for (let k = j + 1; k < P.length; k++) {
    const D = det(P[i].n, P[j].n, P[k].n);
    if (Math.abs(D) < 1e-6) continue;
    const a = G.cross(P[j].n, P[k].n), b = G.cross(P[k].n, P[i].n), c = G.cross(P[i].n, P[j].n);
    const q = [0, 1, 2].map(s => (P[i].d * a[s] + P[j].d * b[s] + P[k].d * c[s]) / D);
    if (P.some(p => dot(p.n, q) > p.d + 1.5e-3)) continue;
    if (!pts.some(o => Math.hypot(...G.sub(o, q)) < 3e-3)) pts.push(q);
  }
  if (pts.length < 4) return null;
  const centre = mean(pts);
  const faces = [];
  for (const p of P) {
    const on = pts.map((q, i) => i).filter(i => Math.abs(dot(p.n, pts[i]) - p.d) < 3e-3);
    if (on.length < 3) continue;
    if (faces.some(f => f.length === on.length && on.every(i => f.includes(i)))) continue;
    const c = mean(on.map(i => pts[i]));
    const u = G.sub(pts[on[0]], c), ul = Math.hypot(...u);
    const e1 = u.map(x => x / ul), e2 = G.cross(p.n, e1);
    on.sort((a, b) => Math.atan2(dot(G.sub(pts[a], c), e2), dot(G.sub(pts[a], c), e1)) - Math.atan2(dot(G.sub(pts[b], c), e2), dot(G.sub(pts[b], c), e1)));
    faces.push(on);
  }
  let volume = 0;
  for (const f of faces) for (let k = 1; k + 1 < f.length; k++)
    volume += Math.abs(det(G.sub(pts[f[0]], centre), G.sub(pts[f[k]], centre), G.sub(pts[f[k + 1]], centre))) / 6;
  if (volume < 2e-4) return null;
  return { pts, faces, centre };
}

// добавить тело в сетку: opts = { sel, tex, mat, flags, uvSrc }
function emit(M, piece, opts) {
  const w = Object.fromEntries(opts.sel.map(n => [n, 1]));
  const ids = piece.pts.map(q => G.addPoint(M, m(q), { ...w }));
  const centre = m(piece.centre);
  // сторона обхода — как у исходной грани тела
  const src = opts.uvSrc.v.map(c => M.points[c.i].p);
  const srcN = G.cross(G.sub(src[1], src[0]), G.sub(src[2], src[0]));
  const srcOld = M.srcCentre.get(opts.uvSrc);
  const sign = Math.sign(dot(srcN, G.sub(src[0], srcOld)));
  for (const f of piece.faces) {
    for (let from = 1; from + 1 < f.length; from += (f.length <= 4 ? f.length : 1)) {
      let loop = f.length <= 4 ? f.map(i => ids[i]) : [ids[f[0]], ids[f[from]], ids[f[from + 1]]];
      const p = loop.map(i => M.points[i].p);
      let n = G.cross(G.sub(p[1], p[0]), G.sub(p[2], p[0]));
      if (Math.sign(dot(n, G.sub(p[0], centre))) !== sign) { loop = loop.reverse(); n = n.map(x => -x); }
      const l = Math.hypot(...n) || 1;
      const v = loop.map(i => ({ i, n: n.map(x => x / l), uv: M.uvIds.map(() => [0, 0]), uvFace: [0, 0] }));
      M.faces.push({ v, tex: opts.tex, mat: opts.mat, flags: opts.flags, sel: new Set(opts.sel) });
      loop.forEach((i, k) => M.sharp.add(G.edgeKey(i, loop[(k + 1) % loop.length])));
    }
  }
}

// ---------- колодец в замкнутом объёме ----------
const key = (M, i) => M.points[i].p.map(x => Math.round(x * 1e4)).join(',');

// вставить в рёбра точки, лежащие на них (после разрезов у соседних граней остаются T-стыки)
function weldT(M, faces) {
  const verts = new Map();
  for (const f of faces) for (const c of f.v) verts.set(key(M, c.i), c.i);
  const list = [...verts.values()];
  return faces.map(f => {
    const v = [];
    let changed = false;
    for (let k = 0; k < f.v.length; k++) {
      const a = f.v[k], b = f.v[(k + 1) % f.v.length];
      v.push(a);
      const A = M.points[a.i].p, d = G.sub(M.points[b.i].p, A), L2 = dot(d, d);
      if (L2 < 1e-10) continue;
      const mids = [];
      for (const i of list) {
        const r = G.sub(M.points[i].p, A), t = dot(r, d) / L2;
        if (t <= 1e-4 || t >= 1 - 1e-4) continue;
        const off = G.sub(r, d.map(x => x * t));
        if (dot(off, off) < 4e-8) mids.push([t, i]);
      }
      mids.sort((p, q) => p[0] - q[0]);
      for (const [, i] of mids) { v.push({ ...a, i }); changed = true; }
    }
    return changed ? { ...f, v } : f;
  });
}
// многоугольники -> треугольники веером из центра (у граней со вставленными точками обычный веер даёт нулевые площади)
function triangles(M, faces) {
  const out = [];
  for (const f of faces) {
    if (f.v.length === 3) { out.push(f); continue; }
    const pts = f.v.map(c => M.points[c.i].p);
    const ci = G.addPoint(M, mean(pts), { ...M.points[f.v[0].i].w });
    const c = { ...f.v[0], i: ci };
    for (let k = 0; k < f.v.length; k++) out.push({ ...f, v: [c, f.v[k], f.v[(k + 1) % f.v.length]], sel: new Set(f.sel) });
  }
  return out;
}
// направленные рёбра без пары
function openEdges(M, faces) {
  const e = new Map();
  for (const f of faces) f.v.forEach((a, k) => {
    const b = f.v[(k + 1) % f.v.length], p = key(M, a.i), q = key(M, b.i);
    if (p === q) return;
    const back = e.get(q + '|' + p);
    if (back && back.length) back.pop();
    else (e.get(p + '|' + q) || e.set(p + '|' + q, []).get(p + '|' + q)).push({ a, b, f });
  });
  return [...e.values()].flat();
}

// planes: стороны проёма (d(p) > 0 снаружи, p — точка MLOD); режется только то, что целиком выше cutY
function well(M, shell, planes, cutY, floorY) {
  const out = [];
  for (const f of shell) {
    const p = f.v.map(c => M.points[c.i].p);
    if (Math.min(...p.map(q => q[1])) < cutY || planes.some(d => p.every(q => d(q) >= -1e-5))) { out.push(f); continue; }
    let inside = f;
    for (let k = 0; k < planes.length && inside; k++) {
      const [neg, pos] = G.splitFace(M, inside, planes[k], 'well' + k);
      if (pos && pos.v.some(c => planes[k](M.points[c.i].p) > 1e-5)) out.push(pos);
      inside = neg;
    }
  }
  let faces = weldT(M, out);
  const border = openEdges(M, faces);
  if (!border.length) throw new Error('колодец: проём не задел объём');
  // Объём может быть полым (наружная крыша и потолок отдельными слоями): тогда стенки от обоих краёв сходятся посередине
  // и колодец не нужен. Полым считается объём, если края разреза лежат на двух разных высотах по всему контуру.
  const heights = border.map(e => M.points[e.a.i].p[1]).sort((p, q) => p - q);
  const gap = heights.slice(1).reduce((r, h, i) => (h - heights[i] > r[0] ? [h - heights[i], (h + heights[i]) / 2] : r), [0, 0]);
  const low2 = heights.filter(h => h < gap[1]).length;
  const hollow = gap[0] > 0.008 && low2 > border.length * 0.3 && low2 < border.length * 0.7;
  if (hollow) floorY = gap[1];
  const low = new Map();
  const down = (c) => {
    const q = M.points[c.i].p, k = q[0].toFixed(4) + ',' + q[2].toFixed(4);
    if (!low.has(k)) low.set(k, G.addPoint(M, [q[0], floorY, q[2]], { ...M.points[c.i].w }));
    return { ...c, i: low.get(k) };
  };
  const make = (v, f) => {
    const p = v.map(c => M.points[c.i].p);
    let n = G.cross(G.sub(p[1], p[0]), G.sub(p[2], p[0]));
    const l = Math.hypot(...n);
    if (l < 1e-9) return null;
    n = n.map(x => x / l);
    return { ...f, v: v.map(c => ({ ...c, n })), sel: new Set(f.sel) };
  };
  const walls = [];
  for (const { a, b, f } of border) {
    const a2 = down(a), b2 = down(b);
    if (a2.i === b2.i) continue;                            // вертикальное ребро: закроет weldT
    walls.push(make([b, a, a2], f), make([b, a2, b2], f));
  }
  faces = weldT(M, [...faces, ...walls.filter(Boolean)]);
  const rim = openEdges(M, faces);
  let floor = [];
  if (rim.length) {
    const centre = mean(rim.map(e => M.points[e.a.i].p));
    const ci = G.addPoint(M, [centre[0], floorY, centre[2]], { ...M.points[rim[0].a.i].w });
    floor = rim.map(({ a, b, f }) => make([b, a, { ...a, i: ci }], f)).filter(Boolean);
  }
  faces = triangles(M, [...faces, ...floor]);
  const left = openEdges(M, faces).length;
  console.log('колодец: краёв %d, %s, дно на %s, открытых рёбер %d', border.length, hollow ? 'объём полый' : 'объём сплошной', floorY.toFixed(3), left);
  return faces;
}

module.exports = { plane, fromFaces, clip, emit, well, openEdges };
