// LOD MLOD <-> редактируемая сетка: разрезы плоскостями с сохранением UV, выделений, острых рёбер и массы.
// Точка: { p:[x,y,z], flags, w:{выделение: вес}, mass }. Грань: { v:[{i, n:[..], uv:[[u,v] на каждый UVSet]}], tex, mat, flags, sel:Set }.
'use strict';

function fromLod(L) {
  const nP = L.points.length / 3, nF = L.faces.length;
  const selTags = L.tags.filter(t => !t.name.startsWith('#'));
  const selNames = selTags.map(t => t.name);
  const uvTags = L.tags.filter(t => t.name === '#UVSet#' && t.data.length > 4);
  const uvIds = uvTags.map(t => t.data.readUInt32LE(0));
  const mass = L.tags.find(t => t.name === '#Mass#');
  const points = [];
  for (let i = 0; i < nP; i++) {
    const w = {};
    for (const t of selTags) if (t.data[i]) w[t.name] = t.data[i];
    points.push({ p: [L.points[i * 3], L.points[i * 3 + 1], L.points[i * 3 + 2]], flags: L.pflags[i], w, mass: mass ? mass.data.readFloatLE(i * 4) : 0 });
  }
  const uvOff = uvTags.map(() => 4);
  const faces = L.faces.map((f, fi) => {
    const v = [];
    for (let k = 0; k < f.n; k++) {
      const [i, ni] = f.v[k];
      const uv = uvTags.map((t, s) => [t.data.readFloatLE(uvOff[s] + k * 8), t.data.readFloatLE(uvOff[s] + k * 8 + 4)]);
      v.push({ i, n: [L.normals[ni * 3] || 0, L.normals[ni * 3 + 1] || 0, L.normals[ni * 3 + 2] || 0], uv, uvFace: [f.v[k][2], f.v[k][3]] });
    }
    uvTags.forEach((_, s) => { uvOff[s] += f.n * 8; });
    const sel = new Set();
    for (const t of selTags) if (t.data[nP + fi]) sel.add(t.name);
    return { v, tex: f.tex, mat: f.mat, flags: f.flags, sel };
  });
  const sharp = new Set();
  for (const t of L.tags) if (t.name === '#SharpEdges#')
    for (let o = 0; o + 8 <= t.data.length; o += 8) sharp.add(edgeKey(t.data.readUInt32LE(o), t.data.readUInt32LE(o + 4)));
  const props = L.tags.filter(t => t.name === '#Property#');
  return { L, points, faces, selNames, uvIds, sharp, props, hasMass: !!mass, splits: new Map() };
}

const edgeKey = (a, b) => (a < b ? a + '_' + b : b + '_' + a);
const lerp = (a, b, t) => a.map((x, k) => x + (b[k] - x) * t);

function addPoint(M, p, w = {}, flags = 0) { M.points.push({ p, flags, w, mass: 0 }); return M.points.length - 1; }
function clonePoint(M, i) { const s = M.points[i]; return addPoint(M, s.p.slice(), { ...s.w }, s.flags); }

// разрез многоугольника плоскостью dist(p) = 0; возвращает [часть с dist<0, часть с dist>=0] (null, если пусто)
function splitFace(M, f, dist, id) {
  const eps = 1e-5;
  const d = f.v.map(c => { const x = dist(M.points[c.i].p); return Math.abs(x) < eps ? 0 : x; });
  if (d.every(x => x <= 0) && d.some(x => x < 0)) return [f, null];
  if (d.every(x => x >= 0)) return [null, f];
  const neg = [], pos = [];
  for (let k = 0; k < f.v.length; k++) {
    const a = f.v[k], b = f.v[(k + 1) % f.v.length], da = d[k], db = d[(k + 1) % f.v.length];
    if (da <= 0) neg.push(a);
    if (da >= 0) pos.push(a);
    if (da * db < 0) {
      const t = da / (da - db);
      const key = edgeKey(a.i, b.i) + ':' + id;
      let m = M.splits.get(key);
      if (m === undefined) {
        const pa = M.points[a.i], pb = M.points[b.i], w = {};
        for (const n of Object.keys(pa.w)) if (pb.w[n]) w[n] = pa.w[n];
        m = addPoint(M, lerp(pa.p, pb.p, t), w);
        M.splits.set(key, m);
        if (M.sharp.has(edgeKey(a.i, b.i))) { M.sharp.add(edgeKey(a.i, m)); M.sharp.add(edgeKey(m, b.i)); }
      }
      const nrm = lerp(a.n, b.n, t), l = Math.hypot(...nrm) || 1;
      const c = { i: m, n: nrm.map(x => x / l), uv: a.uv.map((u, s) => lerp(u, b.uv[s], t)), uvFace: lerp(a.uvFace, b.uvFace, t) };
      neg.push(c); pos.push(c);
    }
  }
  const make = (v) => (v.length < 3 ? null : { ...f, v, sel: new Set(f.sel) });
  return [make(neg), make(pos)];
}

