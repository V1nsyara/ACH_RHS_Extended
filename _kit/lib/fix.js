// Исправления геометрии в LOD'ах MLOD: куски под одним именем, дыры в тенях, разрез тела на два выпуклых.
// Все функции правят переданный LOD на месте. Вызываются из шагов машин (vehicle.json, steps).
'use strict';
const G = require('./mlod_mesh.js');
const { sub, cross } = G;

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (n) => { const l = Math.hypot(...n); return n.map(x => x / l); };
const isComponent = (n) => /^component\d+$/i.test(n);

// обратно в тот же объект LOD; точки без граней и пустые выделения сохраняются
function store(L, M) {
  const names = L.tags.filter(t => !t.name.startsWith('#')).map(t => t.name);
  const N = G.toLod(M, () => true);
  for (const name of names) if (!N.tags.some(t => t.name === name))
    N.tags.splice(N.tags.findIndex(t => t.name.startsWith('#')), 0, { active: 1, name, data: Buffer.alloc(N.points.length / 3 + N.faces.length) });
  Object.assign(L, N);
}

function componentName(M, like) {
  const max = Math.max(0, ...M.selNames.filter(isComponent).map(n => +n.replace(/\D/g, '')));
  const name = like.replace(/\d+$/, '') + String(max + 1).padStart(2, '0');
  M.selNames.push(name);
  return name;
}

const pointsOf = (M, name) => M.points.map((p, i) => (p.w[name] ? i : -1)).filter(i => i >= 0);
const facesOf = (M, set) => M.faces.filter(f => f.v.every(c => set.has(c.i)));

// несвязные куски выделения (связь — общая грань или совпадающие координаты)
function islands(M, name) {
  const pts = pointsOf(M, name), par = new Map(pts.map(i => [i, i])), at = new Map();
  const find = (x) => { while (par.get(x) !== x) x = par.get(x); return x; };
  const join = (a, b) => par.set(find(a), find(b));
  for (const i of pts) { const k = M.points[i].p.map(c => c.toFixed(4)).join(); if (at.has(k)) join(i, at.get(k)); else at.set(k, i); }
  for (const f of facesOf(M, new Set(pts))) for (const c of f.v) join(c.i, f.v[0].i);
  const out = new Map();
  for (const i of pts) { const r = find(i); (out.get(r) || out.set(r, []).get(r)).push(i); }
  return [...out.values()];
}

// тело из нескольких кусков под одним именем componentNN -> каждому куску своё имя. Возвращает новые имена.
function splitIslands(L, name) {
  const M = G.fromLod(L);
  const real = M.selNames.find(n => n.toLowerCase() === name.toLowerCase());
  if (!real) return [];
  const parts = islands(M, real);
  if (parts.length < 2) return [];
  const made = [];
  for (const part of parts.slice(1)) {
    const set = new Set(part), faces = facesOf(M, set), to = componentName(M, real);
    for (const i of part) { M.points[i].w[to] = M.points[i].w[real]; delete M.points[i].w[real]; }
    for (const f of faces) if (f.sel.delete(real)) f.sel.add(to);
    made.push(to);
  }
  store(L, M);
  return made;
}

const corners = (M, f) => f.v.map(c => M.points[c.i].p);
const faceNormal = (M, f) => { const [a, b, c] = corners(M, f); return cross(sub(b, a), sub(c, a)); };
// знак, с которым хранимая нормаль грани соответствует нормали по обходу
const normalSign = (M, f) => Math.sign(dot(faceNormal(M, f), f.v[0].n)) || -1;

function openEdges(M) {
  const net = new Map();
  M.faces.forEach((f) => f.v.forEach((c, k) => {
    const a = c.i, b = f.v[(k + 1) % f.v.length].i, id = G.edgeKey(a, b);
    const e = net.get(id) || { n: 0, uses: [] };
    e.n += a < b ? 1 : -1; e.uses.push({ f, k, a, b }); net.set(id, e);
  }));
  // недостающие направленные рёбра: обратные тем, что остались без пары
  return [...net.values()].filter(e => e.n !== 0).map(e => {
    const u = e.uses.find(x => (x.a < x.b ? 1 : -1) === Math.sign(e.n));
    return { from: u.b, to: u.a, face: u.f, k: u.k };
  });
}

