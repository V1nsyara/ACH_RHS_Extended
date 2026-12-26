// Этап 12 (2026-12-26, решение пользователя: лоб корпуса усилить секциями ДЗ на верхнем лобовом листе).
// Накладной лист (кость ach_armor) делится на три секции ДЗ: gl (x > 0,355), gc, gr (x < −0,355) — границы как у секций носа.
// Устройство — как у остальных секций (stage9): кость ach_sl_<id> прячется при уроне, ach_sl_<id>_d появляется.
// Разрушенный вид плиты — рваная дыра вокруг точки попадания с отогнутыми вверх краями (гнуть брусья, как в stage9, тут нечего).
// Крепёж листа в зоне дыры уходит вместе с секцией, остальной остаётся на кости брони.
// Делает: MLOD (res 1/2/4, Shadow 10000/10010, Fire Geometry, HitPoints, Memory fx_*) и model.cfg. Geometry не трогает.
// Порядок: stage9_slat_sections.js, stage11_era_fx.js, затем этот. Повторный запуск на готовой модели ничего не меняет.
// node src/tools/stage12_glacis_era.js <ACH_Sprut_SDM.p3d> <model.cfg>
'use strict';
const fs = require('fs');
const path = require('path');
const kit = path.resolve(__dirname, '..', '..', '..', '_kit', 'lib');
const M = require(path.join(kit, 'mlod_edit.js'));
const G = require(path.join(kit, 'mlod_mesh.js'));

const BS = String.fromCharCode(92);
const DATA = 'ACH_Sprut' + BS + 'data' + BS;
const BURNT_TEX = DATA + 'ach_sprut_burnt_co.paa';
const BURNT_MAT = DATA + 'ach_sprut_burnt.rvmat';

const IDS = ['gl', 'gc', 'gr'];
const CUT = 0.355;                                     // как NOSE_CUT в stage9
const RANGE = { gl: [CUT, 9], gc: [-CUT, CUT], gr: [-9, -CUT] };
// точка «попадания» (x, z) и радиус дыры
// Расширение листа (2026-12-26, решение пользователя «увеличь площадь покрытия»): вперёд поверх волноотбойного щитка до кромки носа
// и в передние углы с вырезом под фары. Новая передняя цепочка правой половины контура (x ≥ 0), от центра наружу до (1,18; −2,97).
const FRONT = [[0, -3.82], [1.22, -3.82], [1.30, -3.62], [1.45, -3.30], [1.45, -3.22], [1.185, -3.205]];
// изгиб: впереди BEND_Z лист идёт положе и проходит над щитком (лист выпуклый, зазор под передней кромкой ≈ 3 см)
const BEND_Z = -3.35, BEND_K = 0.15;
const lift = (z) => Math.max(0, BEND_Z - z) * BEND_K;
// точка «попадания» (x, z) и радиус дыры
const HIT = { gl: { c: [0.82, -3.22], r: 0.20 }, gc: { c: [0.0, -3.45], r: 0.14 }, gr: { c: [-0.78, -3.25], r: 0.18 } };
// точки зоны в HitPoints LOD (x, z), в средней плоскости листа
const POINTS = {
  gl: [[0.55, -3.65], [0.95, -3.62], [0.55, -3.30], [0.85, -3.20], [1.25, -3.35], [0.75, -2.95], [1.30, -2.75]],
  gc: [[-0.22, -3.62], [0, -3.62], [0.22, -3.62], [-0.22, -3.32], [0, -3.30], [0.22, -3.32]],
  gr: [[-0.55, -3.65], [-0.95, -3.62], [-0.55, -3.30], [-0.85, -3.20], [-1.25, -3.35], [-0.75, -2.95], [-1.30, -2.75]],
};
const sel = (id) => 'ach_sl_' + id;

const sub = (a, b) => a.map((x, k) => x - b[k]);
const dot = (a, b) => a.reduce((s, x, k) => s + x * b[k], 0);
const cross = G.cross;
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };

