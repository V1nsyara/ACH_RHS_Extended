// Замкнутые тела для корпуса Avenger. Координаты: X влево, Y вверх, Z вперёд (как в замерах).
// Тело = список многоугольников { p: [[x,y,z]...], out: [x,y,z] (куда смотрит наружу), n?: нормали по вершинам, in?: внутренняя сторона }.
'use strict';

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a) => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const mean = (p) => p.reduce((s, q) => [s[0] + q[0] / p.length, s[1] + q[1] / p.length, s[2] + q[2] / p.length], [0, 0, 0]);

// ящик с фаской c по всем рёбрам (c = 0 — простой ящик)
function box(x0, x1, y0, y1, z0, z1, c = 0) {
  const lo = [x0, y0, z0], hi = [x1, y1, z1], mid = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2];
  // угол (sx,sy,sz), точка на грани оси a: по этой оси — на габарите, по двум другим — отступ c
  const at = (s, a) => [0, 1, 2].map(k => { const v = s[k] ? hi[k] : lo[k]; return k === a ? v : v + (s[k] ? -c : c); });
  const polys = [];
  const add = (p) => polys.push({ p, out: sub(mean(p), mid) });
  for (let a = 0; a < 3; a++) for (const s of [0, 1]) {
    const [b, d] = [0, 1, 2].filter(k => k !== a);
    const p = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([i, j]) => { const v = [0, 0, 0]; v[a] = s; v[b] = i; v[d] = j; return at(v, a); });
    add(p);
    polys[polys.length - 1].out = [0, 1, 2].map(k => (k === a ? (s ? 1 : -1) : 0));
  }
  if (c > 0) {
    for (let a = 0; a < 3; a++) {                    // рёбра вдоль оси a
      const [b, d] = [0, 1, 2].filter(k => k !== a);
      for (const i of [0, 1]) for (const j of [0, 1]) {
        const v0 = [0, 0, 0], v1 = [0, 0, 0];
        v0[b] = v1[b] = i; v0[d] = v1[d] = j; v1[a] = 1;
        add([at(v0, b), at(v1, b), at(v1, d), at(v0, d)]);
      }
    }
    for (const x of [0, 1]) for (const y of [0, 1]) for (const z of [0, 1]) add([at([x, y, z], 0), at([x, y, z], 1), at([x, y, z], 2)]);
  }
  return polys;
}

// вертикальный цилиндр (ось Y)
function cylinder(cx, cz, r, y0, y1, n) {
  const ring = (y) => Array.from({ length: n }, (_, i) => { const a = 2 * Math.PI * i / n; return [cx + r * Math.cos(a), y, cz + r * Math.sin(a)]; });
  const lo = ring(y0), hi = ring(y1), polys = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n, p = [lo[i], lo[j], hi[j], hi[i]];
    const nr = (q) => unit([q[0] - cx, 0, q[2] - cz]);
    polys.push({ p, out: unit(sub(mean(p), [cx, (y0 + y1) / 2, cz])), n: p.map(nr) });
  }
  for (const [rg, up] of [[lo, -1], [hi, 1]]) for (let i = 1; i + 1 < n; i++) polys.push({ p: [rg[0], rg[i], rg[i + 1]], out: [0, up, 0] });
  return polys;
}

// горизонтальный цилиндр (ось X)
function rod(x0, x1, cy, cz, r, n) {
  const ring = (x) => Array.from({ length: n }, (_, i) => { const a = 2 * Math.PI * i / n; return [x, cy + r * Math.cos(a), cz + r * Math.sin(a)]; });
  const lo = ring(x0), hi = ring(x1), polys = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n, p = [lo[i], lo[j], hi[j], hi[i]];
    polys.push({ p, out: unit(sub(mean(p), [(x0 + x1) / 2, cy, cz])), n: p.map(q => unit([0, q[1] - cy, q[2] - cz])) });
  }
  for (const [rg, s] of [[lo, -1], [hi, 1]]) for (let i = 1; i + 1 < n; i++) polys.push({ p: [rg[0], rg[i], rg[i + 1]], out: [s * Math.sign(x1 - x0), 0, 0] });
  return polys;
}

// выпуклый многоугольник в плоскости XY, выдавленный по Z
function prism(pts, z0, z1) {
  const c = mean(pts.map(([x, y]) => [x, y, 0])), polys = [];
  const a = pts.map(([x, y]) => [x, y, z0]), b = pts.map(([x, y]) => [x, y, z1]);
  for (let i = 0; i < pts.length; i++) {
    const j = (i + 1) % pts.length, p = [a[i], a[j], b[j], b[i]];
    const m = mean(p);
    polys.push({ p, out: [m[0] - c[0], m[1] - c[1], 0] });
  }
  for (let i = 1; i + 1 < pts.length; i++) {
    polys.push({ p: [a[0], a[i], a[i + 1]], out: [0, 0, -1] });
    polys.push({ p: [b[0], b[i], b[i + 1]], out: [0, 0, 1] });
  }
  return polys;
}

// толстый профиль: ломаные outer и inner одной длины (XY), выдавленные по Z. smooth — гладкие нормали по профилю.
function shell(outer, inner, z0, z1, smooth = true) {
  const polys = [];
  const segN = (l, i) => { const t = [l[i + 1][0] - l[i][0], l[i + 1][1] - l[i][1]]; return unit([-t[1], t[0], 0]); };
  // нормаль сегмента наружу: от внутренней ломаной к наружной
  const outward = (i) => {
    let n = segN(outer, i);
    const d = [(outer[i][0] + outer[i + 1][0] - inner[i][0] - inner[i + 1][0]) / 2, (outer[i][1] + outer[i + 1][1] - inner[i][1] - inner[i + 1][1]) / 2, 0];
    return dot(n, d) < 0 ? [-n[0], -n[1], 0] : n;
  };
  const ns = outer.slice(0, -1).map((_, i) => outward(i));
  const vn = (k, i) => {                                 // нормаль вершины k на сегменте i
    const near = [ns[k - 1], ns[k]].filter(n => n && dot(n, ns[i]) > 0.7);
    return smooth ? unit(near.reduce((s, n) => [s[0] + n[0], s[1] + n[1], 0], [0, 0, 0])) : ns[i];
  };
  for (let i = 0; i + 1 < outer.length; i++) {
    for (const [line, sign, isIn] of [[outer, 1, false], [inner, -1, true]]) {
      const p = [[line[i][0], line[i][1], z0], [line[i + 1][0], line[i + 1][1], z0], [line[i + 1][0], line[i + 1][1], z1], [line[i][0], line[i][1], z1]];
      const n = [vn(i, i), vn(i + 1, i), vn(i + 1, i), vn(i, i)].map(v => [v[0] * sign, v[1] * sign, 0]);
      polys.push({ p, out: ns[i].map(v => v * sign), n, in: isIn });
    }
    for (const [z, d] of [[z0, -1], [z1, 1]]) {
      const p = [[...outer[i], z], [...outer[i + 1], z], [...inner[i + 1], z], [...inner[i], z]];
      polys.push({ p, out: [0, 0, d] });
    }
  }
  for (const [k, k2] of [[0, 1], [outer.length - 1, outer.length - 2]]) {
    const p = [[...outer[k], z0], [...inner[k], z0], [...inner[k], z1], [...outer[k], z1]];
    polys.push({ p, out: [outer[k][0] - outer[k2][0], outer[k][1] - outer[k2][1], 0] });
  }
  return polys;
}

module.exports = { box, cylinder, rod, prism, shell, sub, cross, dot, unit, mean };
