// Editing helpers for MLOD LODs (see mlod.js): delete faces/points with consistent tags.
'use strict';
const m = require('./mlod.js');

// Rebuild a LOD without the given faces and points. Points still used by kept faces are never deleted.
function deleteInLod(L, delFace, delPoint) {
  const nP = L.points.length / 3, nF = L.faces.length;
  const used = new Uint8Array(nP);
  L.faces.forEach((f, i) => { if (!delFace[i]) for (let k = 0; k < f.n; k++) used[f.v[k][0]] = 1; });
  const remap = new Int32Array(nP).fill(-1); let np = 0;
  for (let i = 0; i < nP; i++) if (!(delPoint[i] && !used[i])) remap[i] = np++;
  const points = new Float32Array(np * 3), pflags = new Uint32Array(np);
  for (let i = 0; i < nP; i++) if (remap[i] >= 0) { const j = remap[i]; points.set(L.points.subarray(i * 3, i * 3 + 3), j * 3); pflags[j] = L.pflags[i]; }
  const keepF = []; for (let i = 0; i < nF; i++) if (!delFace[i]) keepF.push(i);
  const faces = keepF.map(i => { const f = L.faces[i]; return { ...f, v: f.v.map((v, k) => (k < f.n ? [remap[v[0]], v[1], v[2], v[3]] : v)) }; });
  const faceOffsets = (data) => { // #UVSet#: u32 stage + per face n*8 bytes
    const offs = []; let o = 4; for (let i = 0; i < nF; i++) { offs.push(o); o += L.faces[i].n * 8; }
    if (o !== data.length) throw new Error(`${L.name}: UVSet size mismatch`); return offs;
  };
  const tags = L.tags.map(t => {
    const d = t.data;
    if (t.name === '#Property#' || t.name === '#EndOfFile#') return t;
    if (t.name === '#UVSet#') {
      if (d.length === 4) return t;
      const offs = faceOffsets(d); const parts = [d.subarray(0, 4)];
      for (const i of keepF) parts.push(d.subarray(offs[i], offs[i] + L.faces[i].n * 8));
      return { ...t, data: Buffer.concat(parts) };
    }
    if (t.name === '#SharpEdges#') { // пары номеров точек: переномеровать, рёбра удалённых точек выбросить
      const out = [];
      for (let o = 0; o + 8 <= d.length; o += 8) { const a = remap[d.readUInt32LE(o)], b = remap[d.readUInt32LE(o + 4)]; if (a >= 0 && b >= 0) out.push(a, b); }
      const nb = Buffer.alloc(out.length * 4); out.forEach((v, i) => nb.writeUInt32LE(v, i * 4));
      return { ...t, data: nb };
    }
    if (t.name === '#Mass#') {
      if (d.length !== nP * 4) throw new Error('#Mass# size');
      const nb = Buffer.alloc(np * 4); for (let i = 0; i < nP; i++) if (remap[i] >= 0) d.copy(nb, remap[i] * 4, i * 4, i * 4 + 4);
      return { ...t, data: nb };
    }
    if (d.length === nP + nF) { // named selection / #Selected# / #Hidden# / #Lock#
      const nb = Buffer.alloc(np + keepF.length);
      for (let i = 0; i < nP; i++) if (remap[i] >= 0) nb[remap[i]] = d[i];
      keepF.forEach((fi, j) => { nb[np + j] = d[nP + fi]; });
      return { ...t, data: nb };
    }
    throw new Error(`${L.name}: unknown tag ${t.name} (${d.length} bytes)`);
  });
  Object.assign(L, { points, pflags, faces, tags });
  return { removedFaces: nF - keepF.length, removedPoints: nP - np };
}

// Replace a selection's point set (face part cleared); creates the tag if missing (before #EndOfFile#... after other selections).
function setSelectionPoints(L, name, pts) {
  const nP = L.points.length / 3, nF = L.faces.length;
  const data = Buffer.alloc(nP + nF); for (const p of pts) data[p] = 1;
  const t = L.tags.find(x => x.name === name);
  if (t) t.data = data; else L.tags.splice(L.tags.findIndex(x => x.name.startsWith('#')), 0, { active: 1, name, data });
}

function dropTags(L, names) { L.tags = L.tags.filter(t => !names.includes(t.name)); }