function rng(seed) {
  let s = 2166136261;
  for (const ch of seed) s = Math.imul(s ^ ch.charCodeAt(0), 16777619) >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ---------- многоугольники в плоскости (x, z) ----------
const area2 = (P) => P.reduce((s, p, i) => { const q = P[(i + 1) % P.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;

// часть многоугольника с lo <= coord <= hi (ось 0 — x, 1 — z)
function clipX(poly, lo, hi, axis = 0) {
  let out = poly;
  for (const [limit, keep] of [[lo, (v) => v >= lo - 1e-9], [hi, (v) => v <= hi + 1e-9]]) {
    const src = out; out = [];
    for (let i = 0; i < src.length; i++) {
      const a = src[i], b = src[(i + 1) % src.length];
      if (keep(a[axis])) out.push(a);
      if (keep(a[axis]) !== keep(b[axis])) {
        const s = (limit - a[axis]) / (b[axis] - a[axis]), p = [a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s];
        p[axis] = limit; out.push(p);
      }
    }
  }
  return out.filter((p, i) => { const q = out[(i + 1) % out.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-4; });
}

// новый контур: вместо прежней передней кромки и боковых скосов (всё впереди z = −3,15) — FRONT и его зеркало
function extend(outline) {
  const n = outline.length, front = (p) => p[1] < -3.15;
  const start = outline.findIndex((p, i) => !front(p) && front(outline[(i + 1) % n]));
  if (start < 0) throw new Error('не найдена передняя кромка листа');
  const rot = outline.map((_, i) => outline[(start + i) % n]);        // rot[0] — перед передним участком
  let k = 1; while (front(rot[k])) k++;
  if (rot.slice(k).some(front)) throw new Error('передняя кромка листа не одним куском');
  const right = [...FRONT].reverse(), left = FRONT.slice(1).map(([x, z]) => [-x, z]);
  const chain = rot[0][0] > 0 ? right.concat(left) : left.slice().reverse().concat(FRONT);
  return [rot[0], ...chain, ...rot.slice(k)];
}

// изгиб новых граней: разрезать по линии BEND_Z и поднять всё, что впереди неё; возвращает новые грани
function bend(mesh, faces) {
  const out = [], points = new Set();
  for (const f of faces) {
    for (const part of G.splitFace(mesh, f, (p) => p[2] - BEND_Z, 'bend')) {
      if (!part) continue;
      for (let k = 1; k + 1 < part.v.length; k++) out.push({ ...part, v: [part.v[0], part.v[k], part.v[k + 1]], sel: new Set(part.sel), added: true });
    }
  }
  for (const f of out) for (const c of f.v) points.add(c.i);
  for (const i of points) { const p = mesh.points[i].p; mesh.points[i].p = [p[0], p[1] + lift(p[2]), p[2]]; }
  for (const f of out) {
    const [a, b, c] = f.v.map(x => mesh.points[x.i].p);
    const n = unit(cross(sub(b, a), sub(c, a)));
    f.v = f.v.map(x => ({ ...x, n }));
    for (let k = 0; k < 3; k++) mesh.sharp.add(G.edgeKey(f.v[k].i, f.v[(k + 1) % 3].i));
  }
  const old = new Set(faces);
  mesh.faces = mesh.faces.filter(f => !old.has(f)).concat(out);
  return out;
}

function hull(pts) {
  const P = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const half = (src) => { const h = []; for (const p of src) { while (h.length > 1 && area2([h[h.length - 2], h[h.length - 1], p]) <= 1e-7) h.pop(); h.push(p); } h.pop(); return h; };
  return half(P).concat(half([...P].reverse()));
}

// отсечение ушей; на входе простой многоугольник
function triangulate(poly) {
  const ccw = area2(poly) > 0;
  const idx = poly.map((_, i) => i), tris = [];
  const turn = (a, b, c) => area2([poly[a], poly[b], poly[c]]) * (ccw ? 1 : -1);
  const inside = (p, a, b, c) => turn(a, b, p) >= -1e-9 && turn(b, c, p) >= -1e-9 && turn(c, a, p) >= -1e-9;
  let guard = 0;
  while (idx.length > 3) {
    if (++guard > 400) throw new Error('триангуляция не сходится, осталось вершин ' + idx.length);
    for (let k = 0; k < idx.length; k++) {
      const a = idx[(k + idx.length - 1) % idx.length], b = idx[k], c = idx[(k + 1) % idx.length];
      if (turn(a, b, c) <= 1e-9) continue;
      const same = (p, q) => Math.hypot(poly[p][0] - poly[q][0], poly[p][1] - poly[q][1]) < 1e-9;
      if (idx.some(p => p !== a && p !== b && p !== c && !same(p, a) && !same(p, b) && !same(p, c) && inside(p, a, b, c))) continue;
      tris.push([a, b, c]); idx.splice(k, 1); break;
    }
  }
  tris.push(idx.slice());
  return tris;
}

// ---------- грани ----------
// look: { tex, mat, flags, sels, w, uvs(p, faceCentre) -> [[u,v] по UVSet] }
function makeFace(mesh, ids, outward, look) {
  let v = ids;
  const p = () => v.map(i => mesh.points[i].p);
  const q = p();
  let n = unit(cross(sub(q[1], q[0]), sub(q[2], q[0])));
  // нормали в этих моделях смотрят внутрь тела: cross(p1−p0, p2−p0) и сохранённая нормаль — против outward
  if (dot(n, outward) > 0) { v = [...v].reverse(); n = n.map(x => -x); }
  const centre = p().reduce((s, x) => s.map((y, k) => y + x[k] / v.length), [0, 0, 0]);
  mesh.faces.push({
    v: v.map(i => { const uv = look.uvs ? look.uvs(mesh.points[i].p, centre) : mesh.uvIds.map(() => [0, 0]); return { i, n, uv, uvFace: uv[0] ? uv[0].slice() : [0, 0] }; }),
    tex: look.tex, mat: look.mat, flags: look.flags || 0, sel: new Set(look.sels), added: true,
  });
  for (let k = 0; k < v.length; k++) mesh.sharp.add(G.edgeKey(v[k], v[(k + 1) % v.length]));
}

function pointPool(mesh, w) {
  const made = new Map();
  return (p) => {
    const k = p.map(x => Math.round(x * 5000)).join(',');
    if (!made.has(k)) made.set(k, G.addPoint(mesh, p, { ...w }));
    return made.get(k);
  };
}

// призма по многоугольнику (x, z): верх y = plane.y(z), толщина plane.t; skipWall(a, b) — стенку не строить
function prism(mesh, poly, plane, look, skipWall, pool = pointPool(mesh, look.w)) {
  const top = poly.map(([x, z]) => pool([x, plane.y(z), z]));
  const bottom = poly.map(([x, z]) => pool([x, plane.y(z) - plane.t, z]));
  for (const t of triangulate(poly)) {
    makeFace(mesh, t.map(i => top[i]), [0, 1, 0], look);
    makeFace(mesh, t.map(i => bottom[i]), [0, -1, 0], look);
  }
  const s = area2(poly) > 0 ? 1 : -1;
  poly.forEach((a, i) => {
    const j = (i + 1) % poly.length, b = poly[j];
    if (skipWall && skipWall(a, b)) return;
    const out = [(b[1] - a[1]) * s, 0, -(b[0] - a[0]) * s];
    makeFace(mesh, [top[i], top[j], bottom[j]], out, look);
    makeFace(mesh, [top[i], bottom[j], bottom[i]], out, look);
  });
}

// ---------- разрушенный вид ----------
function rayHit(poly, c, a) {
  const d = [Math.cos(a), Math.sin(a)];
  let best = Infinity;
  for (let i = 0; i < poly.length; i++) {
    const p = poly[i], q = poly[(i + 1) % poly.length];
    const e = [q[0] - p[0], q[1] - p[1]], den = d[0] * e[1] - d[1] * e[0];
    if (Math.abs(den) < 1e-12) continue;
    const t = ((p[0] - c[0]) * e[1] - (p[1] - c[1]) * e[0]) / den;
    const u = ((p[0] - c[0]) * d[1] - (p[1] - c[1]) * d[0]) / den;
    if (t > 1e-6 && u >= -1e-6 && u <= 1 + 1e-6 && t < best) best = t;
  }
  if (!isFinite(best)) throw new Error('луч из точки попадания не нашёл контур');
  return best;
}

// треугольники области между контуром и дырой: мостик из контура в дыру и отсечение ушей
function ringTriangles(outer, inner) {
  const O = area2(outer) > 0 ? outer.map((_, i) => i) : outer.map((_, i) => i).reverse();
  const H = area2(inner) < 0 ? inner.map((_, i) => i) : inner.map((_, i) => i).reverse();
  const crosses = (a, b, c, d) => {
    const s = (p, q, r) => area2([p, q, r]);
    return s(a, b, c) * s(a, b, d) < -1e-14 && s(c, d, a) * s(c, d, b) < -1e-14;
  };
  const edges = [outer, inner].flatMap(P => P.map((p, i) => [p, P[(i + 1) % P.length]]));
  let best = null;
  for (const i of O) for (const k of H) {
    const a = outer[i], b = inner[k], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
    if ((best && d >= best.d) || edges.some(([p, q]) => crosses(a, b, p, q))) continue;
    best = { i, k, d };
  }
  if (!best) throw new Error('нет мостика из контура в дыру');
  const oi = O.indexOf(best.i), hk = H.indexOf(best.k);
  const merged = [
    ...O.slice(0, oi + 1).map(i => ['o', i]),
    ...H.slice(hk).concat(H.slice(0, hk + 1)).map(i => ['h', i]),
    ...O.slice(oi).map(i => ['o', i]),
  ];
  const pts = merged.map(([w, i]) => (w === 'o' ? outer : inner)[i]);
  return triangulate(pts).map(t => t.map(j => merged[j]));
}

// край дыры (рваный, отогнут вверх) → перегиб → остальной лист секции (на месте). up = 0 — дальний вид без отгиба
function wreck(mesh, id, poly, plane, look, segments, up) {
  const rand = rng('glacis ' + id);
  const { c, r } = HIT[id];
  const rings = Array.from({ length: segments }, (_, k) => {
    const a = (k + (rand() - 0.5) * 0.5) * Math.PI * 2 / segments;
    const R = rayHit(poly, c, a);
    const r0 = Math.min(R * 0.62, r * (k % 2 ? 1.25 : 0.75) * (0.85 + rand() * 0.3));
    const r1 = Math.min(r0 + 0.08, R * 0.85);
    const h = up * (k % 3 === 0 ? 0.09 + rand() * 0.05 : 0.02 + rand() * 0.04);
    return [[r0, h], [r1, h * 0.3]].map(([d, y]) => ({ p: [c[0] + Math.cos(a) * d, c[1] + Math.sin(a) * d], up: y }));
  });
  const pool = pointPool(mesh, look.w);
  const at = ({ p: [x, z], up: y }, low) => pool([x, plane.y(z) + y - (low ? plane.t : 0), z]);
  const rim = poly.map(p => ({ p, up: 0 }));
  const top = rings.map(ring => ring.map(v => at(v, false))), bottom = rings.map(ring => ring.map(v => at(v, true)));
  const rimTop = rim.map(v => at(v, false)), rimBottom = rim.map(v => at(v, true));
  const n = rings.length;
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    for (const [g, dir] of [[top, [0, 1, 0]], [bottom, [0, -1, 0]]]) {
      makeFace(mesh, [g[k][0], g[k][1], g[j][1]], dir, look);
      makeFace(mesh, [g[k][0], g[j][1], g[j][0]], dir, look);
    }
    // стенка дыры смотрит к точке попадания
    const a = rings[k][0].p, b = rings[j][0].p;
    let out = [b[1] - a[1], 0, -(b[0] - a[0])];
    if (dot(out, [(a[0] + b[0]) / 2 - c[0], 0, (a[1] + b[1]) / 2 - c[1]]) > 0) out = out.map(x => -x);
    makeFace(mesh, [top[k][0], top[j][0], bottom[j][0]], out, look);
    makeFace(mesh, [top[k][0], bottom[j][0], bottom[k][0]], out, look);
  }
  for (const t of ringTriangles(poly, rings.map(x => x[1].p))) {
    makeFace(mesh, t.map(([w, i]) => (w === 'o' ? rimTop[i] : top[i][1])), [0, 1, 0], look);
    makeFace(mesh, t.map(([w, i]) => (w === 'o' ? rimBottom[i] : bottom[i][1])), [0, -1, 0], look);
  }
  const s = area2(poly) > 0 ? 1 : -1;
  poly.forEach((a, i) => {
    const j = (i + 1) % poly.length, b = poly[j];
    const out = [(b[1] - a[1]) * s, 0, -(b[0] - a[0]) * s];
    makeFace(mesh, [rimTop[i], rimTop[j], rimBottom[j]], out, look);
    makeFace(mesh, [rimTop[i], rimBottom[j], rimBottom[i]], out, look);
  });
}

// ---------- поиск листа и крепежа ----------
const inZone = (p) => p[1] > 1.40 && p[1] < 1.95 && p[2] > -3.6 && p[2] < -2.3 && Math.abs(p[0]) <= 1.51;

function islands(mesh) {
  const key = (i) => mesh.points[i].p.map(x => Math.round(x * 2000)).join(',');
  const faces = mesh.faces.filter(f => f.v.every(c => mesh.points[c.i].w.ach_armor && inZone(mesh.points[c.i].p)));
  const par = new Map();
  const find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
  for (const f of faces) {
    const ks = f.v.map(c => { const k = key(c.i); if (!par.has(k)) par.set(k, k); return k; });
    for (const k of ks) par.set(find(k), find(ks[0]));
  }
  const map = new Map();
  for (const f of faces) {
    const r = find(key(f.v[0].i));
    if (!map.has(r)) map.set(r, []);
    map.get(r).push(f);
  }
  return [...map.values()].map(list => {
    const P = list.flatMap(f => f.v.map(c => mesh.points[c.i].p));
    const lo = [0, 1, 2].map(k => Math.min(...P.map(p => p[k]))), hi = [0, 1, 2].map(k => Math.max(...P.map(p => p[k])));
    return { faces: list, lo, hi, c: lo.map((x, k) => (x + hi[k]) / 2) };
  });
}

// убрать двойные точки и «усы» по стыку половин (в тенях вершины половин расходятся на доли миллиметра)
function clean(poly) {
  const near = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.002;
  const P = [...poly];
  for (let changed = true; changed;) {
    changed = false;
    for (let i = 0; i < P.length; i++) {
      const prev = P[(i + P.length - 1) % P.length], next = P[(i + 1) % P.length];
      if (near(prev, P[i]) || near(prev, next)) { P.splice(i, 1); changed = true; break; }
    }
  }
  return P;
}

// верхняя плоскость листа y = a + b·z, толщина по вертикали и контур верха
function measure(mesh, plate) {
  const normal = (f) => { const [p0, p1, p2] = f.v.map(c => mesh.points[c.i].p); return unit(cross(sub(p1, p0), sub(p2, p0))); };
  const top = plate.faces.filter(f => normal(f)[1] < -0.7);      // нормаль внутрь: верх листа смотрит cross вниз
  if (!top.length) throw new Error('у листа нет верхних граней');
  const P = top.flatMap(f => f.v.map(c => mesh.points[c.i].p));
  const n = P.length, sz = P.reduce((s, p) => s + p[2], 0) / n, sy = P.reduce((s, p) => s + p[1], 0) / n;
  const b = P.reduce((s, p) => s + (p[2] - sz) * (p[1] - sy), 0) / P.reduce((s, p) => s + (p[2] - sz) ** 2, 0);
  const a = sy - b * sz;
  const resid = Math.max(...P.map(p => Math.abs(p[1] - a - b * p[2])));
  const below = plate.faces.flatMap(f => f.v.map(c => mesh.points[c.i].p)).map(p => a + b * p[2] - p[1]);
  const t = Math.max(...below);
  if (resid > 0.004 || t < 0.004 || t > 0.03) throw new Error(`лист не плоский: отклонение ${resid.toFixed(4)}, толщина ${t.toFixed(4)}`);
  // контур: рёбра верха, встречающиеся один раз
  const key = (i) => mesh.points[i].p.map(x => Math.round(x * 2000)).join(',');
  const edges = new Map();
  for (const f of top) f.v.forEach((c, k) => {
    const d = f.v[(k + 1) % f.v.length], x = key(c.i), y = key(d.i), id = x < y ? x + '|' + y : y + '|' + x;
    if (edges.has(id)) edges.delete(id); else edges.set(id, [x, y, mesh.points[c.i].p]);
  });
  const at = new Map();
  for (const [x, y, p] of edges.values()) { (at.get(x) || at.set(x, []).get(x)).push({ to: y, p }); }
  const start = at.keys().next().value, outline = [];
  let cur = start;
  do {
    const next = (at.get(cur) || []).pop();
    if (!next) throw new Error('контур листа разорван');
    outline.push([next.p[0], next.p[2]]); cur = next.to;
  } while (cur !== start);
  if (outline.length !== edges.size) throw new Error(`контур листа из нескольких петель (${outline.length} из ${edges.size})`);
  return { plane: { y: (z) => a + b * z, t }, outline: clean(outline), top };
}

// развёртка листа — ровная проекция отдельно на каждую половину (x ≥ 0 и x < 0): u, v = k0 + k1·x + k2·z
function uvFit(mesh, top) {
  const half = [1, -1].map(side => {
    const C = top.filter(f => f.v.reduce((s, c) => s + mesh.points[c.i].p[0], 0) * side > 0).flatMap(f => f.v);
    return mesh.uvIds.map((_, set) => [0, 1].map(k => {
      const N = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], r = [0, 0, 0];
      for (const c of C) {
        const p = mesh.points[c.i].p, row = [1, p[0], p[2]];
        for (let i = 0; i < 3; i++) { r[i] += row[i] * c.uv[set][k]; for (let j = 0; j < 3; j++) N[i][j] += row[i] * row[j]; }
      }
      for (let i = 0; i < 3; i++) for (let j = i + 1; j < 3; j++) { const q = N[j][i] / N[i][i]; for (let m = i; m < 3; m++) N[j][m] -= q * N[i][m]; r[j] -= q * r[i]; }
      const x = [0, 0, 0];
      for (let i = 2; i >= 0; i--) x[i] = (r[i] - N[i].slice(i + 1).reduce((s, v, j) => s + v * x[i + 1 + j], 0)) / N[i][i];
      const resid = Math.max(...C.map(c => { const p = mesh.points[c.i].p; return Math.abs(x[0] + x[1] * p[0] + x[2] * p[2] - c.uv[set][k]); }));
      if (resid > 0.002) throw new Error('развёртка листа не проекция: ' + resid.toFixed(4));
      return x;
    }));
  });
  return (p, centre) => half[centre[0] >= 0 ? 0 : 1].map(set => set.map(k => k[0] + k[1] * p[0] + k[2] * p[2]));
}

// крепёж прежней передней кромки и скосов переезжает на новые кромки (по |x|, для обеих сторон)
function newPlace([x, , z]) {
  const s = x < 0 ? -1 : 1, ax = Math.abs(x);
  if (z < -3.48 && ax < 0.93) return [x, z - 0.27];
  if (Math.hypot(ax - 1.006, z + 3.465) < 0.03) return [s * 1.245, -3.60];
  if (Math.hypot(ax - 1.062, z + 3.212) < 0.03) return [s * 1.36, -3.36];
  return null;
}

function ensureSel(mesh, name) { if (!mesh.selNames.includes(name)) mesh.selNames.push(name); }

// новые грани своих материалов — в конец блока ach_sprut*, перед пулемётом RHS (порядок материалов, stage9)
function placeFaces(mesh, added) {
  const rest = mesh.faces.filter(f => !added.includes(f));
  let at = rest.length;
  while (at > 0 && !/ach_sprut/i.test(rest[at - 1].mat)) at--;
  mesh.faces = rest.slice(0, at).concat(added, rest.slice(at));
}

function visual(L, report) {
  const lod = L.name;
  const mesh = G.fromLod(L);
  const list = islands(mesh);
  const plate = list.filter(is => is.hi[0] - is.lo[0] > 2.5);
  if (!plate.length) return L;                        // res 8 и прочие без листа
  if (plate.length !== 1) throw new Error(lod + ': листов ' + plate.length);
  const shadow = /^Shadow/.test(lod);
  const { plane, outline: old, top } = measure(mesh, plate[0]);
  const outline = extend(old);
  const tmpl = top[0];
  const keep = shadow ? [] : [...tmpl.sel].filter(s => !s.startsWith('ach_') && !/^component\d+$/i.test(s));
  const fit = shadow ? null : uvFit(mesh, top);
  // за пределами прежнего листа в атласе чужие куски: новую площадь стягиваем внутрь его острова
  const uvs = shadow ? null : (p, centre) => {
    const w = Math.min(1, Math.max(0, (-2.97 - p[2]) / 0.25));
    const z = p[2] >= -3.098 ? p[2] : -3.098 + (p[2] + 3.098) * 0.45 / 0.722;
    return fit([p[0] * (1 - 0.24 * w), p[1], z], centre);
  };
  const bare = keep.filter(s => s !== 'camo_ach');    // выбитый вид — не в camo_ach, иначе текстуру подменит hiddenSelectionsTextures
  const dead = new Set(plate[0].faces);
  const before = mesh.faces.length;

  const intact = [], wrecked = [];
  for (const id of IDS) {
    const name = sel(id), [lo, hi] = RANGE[id];
    ensureSel(mesh, name); ensureSel(mesh, name + '_d');
    const look = (sels, part, extra) => ({ sels: [...sels, part], w: Object.fromEntries([...sels, part].map(s => [s, 1])), uvs, ...extra });
    const whole = look(keep, name, { tex: tmpl.tex, mat: tmpl.mat, flags: tmpl.flags });
    let mark = mesh.faces.length;
    if (shadow) {
      // тени: объём внутри листа (4 мм со всех сторон плоскости) и зазор 4 мм между секциями, чтобы объёмы не касались
      const inner = { y: (z) => plane.y(z) - 0.004, t: plane.t - 0.008 };
      prism(mesh, clipX(outline, lo + 0.002, hi - 0.002), inner, whole);
    } else {
      const poly = clipX(outline, lo, hi);
      const pool = pointPool(mesh, whole.w);
      if (id === 'gc') for (const h of [[0, CUT], [-CUT, 0]]) prism(mesh, clipX(outline, ...h), plane, whole, (a, b) => Math.abs(a[0]) < 1e-6 && Math.abs(b[0]) < 1e-6, pool);
      else prism(mesh, poly, plane, whole, null, pool);
    }
    intact.push(...bend(mesh, mesh.faces.slice(mark)));

    mark = mesh.faces.length;
    const burnt = look(bare, name + '_d', shadow ? { tex: '', mat: '' } : { tex: BURNT_TEX, mat: BURNT_MAT });
    const far = lod === 'res 4';
    const wplane = shadow ? { y: (z) => plane.y(z) - 0.004, t: plane.t - 0.008 } : plane;
    wreck(mesh, id, clipX(outline, shadow ? lo + 0.002 : lo, shadow ? hi - 0.002 : hi), wplane, burnt, far ? 8 : lod === 'res 2' ? 12 : 20, far ? 0 : 1);
    wrecked.push(...bend(mesh, mesh.faces.slice(mark)));
  }

  // крепёж: переезд на новые кромки и по высоте листа; внутри дыры уходит вместе с секцией
  let moved = 0, shifted = 0;
  if (!shadow) for (const is of list) {
    if (is === plate[0]) continue;
    const to = newPlace(is.c);
    const [x, z] = to || [is.c[0], is.c[2]];
    const d = [x - is.c[0], plane.y(z) - plane.y(is.c[2]) + lift(z), z - is.c[2]];      // прежний лист был без изгиба
    if (to) shifted++;
    for (const i of new Set(is.faces.flatMap(f => f.v.map(c => c.i)))) mesh.points[i].p = mesh.points[i].p.map((v, k) => v + d[k]);
    const id = IDS.find(i => Math.hypot(x - HIT[i].c[0], z - HIT[i].c[1]) < HIT[i].r + 0.1);
    if (!id) continue;
    moved++;
    for (const f of is.faces) {
      f.sel.delete('ach_armor'); f.sel.add(sel(id));
      for (const c of f.v) { const w = mesh.points[c.i].w; delete w.ach_armor; w[sel(id)] = 1; }
    }
  }

  // целые секции — на место прежнего листа, выбитые — в конец своего блока
  const first = mesh.faces.findIndex(f => dead.has(f));
  const fresh = new Set([...intact, ...wrecked]);
  const rest = mesh.faces.filter(f => !dead.has(f) && !fresh.has(f));
  rest.splice(Math.min(first, rest.length), 0, ...intact);
  mesh.faces = rest.concat(wrecked);
  if (!shadow) placeFaces(mesh, wrecked);

  report.push(`${lod}: лист ${outline.length} точек контура, толщина ${(plane.t * 1000).toFixed(0)} мм, крепежа перенесено ${shifted}, в секциях ${moved}, граней ${before - (mesh.faces.length - before)} -> ${mesh.faces.length}`);
  return G.toLod(mesh);
}

function fire(L, outline, report) {
  const mesh = G.fromLod(L);
  const comps = mesh.selNames.filter(s => /^component\d+$/i.test(s));
  const plates = comps.map(name => ({ name, pts: mesh.points.filter(p => p.w[name]).map(p => p.p) }))
    .filter(c => c.pts.length && c.pts.every(p => inZone(p)) && Math.max(...c.pts.map(p => p[0])) - Math.min(...c.pts.map(p => p[0])) > 1);
  if (plates.length !== 2) throw new Error('Fire Geometry: тел листа ' + plates.length + ', ждём 2');
  const names = new Set(plates.map(c => c.name));
  const tmpl = mesh.faces.find(f => plates.some(c => f.sel.has(c.name)));
  const all = plates.flatMap(c => c.pts);
  // верх и низ сдвинуты по нормали: сначала прямая y(z) по всем точкам, потом по тем, что выше неё
  const line = (P) => {
    const uz = P.reduce((s, p) => s + p[2], 0) / P.length, uy = P.reduce((s, p) => s + p[1], 0) / P.length;
    const k = P.reduce((s, p) => s + (p[2] - uz) * (p[1] - uy), 0) / P.reduce((s, p) => s + (p[2] - uz) ** 2, 0);
    return [uy - k * uz, k];
  };
  const [a0, b0] = line(all);
  const upper = all.filter(p => p[1] > a0 + b0 * p[2]);
  const [a, b] = line(upper);
  const t = Math.max(...all.map(p => a + b * p[2] - p[1]));
  const resid = Math.max(...upper.map(p => Math.abs(p[1] - a - b * p[2])));
  if (upper.length !== all.length / 2 || resid > 0.004 || t < 0.004 || t > 0.03) throw new Error(`Fire Geometry: не разобрана плоскость листа (${upper.length} из ${all.length}, отклонение ${resid}, толщина ${t})`);
  const plane = { y: (z) => a + b * z, t };

  const removed = mesh.faces.filter(f => [...names].some(s => f.sel.has(s)));
  mesh.faces = mesh.faces.filter(f => !removed.includes(f));
  for (const p of mesh.points) if ([...names].some(s => p.w[s])) p.w = {};
  mesh.selNames = mesh.selNames.filter(s => !names.has(s));
  let next = 1 + Math.max(0, ...comps.map(s => +s.slice(9)));
  const made = [];
  for (const id of IDS) {
    const [lo, hi] = RANGE[id], name = sel(id);
    ensureSel(mesh, name);
    // куски по одну сторону изгиба (иначе тело не выпуклое) и по вырезам контура: [x0, x1, z0, z1] для |x|
    const zones = id === 'gc' ? [[0, CUT, -9, BEND_Z], [0, CUT, BEND_Z, 9]]
      : [[CUT, 9, -9, BEND_Z], [CUT, 9, BEND_Z, -3.21], [CUT, 1.19, -3.21, 9], [1.19, 9, -3.21, 9]];
    const sides = id === 'gc' ? [1, -1] : [id === 'gl' ? 1 : -1];
    for (const [s, [x0, x1, z0, z1]] of sides.flatMap(s => zones.map(z => [s, z]))) {
      const cut = clipX(clipX(outline, s > 0 ? x0 + 0.001 : -x1 + 0.001, s > 0 ? x1 - 0.001 : -x0 - 0.001), z0, z1, 1);
      if (cut.length < 3 || Math.abs(area2(cut)) < 0.01) continue;
      const poly = hull(cut);
      const comp = 'component' + String(next++).padStart(2, '0');
      ensureSel(mesh, comp);
      const mark = mesh.faces.length;
      prism(mesh, poly, plane, { sels: [comp, name], w: { [comp]: 1, [name]: 1 }, tex: tmpl.tex, mat: tmpl.mat, flags: tmpl.flags });
      // тело целиком по одну сторону изгиба: вершины поднимаются без разреза
      for (const i of new Set(mesh.faces.slice(mark).flatMap(f => f.v.map(c => c.i)))) { const p = mesh.points[i].p; mesh.points[i].p = [p[0], p[1] + lift(p[2]), p[2]]; }
      made.push(comp + '=' + id);
    }
  }
  report.push(`Fire Geometry: вместо ${[...names].join(', ')} — ${made.join(', ')}; толщина ${(t * 1000).toFixed(0)} мм, ${tmpl.mat.split(BS).pop()}`);
  return { lod: G.toLod(mesh), plane };
}

function fixModel(file) {
  const m = M.read(file);
  const report = [];
  const at = (name) => m.lods.findIndex(l => l.name === name);
  if (M.selections(m.lods[at('Fire Geometry')]).some(s => s.name === sel('gl'))) return report;
  let plane = null;
  const first = G.fromLod(m.lods[at('res 1')]);
  const sheet = islands(first).find(is => is.hi[0] - is.lo[0] > 2.5);
  const outline = extend(measure(first, sheet).outline);
  for (let i = 0; i < m.lods.length; i++) {
    const L = m.lods[i];
    if (L.name === 'Fire Geometry') { const r = fire(L, outline, report); m.lods[i] = r.lod; plane = r.plane; }
    else if (/^res [1248]$/.test(L.name) || /^Shadow/.test(L.name)) m.lods[i] = visual(L, report);
  }
  const pts = [], sels = {}, fx = [], fxSels = {};
  for (const id of IDS) {
    const mine = POINTS[id].map(([x, z]) => [x, plane.y(z) + lift(z) - plane.t / 2, z]);
    sels[sel(id)] = mine.map(p => pts.push(p) - 1);
    const c = [0, 1, 2].map(k => mine.reduce((s, p) => s + p[k], 0) / mine.length);
    fxSels['fx_' + id] = [fx.push(c) - 1];
    report.push(`fx_${id}: ${c.map(x => x.toFixed(3)).join(', ')}`);
  }
  M.appendGeometry(m.lods[at('HitPoints')], { points: pts, faces: [], pointSels: sels });
  M.appendGeometry(m.lods[at('Memory')], { points: fx, faces: [], pointSels: fxSels });
  M.write(m, file);
  return report;
}

function fixModelCfg(file) {
  let t = fs.readFileSync(file, 'utf8');
  if (t.includes('"ach_sl_gl"')) return false;
  const eol = t.includes('\r\n') ? '\r\n' : '\n';
  const boneAt = /("ach_armor_turret"\s*,\s*"otocvez"\s*,)/;
  if (!boneAt.test(t)) throw new Error('model.cfg: нет кости ach_armor_turret');
  const bones = IDS.map(id => `\t\t\t"${sel(id)}", "ach_armor", "${sel(id)}_d", "ach_armor",`).join(eol);
  t = t.replace(boneAt, (m0) => m0 + eol + bones);
  const anim = (name, selection, source, extra) => ['\t\t\tclass ' + name, '\t\t\t{', '\t\t\t\ttype = "hide";', `\t\t\t\tsource = "${source}";`,
    `\t\t\t\tselection = "${selection}";`, '\t\t\t\tminValue = 0;', '\t\t\t\tmaxValue = 1;', ...extra.map(x => '\t\t\t\t' + x), '\t\t\t};'].join(eol);
  const list = ['\t\t\t// ---- stage 12: glacis ERA sections ----',
    ...IDS.flatMap(id => [anim(sel(id) + '_hide', sel(id), sel(id) + '_source', ['hideValue = 0.9;']),
      anim(sel(id) + '_wreck', sel(id) + '_d', sel(id) + '_source', ['hideValue = 0;', 'unHideValue = 0.9;'])])].join(eol);
  const animAt = /([\t ]*\/\/ ---- caps of the new smoke tubes)/;
  if (!animAt.test(t)) throw new Error('model.cfg: нет места для анимаций');
  t = t.replace(animAt, (m0) => list + eol + m0);
  fs.writeFileSync(file, t);
  return true;
}

if (require.main === module) {
  const r = fixModel(process.argv[2]);
  console.log(r.length ? r.join('\n') : 'модель уже с секциями лба, без изменений');
  console.log(fixModelCfg(process.argv[3]) ? 'model.cfg: добавлены кости и анимации' : 'model.cfg: уже есть');
}
module.exports = { IDS, fixModel, fixModelCfg };