// Закрыть дыры замкнутого объёма. Дыра нулевой площади (точка лежит на ребре соседа, Т-стык) закрывается разрезом
// грани с длинным ребром; настоящий проём (плоский выпуклый контур) — треугольниками веером.
function closeHoles(L) {
  const M = G.fromLod(L), need = openEdges(M);
  const done = { tJunctions: 0, holes: 0, faces: 0 };
  while (need.length) {
    const loop = [need.shift()];
    while (loop[loop.length - 1].to !== loop[0].from) {
      const i = need.findIndex(e => e.from === loop[loop.length - 1].to);
      if (i < 0) throw new Error(`${L.name}: открытые рёбра не складываются в контур`);
      loop.push(need.splice(i, 1)[0]);
    }
    const ids = loop.map(e => e.from), P = ids.map(i => M.points[i].p);
    const len = (e) => Math.hypot(...sub(M.points[e.to].p, M.points[e.from].p));
    const area = Math.max(...P.map((p, i) => (i < 2 ? 0 : Math.hypot(...cross(sub(P[1], P[0]), sub(p, P[0]))) / 2)));
    if (area < 1e-7) {
      if (ids.length !== 3) throw new Error(`${L.name}: щель из ${ids.length} рёбер не поддержана`);
      const long = loop.reduce((a, b) => (len(b) > len(a) ? b : a));
      const mid = ids.find(i => i !== long.from && i !== long.to);
      const f = long.face, a = f.v[long.k], b = f.v[(long.k + 1) % f.v.length], c = f.v[(long.k + 2) % f.v.length];
      if (f.v.length !== 3) throw new Error(`${L.name}: щель у не треугольной грани`);
      const t = Math.hypot(...sub(M.points[mid].p, M.points[a.i].p)) / Math.hypot(...sub(M.points[b.i].p, M.points[a.i].p));
      const m = { i: mid, n: a.n, uv: a.uv.map((u, s) => G.lerp(u, b.uv[s], t)), uvFace: G.lerp(a.uvFace, b.uvFace, t) };
      M.faces.splice(M.faces.indexOf(f), 1, { ...f, v: [a, m, c], sel: new Set(f.sel) }, { ...f, v: [m, b, c], sel: new Set(f.sel) });
      // у разрезанной грани могли быть другие открытые рёбра: перенести их на новые грани
      for (const e of need) if (e.face === f) { const nf = M.faces.find(x => x.v.some((q, k) => q.i === e.to && x.v[(k + 1) % 3].i === e.from) && x.sel.size === f.sel.size); e.face = nf; e.k = nf.v.findIndex(q => q.i === e.to); }
      done.tJunctions++; done.faces++;
    } else {
      const near = loop[0].face, s = normalSign(M, near);
      for (let k = 1; k + 1 < ids.length; k++) {
        const tri = [ids[0], ids[k], ids[k + 1]];
        const face = { v: tri.map(i => ({ i, n: [0, 1, 0], uv: M.uvIds.map(() => [0, 0]), uvFace: [0, 0] })), tex: near.tex, mat: near.mat, flags: near.flags, sel: new Set(near.sel) };
        const n = unit(faceNormal(M, face)).map(x => x * s);
        face.v.forEach(c => { c.n = n; });
        M.faces.push(face); done.faces++;
      }
      done.holes++;
    }
  }
  if (done.faces) store(L, M);
  return done;
}

