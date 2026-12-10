// Step 3a: open rear platform. Cut everything behind the bulkhead lip (z > ZC) above the new side height (y > YC):
// the two tall rear lockers become low side boxes, roof over them goes. Antennas/flag/corner lamps are lowered
// onto the new tops instead of being cut. Visual LODs get caps (UV mapped from the removed roof / rear wall),
// convex LODs (Geometry, PhysX, Fire Geometry) are split into closed convex pieces.
// usage: node step3_open_rear.js <in.p3d> <out.p3d> [ZC=1.045] [YC=1.65]
'use strict';
const E = require('./mlod_edit.js');
const { clipLod, commit, AX } = require('./clip.js');
const [, , inFile, outFile, zcArg, ycArg] = process.argv;
const ZC = Number(zcArg || 1.045), YC = Number(ycArg || 1.65);
const PLANES = [{ axis: 'z', value: ZC }, { axis: 'y', value: YC }];
const M = E.read(inFile);
const log = [];
const sub = (a, b) => a.map((x, k) => x - b[k]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const inR = (q) => q[2] > ZC && q[1] > YC;

// --- conventions: does cross((v1-v0),(v2-v0)) point outward? (from convex Geometry components) ---
function windingSign() {
  const G = M.lods.find(l => l.name === 'Geometry'); let pos = 0, neg = 0;
  for (const s of E.selections(G).filter(s => /^component/i.test(s.name))) {
    const c = [0, 1, 2].map(k => s.pts.reduce((a, p) => a + E.pt(G, p)[k], 0) / s.pts.length);
    for (const fi of s.faces) { const f = G.faces[fi]; const v = f.v.slice(0, f.n).map(x => E.pt(G, x[0]));
      const fc = [0, 1, 2].map(k => v.reduce((a, p) => a + p[k], 0) / v.length); const d = dot(cross(sub(v[1], v[0]), sub(v[2], v[0])), sub(fc, c)); if (d > 0) pos++; else neg++; }
  }
  return pos >= neg ? 1 : -1;
}
const WIND = windingSign();
function normalSign(L) { // stored vertex normal vs outward geometric normal
  let pos = 0, neg = 0;
  for (let i = 0; i < L.faces.length; i += 7) { const f = L.faces[i]; if (f.n < 3 || !f.tex) continue; const v = f.v.slice(0, 3).map(x => E.pt(L, x[0]));
    const g = cross(sub(v[1], v[0]), sub(v[2], v[0])).map(x => x * WIND); const n = [0, 1, 2].map(k => L.normals[f.v[0][1] * 3 + k]); const d = dot(g, n); if (d > 0) pos++; else if (d < 0) neg++; }
  return pos >= neg ? 1 : -1;
}
log.push(`winding: cross product points ${WIND > 0 ? 'outward' : 'inward'}`);

// 2D convex hull (monotone chain) of [{i, a, b}]
function hull2(P) {
  const S = P.slice().sort((p, q) => p.a - q.a || p.b - q.b); const uniq = [];
  for (const p of S) if (!uniq.length || Math.hypot(p.a - uniq[uniq.length - 1].a, p.b - uniq[uniq.length - 1].b) > 1e-4) uniq.push(p);
  if (uniq.length < 3) return [];
  const cr = (o, a, b) => (a.a - o.a) * (b.b - o.b) - (a.b - o.b) * (b.a - o.a);
  const lo = [], up = [];
  // collinear boundary points are KEPT: every cut edge must meet a cap edge (closed meshes, no T-junctions)
  for (const p of uniq) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) < -1e-12) lo.pop(); lo.push(p); }
  for (let k = uniq.length - 1; k >= 0; k--) { const p = uniq[k]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) < -1e-12) up.pop(); up.push(p); }
  const h = lo.slice(0, -1).concat(up.slice(0, -1)); const seen = new Set();
  return h.filter(p => (seen.has(p.i) ? false : (seen.add(p.i), true)));
}
// Section of a convex piece: every cut point is on the boundary -> order all of them by angle (keeps collinear ones)
function ringSort(P) {
  const uniq = []; for (const p of P) if (!uniq.some(q => Math.hypot(p.a - q.a, p.b - q.b) < 1e-5)) uniq.push(p);
  if (uniq.length < 3) return [];
  const ca = uniq.reduce((s, p) => s + p.a, 0) / uniq.length, cb = uniq.reduce((s, p) => s + p.b, 0) / uniq.length;
  return uniq.sort((p, q) => Math.atan2(p.b - cb, p.a - ca) - Math.atan2(q.b - cb, q.a - ca));
}
// build fan faces over hull point indices, oriented so the outward normal is N
function capFaces(C, idx, N, make) {
  if (idx.length < 3) return [];
  const P = (i) => C.pts[i];
  const g = cross(sub(P(idx[1]), P(idx[0])), sub(P(idx[2]), P(idx[0])));
  const ordered = dot(g, N) * WIND > 0 ? idx : idx.slice().reverse();
  const out = [];
  for (let k = 1; k + 1 < ordered.length; k += 2) out.push(make(k + 2 < ordered.length ? [ordered[0], ordered[k], ordered[k + 1], ordered[k + 2]] : [ordered[0], ordered[k], ordered[k + 1]]));
  return out;
}
const planeCoords = (axis) => (axis === 'y' ? [0, 2] : axis === 'z' ? [0, 1] : [2, 1]);

