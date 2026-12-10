// Общие шаги сборки над копиями моделей (vehicle.json: "script": "../_kit/lib/steps.js"). Появились 2026-12-09 по
// итогам проверки всех машин (AUDIT_2026-12-09.md). MLOD в addons не меняются. Каждый шаг безвреден на модели,
// которой не касается.
'use strict';
const E = require('./mlod_edit.js');
const fix = require('./fix.js');
const { openEdges, convexity } = require('./checks.js');

const isComponent = (n) => /^component\d+$/i.test(n);
const isProxy = (n) => /^proxy:/i.test(n);
const isGeometry = (L) => /Geometry/.test(L.name) && !/Buoyancy/i.test(L.name);

// Тело componentNN задано только точками: на его точках есть грани, но в выделении они не отмечены. Дубли имени поверх
// тела, у которого грани отмечены, не трогаются.
function componentFaces(file) {
  const M = E.read(file), out = [];
  for (const L of M.lods.filter(isGeometry)) {
    const nP = L.points.length / 3;
    const sels = E.selections(L), comps = sels.filter(s => isComponent(s.name));
    const taken = new Set(comps.flatMap(s => s.faces));
    sels.filter(s => isProxy(s.name)).forEach(s => s.faces.forEach(i => taken.add(i)));
    const faced = comps.filter(s => s.faces.length).map(s => new Set(s.pts));
    const done = [];
    for (const s of comps.filter(c => !c.faces.length && c.pts.length)) {
      if (faced.some(set => s.pts.every(i => set.has(i)))) continue;
      const own = new Set(s.pts); let n = 0;
      L.faces.forEach((f, i) => {
        if (taken.has(i) || ![...Array(f.n).keys()].every(k => own.has(f.v[k][0]))) return;
        s.tag.data[nP + i] = 1; taken.add(i); n++;
      });
      if (n) done.push(s.name);
    }
    if (done.length) out.push(`${L.name}: ${done.join(' ')}`);
  }
  if (out.length) E.write(M, file);
  return out;
}

// Прокси экипажа видимого LOD'а, которых нет в Fire Geometry: без них по человеку не попасть (справочник 2.2).
// Копируются треугольник прокси и кости, на которых он висит.
const CREW = /^proxy:(.*\\)?(driver|gunner|commander|cargo\d*|pilot)(\.p3d)?\.\d+$/i;
const crewKey = (n) => n.split('\\').pop().replace(/^proxy:/i, '').replace(/\.p3d/i, '').toLowerCase();
function crewFire(file) {
  const M = E.read(file);
  const R = M.lods.filter(l => /^res /.test(l.name)).sort((a, b) => a.res - b.res)[0];
  const FG = M.lods.find(l => l.name === 'Fire Geometry');
  if (!R || !FG) return [];
  const have = new Set(E.selections(FG).filter(s => CREW.test(s.name) && s.faces.length).map(s => crewKey(s.name)));
  const fgTags = new Set(FG.tags.map(t => t.name.toLowerCase()));
  const sels = E.selections(R), added = [];
  for (const p of sels.filter(s => CREW.test(s.name) && s.faces.length)) {
    if (have.has(crewKey(p.name))) continue;
    const f = R.faces[p.faces[0]], vs = f.v.slice(0, f.n).map(v => v[0]);
    const bones = sels.filter(s => s !== p && !isProxy(s.name) && !isComponent(s.name) && s.pts.includes(vs[0]) && fgTags.has(s.name.toLowerCase())).map(s => s.name);
    E.appendGeometry(FG, { points: vs.map(i => E.pt(R, i)), faces: [{ v: vs.map((_, k) => k), uv: null, n: null, tex: '', mat: '', sels: [p.name, ...bones] }] });
    added.push(crewKey(p.name) + (bones.length ? `(${bones.join(',')})` : ''));
  }
  if (added.length) E.write(M, file);
  return added;
}

// Дыры в теневых объёмах 10000–10999.
function closeShadows(file) {
  const M = E.read(file), out = [];
  for (const L of M.lods.filter(l => l.res >= 9999 && l.res < 10999)) {
    const before = openEdges(L);
    if (!before) continue;
    fix.closeHoles(L);
    out.push(`${L.name}: открытых рёбер ${before} → ${openEdges(L)}`);
  }
  if (out.length) E.write(M, file);
  return out;
}

