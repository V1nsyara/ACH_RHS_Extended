// Этап 8: подвесные узлы по размерам образца. Вызывается из stage1_build.js после носа.
// Из образца взяты только размеры и места: балка под крылом 0,12 м шириной и 1,5–1,7 м длиной с острыми концами и двумя
// ушками, под гондолой — плоская рейка, по оси — только ушки (килевая балка у донора уже есть).
// Донорские плоские пластины со стойками удаляются. Законцовки (пилоны 1–2) не меняются.
// Развёртка — на тот же участок body2_co, что у донорских пластин. Здесь «f» — вперёд (= −z MLOD).
'use strict';
const M = require('../../../../_kit/lib/mlod.js');

// высота нашей поверхности над узлом (замер лучом по res 1): [f, y]
const SURF = {
  inner: [[-3.46, -.569], [-2.56, -.571], [-2.2, -.563], [-1.72, -.549]],
  mid: [[-3.96, -.574], [-3.4, -.577], [-2.68, -.564], [-2.23, -.547]],
  outer: [[-4.91, -.572], [-4.4, -.584], [-3.84, -.570], [-3.39, -.551]],
  nacelle: [[-2.38, -1.714], [-1.31, -1.729], [-.48, -1.729]],
  keel: [[-6.8, -.896], [-1.1, -.896]],
};
const interp = (f, T) => {
  if (f <= T[0][0]) return T[0][1];
  for (let i = 1; i < T.length; i++) if (f <= T[i][0]) return T[i - 1][1] + (f - T[i - 1][0]) / (T[i][0] - T[i - 1][0]) * (T[i][1] - T[i - 1][1]);
  return T[T.length - 1][1];
};

// крыльевая балка: задний конец f0, длина прямой части mid, высоты низа (сзади, спереди прямой части, на остром конце)
const wingBeam = (surf, f0, mid, y0, y1, y2) => ({
  surf, w: .12,
  // [f низа, f верха, половина ширины в долях, низ]
  sec: [[f0, f0, 0, y0], [f0 + .21, f0 + .21, 1, y0], [f0 + .21 + mid + .133, f0 + .21 + mid, 1, y1], [f0 + .21 + mid + .453, f0 + .21 + mid + .32, 0, y2]],
});
const LUG = { w: .08, len: .15, h: .037 };
const STATIONS = [
  // x, пилоны (левый, правый), балка, задние концы ушек, f точки подвески
  { x: 6.28, pylons: [3, 4], beam: wingBeam(SURF.outer, -4.91, 1.075, -.791, -.834, -.846), lugs: [-4.63, -3.91], hang: -4.06 },
  { x: 4.62, pylons: [5, 6], beam: wingBeam(SURF.mid, -3.96, 1.287, -.773, -.814, -.825), lugs: [-3.47, -2.75], hang: -3.06 },
  { x: 3.50, pylons: [7, 8], beam: wingBeam(SURF.inner, -3.46, 1.287, -.773, -.815, -.826), lugs: [-2.99, -2.27], hang: -2.56 },
  {
    x: 1.17, pylons: [9, 10], lugs: [-1.75, -1.03], hang: -1.51,
    beam: { surf: SURF.nacelle, w: .13, flush: .075, sec: [[-2.38, -2.38, 0], [-1.97, -1.97, 1], [-.80, -.80, 1], [-.48, -.48, 0]] },
  },
  { x: 0, pylons: [11], beam: null, surf: SURF.keel, lugs: [-2.33, -1.28], hang: -1.63 },
  { x: 0, pylons: [12], beam: null, surf: SURF.keel, lugs: [-6.78, -5.73], hang: -5.82 },
];

// низ балки в сечении k и на любом f
const bottomAt = (b, k) => (b.flush ? interp(b.sec[k][0], b.surf) - b.flush : b.sec[k][3]);
const bottom = (st, f) => (st.beam ? interp(f, st.beam.sec.map((s, k) => [s[0], bottomAt(st.beam, k)])) : interp(f, st.surf));

