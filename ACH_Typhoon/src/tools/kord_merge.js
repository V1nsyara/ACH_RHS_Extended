// ACH_Typhoon_K4386_Kord: merge the MCTAGS-style Kord turret (models/k4386_kord/turret/kord.json from
// blender/kord_export.py) into the unarmed K4386 MLOD.
//   - visual LODs: remove the BM-30-D turret basket left in the cabin (funnel + ceiling disc + small parts: whole mesh
//     islands inside the boxes below), add the turret (res 0/1 <- detail 0, res 2/3/4 + View Pilot <- details 2/3/4/2)
//     turret faces -> bone otocvez, gun -> otochlaven, static race -> no bone; all painted faces in camo_kord,
//     armoured glass -> the K4386 glass texture/rvmat
//   - proxies: gunner (t100k gunner, index 1, on otocvez), muzzle flash (mf_machineGun_M2_50, otochlaven + zasleh)
//   - Geometry / PhysX / Fire Geometry <- convex hulls (+ mass), every Shadow LOD <- closed hulls (inset)
//   - Memory: old BM-30-D gun / smoke points out, new axis_gun, konec/usti hlavne, gunnerview, nabojnice* in
//   - HitPoints: new turret / gun clouds
// usage: node kord_merge.js <ACH_Typhoon_K4386.p3d> <kord.json> <out.p3d>
'use strict';
const fs = require('fs');
const E = require('./mlod_edit.js');
const [, , inFile, jsonFile, outFile] = process.argv;
const J = JSON.parse(fs.readFileSync(jsonFile, 'utf8'));
const M = E.read(inFile);
const TEX = 'ACH_Typhoon\\data\\ach_typhoon_kord_dirt_co.paa', MAT = 'ACH_Typhoon\\data\\ach_typhoon_kord.rvmat';
const GTEX = '#(argb,8,8,3)color(0.32,0.38,0.38,0.3,CA)', GMAT = 'ACH_Typhoon\\data\\ach_typhoon_kord_glass.rvmat';   // uniform tinted glass
const BONE = ['otocvez', 'otochlaven', null];
const GLASS = 4;
const lod = (n) => M.lods.find(l => l.name === n);
const log = [];
const sub = (a, b) => a.map((x, k) => x - b[k]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
log.push('LODs: ' + M.lods.map(l => l.name).join(' | '));

// ------------------------------------------------------------------ BM-30-D turret basket in the cabin
const BASKET = [[-0.37, 1.20, -1.14, 0.37, 2.285, -0.28], [-0.52, 2.205, -1.31, 0.52, 2.285, -0.28]];   // x0,y0,z0,x1,y1,z1
function removeBasket(L) {
  const nP = L.points.length / 3, par = new Int32Array(nP).map((_, i) => i);
  const find = (a) => { while (par[a] !== a) { par[a] = par[par[a]]; a = par[a]; } return a; };
  for (const f of L.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[a] = b; }
  const box = new Map();
  for (let i = 0; i < nP; i++) { const r = find(i); const p = E.pt(L, i); let b = box.get(r); if (!b) box.set(r, b = [9, 9, 9, -9, -9, -9]);
    for (let j = 0; j < 3; j++) { b[j] = Math.min(b[j], p[j]); b[j + 3] = Math.max(b[j + 3], p[j]); } }
  const inside = (b) => BASKET.some(B => b[0] >= B[0] && b[1] >= B[1] && b[2] >= B[2] && b[3] <= B[3] && b[4] <= B[4] && b[5] <= B[5]);
  const kill = new Set([...box].filter(([, b]) => inside(b)).map(([r]) => r));
  const delF = new Uint8Array(L.faces.length), delP = new Uint8Array(nP);
  L.faces.forEach((f, i) => { if (f.tex && !f.tex.startsWith('#') || f.tex === '') { if (kill.has(find(f.v[0][0]))) delF[i] = 1; } });
  // never touch proxies (their triangles are islands of their own)
  const prox = new Uint8Array(nP); for (const s of E.selections(L)) if (/^proxy:/i.test(s.name)) s.pts.forEach(p => { prox[p] = 1; });
  L.faces.forEach((f, i) => { if (delF[i] && [...Array(f.n).keys()].some(k => prox[f.v[k][0]])) delF[i] = 0; });
  L.faces.forEach((f, i) => { if (delF[i]) for (let k = 0; k < f.n; k++) delP[f.v[k][0]] = 1; });
  const r = E.deleteInLod(L, delF, delP);
  log.push(`${L.name}: basket -${r.removedFaces} faces (${kill.size} islands)`);
}

// ------------------------------------------------------------------ hatch hole (v4) under the turret ring
// Roof skin and ceiling plates (near-horizontal faces in the height band) get a round hole of radius J.hole.r:
// faces fully inside go, faces crossing the circle are split (midpoint subdivision down to `eps`, UV interpolated,
// winding kept) and only the parts outside stay. Whole mesh islands inside the cylinder (hatch lid, bolts) go too.
// The jagged edge sits between the well tube (r 0.44) and the trim ring / race annulus (r 0.52+): never visible.
function cutHole(L, eps) {
  const H = J.hole; const nP = L.points.length / 3, nF = L.faces.length;
  const d2 = (p) => Math.hypot(p[0] - H.x, p[2] - H.z);
  const inBand = (p) => p[1] >= H.y0 && p[1] <= H.y1;
  // islands fully inside the cylinder
  const par = new Int32Array(nP).map((_, i) => i); const find = (a) => { while (par[a] !== a) { par[a] = par[par[a]]; a = par[a]; } return a; };
  for (const f of L.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[a] = b; }
  const out = new Uint8Array(nP); for (let i = 0; i < nP; i++) { const p = E.pt(L, i); if (!(d2(p) < H.r && inBand(p))) out[find(i)] = 1; }
  const prox = new Uint8Array(nP); for (const s of E.selections(L)) if (/^proxy:/i.test(s.name)) s.pts.forEach(p => { prox[p] = 1; });
  const delF = new Uint8Array(nF), delP = new Uint8Array(nP); const add = new Map(); let split = 0, islandF = 0;
  const tags = L.tags.filter(t => !t.name.startsWith('#') && t.data.length === nP + nF);
  L.faces.forEach((f, fi) => {
    const vs = f.v.slice(0, f.n), P = vs.map(v => E.pt(L, v[0]));
    if (vs.some(v => prox[v[0]])) return;
    if (!out[find(vs[0][0])]) { delF[fi] = 1; vs.forEach(v => { delP[v[0]] = 1; }); islandF++; return; }
    if (!P.every(inBand)) return;
    const c = cross(sub(P[1], P[0]), sub(P[2], P[0])), len = Math.hypot(...c) || 1; if (Math.abs(c[1] / len) < 0.7) return;   // near-horizontal only
    // does the face touch the disc at all?
    const D = P.map(d2); const allIn = D.every(x => x < H.r);
    const segDist = (a, b) => { const ax = a[0] - H.x, az = a[2] - H.z, bx = b[0] - H.x, bz = b[2] - H.z, ex = bx - ax, ez = bz - az; const t = Math.max(0, Math.min(1, -(ax * ex + az * ez) / ((ex * ex + ez * ez) || 1))); return Math.hypot(ax + t * ex, az + t * ez); };
    const inside2d = (() => { let sgn = 0; for (let k = 0; k < P.length; k++) { const a = P[k], b = P[(k + 1) % P.length]; const s = Math.sign((b[0] - a[0]) * (H.z - a[2]) - (b[2] - a[2]) * (H.x - a[0])); if (s && sgn && s !== sgn) return false; if (s) sgn = s; } return true; })();
    const touches = allIn || inside2d || P.some((p, k) => segDist(p, P[(k + 1) % P.length]) < H.r);
    if (!touches) return;
    delF[fi] = 1; if (allIn) { vs.forEach(v => { delP[v[0]] = 1; }); return; }
    split++;
    const sels = tags.filter(t => t.data[nP + fi]).map(t => t.name);
    const key = f.tex + '|' + f.mat + '|' + sels.join(','); if (!add.has(key)) add.set(key, { tex: f.tex, mat: f.mat, sels, tris: [] });
    const V = vs.map(v => ({ p: E.pt(L, v[0]), uv: [v[2], v[3]], n: [0, 1, 2].map(k => L.normals[v[1] * 3 + k]) }));
    const mid = (a, b) => ({ p: a.p.map((x, k) => (x + b.p[k]) / 2), uv: [(a.uv[0] + b.uv[0]) / 2, (a.uv[1] + b.uv[1]) / 2], n: a.n });
    const rec = (a, b, c2) => {
      const T = [a, b, c2], dd = T.map(t => d2(t.p));
      if (dd.every(x => x < H.r)) return;
      const far = dd.every(x => x >= H.r) && !T.some((t, k) => segDist(t.p, T[(k + 1) % 3].p) < H.r);
      const e = Math.max(...T.map((t, k) => Math.hypot(...sub(t.p, T[(k + 1) % 3].p))));
      if (far) { add.get(key).tris.push(T); return; }
      if (e < eps) { const cc = [0, 1, 2].map(k => (a.p[k] + b.p[k] + c2.p[k]) / 3); if (d2(cc) >= H.r) add.get(key).tris.push(T); return; }
      const ab = mid(a, b), bc = mid(b, c2), ca = mid(c2, a);
      rec(a, ab, ca); rec(ab, b, bc); rec(ca, bc, c2); rec(ab, bc, ca);
    };
    rec(V[0], V[1], V[2]); if (V.length === 4) rec(V[0], V[2], V[3]);
  });
  const r = E.deleteInLod(L, delF, delP);
  let nt = 0;
  for (const g of add.values()) {
    const points = [], faces = [];
    for (const T of g.tris) { const b = points.length; T.forEach(t => points.push(t.p)); faces.push({ v: [b, b + 1, b + 2], uv: T.map(t => t.uv), n: T.map(t => t.n), tex: g.tex, mat: g.mat, sels: g.sels }); }
    if (faces.length) E.appendGeometry(L, { points, faces }); nt += faces.length;
  }
  log.push(`${L.name}: hatch hole r ${H.r}: -${r.removedFaces} faces (${islandF} in lid/fittings islands, ${split} split), +${nt} triangles`);
}

// stored-normal convention of a LOD: +1 if stored normals point outward
function normalSign(L) {
  let pos = 0, neg = 0;
  for (let i = 0; i < L.faces.length; i += 7) { const f = L.faces[i]; if (f.n < 3 || !f.tex) continue; const v = f.v.slice(0, 3).map(x => E.pt(L, x[0]));
    const g = cross(sub(v[1], v[0]), sub(v[2], v[0])).map(x => -x); const n = [0, 1, 2].map(k => L.normals[f.v[0][1] * 3 + k]); const d = dot(g, n); if (d > 0) pos++; else if (d < 0) neg++; }
  return pos >= neg ? 1 : -1;
}
function addVisual(L, mesh, textured) {
  const s = normalSign(L);
  const g = { points: mesh.verts, faces: mesh.faces.map(f => {
    const glass = f.m === GLASS, b = BONE[f.p];
    const sels = [...(b ? [b] : []), ...(textured && !glass ? ['camo_kord'] : [])];
    return { v: f.v, uv: f.uv, n: f.n.map(n => n.map(x => x * s)), tex: textured ? (glass ? GTEX : TEX) : '', mat: textured ? (glass ? GMAT : MAT) : '', sels };
  }) };
  E.appendGeometry(L, g);
  log.push(`${L.name}: +${mesh.verts.length} points, +${mesh.faces.length} faces`);
}
function addProxy(L, key) {
  const p = J.proxies[key], o = p.pos;
  const name = `proxy:${p.name}.${String(p.index).padStart(3, '0')}`;
  // same frame as the driver / light proxies of this model: v1 = +2 up, v2 = +1 along +Z (the model faces -Z)
  const pts = [o, [o[0], o[1] + 2, o[2]], [o[0], o[1], o[2] + 1]];
  E.appendGeometry(L, { points: pts, faces: [{ v: [0, 1, 2], uv: null, n: null, tex: '', mat: '', sels: [name, ...(p.sel ? [p.sel] : [p.bone])] }] });   // zasleh is a child bone of otochlaven: own selection only
}

const nextComp = (L) => { const used = E.selections(L).map(s => Number((s.name.match(/^component(\d+)$/i) || [0, 0])[1])); return `Component${String(Math.max(...used, 0) + 1).padStart(2, '0')}`; };
function addHulls(L, hulls, opts = {}) {
  for (const h0 of hulls) {
    let h = h0;
    if (opts.inset) {
      const c = [0, 1, 2].map(k => h.verts.reduce((a, v) => a + v[k], 0) / h.verts.length);
      h = { ...h, verts: h.verts.map(v => v.map((x, k) => { const d = x - c[k]; return c[k] + Math.sign(d) * Math.max(Math.abs(d) - opts.inset, Math.abs(d) * 0.25); })) };
    }
    const sels = BONE[h.part] ? [BONE[h.part]] : [];
    if (opts.components) sels.push(nextComp(L));
    if (opts.fire && h.part !== 2) sels.push(...(h.part ? ['zbran', 'hit_main_gun'] : ['vez', 'hit_main_turret']));
    const g = { points: h.verts, faces: h.tris.map(t => ({ v: t, uv: null, n: null, tex: '', mat: opts.fire ? h.mat : '', sels })),
      mass: opts.mass ? h.verts.map(() => h.mass / h.verts.length) : null };
    E.appendGeometry(L, g);
  }
  log.push(`${L.name}: +${hulls.length} closed hulls`);
}

// ------------------------------------------------------------------ visual LODs
// ------------------------------------------------------------------ the RHS Kord (v3; user has RHS permission)
// KORD_6u16sp.p3d decompiled by Dep3d (models/k4386_kord/rhs_kord). Kept: the gun faces (kord_body texture) only.
// Dropped: the 6U16 stand and cradle (kord_6u16sp texture), the two spare boxes, RHS proxies. Textures stay RHS paths
// (RHS AFRF is required). v6: the stock is KEPT - the rhs_KORD_Gunner pose puts the shoulder on it (without it the
// gunner stood 0.4 m behind the gun). KEEP_STOCK = false brings back the v3-v5 cut (stock + rail past z 0.70).
const KEEP_STOCK = true;
// v8 (2026-11-15): the DShKM (DShKM_mg.p3d, rhs_heavyweapons\DShKM, Dep3d -> models/k4386_dshkm/rhs_dshkm/mlod) replaces
// the Kord. Kept by the RHS bones of each face: dshkm_co faces (gun, 50-round box, feed cover) and the tripod_dshk faces
// that elevate (cradle) -> otochlaven; tripod_dshk faces that traverse (tripod head) -> otocvez; the tripod legs and
// the column (no bone) are dropped. J.rhs_gun.kind = 'kord' | 'dshkm' (blender/kord_build.py GUN).
const KIND = J.rhs_gun ? J.rhs_gun.kind || 'kord' : null;
const RHS_FILE = process.argv[5] || (J.rhs_gun && J.rhs_gun.file) || 'models/k4386_kord/rhs_kord/KORD_6u16sp.p3d';
const RHS_LOD = KIND === 'dshkm'
  ? { 'res 0': 'res 1', 'res 1': 'res 1', 'res 2': 'res 2', 'res 3': 'res 3', 'res 4': 'res 4', 'View Pilot': 'res 1' }
  : { 'res 0': 'res 0', 'res 1': 'res 0.5', 'res 2': 'res 1', 'res 3': 'res 2', 'res 4': 'res 3.5', 'View Pilot': 'res 1' };
const SPARE_BOXES = [[-0.40, -0.36, -0.09, -0.15], [0.095, 0.13, 0.40, 0.32]];   // x0, z0, x1, z1 (RHS coords)
const R = J.rhs_gun ? E.read(RHS_FILE) : null;
function addRhsDshkm(L, rhsName) {
  const S = R.lods.find(l => l.name === rhsName); const t = J.rhs_gun.translate; const nP = S.points.length / 3;
  const mark = (re) => { const a = new Uint8Array(nP); for (const s of E.selections(S)) if (re.test(s.name)) s.pts.forEach(p => { a[p] = 1; }); return a; };
  const gun = mark(/^(otochlaven(_shake)?|magazine|ammo_belt|feedtray_cover|bullet\d+)$/i), trav = mark(/^otocvez$/i);
  const n = { gun: 0, head: 0, drop: 0 };
  const faces = [];
  const map = new Map(), points = [];
  for (const f of S.faces) {
    const vs = f.v.slice(0, f.n);
    let bone = null;
    if (/dshkm_co/i.test(f.tex)) bone = 'otochlaven';                                       // gun, box, cover (all elevate)
    else if (/tripod_dshk/i.test(f.tex)) bone = vs.every(v => gun[v[0]]) ? 'otochlaven' : vs.every(v => trav[v[0]] && !gun[v[0]]) ? 'otocvez' : null;
    if (!bone) { n.drop++; continue; }
    n[bone === 'otochlaven' ? 'gun' : 'head']++;
    faces.push({ v: vs.map(v => { if (!map.has(v[0])) { map.set(v[0], points.length); const p = E.pt(S, v[0]); points.push([p[0] + t[0], p[1] + t[1], p[2] + t[2]]); } return map.get(v[0]); }),
      uv: vs.map(v => [v[2], v[3]]), n: vs.map(v => [0, 1, 2].map(k => S.normals[v[1] * 3 + k])), tex: f.tex, mat: f.mat, sels: [bone] });
  }
  E.appendGeometry(L, { points, faces });
  log.push(`${L.name}: + RHS DShKM (${rhsName}) gun/cradle ${n.gun}, tripod head ${n.head}, dropped ${n.drop} faces`);
}
function addRhsGun(L, rhsName) {
  if (KIND === 'dshkm') return addRhsDshkm(L, rhsName);
  const S = R.lods.find(l => l.name === rhsName); const t = J.rhs_gun.translate;
  const nP = S.points.length / 3, par = new Int32Array(nP).map((_, i) => i);
  const find = (a) => { while (par[a] !== a) { par[a] = par[par[a]]; a = par[a]; } return a; };
  for (const f of S.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[a] = b; }
  const box = new Map();
  for (const f of S.faces) for (let k = 0; k < f.n; k++) { const pi = f.v[k][0], r = find(pi), p = E.pt(S, pi); let b = box.get(r); if (!b) box.set(r, b = [9, 9, 9, -9, -9, -9]);
    for (let j = 0; j < 3; j++) { b[j] = Math.min(b[j], p[j]); b[j + 3] = Math.max(b[j + 3], p[j]); } }
  const inBox = (x, z) => SPARE_BOXES.some(([x0, z0, x1, z1]) => x >= x0 && x <= x1 && z >= z0 && z <= z1);
  const keep = S.faces.filter(f => {
    if (!/kord_body/i.test(f.tex)) return false;
    const b = box.get(find(f.v[0][0]));
    if (!KEEP_STOCK && b[2] > 0.25 && b[5] > 0.70) return false;                        // stock + stock rail
    if (inBox(b[0], b[2]) && inBox(b[3], b[5])) return false;                            // spare box islands
    const c = [0, 2].map(j => f.v.slice(0, f.n).reduce((s, v) => s + E.pt(S, v[0])[j], 0) / f.n);
    if (inBox(c[0], c[1]) || (!KEEP_STOCK && c[1] > 0.70)) return false;                 // same, per face (merged LOD islands)
    return true;
  });
  const map = new Map(), points = [];
  const faces = keep.map(f => ({ v: f.v.slice(0, f.n).map(v => { if (!map.has(v[0])) { map.set(v[0], points.length); const p = E.pt(S, v[0]); points.push([p[0] + t[0], p[1] + t[1], p[2] + t[2]]); } return map.get(v[0]); }),
    uv: f.v.slice(0, f.n).map(v => [v[2], v[3]]), n: f.v.slice(0, f.n).map(v => [0, 1, 2].map(k => S.normals[v[1] * 3 + k])),
    tex: f.tex, mat: f.mat, sels: ['otochlaven'] }));
  E.appendGeometry(L, { points, faces });
  log.push(`${L.name}: + RHS Kord (${rhsName}) ${faces.length} of ${S.faces.length} faces`);
}

for (const [ln, key] of [['res 0', '0'], ['res 1', '0'], ['res 2', '2'], ['res 3', '3'], ['res 4', '4'], ['View Pilot', J.res.vp ? 'vp' : '2']]) {
  const L = lod(ln); if (!L) continue;
  removeBasket(L); if (J.hole) cutHole(L, { 'res 0': 0.025, 'res 1': 0.04, 'res 2': 0.06, 'res 3': 0.1, 'res 4': 0.15 }[ln] || 0.06); addVisual(L, J.res[key], true); addProxy(L, 'gunner'); addProxy(L, 'zasleh');
  if (R) addRhsGun(L, RHS_LOD[ln]);
}
// ------------------------------------------------------------------ geometry LODs
const massOf = (L) => { const t = L.tags.find(x => x.name === '#Mass#'); let s = 0; for (let i = 0; i < L.points.length / 3; i++) s += t.data.readFloatLE(i * 4); return s; };
const G = lod('Geometry'); const m0 = massOf(G);
addHulls(G, J.hulls.geometry, { components: true, mass: true });
log.push(`Geometry mass ${m0.toFixed(1)} -> ${massOf(G).toFixed(1)} kg`);
// the unarmed model carries empty components (points, no faces): Binarize "None face in componentNN"
function dropEmptyComponents(L) {
  const nP = L.points.length / 3;
  const empty = L.tags.filter(t => /^component\d+$/i.test(t.name) && !t.data.subarray(nP).some(x => x)).map(t => t.name);
  if (empty.length) { E.dropTags(L, empty); log.push(`${L.name}: dropped empty ${empty.join(', ')}`); }
}
for (const n of ['Geometry', 'Geometry PhysX', 'Fire Geometry']) if (lod(n)) dropEmptyComponents(lod(n));
if (lod('Geometry PhysX')) addHulls(lod('Geometry PhysX'), J.hulls.physx, { components: true });
addHulls(lod('Fire Geometry'), J.hulls.fire, { components: true, fire: true });
for (const L of M.lods.filter(l => /^Shadow/.test(l.name))) addHulls(L, L.name === 'Shadow 10000' ? J.hulls.shadow0 : J.hulls.shadow10, { inset: 0.008 });
// ------------------------------------------------------------------ memory
const Mem = lod('Memory');
{
  const DROP = ['otochlaven', 'mantle', 'ejector_30mm', 'ejector_30mm_dir', 'axis_gun', 'machinegun', 'recoil_begin', 'recoil', 'usti hlavne', 'recoil_axis',
    'gun_start', 'gun_end', 'maingunview', 'pip0_pos', 'pip0_dir', 'konec hlavne', 'gunnerview', ...[1, 2, 3, 4, 5, 6].flatMap(i => [`smoke${i}`, `smoke${i}_dir`])];
  const S = E.selections(Mem); const nP = Mem.points.length / 3;
  const inDrop = new Uint8Array(nP), keep = new Uint8Array(nP);
  S.forEach(s => s.pts.forEach(p => { if (DROP.includes(s.name)) inDrop[p] = 1; else if (s.name !== 'otocvez') keep[p] = 1; }));
  const del = new Uint8Array(nP); for (let p = 0; p < nP; p++) if (inDrop[p] && !keep[p]) del[p] = 1;
  const r = E.deleteInLod(Mem, new Uint8Array(Mem.faces.length), del);
  E.dropTags(Mem, DROP);
  log.push(`Memory: -${r.removedPoints} BM-30-D points`);
  for (const [name, m] of Object.entries(J.memory)) {
    const idx = m.pts.map((_, i) => i); const ps = { [name]: idx }; for (const b of m.bones) ps[b] = idx;
    E.appendGeometry(Mem, { points: m.pts, faces: [], pointSels: ps });
  }
  // turret axis over the hatch (v4): move the unarmed model's axis_turret points to the hole centre
  if (J.hole) { const a = Mem.tags.find(t => t.name === 'axis_turret'), np = Mem.points.length / 3; let n = 0;
    for (let i = 0; i < np; i++) if (a.data[i]) { Mem.points[i * 3] = J.hole.x; Mem.points[i * 3 + 2] = J.hole.z; n++; }
    log.push(`Memory: axis_turret (${n} points) -> x ${J.hole.x}, z ${J.hole.z}`); }
  // muzzle flash spin axis (model.cfg zasleh_rot): along the barrel at the muzzle
  const mz = J.proxies.zasleh.pos;
  E.appendGeometry(Mem, { points: [mz, [mz[0], mz[1], mz[2] - 0.2]], faces: [], pointSels: { zasleh_axis: [0, 1], otochlaven: [0, 1] } });
  log.push(`Memory: + ${Object.keys(J.memory).join(', ')}, zasleh_axis`);
}
// ------------------------------------------------------------------ hitpoints
const H = lod('HitPoints');
{
  const OLD = ['vez', 'zbran', 'otocvez', 'otochlaven', 'hit_main_turret_point', 'hit_main_gun_point', 'mainsight'];
  const S = E.selections(H); const nP = H.points.length / 3;
  const inOld = new Uint8Array(nP), inOther = new Uint8Array(nP);
  S.forEach(s => s.pts.forEach(p => { if (OLD.includes(s.name)) inOld[p] = 1; else inOther[p] = 1; }));
  const del = new Uint8Array(nP); for (let p = 0; p < nP; p++) if (inOld[p] && !inOther[p]) del[p] = 1;
  const r = E.deleteInLod(H, new Uint8Array(H.faces.length), del); E.dropTags(H, ['mainsight']);
  const t = J.hitpoints.turret, gp = J.hitpoints.gun;
  E.appendGeometry(H, { points: t.concat(gp), faces: [], pointSels: {
    vez: t.map((_, i) => i), otocvez: t.map((_, i) => i), hit_main_turret_point: t.map((_, i) => i),
    zbran: gp.map((_, i) => t.length + i), otochlaven: gp.map((_, i) => t.length + i), hit_main_gun_point: gp.map((_, i) => t.length + i) } });
  log.push(`HitPoints: -${r.removedPoints} old turret points, +${t.length} turret, +${gp.length} gun`);
}
E.write(M, outFile);
console.log(log.join('\n'));