// выпуклая оболочка (наращиванием) небольшого набора точек: треугольники с нормалью наружу
function hullTriangles(P, eps = 1e-4) {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const len = (a) => Math.hypot(...a);
  const far = (score) => P.reduce((best, _, i) => (score(i) > score(best) ? i : best), 0);
  const a = 0, b = far(i => len(sub(P[i], P[a])));
  const c = far(i => len(cross(sub(P[b], P[a]), sub(P[i], P[a]))));
  const n0 = cross(sub(P[b], P[a]), sub(P[c], P[a]));
  const d = far(i => Math.abs(dot(n0, sub(P[i], P[a]))) / len(n0));
  if (Math.abs(dot(n0, sub(P[d], P[a]))) / len(n0) < eps) throw new Error('тело плоское');
  const centre = [0, 1, 2].map(k => (P[a][k] + P[b][k] + P[c][k] + P[d][k]) / 4);
  const face = (i, j, k) => {
    let n = cross(sub(P[j], P[i]), sub(P[k], P[i])), v = [i, j, k];
    if (dot(n, sub(centre, P[i])) > 0) { v = [i, k, j]; n = n.map(x => -x); }
    const l = len(n) || 1;
    return { v, n: n.map(x => x / l) };
  };
  let faces = [face(a, b, c), face(a, b, d), face(a, c, d), face(b, c, d)];
  // сначала самые дальние: точки на рёбрах и в плоскостях граней тогда уже внутри
  const order = P.map((_, i) => i).filter(i => ![a, b, c, d].includes(i)).sort((i, j) => len(sub(P[j], centre)) - len(sub(P[i], centre)));
  for (const p of order) {
    const height = (f) => dot(f.n, sub(P[p], P[f.v[0]]));
    if (!faces.some(f => height(f) > eps)) continue;
    // вместе с видимыми снимаются и грани в той же плоскости, иначе новая грань на их ребре вырождается в отрезок
    const seen = faces.filter(f => height(f) > -1e-7);
    const edges = new Set(seen.flatMap(f => [0, 1, 2].map(k => `${f.v[k]}_${f.v[(k + 1) % 3]}`)));
    const rim = [...edges].map(e => e.split('_').map(Number)).filter(([i, j]) => !edges.has(`${j}_${i}`));
    faces = faces.filter(f => !seen.includes(f));
    for (const [i, j] of rim) faces.push(face(i, j, p));
  }
  const worst = Math.max(...faces.flatMap(f => P.map(q => dot(f.n, sub(q, P[f.v[0]])))));
  const net = new Map();
  for (const f of faces) for (let k = 0; k < 3; k++) { const i = f.v[k], j = f.v[(k + 1) % 3], id = i < j ? `${i}_${j}` : `${j}_${i}`; net.set(id, (net.get(id) || 0) + (i < j ? 1 : -1)); }
  if (worst > 0.002 || [...net.values()].some(v => v)) throw new Error(`оболочка не построилась (выступ ${worst.toFixed(4)} м)`);
  return faces;
}

// Невыпуклые тела (выступ больше 1 см) — гранями по выпуклой оболочке своих же точек. Точки и масса не меняются.
function convexBodies(file) {
  const M = E.read(file), out = [];
  for (const L of M.lods.filter(isGeometry)) {
    const bad = convexity(L).filter(r => r.worst > 0.01);
    const done = [];
    for (const r of bad) {
      const s = E.selections(L).find(x => x.name === r.name);
      const set = new Set(s.pts);
      // грани тела: все вершины на его точках; соседние тела могут иметь точки в тех же местах, но не те же самые
      const old = L.faces.map((f, i) => i).filter(i => { const f = L.faces[i]; return [...Array(f.n).keys()].every(k => set.has(f.v[k][0])); });
      if (!old.length) continue;
      const proto = L.faces[old[0]];
      const P = s.pts.map(i => E.pt(L, i));
      // обход исходных граней: куда смотрит (b-a)x(c-a) относительно середины тела
      const centre = [0, 1, 2].map(k => P.reduce((t, p) => t + p[k], 0) / P.length);
      const turn = (A, B, C) => { const u = B.map((x, k) => x - A[k]), v = C.map((x, k) => x - A[k]); const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; return Math.sign(n.reduce((t, x, k) => t + x * (A[k] - centre[k]), 0)); };
      let winding = 0; for (const i of old) { const f = L.faces[i]; winding += turn(E.pt(L, f.v[0][0]), E.pt(L, f.v[1][0]), E.pt(L, f.v[2][0])); }
      const outward = (winding || -1) > 0;
      // хранимые нормали у MLOD смотрят внутрь
      const faces = hullTriangles(P).map(f => {
        const v = outward ? f.v : [f.v[0], f.v[2], f.v[1]];
        const inward = f.n.map(x => -x);
        return { v, uv: null, n: [inward, inward, inward], tex: proto.tex, mat: proto.mat, sels: [r.name] };
      });
      const del = new Uint8Array(L.faces.length); for (const i of old) del[i] = 1;
      E.deleteInLod(L, del, new Uint8Array(L.points.length / 3));
      const now = E.selections(L).find(x => x.name === r.name);
      const nP = L.points.length / 3, base = L.points.length / 3;
      // appendGeometry добавляет свои точки: грани сначала строятся на копиях, потом номера возвращаются на точки тела
      const used = [...new Set(faces.flatMap(f => f.v))];
      const local = new Map(used.map((i, k) => [i, k]));
      const { nF0 } = E.appendGeometry(L, { points: used.map(i => E.pt(L, now.pts[i])), faces: faces.map(f => ({ ...f, v: f.v.map(i => local.get(i)) })) });
      const nPa = L.points.length / 3;
      L.faces.forEach((f, fi) => { if (fi < nF0) return; for (let k = 0; k < f.n; k++) f.v[k][0] = now.pts[used[f.v[k][0] - base]]; });
      // отметки точек у временных копий снять и убрать сами копии
      for (const t of L.tags) if (!t.name.startsWith('#')) for (let i = nP; i < nPa; i++) t.data[i] = 0;
      const drop = new Uint8Array(nPa); for (let i = nP; i < nPa; i++) drop[i] = 1;
      E.deleteInLod(L, new Uint8Array(L.faces.length), drop);
      done.push(`${r.name} ${r.worst.toFixed(3)} м`);
    }
    if (done.length) out.push(`${L.name}: ${done.join(', ')}`);
  }
  if (out.length) E.write(M, file);
  return out;
}

module.exports = { componentFaces, crewFire, closeShadows, convexBodies, hullTriangles };
