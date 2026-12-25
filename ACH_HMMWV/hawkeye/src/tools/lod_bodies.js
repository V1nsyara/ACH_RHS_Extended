// Этап 6: свои тела res 1 (с готовой краской) -> упрощённые тела для res 2/3, теней и коллизий.
// Тело — связный по точкам кусок граней (как в paint_parts.js). Вид узнаётся по топологии, потому что все они сделаны solids.js:
//   box    ящик с фаской: 24 точки, 18 четырёхугольников, 8 треугольников -> 6 граней без фасок;
//   round  тело вращения: n боковых полос по кольцам и крышки веером -> каждая вторая точка кольца, лишние кольца убраны;
//   prism  косынка: остаётся как есть.
// UV новой грани продолжается по той же развёртке: своя краска одна на все LOD.
// Координаты — MLOD, нормали внутрь (как в файле).
'use strict';
const S = require('../../../avenger/src/tools/solids.js');
const { sub, cross, dot, unit } = S;

const lerp2 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const mean = (P) => P.reduce((s, p) => [s[0] + p[0] / P.length, s[1] + p[1] / P.length, s[2] + p[2] / P.length], [0, 0, 0]);

// грани списка -> тела { pts: Map(номер точки -> координаты), faces: [{ v: [{ i, n, uv }] }], sels, tex, mat }
function bodiesOf(mesh, faces) {
  const par = new Map();
  const find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
  for (const f of faces) {
    for (const c of f.v) if (!par.has(c.i)) par.set(c.i, c.i);
    for (const c of f.v) par.set(find(c.i), find(f.v[0].i));
  }
  const groups = new Map();
  for (const f of faces) { const r = find(f.v[0].i); (groups.get(r) || groups.set(r, []).get(r)).push(f); }
  return [...groups.values()].map((fs) => {
    const pts = new Map();
    for (const f of fs) for (const c of f.v) pts.set(c.i, mesh.points[c.i].p);
    const w = mesh.points[fs[0].v[0].i].w;
    const P = [...pts.values()];
    const lo = [0, 1, 2].map(k => Math.min(...P.map(p => p[k]))), hi = [0, 1, 2].map(k => Math.max(...P.map(p => p[k])));
    return { pts, faces: fs.map(f => ({ v: f.v.map(c => ({ i: c.i, n: c.n, uv: c.uvFace })) })), sels: Object.keys(w), tex: fs[0].tex, mat: fs[0].mat, lo, hi, kind: null };
  }).map(b => Object.assign(b, classify(b)));
}

function classify(b) {
  const q = b.faces.filter(f => f.v.length === 4), t = b.faces.filter(f => f.v.length === 3);
  if (b.pts.size === 24 && q.length === 18 && t.length === 8) return { kind: 'box', ...boxOf(b, q, t) };
  const r = roundOf(b, q);
  return r ? { kind: 'round', ...r } : { kind: 'prism' };
}

