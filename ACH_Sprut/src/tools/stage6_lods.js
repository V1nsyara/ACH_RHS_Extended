// Этап 6: упрощённые видимые LOD'ы и тени своей геометрии из src/models/uv/own.obj.
// node stage6_lods.js <own.obj> <папка выхода>
// Выход (OBJ того же вида, что own.obj, координаты донора): res2.obj, res4.obj, res8.obj, shadow10000.obj, shadow10010.obj,
// сводка lods.json. res 1 = own.obj без изменений. Пороги подобраны по счёту граней и рендерам (STAGE6.md):
//  - res 2: без крепежа (bolt_*), проводов (wire_*) и мелочи < 4 см; решётки остаются прутьями;
//  - res 4: секции решёток — одна коробка секции; броня — коробки и крупные листы; прочее крупнее 13 см; тела вращения — 12 сторон;
//  - res 8: коробки секций от 0,25 м² и листы от 1 м, прочее крупнее 30 см; тела вращения — 8 сторон, сложные листы — коробкой;
//  - тени: замкнутые тела без UV, треугольниками, вжаты внутрь на 4-5 мм; решётки — коробкой секции; круглое — многогранник,
//    вписанный в исходную поверхность; крепёж, стыки, кронштейны, стёкла и мелочь не отбрасывают тень.
'use strict';
const fs = require('fs'), path = require('path');
const L = require('./own_lib.js');

