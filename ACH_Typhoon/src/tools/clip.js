// Cut away the region R = intersection of half-spaces { coord[axis] > value } from MLOD LODs.
// Faces crossing the planes are clipped (UV sets, normals and selection weights interpolated, shared
// edge points reused so the mesh stays watertight). Returns per-piece bookkeeping so callers can cap.
'use strict';
const m = require('./mlod.js');

const AX = { x: 0, y: 1, z: 2 };

function parseUVSets(L) {
  const sets = [];
  for (const t of L.tags) {
    if (t.name !== '#UVSet#' || t.data.length <= 4) continue;
    const id = t.data.readUInt32LE(0); let o = 4; const faces = [];
    for (const f of L.faces) { const uv = []; for (let k = 0; k < f.n; k++) { uv.push([t.data.readFloatLE(o), t.data.readFloatLE(o + 4)]); o += 8; } faces.push(uv); }
    sets.push({ tag: t, id, faces });
  }
  return sets;
}

// planes: [{axis:'z', value:1.045}, {axis:'y', value:1.65}] ; region = all coords greater than values
function clipLod(L, planes, opts = {}) {
  const nP0 = L.points.length / 3, nF0 = L.faces.length;
  const pts = Array.from({ length: nP0 }, (_, i) => [L.points[i * 3], L.points[i * 3 + 1], L.points[i * 3 + 2]]);
  const pflags = Array.from(L.pflags);
  const normals = Array.from({ length: L.normals.length / 3 }, (_, i) => [L.normals[i * 3], L.normals[i * 3 + 1], L.normals[i * 3 + 2]]);
  const uvsets = parseUVSets(L);
  const selTags = L.tags.filter(t => !t.name.startsWith('#'));
  const pw = selTags.map(t => Array.from(t.data.subarray(0, nP0)));          // point weights per selection
  const fsel = selTags.map(t => t.data.subarray(nP0, nP0 + nF0));           // face flags per selection (old faces)
  const mass = L.tags.find(t => t.name === '#Mass#');
  const pmass = mass ? Array.from({ length: nP0 }, (_, i) => mass.data.readFloatLE(i * 4)) : null;
  const cache = new Map();
  const newPts = []; // {idx, plane}
  const side = (p, pl) => pts[p][AX[pl.axis]] - pl.value; // > 0 : inside region side

  function splitVertex(a, b, pl, pi) {
    const key = `${Math.min(a.p, b.p)}|${Math.max(a.p, b.p)}|${pi}`;
    const da = side(a.p, pl), db = side(b.p, pl); const t = da / (da - db);
    const lerp2 = (x, y) => [x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t];
    let p = cache.get(key);
    if (p === undefined) {
      p = pts.length;
      const q = pts[a.p].map((c, k) => c + (pts[b.p][k] - c) * t); q[AX[pl.axis]] = pl.value; pts.push(q);
      pflags.push(pflags[a.p]);
      const src = t < 0.5 ? a.p : b.p; pw.forEach(w => w.push(w[src]));
      if (pmass) pmass.push(0);
      cache.set(key, p); newPts.push({ idx: p, plane: pi });
    }
    const na = normals[a.n] || [0, 0, 0], nb = normals[b.n] || [0, 0, 0];
    const nn = na.map((c, k) => c + (nb[k] - c) * t); const l = Math.hypot(...nn) || 1; normals.push(nn.map(c => c / l));
    return { p, n: normals.length - 1, uv: lerp2(a.uv, b.uv), uvs: a.uvs.map((u, s) => lerp2(u, b.uvs[s])) };
  }
  function splitPoly(poly, pl, pi) { // returns [outsidePart, insidePart]
    const outP = [], inP = [];
    for (let k = 0; k < poly.length; k++) {
      const a = poly[k], b = poly[(k + 1) % poly.length];
      const da = side(a.p, pl), db = side(b.p, pl);
      if (da <= 0) outP.push(a); if (da >= 0) inP.push(a);
      if ((da < 0 && db > 0) || (da > 0 && db < 0)) { const v = splitVertex(a, b, pl, pi); outP.push(v); inP.push(v); }
    }
    const clean = (P) => P.filter((v, i) => v.p !== P[(i + 1) % P.length].p);
    return [clean(outP), clean(inP)];
  }

  // proxy triangles define a transform: never clip them
  const proxyFace = new Uint8Array(nF0);
  selTags.forEach((t, s) => { if (t.name.startsWith('proxy:')) for (let i = 0; i < nF0; i++) if (fsel[s][i]) proxyFace[i] = 1; });
  const outFaces = []; // {src, piece, verts}
  L.faces.forEach((f, fi) => {
    let cur = f.v.slice(0, f.n).map((v, k) => ({ p: v[0], n: v[1], uv: [v[2], v[3]], uvs: uvsets.map(s => s.faces[fi][k]) }));
    if (proxyFace[fi] || (opts.protect && opts.protect(fi))) { outFaces.push({ src: fi, piece: 0, verts: cur }); return; }
    for (let pi = 0; pi < planes.length; pi++) {
      const [o, i] = splitPoly(cur, planes[pi], pi);
      if (o.length >= 3) outFaces.push({ src: fi, piece: pi, verts: o });
      if (i.length < 3) { cur = null; break; }
      cur = i;
      if (o.length >= 3 && i.length >= 3) {} // split
    }
    // remaining `cur` lies inside the region -> removed
  });
  // polygons may have > 4 vertices: fan-split into quads/triangles
  const faces = [];
  for (const of of outFaces) {
    const V = of.verts; const f = L.faces[of.src];
    const chunks = [];
    if (V.length <= 4) chunks.push(V);
    else { for (let k = 1; k + 1 < V.length; k += 2) chunks.push(k + 2 < V.length ? [V[0], V[k], V[k + 1], V[k + 2]] : [V[0], V[k], V[k + 1]]); }
    for (const C of chunks) faces.push({ src: of.src, piece: of.piece, verts: C, flags: f.flags, tex: f.tex, mat: f.mat });
  }
  return { L, planes, pts, pflags, normals, uvsets, selTags, pw, fsel, pmass, faces, newPts, nP0 };
}