// ---------- ящик ----------
function boxOf(b, quads, tris) {
  const inTri = new Map();
  tris.forEach((t, k) => t.v.forEach(c => inTri.set(c.i, k)));
  // большие грани — четыре точки из четырёх разных углов
  const main = quads.filter(f => new Set(f.v.map(c => inTri.get(c.i))).size === 4);
  if (main.length !== 6) throw new Error('ящик не распознан');
  const plane = main.map(f => { const n = unit(cross(sub(b.pts.get(f.v[1].i), b.pts.get(f.v[0].i)), sub(b.pts.get(f.v[2].i), b.pts.get(f.v[0].i)))); return { n, d: dot(n, b.pts.get(f.v[0].i)) }; });
  const mid = mean([...b.pts.values()]);
  for (const p of plane) if (dot(p.n, mid) > p.d) { p.n = p.n.map(x => -x); p.d = -p.d; }     // наружу
  const planesOf = tris.map((t) => t.v.map(c => main.findIndex(f => f.v.some(q => q.i === c.i))));
  return { main, plane, corner: inTri, planesOf };
}
// угол ящика, если каждую грань сдвинуть внутрь на d
function corner(b, k, d) {
  const [A, B, C] = b.planesOf[k].map(i => b.plane[i]);
  const bc = cross(B.n, C.n), ca = cross(C.n, A.n), ab = cross(A.n, B.n), det = dot(A.n, bc);
  return [0, 1, 2].map(j => ((A.d - d) * bc[j] + (B.d - d) * ca[j] + (C.d - d) * ab[j]) / det);
}
// UV точки p на плоскости грани: аффинное продолжение по трём её вершинам
function affine(pts, v, p) {
  const [a, b, c] = v.map(q => pts.get(q.i)), u = sub(b, a), w = sub(c, a), r = sub(p, a);
  const uu = dot(u, u), ww = dot(w, w), uw = dot(u, w), ru = dot(r, u), rw = dot(r, w), det = uu * ww - uw * uw;
  const s = (ru * ww - rw * uw) / det, t = (rw * uu - ru * uw) / det;
  return [0, 1].map(k => v[0].uv[k] + (v[1].uv[k] - v[0].uv[k]) * s + (v[2].uv[k] - v[0].uv[k]) * t);
}
function boxLow(b, d = 0) {
  const P = b.planesOf.map((_, k) => corner(b, k, d));
  return { P, F: b.main.map((f) => {
    const v = f.v.map(c => b.corner.get(c.i));
    return { v, n: f.v.map(c => c.n), uv: v.map(k => affine(b.pts, f.v, P[k])) };
  }) };
}