// Deep copy of a LOD keeping only faces where keepFace(i) is true (and the points they use).
function copyLod(L, keepFace) {
  const C = { ...L, points: Float32Array.from(L.points), pflags: Uint32Array.from(L.pflags), normals: Float32Array.from(L.normals),
    faces: L.faces.map(f => ({ ...f, v: f.v.map(v => v.slice()) })), tags: L.tags.map(t => ({ ...t, data: Buffer.from(t.data) })) };
  const nF = L.faces.length, delF = new Uint8Array(nF); for (let i = 0; i < nF; i++) delF[i] = keepFace(i) ? 0 : 1;
  deleteInLod(C, delF, new Uint8Array(L.points.length / 3).fill(1));
  return C;
}

// Append LOD b's geometry to LOD a (selections merged by name, UV sets by id, #Mass# dropped).
function mergeInto(a, b) {
  const nPa = a.points.length / 3, nFa = a.faces.length, nNa = a.normals.length / 3;
  const nPb = b.points.length / 3, nFb = b.faces.length;
  const pts = new Float32Array((nPa + nPb) * 3); pts.set(a.points); pts.set(b.points, nPa * 3);
  const pfl = new Uint32Array(nPa + nPb); pfl.set(a.pflags); pfl.set(b.pflags, nPa);
  const nrm = new Float32Array(a.normals.length + b.normals.length); nrm.set(a.normals); nrm.set(b.normals, a.normals.length);
  const facesB = b.faces.map(f => ({ ...f, v: f.v.map((v, k) => (k < f.n ? [v[0] + nPa, v[1] + nNa, v[2], v[3]] : v.slice())) }));
  const uvFaces = (L, id) => { const t = L.tags.find(x => x.name === '#UVSet#' && x.data.length > 4 && x.data.readUInt32LE(0) === id);
    if (t) return t.data.subarray(4); const z = Buffer.alloc(L.faces.reduce((s, f) => s + f.n * 8, 0)); return z; };
  const ids = [...new Set([a, b].flatMap(L => L.tags.filter(t => t.name === '#UVSet#' && t.data.length > 4).map(t => t.data.readUInt32LE(0))))];
  const selNames = [...new Set([a, b].flatMap(L => L.tags.filter(t => !t.name.startsWith('#')).map(t => t.name)))];
  const sel = (L, name, nP, nF) => { const t = L.tags.find(x => x.name === name); return t ? t.data : Buffer.alloc(nP + nF); };
  const tags = [];
  for (const name of selNames) {
    const da = sel(a, name, nPa, nFa), db = sel(b, name, nPb, nFb);
    tags.push({ active: 1, name, data: Buffer.concat([da.subarray(0, nPa), db.subarray(0, nPb), da.subarray(nPa), db.subarray(nPb)]) });
  }
  for (const id of ids) { const h = Buffer.alloc(4); h.writeUInt32LE(id); tags.push({ active: 1, name: '#UVSet#', data: Buffer.concat([h, uvFaces(a, id), uvFaces(b, id)]) }); }
  tags.push(...a.tags.filter(t => t.name === '#Property#'));
  tags.push({ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) });
  Object.assign(a, { points: pts, pflags: pfl, normals: nrm, faces: a.faces.concat(facesB), tags });
}

function setProps(L, props) {
  L.tags = L.tags.filter(t => t.name !== '#Property#');
  const at = L.tags.findIndex(t => t.name === '#EndOfFile#');
  for (const [k, v] of Object.entries(props)) { const d = Buffer.alloc(128); d.write(k, 0, 'latin1'); d.write(String(v), 64, 'latin1'); L.tags.splice(at, 0, { active: 1, name: '#Property#', data: d }); }
}

// Split every quad into two triangles (shadow volumes accept triangles only). UV sets and selection face flags follow.
function triangulate(L) {
  const nP = L.points.length / 3, nF = L.faces.length;
  const map = []; // new face -> [old face, vertex indices]
  L.faces.forEach((f, i) => { if (f.n === 4) { map.push([i, [0, 1, 2]], [i, [0, 2, 3]]); } else map.push([i, [0, 1, 2]]); });
  const uvTags = L.tags.filter(t => t.name === '#UVSet#' && t.data.length > 4);
  const uvOld = uvTags.map(t => { let o = 4; return L.faces.map(f => { const a = []; for (let k = 0; k < f.n; k++) { a.push([t.data.readFloatLE(o), t.data.readFloatLE(o + 4)]); o += 8; } return a; }); });
  const faces = map.map(([i, ks]) => { const f = L.faces[i]; const v = ks.map(k => f.v[k].slice()); v.push([0, 0, 0, 0]); return { ...f, n: 3, v }; });
  uvTags.forEach((t, s) => { const parts = [t.data.subarray(0, 4)]; map.forEach(([i, ks]) => { const b = Buffer.alloc(24); ks.forEach((k, j) => { b.writeFloatLE(uvOld[s][i][k][0], j * 8); b.writeFloatLE(uvOld[s][i][k][1], j * 8 + 4); }); parts.push(b); }); t.data = Buffer.concat(parts); });
  for (const t of L.tags) if (!t.name.startsWith('#') && t.data.length === nP + nF) {
    const d = Buffer.alloc(nP + faces.length); t.data.copy(d, 0, 0, nP); map.forEach(([i], j) => { d[nP + j] = t.data[nP + i]; }); t.data = d;
  }
  L.faces = faces;
  return map.length - nF;
}

