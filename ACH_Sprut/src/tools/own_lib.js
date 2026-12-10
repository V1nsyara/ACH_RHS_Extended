// Этап 6: общая часть — чтение own.obj (тела «кость|имя» с развёрткой и нормалями), габариты, ориентированные
// коробки (OBB), группы прутьев решёток, запись OBJ того же вида. Координаты — донора (X влево, Y вверх, Z вперёд);
// в MLOD z меняет знак при вклейке (stage6_build.js).
'use strict';
const fs = require('fs');

// ---------- OBJ ----------
// тело: { full, bone, name, pts: [[x,y,z]], faces: [{ v: [локальный индекс], uv: [[u,v]|null], n: [[x,y,z]|null] }] }
function readObj(file) {
  const v = [], vt = [], vn = [], bodies = [];
  let cur;
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const k = line.slice(0, 2);
    if (k === 'v ') v.push(line.slice(2).trim().split(/\s+/).map(Number));
    else if (k === 'vt') vt.push(line.slice(3).trim().split(/\s+/).map(Number));
    else if (k === 'vn') vn.push(line.slice(3).trim().split(/\s+/).map(Number));
    else if (k === 'o ') {
      const full = line.slice(2).trim(), [bone, ...rest] = full.split('|');
      cur = { full, bone, name: rest.join('|'), pts: [], faces: [], map: new Map() };
      bodies.push(cur);
    } else if (k === 'f ' && cur) {
      const c = line.slice(2).trim().split(/\s+/).map((s) => s.split('/').map((x) => (x ? Number(x) - 1 : -1)));
      const idx = c.map((q) => { let j = cur.map.get(q[0]); if (j === undefined) { j = cur.pts.length; cur.pts.push(v[q[0]]); cur.map.set(q[0], j); } return j; });
      cur.faces.push({ v: idx, uv: c.map((q) => (q[1] >= 0 && vt[q[1]] ? [vt[q[1]][0], vt[q[1]][1]] : null)), n: c.map((q) => (q[2] >= 0 && vn[q[2]] ? vn[q[2]] : null)) });
    }
  }
  for (const b of bodies) delete b.map;
  return bodies;
}

function writeObj(file, bodies, header) {
  const L = [header ? '# ' + header : '# ACH_Sprut'];
  let nv = 0, nt = 0, nn = 0;
  const f5 = (x) => x.toFixed(5);
  for (const b of bodies) {
    L.push('o ' + b.full);
    const base = nv;
    for (const p of b.pts) { L.push('v ' + p.map(f5).join(' ')); nv++; }
    for (const f of b.faces) {
      const c = f.v.map((i, k) => {
        let s = String(base + i + 1);
        const uv = f.uv && f.uv[k], n = f.n && f.n[k];
        if (uv) { L.push('vt ' + uv[0].toFixed(6) + ' ' + uv[1].toFixed(6)); nt++; s += '/' + nt; } else if (n) s += '/';
        if (n) { L.push('vn ' + n.map((x) => x.toFixed(4)).join(' ')); nn++; s += '/' + nn; }
        return s;
      });
      L.push('f ' + c.join(' '));
    }
  }
  fs.writeFileSync(file, L.join('\n') + '\n');
}

// ---------- векторы ----------
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a) => Math.hypot(a[0], a[1], a[2]);
const unit = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

function bbox(pts) {
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (const p of pts) for (let k = 0; k < 3; k++) { if (p[k] < mn[k]) mn[k] = p[k]; if (p[k] > mx[k]) mx[k] = p[k]; }
  return { mn, mx, size: mx.map((x, k) => x - mn[k]) };
}

// собственные векторы симметричной 3x3 (Якоби)
function eig3(S) {
  const A = S.map((r) => r.slice()), V = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  for (let it = 0; it < 40; it++) {
    let p = 0, q = 1, mx = Math.abs(A[0][1]);
    if (Math.abs(A[0][2]) > mx) { p = 0; q = 2; mx = Math.abs(A[0][2]); }
    if (Math.abs(A[1][2]) > mx) { p = 1; q = 2; mx = Math.abs(A[1][2]); }
    if (mx < 1e-14) break;
    const th = (A[q][q] - A[p][p]) / (2 * A[p][q]);
    const t = Math.sign(th || 1) / (Math.abs(th) + Math.sqrt(th * th + 1)), c = 1 / Math.sqrt(t * t + 1), s = t * c;
    for (let k = 0; k < 3; k++) { const a = A[k][p], b = A[k][q]; A[k][p] = c * a - s * b; A[k][q] = s * a + c * b; }
    for (let k = 0; k < 3; k++) { const a = A[p][k], b = A[q][k]; A[p][k] = c * a - s * b; A[q][k] = s * a + c * b; }
    for (let k = 0; k < 3; k++) { const a = V[k][p], b = V[k][q]; V[k][p] = c * a - s * b; V[k][q] = s * a + c * b; }
  }
  return { values: [A[0][0], A[1][1], A[2][2]], vectors: [[V[0][0], V[1][0], V[2][0]], [V[0][1], V[1][1], V[2][1]], [V[0][2], V[1][2], V[2][2]]] };
}