// точки подвески [x, y, z MLOD] по номерам 3–12: низ ушек
const POINTS = [];
for (const st of STATIONS) st.pylons.forEach((n, i) => { POINTS[n - 3] = [(i ? -1 : 1) * st.x, bottom(st, st.hang) - LUG.h, -st.hang]; });

const sub = (a, b) => a.map((v, i) => v - b[i]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// многогранник: грани плоские, out — точка внутри тела, по ней выбирается наружная сторона
function solid(points, quads, inside, sign, uv) {
  return quads.map(q => {
    const p = q.map(i => points[i]);
    const n = cross(sub(p[1], p[0]), sub(p[p.length - 1], p[0]));
    const centre = [0, 1, 2].map(k => p.reduce((s, x) => s + x[k], 0) / p.length);
    let inward = n.map(v => v / (Math.hypot(...n) || 1));
    if (dot(inward, sub(inside, centre)) < 0) inward = inward.map(v => -v);
    const v = Math.sign(dot(n, inward)) === sign ? q : q.slice().reverse();
    return { v, n: v.map(() => inward), uv: v.map(i => uv(points[i])) };
  });
}

// Балки — на ровной краске низа носовой части (тон как у низа крыла в обеих окрасках, в тепловизоре холодная):
// участок донорских пластин в 2,5 раза темнее крыла. Ушки остаются на нём, это металл.
const beamUv = (t, top) => [1.502 + .141 * t, top ? .616 : .628];

function beamGeometry(st, x, sign) {
  const b = st.beam, points = [], at = [];
  for (let k = 0; k < b.sec.length; k++) {
    const [fb, ft, half] = b.sec[k], yb = bottomAt(b, k), yt = interp(ft, b.surf) + .02;
    const sides = half ? [1, -1] : [0];
    at.push(sides.map(s => {
      points.push([x + s * b.w / 2, yb, -fb], [x + s * b.w / 2, yt, -ft]);
      return { b: points.length - 2, t: points.length - 1 };
    }));
  }
  const [R, A, B, F] = at, quads = [];
  for (const s of [0, 1]) quads.push([R[0].b, A[s].b, A[s].t, R[0].t], [A[s].b, B[s].b, B[s].t, A[s].t], [B[s].b, F[0].b, F[0].t, B[s].t]);
  for (const e of ['b', 't']) quads.push([R[0][e], A[0][e], A[1][e]], [A[0][e], B[0][e], B[1][e], A[1][e]], [B[0][e], F[0][e], B[1][e]]);
  const mid = (b.sec[1][0] + b.sec[2][0]) / 2;
  const inside = [x, (bottom(st, mid) + interp(mid, b.surf)) / 2, -mid];
  const f0 = b.sec[0][0], f1 = b.sec[3][0];
  return { points, faces: solid(points, quads, inside, sign, (p) => beamUv((-p[2] - f0) / (f1 - f0), p[1] > interp(-p[2], b.surf))) };
}

function lugGeometry(st, x, f0, sign) {
  const f1 = f0 + LUG.len, points = [];
  for (const f of [f0, f1]) for (const s of [-1, 1]) {
    const y = bottom(st, f);
    points.push([x + s * LUG.w / 2, y - LUG.h, -f], [x + s * LUG.w / 2, y + .012, -f]);
  }
  // 0 1 — зад левый низ/верх, 2 3 — зад правый, 4 5 — перед левый, 6 7 — перед правый
  const quads = [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2]];
  const inside = [x, bottom(st, (f0 + f1) / 2) - LUG.h / 2, -(f0 + f1) / 2];
  return { points, faces: solid(points, quads, inside, sign, (p) => [1.022 + .021 * (-p[2] - f0) / LUG.len, p[1] > inside[1] ? .038 : .045]) };
}

