// Пересадка колеса из MLOD донора колёс на кость донора корпуса: геометрия, развёртка и материал — БМД-4М,
// выделения и место — «Спрута». Ось вращения в model.cfg не задана: Binarize берёт центр габарита кости
// в каждом LOD'е, поэтому новое колесо ставится центром своего габарита (y, z) на центр прежнего в том же LOD'е.
'use strict';
const G = require('../../../_kit/lib/mlod_mesh.js');

const bbox = (pts) => {
  const mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
  for (const p of pts) for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], p[k]); mx[k] = Math.max(mx[k], p[k]); }
  return { mn, mx, c: mn.map((v, k) => (v + mx[k]) / 2), d: mn.map((v, k) => mx[k] - v) };
};

// точки и грани кости: у MLOD от Dep3d выделения костей заданы точками, грань — та, все точки которой в выделении
function bonePart(M, bone) {
  const pts = [];
  M.points.forEach((q, i) => { if (q.w[bone]) pts.push(i); });
  const faces = M.faces.filter((f) => f.v.every((c) => M.points[c.i].w[bone]));
  return { pts, faces, box: pts.length ? bbox(pts.map((i) => M.points[i].p)) : null };
}

// радиус колеса и середина обода по ширине (по вершинам внешних 15 % радиуса)
function rim(M, part) {
  const c = part.box.c;
  const r = (p) => Math.hypot(p[1] - c[1], p[2] - c[2]);
  const R = Math.max(...part.pts.map((i) => r(M.points[i].p)));
  const xs = part.pts.map((i) => M.points[i].p).filter((p) => r(p) > 0.85 * R).map((p) => p[0]);
  return { R, x: (Math.min(...xs) + Math.max(...xs)) / 2, x0: Math.min(...xs), x1: Math.max(...xs) };
}

// dst — LOD корпуса (сетка mlod_mesh), src — LOD донора колёс.
// o: { bone, from, scale, rimX (куда встаёт середина обода),
//      replace: [грани dst] — только для пустой кости: неподвижная деталь донора, на место которой встаёт колесо;
//      выделения берутся с первой из них (кость добавляется), центр — по габариту граней template (по умолчанию replace) }
function putWheel(dst, src, o) {
  const bone = bonePart(dst, o.bone), part = bonePart(src, o.from);
  if (!part.faces.length) throw new Error(`${src.L.name}: у донора колёс нет граней кости ${o.from}`);
  const oldFaces = bone.faces.length ? bone.faces : o.replace || [];
  if (!oldFaces.length) throw new Error(`${dst.L.name}: на кости ${o.bone} нет граней и не заданы replace`);
  const template = bone.faces.length ? oldFaces : o.template || oldFaces;
  const oldPts = [...new Set(oldFaces.flatMap((f) => f.v.map((c) => c.i)).concat(bone.pts))];
  const tPts = [...new Set(template.flatMap((f) => f.v.map((c) => c.i)))];
  const tBox = bbox(tPts.map((i) => dst.points[i].p));
  const f0 = template[0];
  const faceSel = [...f0.sel];
  const pointSel = { ...dst.points[f0.v[0].i].w, [o.bone]: dst.points[f0.v[0].i].w[o.bone] || 1 };
  const centre = [tBox.c[1], tBox.c[2]];
  const at = Math.min(...oldFaces.map((f) => dst.faces.indexOf(f)));
  if (bone.faces.length) for (const f of oldFaces) if (f.sel.size !== f0.sel.size || [...f.sel].some((s) => !f0.sel.has(s))) throw new Error(`${dst.L.name}: у граней ${o.bone} разные выделения`);
  const gone = new Set(oldFaces);
  const stray = oldPts.filter((i) => dst.faces.some((f) => !gone.has(f) && f.v.some((c) => c.i === i)));
  if (stray.length) throw new Error(`${dst.L.name}: ${stray.length} точек ${o.bone} заняты чужими гранями`);

  const s = o.scale, from = rim(src, part), c = part.box.c;
  const place = (p) => [o.rimX + (p[0] - from.x) * s, centre[0] + (p[1] - c[1]) * s, centre[1] + (p[2] - c[2]) * s];
  const map = new Map(), fresh = [];
  for (const f of part.faces) {
    const v = f.v.map((k) => {
      let j = map.get(k.i);
      if (j === undefined) {
        const q = src.points[k.i];
        for (const n of Object.keys(pointSel)) if (!dst.selNames.includes(n)) dst.selNames.push(n);
        j = G.addPoint(dst, place(q.p), { ...pointSel }, q.flags);
        map.set(k.i, j);
      }
      const uv = dst.uvIds.map((id) => { const n = src.uvIds.indexOf(id); return (n < 0 ? k.uv[0] : k.uv[n]).slice(); });
      return { i: j, n: k.n.slice(), uv, uvFace: k.uvFace.slice() };
    });
    for (let k = 0; k < f.v.length; k++) {
      const a = f.v[k].i, b = f.v[(k + 1) % f.v.length].i;
      if (src.sharp.has(G.edgeKey(a, b))) dst.sharp.add(G.edgeKey(map.get(a), map.get(b)));
    }
    fresh.push({ v, tex: f.tex, mat: f.mat, flags: f.flags, sel: new Set(faceSel) });
  }
  // прежние грани убрать, новые — на место первой из них
  const before = dst.faces.slice(0, at).filter((f) => !gone.has(f)).length;
  const rest = dst.faces.filter((f) => !gone.has(f));
  rest.splice(before, 0, ...fresh);
  dst.faces = rest;
  for (const i of oldPts) { dst.points[i].w = {}; dst.points[i].dead = true; }
  return { removed: oldFaces.length, added: fresh.length, scale: s, srcR: from.R, centre };
}

// обратно в LOD: прежние точки без граней, кроме выброшенных, сохраняются
const finish = (M) => G.toLod(M, (i) => !M.points[i].dead);

module.exports = { putWheel, bonePart, rim, bbox, finish, fromLod: G.fromLod };