function area(M, f) {
  const p = f.v.map(c => M.points[c.i].p);
  let s = 0;
  for (let k = 1; k + 1 < p.length; k++) s += Math.hypot(...cross(sub(p[k], p[0]), sub(p[k + 1], p[0]))) / 2;
  return s;
}
const sub = (a, b) => a.map((x, k) => x - b[k]);
const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];

// обратно в LOD: только используемые точки (и точки без граней из keepLoose), грани веером до треугольников
function toLod(M, keepLoose = () => false) {
  const faces = [];
  for (const f of M.faces) {
    if (f.v.length <= 4) { faces.push(f); continue; }
    for (let k = 1; k + 1 < f.v.length; k++) faces.push({ ...f, v: [f.v[0], f.v[k], f.v[k + 1]] });
  }
  const used = new Uint8Array(M.points.length);
  for (const f of faces) for (const c of f.v) used[c.i] = 1;
  for (let i = 0; i < M.points.length; i++) if (!used[i] && keepLoose(i)) used[i] = 1;
  const remap = new Int32Array(M.points.length).fill(-1);
  let nP = 0;
  for (let i = 0; i < M.points.length; i++) if (used[i]) remap[i] = nP++;
  const nF = faces.length;
  const points = new Float32Array(nP * 3), pflags = new Uint32Array(nP);
  M.points.forEach((q, i) => { const j = remap[i]; if (j >= 0) { points.set(q.p, j * 3); pflags[j] = q.flags; } });
  const normals = [], nmap = new Map();
  const normal = (n) => {
    const k = n.map(x => Math.round(x * 1e5)).join(',');
    let j = nmap.get(k);
    if (j === undefined) { j = normals.length / 3; normals.push(...n); nmap.set(k, j); }
    return j;
  };
  const outFaces = faces.map(f => {
    const v = f.v.map(c => [remap[c.i], normal(c.n), c.uvFace[0], c.uvFace[1]]);
    while (v.length < 4) v.push([0, 0, 0, 0]);
    return { n: f.v.length, v, flags: f.flags, tex: f.tex, mat: f.mat };
  });
  const tags = [];
  for (const name of M.selNames) {
    const d = Buffer.alloc(nP + nF);
    let any = false;
    M.points.forEach((q, i) => { if (remap[i] >= 0 && q.w[name]) { d[remap[i]] = q.w[name]; any = true; } });
    faces.forEach((f, i) => { if (f.sel.has(name)) { d[nP + i] = 1; any = true; } });
    if (any) tags.push({ active: 1, name, data: d });
  }
  M.uvIds.forEach((id, s) => {
    const parts = [Buffer.alloc(4)];
    parts[0].writeUInt32LE(id);
    for (const f of faces) { const b = Buffer.alloc(f.v.length * 8); f.v.forEach((c, k) => { b.writeFloatLE(c.uv[s][0], k * 8); b.writeFloatLE(c.uv[s][1], k * 8 + 4); }); parts.push(b); }
    tags.push({ active: 1, name: '#UVSet#', data: Buffer.concat(parts) });
  });
  if (M.hasMass) { const d = Buffer.alloc(nP * 4); M.points.forEach((q, i) => { if (remap[i] >= 0) d.writeFloatLE(q.mass, remap[i] * 4); }); tags.push({ active: 1, name: '#Mass#', data: d }); }
  tags.push(...M.props);
  if (M.sharp.size) {
    // ребро остаётся острым, только если оно ещё принадлежит какой-то грани
    const alive = new Set();
    for (const f of faces) f.v.forEach((c, k) => alive.add(edgeKey(c.i, f.v[(k + 1) % f.v.length].i)));
    const list = [...M.sharp].filter(k => alive.has(k)).map(k => k.split('_').map(Number));
    const d = Buffer.alloc(list.length * 8);
    list.forEach(([a, b], k) => { d.writeUInt32LE(remap[a], k * 8); d.writeUInt32LE(remap[b], k * 8 + 4); });
    tags.push({ active: 1, name: '#SharpEdges#', data: d });
  }
  tags.push({ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) });
  return { ...M.L, points, pflags, normals: Float32Array.from(normals.length ? normals : [0, 1, 0]), faces: outFaces, tags };
}

module.exports = { fromLod, toLod, splitFace, addPoint, clonePoint, area, edgeKey, lerp, sub, cross };