// --- visual LODs ---------------------------------------------------------------------------------
function lowerRoofItems(L) {
  const nP = L.points.length / 3; const par = new Int32Array(nP).map((_, i) => i);
  const find = (x) => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
  for (const f of L.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[a] = b; }
  const comps = new Map(); L.faces.forEach(f => { const r = find(f.v[0][0]); if (!comps.has(r)) comps.set(r, new Set()); for (let k = 0; k < f.n; k++) comps.get(r).add(f.v[k][0]); });
  const cand = []; const keepWhole = new Uint8Array(nP); let straddling = 0;
  for (const pts of comps.values()) { const q = [...pts].map(p => E.pt(L, p)); const mnY = Math.min(...q.map(p => p[1]));
    // roof items (lifting eyes, rails) crossing the cut plane stay whole instead of being sliced
    if (mnY >= 2.30 && pts.size < 2000 && q.some(inR) && !q.every(inR)) { pts.forEach(p => { keepWhole[p] = 1; }); straddling++; }
    if (q.every(inR) && mnY >= 2.30 && pts.size < 2000) cand.push({ pts, q, mnY, x: [Math.min(...q.map(p => p[0])), Math.max(...q.map(p => p[0]))], z: [Math.min(...q.map(p => p[2])), Math.max(...q.map(p => p[2]))] }); }
  const near = (a, b) => a.x[0] <= b.x[1] + 0.05 && b.x[0] <= a.x[1] + 0.05 && a.z[0] <= b.z[1] + 0.05 && b.z[0] <= a.z[1] + 0.05;
  const clusters = []; for (const c of cand) { const hit = clusters.filter(cl => cl.some(o => near(o, c))); if (!hit.length) clusters.push([c]); else { const merged = hit.flat().concat([c]); for (const h of hit) clusters.splice(clusters.indexOf(h), 1); clusters.push(merged); } }
  let moved = 0; const movedPts = new Uint8Array(nP);
  for (const cl of clusters) { const dy = Math.min(...cl.map(c => c.mnY)) - YC; for (const c of cl) for (const p of c.pts) { L.points[p * 3 + 1] -= dy; movedPts[p] = 1; moved++; } }
  const protect = (fi) => { const f = L.faces[fi]; for (let k = 0; k < f.n; k++) if (!movedPts[f.v[k][0]] && !keepWhole[f.v[k][0]]) return false; return true; };
  return { text: `${clusters.length} roof items lowered (${moved} pts), ${straddling} kept whole`, protect };
}
function uvAffine(C, fi, axis) { // affine (a,b) -> uv for main uv and each uv set, from source face fi
  const f = C.L.faces[fi]; const [ia, ib] = planeCoords(axis);
  const v = f.v.slice(0, 3); const A = v.map(x => [C.pts[x[0]][ia], C.pts[x[0]][ib], 1]);
  const solve = (vals) => { // 3x3 Cramer
    const det = (M3) => M3[0][0] * (M3[1][1] * M3[2][2] - M3[1][2] * M3[2][1]) - M3[0][1] * (M3[1][0] * M3[2][2] - M3[1][2] * M3[2][0]) + M3[0][2] * (M3[1][0] * M3[2][1] - M3[1][1] * M3[2][0]);
    const D = det(A); return [0, 1, 2].map(c => det(A.map((r, i) => r.map((x, j) => (j === c ? vals[i] : x)))) / D);
  };
  const maps = [[v.map(x => x[2]), v.map(x => x[3])]].concat(C.uvsets.map(s => [s.faces[fi].slice(0, 3).map(u => u[0]), s.faces[fi].slice(0, 3).map(u => u[1])]));
  const coef = maps.map(([us, vs]) => [solve(us), solve(vs)]);
  // coordFn (optional): maps a point to the source plane coordinates (used to put the vertical bulkhead caps on the roof texture)
  return (p, coordFn) => { const [a, b] = coordFn ? coordFn(C.pts[p]) : [C.pts[p][ia], C.pts[p][ib]]; const ev = (k) => [k[0][0] * a + k[0][1] * b + k[0][2], k[1][0] * a + k[1][1] * b + k[1][2]]; return { uv: ev(coef[0]), uvs: coef.slice(1).map(ev) }; };
}
function pickSource(L, N, sideSign) { // largest removed body face whose geometric normal ~ N on the given x side
  let best = -1, bestA = 0;
  L.faces.forEach((f, fi) => {
    if (!/k4386_body/.test(f.tex) || f.n < 3) return;
    const v = f.v.slice(0, f.n).map(x => E.pt(L, x[0])); if (!v.some(inR)) return; // UV map is affine, a face touching R is enough
    if (!v.every(p => Math.sign(p[0]) === sideSign)) return;
    const g = cross(sub(v[1], v[0]), sub(v[2], v[0])).map(x => x * WIND); const a = Math.hypot(...g); if (a < 1e-6) return;
    if (dot(g, N) / a < 0.97) return; if (a > bestA) { bestA = a; best = fi; }
  });
  return best;
}
function processVisual(L) {
  const lowered = lowerRoofItems(L);
  const nsign = normalSign(L);
  const src = {}; for (const s of [1, -1]) { src['y' + s] = pickSource(L, [0, 1, 0], s); src['z' + s] = pickSource(L, [0, 0, 1], s); }
  const C = clipLod(L, PLANES, { protect: lowered.protect });
  const caps = [];
  for (const [axis, N, filt] of [['y', [0, 1, 0], (q) => Math.abs(q[1] - YC) < 1e-6 && q[2] >= ZC - 1e-6], ['z', [0, 0, 1], (q) => Math.abs(q[2] - ZC) < 1e-6 && q[1] >= YC - 1e-6]]) {
    for (const s of [1, -1]) {
      // UV source: always the removed ROOF face (plain paint). The rear-wall faces of the lockers carry a dark hatch
      // in the atlas, which showed up as black panels on the bulkhead caps in game.
      const fi = src['y' + s]; if (fi < 0) { log.push(`  ${L.name}: no UV source for cap ${axis}${s > 0 ? '+x' : '-x'}`); continue; }
      const [ia, ib] = planeCoords(axis);
      const P = C.newPts.map(n => n.idx).filter(i => filt(C.pts[i]) && Math.sign(C.pts[i][0]) === s).map(i => ({ i, a: C.pts[i][ia], b: C.pts[i][ib] }));
      const h = hull2(P).map(p => p.i); if (h.length < 3) continue;
      const map = uvAffine(C, fi, 'y'); const f0 = L.faces[fi];
      const coordFn = axis === 'z' ? (q) => [q[0], ZC + 0.10 + (q[1] - YC)] : null;   // wall height -> along the roof, behind the cut
      C.normals.push(N.map(x => x * nsign)); const ni = C.normals.length - 1;
      caps.push(...capFaces(C, h, N, (ids) => ({ src: fi, piece: -1, verts: ids.map(p => ({ p, n: ni, ...map(p, coordFn) })), flags: f0.flags, tex: f0.tex, mat: f0.mat })));
    }
  }
  const r = commit(C, caps);
  return `${lowered.text}; ${caps.length} cap faces; now ${r.points} pts / ${r.faces} faces`;
}