// ориентированная коробка: оси — главные направления облака точек, затем габарит по каждой оси
function obb(pts) {
  const n = pts.length, c = [0, 0, 0];
  for (const p of pts) for (let k = 0; k < 3; k++) c[k] += p[k] / n;
  const S = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  for (const p of pts) { const d = sub(p, c); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) S[i][j] += d[i] * d[j] / n; }
  let ax = eig3(S).vectors.map(unit);
  // ось, ближайшая к мировой, берётся за мировую: прямоугольные тела остаются ровными
  ax = ax.map((a) => { const m = a.map(Math.abs); const i = m.indexOf(Math.max(...m)); if (m[i] > 0.9999) { const w = [0, 0, 0]; w[i] = Math.sign(a[i]); return w; } return a; });
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const p of pts) for (let k = 0; k < 3; k++) { const t = dot(sub(p, c), ax[k]); if (t < lo[k]) lo[k] = t; if (t > hi[k]) hi[k] = t; }
  return { c, ax, lo, hi, ext: hi.map((h, k) => h - lo[k]) };
}

// 8 углов и 6 четырёхугольников (обход против часовой стрелки снаружи в координатах донора: cross(p1-p0, p2-p0) наружу)
function boxFromObb(B, shrink = 0, grow = [0, 0, 0]) {
  const lo = B.lo.map((x, k) => x + shrink - grow[k]), hi = B.hi.map((x, k) => x - shrink + grow[k]);
  for (let k = 0; k < 3; k++) if (hi[k] <= lo[k]) { const m = (hi[k] + lo[k]) / 2; lo[k] = m - 0.0005; hi[k] = m + 0.0005; }
  // оси должны образовать правую тройку, иначе обход выйдет наизнанку
  const right = dot(cross(B.ax[0], B.ax[1]), B.ax[2]) > 0;
  const P = (i, j, k) => { const t = [i ? hi[0] : lo[0], j ? hi[1] : lo[1], k ? hi[2] : lo[2]]; let q = B.c.slice(); for (let a = 0; a < 3; a++) q = add(q, mul(B.ax[a], t[a])); return q; };
  const pts = [P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0), P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)];
  // грани наружу для правой тройки
  let quads = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]];
  if (!right) quads = quads.map((q) => q.slice().reverse());
  return { pts, quads };
}

function triArea(a, b, c) { return len(cross(sub(b, a), sub(c, a))) / 2; }
function bodyTris(b) { return b.faces.reduce((s, f) => s + f.v.length - 2, 0); }
function bodyArea(b) { let s = 0; for (const f of b.faces) for (let k = 1; k + 1 < f.v.length; k++) s += triArea(b.pts[f.v[0]], b.pts[f.v[k]], b.pts[f.v[k + 1]]); return s; }

// объём замкнутого тела (знак зависит от обхода: берётся модуль)
function bodyVolume(b) {
  let v = 0;
  for (const f of b.faces) for (let k = 1; k + 1 < f.v.length; k++) v += dot(b.pts[f.v[0]], cross(b.pts[f.v[k]], b.pts[f.v[k + 1]])) / 6;
  return Math.abs(v);
}

// прямоугольник развёртки самой большой грани тела (для упрощённых тел: вся поверхность берёт цвет с этого участка)
function uvPatch(b) {
  let best = null, area = -1;
  for (const f of b.faces) {
    if (!f.uv[0]) continue;
    const a = bodyArea({ pts: b.pts, faces: [f] });
    if (a > area) { area = a; best = f; }
  }
  if (!best) return null;
  const u = best.uv.map((q) => q[0]), v = best.uv.map((q) => q[1]);
  return [Math.min(...u), Math.max(...u), Math.min(...v), Math.max(...v)];
}

