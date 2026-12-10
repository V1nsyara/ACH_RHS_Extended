// Этап 6, открытый вопрос: насколько экраны ослабляют кумулятивные. Числа по геометрии своих тел (own.obj):
// лучи сеткой 2 см сквозь каждую группу экранов, снаружи внутрь; считается, какая доля лучей задевает сталь и сколько мм стали
// (сумма хорд по замкнутым телам) они пересекают. Плотное тело (лист) и решётка (прутья, стойки, крепёж) — раздельно.
// node stage6_screens.js <own.obj> <выход.json>
'use strict';
const fs = require('fs');
const L = require('./own_lib.js');
const { GROUPS } = require('./own_groups.js');

const [OWN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_screens.js <own.obj> <out.json>');
const bodies = L.readObj(OWN);
const SOLID = /^(skirt_[lr]$|skirt_nose_|glacis_plate_|nose_plate$|cheek_plate_|side_plate_)/;
const FAMILY = (id) => id.replace(/_[lr]$/, '');
const SCREEN_FAMILIES = ['cage', 'glacis', 'nose', 'cheek', 'fence', 'side'];

function bodyTris(b) {
  const t = [];
  for (const f of b.faces) for (let k = 1; k + 1 < f.v.length; k++) t.push([b.pts[f.v[0]], b.pts[f.v[k]], b.pts[f.v[k + 1]]]);
  return t;
}
function prep(b) {
  const tris = bodyTris(b), bb = L.bbox(b.pts);
  return { tris, mn: bb.mn, mx: bb.mx };
}
// луч (o, d) -> t пересечений с телом (оба знака граней), без совпадающих
function hits(P, o, d) {
  // AABB
  let t0 = -1e9, t1 = 1e9;
  for (let k = 0; k < 3; k++) {
    if (Math.abs(d[k]) < 1e-12) { if (o[k] < P.mn[k] || o[k] > P.mx[k]) return null; continue; }
    let a = (P.mn[k] - o[k]) / d[k], b = (P.mx[k] - o[k]) / d[k];
    if (a > b) { const x = a; a = b; b = x; }
    if (a > t0) t0 = a; if (b < t1) t1 = b;
    if (t0 > t1) return null;
  }
  const ts = [];
  for (const [p0, p1, p2] of P.tris) {
    const e1 = L.sub(p1, p0), e2 = L.sub(p2, p0), h = L.cross(d, e2), a = L.dot(e1, h);
    if (Math.abs(a) < 1e-14) continue;
    const f = 1 / a, s = L.sub(o, p0), u = f * L.dot(s, h);
    if (u < 0 || u > 1) continue;
    const q = L.cross(s, e1), v = f * L.dot(d, q);
    if (v < 0 || u + v > 1) continue;
    const t = f * L.dot(e2, q);
    if (!ts.some((x) => Math.abs(x - t) < 1e-7)) ts.push(t);
  }
  return ts.length ? ts.sort((x, y) => x - y) : null;
}
const rotY = (v, a) => [v[0] * Math.cos(a) + v[2] * Math.sin(a), v[1], -v[0] * Math.sin(a) + v[2] * Math.cos(a)];

function cast(parts, B, centre, angleDeg) {
  // нормаль плиты — самая короткая ось коробки группы, наружу — от оси машины
  const axes = B.ax.map((a, i) => ({ a, e: B.ext[i] })).sort((x, y) => x.e - y.e);
  let n = axes[0].a;
  if (L.dot(n, L.sub(B.c, centre)) < 0) n = L.mul(n, -1);
  const d = rotY(L.mul(n, -1), angleDeg * Math.PI / 180);
  const up = Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0];
  const a = L.unit(L.cross(d, up)), b = L.cross(d, a);
  const allMn = [1e9, 1e9, 1e9], allMx = [-1e9, -1e9, -1e9];
  for (const P of parts) for (let k = 0; k < 3; k++) { allMn[k] = Math.min(allMn[k], P.mn[k]); allMx[k] = Math.max(allMx[k], P.mx[k]); }
  const corners = [];
  for (const x of [0, 1]) for (const y of [0, 1]) for (const z of [0, 1]) corners.push([[allMn[0], allMx[0]][x], [allMn[1], allMx[1]][y], [allMn[2], allMx[2]][z]]);
  const pa = corners.map((c) => L.dot(L.sub(c, B.c), a)), pb = corners.map((c) => L.dot(L.sub(c, B.c), b));
  const step = 0.02, a0 = Math.min(...pa), a1 = Math.max(...pa), b0 = Math.min(...pb), b1 = Math.max(...pb);
  let rays = 0, hit = 0, steel = 0, layersMax = 0;
  for (let s = a0 + step / 2; s < a1; s += step) for (let t = b0 + step / 2; t < b1; t += step) {
    const o = L.add(B.c, L.add(L.mul(a, s), L.add(L.mul(b, t), L.mul(d, -10))));
    let path = 0, layers = 0;
    for (const P of parts) {
      const ts = hits(P, o, d);
      if (!ts) continue;
      layers++;
      for (let i = 0; i + 1 < ts.length; i += 2) path += ts[i + 1] - ts[i];
    }
    rays++;
    if (layers) { hit++; steel += path; if (layers > layersMax) layersMax = layers; }
  }
  return { rays, hit, area: rays * step * step, steel, layersMax };
}

const centre = [0, 1.3, 0.3];
const rows = [];
for (const gr of GROUPS) {
  if (!SCREEN_FAMILIES.includes(FAMILY(gr.id))) continue;
  const bs = bodies.filter(gr.test);
  const B = L.obb(bs.flatMap((b) => b.pts));
  const solid = bs.filter((b) => SOLID.test(b.name)).map(prep);
  const lattice = bs.filter((b) => !SOLID.test(b.name)).map(prep);
  const all = [...solid, ...lattice];
  for (const ang of [0, 30]) {
    const r = { group: gr.id, angle: ang, bone: gr.bone };
    for (const [name, parts] of [['all', all], ['solid', solid], ['lattice', lattice]]) {
      if (!parts.length) { r[name] = null; continue; }
      const c = cast(parts, B, centre, ang);
      r[name] = { coverage: +(100 * c.hit / c.rays).toFixed(1), meanPathHitMm: c.hit ? +(1000 * c.steel / c.hit).toFixed(1) : 0, meanPathAllMm: +(1000 * c.steel / c.rays).toFixed(2), layersMax: c.layersMax, areaM2: +c.area.toFixed(2) };
    }
    rows.push(r);
  }
}
fs.writeFileSync(OUT, JSON.stringify(rows, null, 1));
const fmt = (x) => (x ? `${x.coverage}% / ${x.meanPathHitMm} мм (слоёв ${x.layersMax})` : '—');
for (const r of rows) console.log(r.group.padEnd(10), String(r.angle).padStart(2) + '°', 'площадь', (r.all.areaM2 + '').padStart(6), '| всё', fmt(r.all).padEnd(34), '| сплошное', fmt(r.solid).padEnd(34), '| решётка', fmt(r.lattice));