// ---------- тело вращения ----------
function roundOf(b, quads) {
  // цепочка колец: боковые грани связывают точку кольца с соседкой по кольцу и с точкой следующего кольца
  const n = quads.length && b.faces.length - quads.length ? null : undefined;
  if (n === undefined) return null;
  const rings = [];
  const tri = b.faces.filter(f => f.v.length === 3);
  // первое кольцо — точки одной крышки (крышки не имеют общих точек)
  const cap = new Set(tri[0].v.map(c => c.i));
  for (let grow = true; grow;) { grow = false; for (const f of tri) if (f.v.some(c => cap.has(c.i))) for (const c of f.v) if (!cap.has(c.i)) { cap.add(c.i); grow = true; } }
  const N = cap.size;
  if (N < 6 || b.pts.size % N || quads.length !== (b.pts.size / N - 1) * N || tri.length !== 2 * (N - 2)) return null;
  // порядок по кольцу
  const nextOf = (f, set) => { const k = f.v.findIndex((c, j) => set.has(c.i) && set.has(f.v[(j + 1) % 4].i)); return k < 0 ? null : k; };
  let set = cap, order = null;
  const strips = [];
  const left = new Set(quads);
  while (left.size) {
    const row = [...left].filter(f => nextOf(f, set) !== null);
    if (row.length !== N) return null;
    // каждая грань: (a, b) на этом кольце, (c, d) на следующем; d над a
    const cell = new Map();
    for (const f of row) { left.delete(f); const k = nextOf(f, set), [a, bb, c, d] = [0, 1, 2, 3].map(j => f.v[(k + j) % 4]); cell.set(a.i, { f, a, b: bb, c, d }); }
    if (!order) { order = [row[0].v[nextOf(row[0], set)].i]; while (order.length < N) order.push(cell.get(order[order.length - 1]).b.i); rings.push(order); }
    const ring = rings[rings.length - 1];
    // обход у соседних полос одинаков, поэтому порядок кольца сохраняется
    const strip = ring.map(i => cell.get(i));
    if (strip.some(s => !s)) return null;
    strips.push(strip);
    rings.push(strip.map(s => s.d.i));
    set = new Set(rings[rings.length - 1]);
  }
  const C = rings.map(r => mean(r.map(i => b.pts.get(i))));
  const axis = unit(sub(C[C.length - 1], C[0]));
  return { rings, strips, C, axis, N, R: Math.max(...rings.map((r, k) => dist(b.pts.get(r[0]), C[k]))), len: dist(C[0], C[C.length - 1]) };
}
// step — через сколько точек кольца; tol — допуск профиля; d — внутрь на столько
function roundLow(b, step, tol, d = 0) {
  const { rings, strips, C, axis, N } = b, last = rings.length - 1;
  const prof = rings.map((r, k) => [dot(sub(C[k], C[0]), axis), dist(b.pts.get(r[0]), C[k])]);
  const keep = new Set([0, last]);
  (function thin(i, j) {
    let w = tol, at = -1;
    for (let k = i + 1; k < j; k++) {
      const t = prof[j][0] === prof[i][0] ? 0 : (prof[k][0] - prof[i][0]) / (prof[j][0] - prof[i][0]);
      const e = Math.abs(prof[k][1] - lerp2(prof[i], prof[j], t)[1]);
      if (e > w) { w = e; at = k; }
    }
    if (at >= 0) { keep.add(at); thin(i, at); thin(at, j); }
  })(0, last);
  const K = [...keep].sort((a, c) => a - c);
  if (N % step) throw new Error(`кольцо ${N} не делится на ${step}`);
  // развёртка боковины может рваться по образующей: начало подбирается так, чтобы разрыв попал между новыми гранями
  const same = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 1e-5;
  const breaks = (s0) => { let n = 0; for (const st of strips) for (let k = 0; k < N; k++) if (((k - s0) % step + step) % step !== 0) { const p = st[(k + N - 1) % N], q = st[k]; if (!same(p.b.uv, q.a.uv) || !same(p.c.uv, q.d.uv)) n++; } return n; };
  let start = 0; for (let s = 1; s < step; s++) if (breaks(s) < breaks(start)) start = s;
  const idx = Array.from({ length: N / step }, (_, k) => (start + k * step) % N), m = idx.length;
  const P = [], id = (r, k) => r * m + (k % m);
  K.forEach((r) => idx.forEach((k) => {
    const p = b.pts.get(rings[r][k]), out = unit(sub(p, C[r])), end = r === 0 ? 1 : r === last ? -1 : 0;
    P.push([0, 1, 2].map(j => p[j] - out[j] * d + axis[j] * d * end));
  }));
  const F = [];
  for (let r = 0; r + 1 < K.length; r++) for (let k = 0; k < m; k++) {
    const lo = strips[K[r]], hi = strips[K[r + 1] - 1], a = lo[idx[k]], e = lo[(idx[k] + step - 1) % N], h = hi[idx[k]], g = hi[(idx[k] + step - 1) % N];
    const corners = [a.a, e.b, g.c, h.d], v = [id(r, k), id(r, k + 1), id(r + 1, k + 1), id(r + 1, k)];
    // если полосы профиля лежат в развёртке порознь — тянем UV по самой длинной полосе
    let uv = corners.map(c => c.uv);
    if (K[r + 1] - K[r] > 1) {
      let big = K[r]; for (let j = K[r]; j < K[r + 1]; j++) if (dist(C[j], C[j + 1]) > dist(C[big], C[big + 1])) big = j;
      const cont = () => { for (let j = K[r]; j + 1 < K[r + 1]; j++) if (!same(strips[j][idx[k]].d.uv, strips[j + 1][idx[k]].a.uv)) return false; return true; };
      if (!cont()) { const s = strips[big], x = s[idx[k]], y = s[(idx[k] + step - 1) % N]; uv = [x.a.uv, y.b.uv, y.c.uv, x.d.uv]; }
    }
    // разрыв развёртки внутри новой грани: UV продолжаются от одной полоски, иначе грань протянется через весь атлас
    let big = K[r]; for (let j = K[r]; j < K[r + 1]; j++) if (dist(C[j], C[j + 1]) > dist(C[big], C[big + 1])) big = j;
    const s = strips[big];
    const torn = Array.from({ length: step - 1 }, (_, j) => [s[(idx[k] + j) % N], s[(idx[k] + j + 1) % N]]).some(([x, y]) => !same(x.b.uv, y.a.uv) || !same(x.c.uv, y.d.uv));
    if (torn) {
      const x = s[idx[k]], ext = (p, q) => [0, 1].map(j => p.uv[j] + (q.uv[j] - p.uv[j]) * step);
      uv = [x.a.uv, ext(x.a, x.b), ext(x.d, x.c), x.d.uv];
    }
    F.push({ v, n: corners.map(c => c.n), uv });
  }
  // крышки: веер от первой точки по тем же UV
  const capUv = [new Map(), new Map()];
  for (const f of b.faces) if (f.v.length === 3) for (const c of f.v) for (const e of [0, 1]) if (rings[e ? last : 0].includes(c.i)) capUv[e].set(c.i, c);
  for (const e of [0, 1]) {
    const ring = rings[e ? last : 0], R = e ? K.length - 1 : 0;
    for (let k = 1; k + 1 < m; k++) {
      const t = e ? [0, k, k + 1] : [0, k + 1, k], c = t.map(q => capUv[e].get(ring[idx[q]]));
      F.push({ v: t.map(q => id(R, q)), n: c.map(q => q.n), uv: c.map(q => q.uv) });
    }
  }
  return { P, F };
}