// Append geometry to a LOD.
// g = { points: [[x,y,z]], faces: [{ v: [localPointIdx], uv: [[u,v]], n: [[nx,ny,nz]] | null, tex, mat, sels: [names] }],
//       pointSels: { name: [localPointIdx] }, mass: [perPointKg] | null }
// Selection tags are created when missing; every UV set gets the same UVs; normals are stored as given.
function appendGeometry(L, g) {
  const nP0 = L.points.length / 3, nF0 = L.faces.length, nN0 = L.normals.length / 3;
  const nP = nP0 + g.points.length;
  const pts = new Float32Array(nP * 3); pts.set(L.points); g.points.forEach((p, i) => pts.set(p, (nP0 + i) * 3));
  const pfl = new Uint32Array(nP); pfl.set(L.pflags);
  const normals = [];
  const faces = g.faces.map(f => {
    const v = f.v.map((pi, k) => { let ni = 0; if (f.n) { normals.push(f.n[k]); ni = nN0 + normals.length - 1; } const uv = f.uv ? f.uv[k] : [0, 0]; return [nP0 + pi, ni, uv[0], uv[1]]; });
    while (v.length < 4) v.push([0, 0, 0, 0]);
    return { n: f.v.length, v, flags: 0, tex: f.tex || '', mat: f.mat || '' };
  });
  const nrm = new Float32Array((nN0 + normals.length) * 3); nrm.set(L.normals); normals.forEach((n, i) => nrm.set(n, (nN0 + i) * 3));
  if (nN0 + normals.length === 0) { /* LOD without normals: keep one dummy */ }
  const nF = nF0 + faces.length;
  // selections
  const names = new Set([...g.faces.flatMap(f => f.sels || []), ...Object.keys(g.pointSels || {})]);
  for (const name of names) if (!L.tags.find(t => t.name === name)) L.tags.splice(L.tags.findIndex(t => t.name.startsWith('#')), 0, { active: 1, name, data: Buffer.alloc(nP0 + nF0) });
  for (const t of L.tags) {
    if (t.name.startsWith('#')) continue;
    const d = Buffer.alloc(nP + nF); t.data.copy(d, 0, 0, nP0); t.data.copy(d, nP, nP0, nP0 + nF0);
    g.faces.forEach((f, j) => { if ((f.sels || []).includes(t.name)) { d[nP + nF0 + j] = 1; f.v.forEach(pi => { d[nP0 + pi] = 1; }); } });
    for (const pi of (g.pointSels || {})[t.name] || []) d[nP0 + pi] = 1;
    t.data = d;
  }
  for (const t of L.tags) if (t.name === '#UVSet#' && t.data.length > 4) {
    const parts = [t.data]; for (const f of g.faces) { const b = Buffer.alloc(f.v.length * 8); f.v.forEach((_, k) => { const uv = f.uv ? f.uv[k] : [0, 0]; b.writeFloatLE(uv[0], k * 8); b.writeFloatLE(uv[1], k * 8 + 4); }); parts.push(b); }
    t.data = Buffer.concat(parts);
  }
  const mt = L.tags.find(t => t.name === '#Mass#');
  if (mt) { const d = Buffer.alloc(nP * 4); mt.data.copy(d, 0, 0, nP0 * 4); (g.mass || []).forEach((w, i) => d.writeFloatLE(w, (nP0 + i) * 4)); mt.data = d; }
  Object.assign(L, { points: pts, pflags: pfl, normals: nrm, faces: L.faces.concat(faces) });
  return { nP0, nF0 };
}

module.exports = { deleteInLod, setSelectionPoints, dropTags, copyLod, mergeInto, setProps, triangulate, appendGeometry, ...m };
