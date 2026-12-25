// Общее для сборщиков корпуса и орудия: система замеров, краска донора и тела из solids.js в сетку MLOD.
// Координаты: X влево, Y вверх от земли, Z вперёд (MLOD m1152: z = -Z, y = Y - 1,66).
'use strict';
const G = require('../../../../_kit/lib/mlod_mesh.js');
const M_ = require('../../../../_kit/lib/mlod.js');
const S = require('../../../avenger/src/tools/solids.js');

const GY = 1.66;                                         // земля у ODOL m1152 (автоцентр) на -1,66
const toG = (p) => [p[0], p[1] + GY, -p[2]];             // MLOD -> замеры
const toM = (p) => [p[0], p[1] - GY, -p[2]];             // замеры -> MLOD
const flip = (p) => [p[0], p[1], -p[2]];                 // направления
const REST_HINGE = [0, 1.875, 0.270];                    // ось откидного верха опоры ствола (вдоль X)

const isProxy = (f) => [...f.sel].some(n => n.startsWith('proxy:'));
const matKey = (f) => ((f.tex || '').split('\\').pop() + '|' + (f.mat || '').split('\\').pop()).toLowerCase();
const ensureSel = (mesh, name) => { if (!mesh.selNames.includes(name)) mesh.selNames.push(name); };

// знак обхода по замкнутым телам Geometry донора (объём со знаком по порядку вершин) и сверка с нормалями, смотрящими внутрь
function windingSign(model) {
  const g = model.lods.find(l => l.name === 'Geometry');
  let v = 0;
  for (const f of g.faces) for (let k = 1; k + 1 < f.n; k++) {
    const [a, b, c] = [f.v[0], f.v[k], f.v[k + 1]].map(q => M_.pt(g, q[0]));
    v += S.dot(a, S.cross(b, c));
  }
  const sign = Math.sign(v), L = model.lods[0];
  let agree = 0, total = 0;
  for (const f of L.faces) {
    if (f.n < 3 || !f.tex) continue;
    const [a, b, c] = [0, 1, 2].map(k => M_.pt(L, f.v[k][0]));
    const gn = S.cross(S.sub(b, a), S.sub(c, a)).map(x => x * sign);
    const n = [L.normals[f.v[0][1] * 3], L.normals[f.v[0][1] * 3 + 1], L.normals[f.v[0][1] * 3 + 2]];
    if (Math.abs(S.dot(S.unit(gn), n)) > 0.5) { total++; if (S.dot(gn, n) < 0) agree++; }
  }
  if (agree / total < 0.95) throw new Error(`обход/нормали не сходятся: ${agree} из ${total}`);
  return sign;
}

// краска своих деталей: самая большая грань с наружной текстурой кузова, UV пятном вокруг её центра
function paintOf(mesh, re) {
  const f = mesh.faces.filter(q => re.test(q.tex + ' ' + q.mat) && !isProxy(q)).sort((a, b) => G.area(mesh, b) - G.area(mesh, a))[0];
  if (!f) return null;
  return { tex: f.tex, mat: f.mat, flags: f.flags, key: matKey(f), sel: [...f.sel].filter(n => /^camo\d*$|^zbytek$/i.test(n)),
    uv: f.v.reduce((s, c) => [s[0] + c.uvFace[0] / f.v.length, s[1] + c.uvFace[1] / f.v.length], [0, 0]) };
}

// добавить тело: многоугольники из solids.js (система замеров); возвращает грани и новые точки
function solid(mesh, polys, paint, sels, weld, sign) {
  const faces = [], added = [];
  const point = (p) => {
    const k = p.map(x => Math.round(x * 1e4)).join();
    let i = weld.get(k);
    if (i === undefined) { i = G.addPoint(mesh, toM(p), {}); weld.set(k, i); added.push(i); }
    return i;
  };
  for (const q of polys) {
    const pts = q.p.map(toM), ns = q.n ? q.n.map(flip) : null, out = flip(q.out);
    const g = S.cross(S.sub(pts[1], pts[0]), S.sub(pts[2], pts[0])).map(x => x * sign);
    if (Math.hypot(...g) < 1e-9) continue;
    const face = S.unit(S.dot(g, out) < 0 ? g.map(x => -x) : g);
    const src = q.p.map((_, i) => i);
    if (S.dot(g, out) < 0) src.reverse();
    const ax = face.map(Math.abs).indexOf(Math.max(...face.map(Math.abs)));
    const v = src.map((i) => {
      const n = (ns ? ns[i] : face).map(x => -x);                 // внутрь
      const [a, b] = [0, 1, 2].filter(k => k !== ax);
      const uv = paint ? [paint.uv[0] + pts[i][a] * 0.004, paint.uv[1] + pts[i][b] * 0.004] : [0, 0];
      return { i: point(q.p[i]), n, uv: mesh.uvIds.map(() => uv.slice()), uvFace: uv };
    });
    for (const c of v) for (const s of sels) mesh.points[c.i].w[s] = 1;
    faces.push({ v, tex: paint ? paint.tex : '', mat: paint ? paint.mat : '', flags: paint ? paint.flags : 0, sel: new Set(sels) });
  }
  return { faces, added };
}

module.exports = { GY, REST_HINGE, toG, toM, flip, isProxy, matKey, ensureSel, windingSign, paintOf, solid };