// выпуклая оболочка небольшого набора точек: список граней (индексы по контуру, нормаль наружу)
function hull(M, ids) {
  const P = (i) => M.points[i].p, found = new Map();
  const centre = [0, 1, 2].map(k => ids.reduce((s, i) => s + P(i)[k], 0) / ids.length);
  for (let x = 0; x < ids.length; x++) for (let y = x + 1; y < ids.length; y++) for (let z = y + 1; z < ids.length; z++) {
    let n = cross(sub(P(ids[y]), P(ids[x])), sub(P(ids[z]), P(ids[x])));
    if (Math.hypot(...n) < 1e-8) continue;
    n = unit(n);
    if (dot(n, sub(centre, P(ids[x]))) > 0) n = n.map(v => -v);
    const d = ids.map(i => dot(n, sub(P(i), P(ids[x]))));
    if (d.some(v => v > 1e-3)) continue;
    const on = ids.filter((_, i) => d[i] > -1e-3);
    found.set(on.join(), { on, n });
  }
  return [...found.values()].map(({ on, n }) => {
    const c = [0, 1, 2].map(k => on.reduce((s, i) => s + P(i)[k], 0) / on.length);
    const u = unit(sub(P(on[0]), c)), v = cross(n, u);
    const angle = (i) => Math.atan2(dot(sub(P(i), c), v), dot(sub(P(i), c), u));
    return { ids: [...on].sort((a, b) => angle(a) - angle(b)), n };
  });
}

const volume = (M, faces) => faces.reduce((s, f) => {
  const P = corners(M, f);
  for (let k = 1; k + 1 < P.length; k++) s += dot(P[0], cross(P[k], P[k + 1])) / 6;
  return s;
}, 0);

// Тело componentNN, у которого в плоскости axis=value есть кольцо точек, -> два выпуклых тела. Точки кольца
// удваиваются, их масса делится пополам: масса, центр масс и моменты инерции не меняются.
// Возвращает { name, volumes: [до, [первое, второе]] }.
function splitConvex(L, name, axis, value, tol = 0.002) {
  const M = G.fromLod(L);
  const real = M.selNames.find(n => n.toLowerCase() === name.toLowerCase());
  if (!real) throw new Error(`${L.name}: нет тела ${name}`);
  const ids = pointsOf(M, real), set = new Set(ids), old = facesOf(M, set);
  const x = (i) => M.points[i].p[axis];
  const ring = ids.filter(i => Math.abs(x(i) - value) < tol);
  const low = ids.filter(i => x(i) < value - tol), high = ids.filter(i => x(i) > value + tol);
  if (ring.length < 3 || !low.length || !high.length) throw new Error(`${L.name} ${real}: в плоскости ${value} нет кольца точек`);
  const before = volume(M, old), winding = Math.sign(before), stored = normalSign(M, old[0]);
  const proto = old[0], flagged = old.some(f => f.sel.has(real));
  const to = componentName(M, real);
  const clones = ring.map(i => {
    const j = G.clonePoint(M, i);
    M.points[i].mass /= 2; M.points[j].mass = M.points[i].mass;
    delete M.points[j].w[real]; M.points[j].w[to] = M.points[i].w[real];
    return j;
  });
  for (const i of high) { M.points[i].w[to] = M.points[i].w[real]; delete M.points[i].w[real]; }
  M.faces = M.faces.filter(f => !old.includes(f));
  const volumes = [[real, [...low, ...ring]], [to, [...high, ...clones]]].map(([sel, pts]) => {
    const made = [];
    for (const h of hull(M, pts)) for (let k = 1; k + 1 < h.ids.length; k++) {
      let tri = [h.ids[0], h.ids[k], h.ids[k + 1]];
      const geo = cross(sub(M.points[tri[1]].p, M.points[tri[0]].p), sub(M.points[tri[2]].p, M.points[tri[0]].p));
      if (Math.sign(dot(geo, h.n)) !== winding) tri = [tri[0], tri[2], tri[1]];
      const f = { v: tri.map(i => ({ i, n: [0, 1, 0], uv: M.uvIds.map(() => [0, 0]), uvFace: [0, 0] })), tex: proto.tex, mat: proto.mat, flags: proto.flags, sel: new Set(flagged ? [sel] : []) };
      const n = unit(faceNormal(M, f)).map(v => v * stored);
      f.v.forEach(c => { c.n = n; });
      made.push(f);
    }
    M.faces.push(...made);
    return Math.abs(volume(M, made));
  });
  store(L, M);
  return { name: to, volumes: [Math.abs(before), volumes] };
}

module.exports = { islands, splitIslands, closeHoles, splitConvex };