// Тело вращения -> то же с меньшим числом сторон. Ось — главная ось OBB, у которой два других размера равны;
// профиль — кольца точек по оси. Возвращает null, если тело не вращения (радиус внутри кольца не постоянен).
// inscribed: радиус умножается на cos(pi/sides) — многогранник лежит внутри исходной поверхности (для теней).
function lathe(b, sides, inscribed = false) {
  const B = obb(b.pts);
  let k = -1, best = 1;
  for (let a = 0; a < 3; a++) {
    const i = (a + 1) % 3, j = (a + 2) % 3, d = Math.abs(B.ext[i] - B.ext[j]) / Math.max(B.ext[i], B.ext[j]);
    if (d < best) { best = d; k = a; }
  }
  if (k < 0 || best > 0.03) return null;
  const ax = B.ax[k], u = B.ax[(k + 1) % 3], w = B.ax[(k + 2) % 3];
  // ось вращения — через середину габарита вдоль двух других осей
  const mid = [0, 1, 2].map((a) => (a === k ? 0 : (B.lo[a] + B.hi[a]) / 2));
  const origin = add(B.c, add(mul(B.ax[0], mid[0]), add(mul(B.ax[1], mid[1]), mul(B.ax[2], mid[2]))));
  const pr = b.pts.map((p) => { const d = sub(p, origin); const t = dot(d, ax); const r = Math.hypot(dot(d, u), dot(d, w)); return { t, r }; });
  const order = pr.map((_, i) => i).sort((x, y) => pr[x].t - pr[y].t);
  const rings = [];
  for (const i of order) {
    const last = rings[rings.length - 1];
    if (last && Math.abs(pr[i].t - last.t) < 0.0002) { if (Math.abs(pr[i].r - last.r) > 0.0006 + 0.02 * last.r) return null; last.n++; } else rings.push({ t: pr[i].t, r: pr[i].r, n: 1 });
  }
  if (rings.length < 2) return null;
  const k0 = inscribed ? Math.cos(Math.PI / sides) : 1;
  const pts = [], faces = [], ringIdx = [];
  const patch = uvPatch(b);
  const uvq = patch ? [[patch[0], patch[2]], [patch[1], patch[2]], [patch[1], patch[3]], [patch[0], patch[3]]] : null;
  for (const R of rings) {
    const idx = [];
    if (R.r < 0.0005) { idx.push(pts.length); pts.push(add(origin, mul(ax, R.t))); } else
      for (let j = 0; j < sides; j++) { const a = 2 * Math.PI * j / sides; idx.push(pts.length); pts.push(add(origin, add(mul(ax, R.t), add(mul(u, Math.cos(a) * R.r * k0), mul(w, Math.sin(a) * R.r * k0))))); }
    ringIdx.push(idx);
  }
  const uvOf = (q) => (uvq ? q.map((c) => uvq[c]) : [null, null, null, null]);
  const sideFaces = [], capLo = [], capHi = [];
  for (let i = 0; i + 1 < ringIdx.length; i++) {
    const A = ringIdx[i], C = ringIdx[i + 1];
    for (let j = 0; j < sides; j++) {
      const j1 = (j + 1) % sides;
      if (A.length === 1 && C.length === 1) continue;
      if (A.length === 1) sideFaces.push({ v: [A[0], C[j], C[j1]], uv: uvq ? [uvq[0], uvq[1], uvq[2]] : [null, null, null], n: [null, null, null] });
      else if (C.length === 1) sideFaces.push({ v: [A[j], C[0], A[j1]], uv: uvq ? [uvq[0], uvq[1], uvq[2]] : [null, null, null], n: [null, null, null] });
      else sideFaces.push({ v: [A[j], C[j], C[j1], A[j1]], uv: uvOf([0, 1, 2, 3]), n: [null, null, null, null] });
    }
  }
  for (const [ri, dst] of [[0, capLo], [ringIdx.length - 1, capHi]]) {
    const R = ringIdx[ri];
    if (R.length < 3) continue;
    for (let j = 1; j + 1 < R.length; j++) dst.push({ v: [R[0], R[j], R[j + 1]], uv: uvq ? [uvq[0], uvq[1], uvq[2]] : [null, null, null], n: [null, null, null] });
  }
  const nrm = (f) => unit(cross(sub(pts[f.v[1]], pts[f.v[0]]), sub(pts[f.v[2]], pts[f.v[0]])));
  const flip = (f) => ({ v: f.v.slice().reverse(), uv: f.uv.slice().reverse(), n: f.n.slice().reverse() });
  const cen = (f) => f.v.reduce((q, i) => add(q, mul(pts[i], 1 / f.v.length)), [0, 0, 0]);
  let sf = sideFaces.find((f) => len(cross(sub(pts[f.v[1]], pts[f.v[0]]), sub(pts[f.v[2]], pts[f.v[0]]))) > 1e-9);
  if (sf) {
    const d = sub(cen(sf), origin), radial = sub(d, mul(ax, dot(d, ax)));
    if (dot(nrm(sf), radial) < 0) for (let i = 0; i < sideFaces.length; i++) sideFaces[i] = flip(sideFaces[i]);
  }
  for (let i = 0; i < capLo.length; i++) if (dot(nrm(capLo[i]), ax) > 0) capLo[i] = flip(capLo[i]);
  for (let i = 0; i < capHi.length; i++) if (dot(nrm(capHi[i]), ax) < 0) capHi[i] = flip(capHi[i]);
  const out = { ...b, pts, faces: [...sideFaces, ...capLo, ...capHi] };
  for (const f of out.faces) { const n = nrm(f); f.n = f.v.map(() => n); }
  return out;
}