// --- convex LODs: split components into closed convex pieces --------------------------------------
function processConvex(L) {
  const S = E.selections(L); const comps = S.filter(s => /^component/i.test(s.name));
  const compOfFace = new Int32Array(L.faces.length).fill(-1); comps.forEach((s, ci) => s.faces.forEach(fi => { compOfFace[fi] = ci; }));
  // some LODs (PhysX) store component selections as points only: assign faces by their vertices
  comps.forEach((s, ci) => { const ps = new Set(s.pts); L.faces.forEach((f, fi) => { if (compOfFace[fi] < 0 && f.v.slice(0, f.n).every(v => ps.has(v[0]))) compOfFace[fi] = ci; }); });
  const massBefore = new Map(); const mt = L.tags.find(t => t.name === '#Mass#');
  if (mt) comps.forEach(s => massBefore.set(s.name, s.pts.reduce((a, p) => a + mt.data.readFloatLE(p * 4), 0)));
  const C = clipLod(L, PLANES);
  const groups = new Map(); // `${ci}|${piece}` -> faces
  C.faces.forEach(f => { const ci = compOfFace[f.src]; const k = `${ci}|${f.piece}`; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(f); });
  // pieces of one component must not share points (shared cut edges would be non-manifold): duplicate them
  const byComp = new Map(); for (const [k, fs] of groups) { const ci = Number(k.split('|')[0]); if (ci < 0) continue; if (!byComp.has(ci)) byComp.set(ci, []); byComp.get(ci).push([Number(k.split('|')[1]), fs]); }
  let dups = 0;
  for (const list of byComp.values()) {
    list.sort((a, b) => a[0] - b[0]); const taken = new Set();
    for (const [piece, fs] of list) {
      const remap = new Map();
      for (const f of fs) f.verts = f.verts.map(v => { // vertex objects are shared between split halves: copy, never mutate
        if (!(piece > 0 && taken.has(v.p))) return v;
        if (!remap.has(v.p)) { const q = C.pts.length; C.pts.push(C.pts[v.p].slice()); C.pflags.push(C.pflags[v.p]); C.pw.forEach(w => w.push(w[v.p])); if (C.pmass) C.pmass.push(0); remap.set(v.p, q); dups++; }
        return { ...v, p: remap.get(v.p) };
      });
      fs.forEach(f => f.verts.forEach(v => taken.add(v.p)));
    }
  }
  let maxN = Math.max(0, ...comps.map(s => Number((s.name.match(/(\d+)$/) || [0, 0])[1])));
  const caps = []; const newSel = []; // {name, faces[], pts Set}
  for (const [k, fs] of groups) {
    const [ci, piece] = k.split('|').map(Number); if (ci < 0) continue;
    const pts = new Set(); fs.forEach(f => f.verts.forEach(v => pts.add(v.p)));
    const split = piece > 0 || fs.some(f => f.verts.some(v => v.p >= C.nP0));
    if (!split) continue;
    const name = piece === 0 ? comps[ci].name : `Component${String(++maxN).padStart(2, '0')}`;
    const capList = [];
    for (let pi = 0; pi <= piece; pi++) {
      const pl = PLANES[pi]; const ax = AX[pl.axis]; const [ia, ib] = planeCoords(pl.axis);
      const on = [...pts].filter(p => Math.abs(C.pts[p][ax] - pl.value) < 1e-6).map(i => ({ i, a: C.pts[i][ia], b: C.pts[i][ib] }));
      const h = ringSort(on).map(p => p.i); if (h.length < 3) continue;
      const N = [0, 0, 0]; N[ax] = pi === piece ? 1 : -1; // outside the plane of its own piece -> faces the cut region
      const f0 = L.faces[fs[0].src];
      capList.push(...capFaces(C, h, N, (ids) => ({ src: fs[0].src, piece, verts: ids.map(p => ({ p, n: 0, uv: [0, 0], uvs: C.uvsets.map(() => [0, 0]) })), flags: f0.flags, tex: f0.tex, mat: f0.mat })));
    }
    caps.push(...capList);
    if (piece > 0) newSel.push({ name, from: comps[ci].name, faces: fs.concat(capList), pts });
    else newSel.push({ name, from: name, faces: fs.concat(capList), pts, keep: true });
  }
  // selection membership: faces of a new piece must leave the old component and join the new one
  const allFaces = C.faces.concat(caps);
  for (const ns of newSel) for (const f of ns.faces) f.sel = null;
  const pieceName = new Map(); newSel.forEach(ns => ns.faces.forEach(f => pieceName.set(f, ns)));
  // assign explicit selection lists for every face of split components
  const selNames = C.selTags.map(t => t.name);
  for (const f of allFaces) {
    const ns = pieceName.get(f); if (!ns) continue;
    f.sel = selNames.filter((n, s) => C.fsel[s][f.src] && !/^component/i.test(n)).concat([ns.name]);
  }
  // point membership for component selections
  for (const ns of newSel) {
    let t = C.selTags.find(x => x.name === ns.name);
    if (!t) { t = { active: 1, name: ns.name, data: Buffer.alloc(0) }; L.tags.splice(L.tags.findIndex(x => x.name.startsWith('#')), 0, t); C.selTags.push(t); C.pw.push(new Array(C.pts.length).fill(0)); C.fsel.push(Buffer.alloc(L.faces.length)); }
    const s = C.selTags.indexOf(t); const own = C.pw[s];
    if (ns.keep) for (let i = 0; i < own.length; i++) own[i] = 0;
    for (const p of ns.pts) own[p] = 1; // MLOD: 1 = full weight
  }
  // fix component point weights: a point on a shared cut belongs to both pieces (already set), others unchanged
  if (C.pmass) { // keep each original component's mass: spread the removed part over its remaining points
    for (const [cname, m0] of massBefore) {
      const pieces = newSel.filter(ns => ns.from === cname); if (!pieces.length) continue;
      const pts = new Set(); pieces.forEach(ns => ns.pts.forEach(p => pts.add(p)));
      const m1 = [...pts].reduce((a, p) => a + C.pmass[p], 0); const add = (m0 - m1) / pts.size;
      for (const p of pts) C.pmass[p] += add;
    }
  }
  const r = commit(C, caps);
  return `${newSel.filter(n => !n.keep).length} new convex pieces, ${caps.length} cap faces; now ${r.points} pts / ${r.faces} faces`;
}

for (const L of M.lods) {
  if (/^res|View Pilot/.test(L.name)) log.push(`${L.name}: ${processVisual(L)}`);
  else if (/^Geometry|Fire Geometry/.test(L.name)) log.push(`${L.name}: ${processConvex(L)}`);
  else if (L.name === 'HitPoints') {
    const nP = L.points.length / 3; const del = new Uint8Array(nP); for (let i = 0; i < nP; i++) if (inR(E.pt(L, i))) del[i] = 1;
    const r = E.deleteInLod(L, new Uint8Array(L.faces.length), del); log.push(`HitPoints: -${r.removedPoints} points in the removed volume`);
  }
}
E.write(M, outFile);
console.log(`ZC=${ZC} YC=${YC}\n` + log.join('\n'));