// Write a clip result (plus extra faces) back into the LOD; drops points no longer referenced if they were inside R.
function commit(C, extraFaces = []) {
  const { L, pts, pflags, normals, uvsets, selTags, pw, fsel, pmass } = C;
  const all = C.faces.concat(extraFaces);
  const used = new Uint8Array(pts.length); all.forEach(f => f.verts.forEach(v => { used[v.p] = 1; }));
  const inside = (q) => C.planes.every(pl => q[AX[pl.axis]] > pl.value + 1e-6); // only unused points inside R are dropped
  const remap = new Int32Array(pts.length).fill(-1); let np = 0;
  for (let i = 0; i < pts.length; i++) if (used[i] || !inside(pts[i])) remap[i] = np++;
  L.points = new Float32Array(np * 3); L.pflags = new Uint32Array(np);
  for (let i = 0; i < pts.length; i++) if (remap[i] >= 0) { L.points.set(pts[i], remap[i] * 3); L.pflags[remap[i]] = pflags[i]; }
  L.normals = new Float32Array(normals.length * 3); normals.forEach((n, i) => L.normals.set(n, i * 3));
  L.faces = all.map(f => {
    const v = f.verts.map(x => [remap[x.p], x.n, x.uv[0], x.uv[1]]);
    while (v.length < 4) v.push([0, 0, 0, 0]);
    return { n: f.verts.length, v, flags: f.flags, tex: f.tex, mat: f.mat };
  });
  const nF = L.faces.length;
  // texture/section selections (not bones): every point of a member face must be a member too
  const FACE_SELS = /^(camo\d*|zbytek|clan|clan_sign|hull_hit|glass\d)$/i;
  selTags.forEach((t, s) => {
    const d = Buffer.alloc(np + nF);
    for (let i = 0; i < pts.length; i++) if (remap[i] >= 0) d[remap[i]] = pw[s][i];
    all.forEach((f, j) => {
      const on = f.sel ? (f.sel.includes(t.name) ? 1 : 0) : (f.src >= 0 ? fsel[s][f.src] : 0);
      d[np + j] = on;
      if (on && FACE_SELS.test(t.name)) f.verts.forEach(v => { if (!d[remap[v.p]]) d[remap[v.p]] = 1; }); // MLOD: 1 = full weight
    });
    t.data = d;
  });
  for (const s of uvsets) {
    const parts = [Buffer.alloc(4)]; parts[0].writeUInt32LE(s.id);
    all.forEach(f => { const b = Buffer.alloc(f.verts.length * 8); f.verts.forEach((v, k) => { const uv = v.uvs[uvsets.indexOf(s)]; b.writeFloatLE(uv[0], k * 8); b.writeFloatLE(uv[1], k * 8 + 4); }); parts.push(b); });
    s.tag.data = Buffer.concat(parts);
  }
  const mt = L.tags.find(t => t.name === '#Mass#');
  if (mt) { const d = Buffer.alloc(np * 4); for (let i = 0; i < pts.length; i++) if (remap[i] >= 0) d.writeFloatLE(pmass[i], remap[i] * 4); mt.data = d; }
  for (const t of L.tags) if (t.name === '#UVSet#' && t.data.length <= 4 && false) void 0;
  return { points: np, faces: nF };
}

module.exports = { clipLod, commit, parseUVSets, AX };