// дальний LOD: одна двусторонняя пластина по боковому обводу балки
function plateGeometry(st, x, sign) {
  const b = st.beam, f0 = b.sec[0][0], f1 = b.sec[3][0];
  const points = [[x, bottomAt(b, 0), -f0], [x, bottomAt(b, 3), -f1], [x, interp(b.sec[3][1], b.surf) + .02, -b.sec[3][1]], [x, interp(f0, b.surf) + .02, -f0]];
  const faces = [1, -1].flatMap(s => solid(points, [[0, 1, 2, 3]], [x - s, -1, -(f0 + f1) / 2], sign, (p) => beamUv((-p[2] - f0) / (f1 - f0), p[1] > interp(-p[2], b.surf))));
  return { points, faces };
}

// куски донорских пластин и стоек: отдельные тела узкой формы у своих станций
function donorParts(L) {
  const key = (i) => M.pt(L, i).map(v => v.toFixed(3)).join();
  const par = new Map(), find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
  for (const f of L.faces) {
    const ks = f.v.slice(0, f.n).map(v => key(v[0]));
    for (const k of ks) if (!par.has(k)) par.set(k, k);
    for (const k of ks) par.set(find(k), find(ks[0]));
  }
  const parts = new Map();
  L.faces.forEach((f, i) => {
    if (/^proxy/i.test(f.tex)) return;
    const r = find(key(f.v[0][0]));
    let c = parts.get(r);
    if (!c) parts.set(r, c = { faces: [], pts: new Set(), mn: [99, 99, 99], mx: [-99, -99, -99] });
    c.faces.push(i);
    for (const v of f.v.slice(0, f.n)) {
      c.pts.add(v[0]);
      M.pt(L, v[0]).forEach((q, k) => { c.mn[k] = Math.min(c.mn[k], q); c.mx[k] = Math.max(c.mx[k], q); });
    }
  });
  const WHERE = [[[3.37, 4.49, 6.01], -4.9, -.8, -.94, -.5], [[1.17], -2.1, .82, -1.94, -1.66], [[0], -2.1, .82, -1.06, -.8]];
  return [...parts.values()].filter(c => {
    const x = Math.abs(c.mn[0] + c.mx[0]) / 2;
    if (c.mx[0] - c.mn[0] > .065) return false;
    return WHERE.some(([xs, f0, f1, y0, y1]) => xs.some(s => Math.abs(x - s) < .035) && -c.mx[2] >= f0 && -c.mn[2] <= f1 && c.mn[1] >= y0 && c.mx[1] <= y1);
  });
}

const PLAN = { 'res 1': 'full', 'res 2': 'full', 'res 3': 'beam', 'res 4': 'plate' };

function rebuild(L, E, sign, kind) {
  const old = donorParts(L);
  if (old.length < 9) throw new Error(`${L.name}: донорских пилонов найдено ${old.length}`);
  const faces = old.flatMap(c => c.faces), pts = [...new Set(old.flatMap(c => [...c.pts]))];
  const { tex, mat } = L.faces[faces.find(i => /body2/i.test(L.faces[i].tex))];
  const also = M.selections(L).filter(x => pts.filter(p => x.tag.data[p]).length > .85 * pts.length).map(x => x.name);
  const dF = new Uint8Array(L.faces.length), dP = new Uint8Array(L.points.length / 3);
  for (const i of faces) dF[i] = 1;
  for (const p of pts) dP[p] = 1;
  E.deleteInLod(L, dF, dP);
  const add = (g) => E.appendGeometry(L, { points: g.points, faces: g.faces.map(fc => ({ ...fc, tex, mat, sels: also })) });
  for (const st of STATIONS) for (const x of st.x ? [st.x, -st.x] : [0]) {
    if (st.beam) add(kind === 'plate' ? plateGeometry(st, x, sign) : beamGeometry(st, x, sign));
    if (kind === 'full') for (const f of st.lugs) add(lugGeometry(st, x, f, sign));
  }
  return faces.length;
}

function rebuildPylons(model, E, sign) {
  for (const L of model.lods) if (PLAN[L.name]) rebuild(L, E, sign, PLAN[L.name]);
}

module.exports = { rebuildPylons, POINTS };