// ---------- выпуклая оболочка ----------
// Точки -> { pts, tris } (треугольники наружу: cross(p1-p0, p2-p0) смотрит из тела). Инкрементальный алгоритм, допуск eps (м).
function hull3(input, eps = 1e-7) {
  // без совпадающих точек
  const seen = new Set(), P = [];
  for (const p of input) { const k = p.map((x) => Math.round(x / 1e-6)).join(','); if (!seen.has(k)) { seen.add(k); P.push(p); } }
  if (P.length < 4) throw new Error('hull3: меньше 4 точек');
  // начальный тетраэдр: самые далёкие точки
  let i0 = 0, i1 = 0, best = -1;
  for (let i = 0; i < P.length; i++) { const d = len(sub(P[i], P[0])); if (d > best) { best = d; i1 = i; } }
  best = -1; let i2 = -1;
  for (let i = 0; i < P.length; i++) { const d = len(cross(sub(P[i1], P[i0]), sub(P[i], P[i0]))); if (d > best) { best = d; i2 = i; } }
  best = -1; let i3 = -1;
  const n0 = unit(cross(sub(P[i1], P[i0]), sub(P[i2], P[i0])));
  for (let i = 0; i < P.length; i++) { const d = Math.abs(dot(n0, sub(P[i], P[i0]))); if (d > best) { best = d; i3 = i; } }
  if (best < 1e-6) throw new Error('hull3: точки лежат в одной плоскости');
  const centre = mul(add(add(P[i0], P[i1]), add(P[i2], P[i3])), 0.25);
  let faces = [];
  const mk = (a, b, c) => {
    let n = cross(sub(P[b], P[a]), sub(P[c], P[a]));
    if (dot(n, sub(centre, P[a])) > 0) { const t = b; b = c; c = t; n = mul(n, -1); }
    const l = len(n); n = mul(n, 1 / (l || 1));
    return { v: [a, b, c], n, d: dot(n, P[a]), alive: true };
  };
  faces.push(mk(i0, i1, i2), mk(i0, i1, i3), mk(i0, i2, i3), mk(i1, i2, i3));
  const used = new Set([i0, i1, i2, i3]);
  for (let pi = 0; pi < P.length; pi++) {
    if (used.has(pi)) continue;
    const vis = faces.filter((f) => f.alive && dot(f.n, P[pi]) - f.d > eps);
    if (!vis.length) continue;
    const edges = new Map();
    for (const f of vis) for (let k = 0; k < 3; k++) edges.set(f.v[k] + '_' + f.v[(k + 1) % 3], [f.v[k], f.v[(k + 1) % 3]]);
    const horizon = [...edges].filter(([key, [a, b]]) => !edges.has(b + '_' + a)).map(([, e]) => e);
    for (const f of vis) f.alive = false;
    for (const [a, b] of horizon) {
      let n = cross(sub(P[b], P[a]), sub(P[pi], P[a])), l = len(n);
      if (l < 1e-12) continue;
      n = mul(n, 1 / l);
      faces.push({ v: [a, b, pi], n, d: dot(n, P[a]), alive: true });
    }
    used.add(pi);
    if (faces.length > 4000) faces = faces.filter((f) => f.alive);
  }
  faces = faces.filter((f) => f.alive);
  const remap = new Map(), pts = [];
  const tris = faces.map((f) => f.v.map((i) => { if (!remap.has(i)) { remap.set(i, pts.length); pts.push(P[i]); } return remap.get(i); }));
  return { pts, tris };
}

// опорные точки: по одной самой дальней точке в каждом из n направлений (равномерно по сфере) — оболочка из десятков вершин
function supportPoints(pts, n = 48) {
  const dirs = [];
  for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + 0.5) / n, r = Math.sqrt(1 - y * y), a = i * Math.PI * (3 - Math.sqrt(5)); dirs.push([r * Math.cos(a), y, r * Math.sin(a)]); }
  for (const d of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) dirs.push(d);
  const out = new Map();
  for (const d of dirs) { let bi = 0, bv = -1e9; pts.forEach((p, i) => { const v = dot(p, d); if (v > bv) { bv = v; bi = i; } }); out.set(bi, pts[bi]); }
  return [...out.values()];
}

module.exports = { readObj, writeObj, sub, add, mul, dot, cross, len, unit, bbox, eig3, obb, boxFromObb, triArea, bodyTris, bodyArea, bodyVolume, uvPatch, lathe, hull3, supportPoints };