function asIs(b) {
  const ids = [...b.pts.keys()], at = new Map(ids.map((i, k) => [i, k]));
  return { P: ids.map(i => b.pts.get(i)), F: b.faces.map(f => ({ v: f.v.map(c => at.get(c.i)), n: f.v.map(c => c.n), uv: f.v.map(c => c.uv) })) };
}
const size = (b) => {                                       // габариты по осям самого тела, по убыванию
  if (b.kind === 'box') { const P = b.planesOf.map((_, k) => corner(b, k, 0)); const e = b.main.flatMap(f => { const v = f.v.map(c => P[b.corner.get(c.i)]); return [dist(v[0], v[1]), dist(v[1], v[2])]; }).sort((x, y) => y - x); return [e[0], e[4], e[8]]; }
  if (b.kind === 'round') return [b.len, 2 * b.R, 2 * b.R].sort((x, y) => y - x);
  return [0, 1, 2].map(k => b.hi[k] - b.lo[k]).sort((x, y) => y - x);
};
const steps = (N, most) => { let s = 1; for (let k = 2; k <= N / 3; k++) if (N % k === 0 && N / s > most && N / k >= 5) s = k; return s; };

// level 1 — res 2 и вид водителя, 2 — res 3; null — деталь в этом LOD не видна
function simplify(b, level) {
  const [a, m, s] = size(b);
  if (level === 1 && a < 0.06) return null;
  if (level === 2 && (a < 0.14 || m < 0.022 || (a < 0.30 && s < 0.02))) return null;
  if (b.kind === 'box') return boxLow(b);
  if (b.kind === 'round') return roundLow(b, steps(b.N, level === 1 && b.R > 0.06 ? 14 : 8), level === 1 ? 0.0015 : 0.006);
  return asIs(b);
}
// замкнутое тело внутри видимого (тень) или null, если деталь слишком тонкая
function inset(b, d) {
  const [a, , s] = size(b);
  if (a < 0.14 || s < 2 * d + 0.006) return null;
  if (b.kind === 'box') return boxLow(b, d);
  if (b.kind === 'round') return roundLow(b, steps(b.N, 8), 0.004, d);
  return null;
}
// грубое тело без отступа — точки для оболочек коллизий
function rough(b) { return b.kind === 'box' ? boxLow(b).P : b.kind === 'round' ? roundLow(b, steps(b.N, 8), 0.004).P : [...b.pts.values()]; }

// лист на верху задней колёсной арки RHS (правится в res 2 и res 3, см. mlod_build.js): место в замерах
function isArchTop(mesh, f, hullPaint) {
  if (!hullPaint || f.v.length < 3) return false;
  const P = f.v.map(c => mesh.points[c.i].p), r = (g) => { const v = P.map(g); return [Math.min(...v), Math.max(...v)]; };
  const x = r(p => Math.abs(p[0])), y = r(p => p[1] + 1.66), z = r(p => -p[2]);
  return x[0] > 0.68 && x[1] < 1.06 && x[1] - x[0] > 0.3 && y[0] > 1.195 && y[1] < 1.225 && z[0] > -2.09 && z[1] < -1.16 && z[1] - z[0] > 0.8;
}

module.exports = { bodiesOf, simplify, inset, rough, size, isArchTop };