const [OWN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_lods.js <own.obj> <папка выхода>');
fs.mkdirSync(OUT, { recursive: true });
const bodies = L.readObj(OWN);

const maxdim = (b) => Math.max(...L.bbox(b.pts).size);
const isBolt = (b) => /^bolt_/.test(b.name);
const isWire = (b) => /^wire_/.test(b.name);
const isGlass = (b) => /^glass_/.test(b.name);
const isArmour = (b) => /^ach_armor/.test(b.bone);
// стойки и поперечины внутри секции решётки: в коробке секции они уже есть
const INSIDE = /^(slat_post|slat_mid_bar|slat_front_arm|side_post|fence_post|nose_post|cheek_rib)/;
const tris = (arr) => arr.reduce((s, b) => s + L.bodyTris(b), 0);

// ---------- ориентация (в координатах OBJ cross(p1-p0, p2-p0) смотрит наружу: объём со знаком > 0) ----------
const signedVolume = (b) => { let v = 0; for (const f of b.faces) for (let k = 1; k + 1 < f.v.length; k++) v += L.dot(b.pts[f.v[0]], L.cross(b.pts[f.v[k]], b.pts[f.v[k + 1]])) / 6; return v; };
console.log('тел', bodies.length, 'обход наизнанку:', bodies.filter((b) => signedVolume(b) < 0).length);

// ---------- секции решёток ----------
const stem = (n) => n.replace(/\d+$/, '');
const NOT_BAR = /(joint|link|pin|arm|strap|cable|wire|hinge|mask_)/;
const groups = new Map();
for (const b of bodies) {
  if (!/bar/.test(b.name) || NOT_BAR.test(b.name) || isBolt(b)) continue;
  const k = b.bone + '|' + stem(b.name);
  (groups.get(k) || groups.set(k, []).get(k)).push(b);
}
let plates = [];
for (const [k, g] of groups) if (g.length >= 3) plates.push({ key: k, members: g, B: L.obb(g.flatMap((b) => b.pts)) });
// секции в одной плоскости с почти тем же контуром (прутья и стойки одной ограды) — одна коробка
const sortedExt = (p) => p.B.ext.slice().sort((a, b) => a - b);
const similar = (a, b) => L.len(L.sub(a.B.c, b.B.c)) < 0.05 && sortedExt(a).every((e, i) => Math.abs(e - sortedExt(b)[i]) < 0.05);
const merged = [];
for (const p of plates) {
  const m = merged.find((q) => q.members[0].bone === p.members[0].bone && similar(q, p));
  if (m) { m.members.push(...p.members); m.key += '+' + p.key.split('|')[1]; m.B = L.obb(m.members.flatMap((b) => b.pts)); } else merged.push({ ...p });
}
plates = merged;
const inPlate = new Set(plates.flatMap((p) => p.members));
console.log('секций решёток:', plates.length, '| тел в них:', inPlate.size, '| треугольников в них:', tris([...inPlate]));

// коробка вокруг облака точек: тело с гранями наружу; развёртка — участок самой большой грани образца
function boxBody(bone, name, pts, sample, withUv, minThick = 0.012) {
  const B = L.obb(pts);
  const grow = B.ext.map((e) => (e < minThick ? (minThick - e) / 2 : 0));
  const box = L.boxFromObb(B, 0, grow), r = withUv ? L.uvPatch(sample) : null;
  const faces = box.quads.map((q) => {
    const P = q.map((j) => box.pts[j]);
    const n = L.unit(L.cross(L.sub(P[1], P[0]), L.sub(P[2], P[0])));
    return { v: q.slice(), uv: r ? [[r[0], r[2]], [r[1], r[2]], [r[1], r[3]], [r[0], r[3]]] : [null, null, null, null], n: [n, n, n, n] };
  });
  return { full: bone + '|' + name, bone, name, pts: box.pts, faces, plate: true, area: 2 * (B.ext[0] * B.ext[1] + B.ext[1] * B.ext[2] + B.ext[0] * B.ext[2]) / 2, ext: B.ext };
}
const plateBody = (p, i, withUv) => boxBody(p.members[0].bone, 'plate_' + String(i).padStart(2, '0') + '_' + p.key.split('|')[1].replace(/[^\w]+/g, '_'), p.members.flatMap((b) => b.pts), p.members[0], withUv);

// тело вращения -> меньше сторон; не вращения оставляется
const simp = (b, sides, inscribed) => (L.bodyTris(b) > sides * 2 + 8 ? L.lathe(b, sides, inscribed) || b : b);
// сложное несущее тело -> коробка (листы с окнами и т.п.)
const boxy = (b, withUv) => (L.bodyTris(b) > 36 ? boxBody(b.bone, b.name, b.pts, b, withUv) : b);

const stats = {};
stats.res1 = { bodies: bodies.length, triangles: tris(bodies) };
function writeLod(name, out) {
  stats[name] = { bodies: out.length, triangles: tris(out), plates: out.filter((b) => b.plate).length };
  L.writeObj(path.join(OUT, name + '.obj'), out, 'ACH_Sprut ' + name + ' (stage6_lods.js)');
}
function visible(name, keep, usePlates, plateMinArea, sides, boxLarge) {
  const out = [];
  for (const b of bodies) {
    if ((usePlates && inPlate.has(b)) || !keep(b)) continue;
    let q = sides ? simp(b, sides, false) : b;
    if (boxLarge && q === b) q = boxy(b, true);
    out.push(q);
  }
  if (usePlates) plates.forEach((p, i) => { const pb = plateBody(p, i, true); if (pb.area >= plateMinArea) out.push(pb); });
  writeLod(name, out);
  return out;
}
visible('res2', (b) => !isBolt(b) && !isWire(b) && maxdim(b) >= 0.04, false, 0, 0, false);
visible('res4', (b) => !isBolt(b) && !isWire(b) && (isArmour(b) ? maxdim(b) >= 0.70 && !INSIDE.test(b.name) : maxdim(b) >= 0.13), true, 0.05, 12, false);
visible('res8', (b) => !isBolt(b) && !isWire(b) && (isArmour(b) ? maxdim(b) >= 1.0 : b.bone === 'antena2' ? /whip|base$/.test(b.name) : maxdim(b) >= 0.30), true, 0.25, 8, true);

// ---------- тени ----------
// вершина смещается против средней нормали вершины на delta (не более четверти наименьшего размера тела)
function inset(b, deltaMax) {
  const delta = Math.min(deltaMax, L.obb(b.pts).ext.slice().sort((a, c) => a - c)[0] * 0.25);
  const key = (p) => p.map((x) => Math.round(x * 20000)).join(',');
  const sum = new Map();
  for (const f of b.faces) {
    const n = L.cross(L.sub(b.pts[f.v[1]], b.pts[f.v[0]]), L.sub(b.pts[f.v[2]], b.pts[f.v[0]]));
    for (const i of f.v) { const k = key(b.pts[i]); sum.set(k, L.add(sum.get(k) || [0, 0, 0], n)); }
  }
  const pts = b.pts.map((p) => L.sub(p, L.mul(L.unit(sum.get(key(p))), delta)));
  const faces = [];
  for (const f of b.faces) for (let k = 1; k + 1 < f.v.length; k++) faces.push({ v: [f.v[0], f.v[k], f.v[k + 1]], uv: [null, null, null], n: [null, null, null] });
  return { ...b, pts, faces };
}
function shadow(name, keep, minPlateArea, sides, delta) {
  const out = [];
  for (const b of bodies) {
    if (inPlate.has(b) || isBolt(b) || isWire(b) || isGlass(b) || !keep(b)) continue;
    let q = simp(b, sides, true);
    if (q === b && L.bodyTris(b) > 60) q = boxBody(b.bone, b.name, b.pts, b, false);
    out.push(inset(q, delta));
  }
  plates.forEach((p, i) => { const pb = plateBody(p, i, false); if (pb.area >= minPlateArea) out.push(inset(pb, delta)); });
  writeLod(name, out);
}
shadow('shadow10000', (b) => (isArmour(b) ? maxdim(b) >= 0.50 && !INSIDE.test(b.name) : maxdim(b) >= 0.15), 0, 12, 0.004);
shadow('shadow10010', (b) => (isArmour(b) ? maxdim(b) >= 1.0 : maxdim(b) >= 0.30), 0.30, 8, 0.005);

// для сравнения со STAGE3
stats.shadow_asis = { triangles: tris(bodies) };
stats.shadow_nofasteners = { triangles: tris(bodies.filter((b) => !isBolt(b) && !isWire(b) && !isGlass(b))) };
stats.groups = plates.map((p) => ({ key: p.key, members: p.members.length, triangles: tris(p.members), ext: p.B.ext.map((x) => +x.toFixed(3)) }));
fs.writeFileSync(path.join(OUT, 'lods.json'), JSON.stringify(stats, null, 1));
// коробки секций решёток для Fire Geometry (stage6_build.js): ориентированная коробка и кость
fs.writeFileSync(path.join(OUT, 'plates.json'), JSON.stringify(plates.map((p) => ({ key: p.key, bone: p.members[0].bone, members: p.members.length, B: p.B }))));
for (const k of ['res1', 'res2', 'res4', 'res8', 'shadow10000', 'shadow10010', 'shadow_asis', 'shadow_nofasteners']) console.log(k.padEnd(20), JSON.stringify(stats[k]));
