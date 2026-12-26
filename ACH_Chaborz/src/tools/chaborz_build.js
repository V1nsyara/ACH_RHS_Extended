// ACH_Chaborz_M6_DShKM: build the MLOD addons/ACH_Chaborz/ACH_Chaborz_M6_DShKM.p3d from
//   models/m6_dshkm/export.json (blender/chaborz_export.py), models/m6_dshkm/layout.json (tools/layout.js: proxies, RHS
//   placements, PKP pintle) and the RHS models (DShKM_mg.p3d via ACH_Typhoon, PKP.p3d decompiled with Dep3d; RHS
//   texture paths kept - RHS AFRF is required, user has RHS permission).
// Conventions (ACH_Typhoon k53949_build.js, in-game tested): front -Z, left +X, up +Y, ground y 0; stored normals inverted,
// proxy triangle = origin, +2 up, +1 back (+Z).
// Bones: wheel_X_Y(_steering/_damper/_damper_land), otocvez/otochlaven (DShKM on the ring), otocvez_pkp/otochlaven_pkp,
//        zasleh / zasleh_pkp (muzzle flash proxies), reverse_light (Memory).
// usage: node chaborz_build.js <export.json> <layout.json> <out.p3d>
'use strict';
const fs = require('fs'), path = require('path');
const TY = process.env.TYPHOON || path.join(__dirname, '../../../ACH_Typhoon/src');
const m = require(path.join(TY, 'tools/mlod.js')), E = require(path.join(TY, 'tools/mlod_edit.js'));
const [, , IN, LAY, OUT, VARIANT = 'dshkm'] = process.argv;
// VARIANT 'dshkm' = ACH_Chaborz_M6_DShKM; 'unarmed' = ACH_Chaborz_M6 (2026-11-16): no DShKM / PKP / pintle / arm, ring + post
// + dash bracket kept (static), crew: driver, front passenger FFV, row 2 FFV x2, one standing FFV in the ring
const ARMED = VARIANT !== 'unarmed';
const X = JSON.parse(fs.readFileSync(IN, 'utf8')), J = JSON.parse(fs.readFileSync(LAY, 'utf8'));
const SRC = path.join(__dirname, '..');
const K = X.scale;

const D = 'ACH_Chaborz\\data\\';
const MAT = {
  // default = the Typhoon Green_Dirt scheme (2026-11-17: the source skins are not shipped any more)
  body: { tex: D + 'ach_chaborz_m6_green_dirt_co.paa', mat: D + 'ach_chaborz_m6.rvmat' },
  cut: { tex: D + 'ach_chaborz_m6_green_dirt_ca.paa', mat: D + 'ach_chaborz_m6.rvmat' },
  glass: { tex: D + 'ach_chaborz_m6_glass_ca.paa', mat: D + 'ach_chaborz_m6_glass.rvmat' },
  metal: { tex: '#(argb,8,8,3)color(0.14,0.15,0.13,1,CO)', mat: D + 'ach_chaborz_m6_metal.rvmat' },
  wheelFar: { tex: '#(argb,8,8,3)color(0.08,0.08,0.075,1,CO)', mat: D + 'ach_chaborz_m6.rvmat' },
  head: { tex: '#(argb,8,8,3)color(1,0.97,0.9,1,CO)', mat: 'a3\\data_f\\lights\\car_headlight_emit.rvmat' },
  tail: { tex: '#(argb,8,8,3)color(1,0.08,0.03,1,CO)', mat: 'a3\\data_f\\lights\\car_rearsidelights_emit.rvmat' },
  brake: { tex: '#(argb,8,8,3)color(1,0.08,0.03,1,CO)', mat: 'a3\\data_f\\lights\\car_brakelight_emit.rvmat' },
  reverse: { tex: '#(argb,8,8,3)color(1,1,0.95,1,CO)', mat: 'a3\\data_f\\lights\\car_headlight_emit.rvmat' },
};
const PEN = 'a3\\data_f\\penetration\\';
const MASS = 3924;                                   // Qilin (its PhysX tuning: springs, gearbox) - user: Qilin physics
const SPECIAL = { 'View Gunner': 1e3, 'View Pilot': 1.1e3, 'View Cargo': 1.2e3, 'Shadow 11000': 1.1e4, Geometry: 1e13,
  'Geometry PhysX': 4e13, Memory: 1e15, LandContact: 2e15, HitPoints: 5e15, 'View Geometry': 6e15, 'Fire Geometry': 7e15 };

// ---------- LOD builder (ACH_Typhoon k53949_build.js) ----------
function lod(res) { return { res, P: [], N: [], F: [], sel: new Map(), props: [], mass: null }; }
function sel(L, name) { if (!L.sel.has(name)) L.sel.set(name, { pts: new Set(), faces: new Set() }); return L.sel.get(name); }
function addPoint(L, p, names = []) { const i = L.P.length / 3; L.P.push(p[0], p[1], p[2]); for (const n of names) sel(L, n).pts.add(i); return i; }
function addMesh(L, mesh, opt) {
  const used = new Map(); for (const f of mesh.f) for (const i of f) if (!used.has(i)) used.set(i, used.size);
  const base = L.P.length / 3; for (const i of used.keys()) L.P.push(mesh.p[i * 3], mesh.p[i * 3 + 1], mesh.p[i * 3 + 2]);
  let corner = 0;
  mesh.f.forEach((f) => {
    if (f.length > 4) throw new Error('ngon');
    const fv = [];
    for (let k = 0; k < f.length; k++, corner++) {
      let nx = 0, ny = 1, nz = 0;
      if (mesh.n) { nx = -mesh.n[corner * 3]; ny = -mesh.n[corner * 3 + 1]; nz = -mesh.n[corner * 3 + 2]; }
      const ni = L.N.length / 3; L.N.push(nx, ny, nz);
      const u = mesh.uv ? mesh.uv[corner * 2] : 0, v = mesh.uv ? mesh.uv[corner * 2 + 1] : 0;
      fv.push([base + used.get(f[k]), ni, u, v]);
    }
    const idx = L.F.length; L.F.push({ fv, tex: opt.tex || '', mat: opt.mat || '' });
    for (const n of opt.sels || []) { const s = sel(L, n); s.faces.add(idx); for (const x of fv) s.pts.add(x[0]); }
  });
  if (!mesh.n) fixNormals(L, L.F.length - mesh.f.length);
}
function fixNormals(L, from) {
  for (let i = from; i < L.F.length; i++) {
    const f = L.F[i]; const p = f.fv.map(v => [L.P[v[0] * 3], L.P[v[0] * 3 + 1], L.P[v[0] * 3 + 2]]);
    const a = [p[1][0] - p[0][0], p[1][1] - p[0][1], p[1][2] - p[0][2]], b = [p[2][0] - p[0][0], p[2][1] - p[0][1], p[2][2] - p[0][2]];
    let c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const l = Math.hypot(...c) || 1; c = c.map(x => x / l);
    for (const v of f.fv) { L.N[v[1] * 3] = c[0]; L.N[v[1] * 3 + 1] = c[1]; L.N[v[1] * 3 + 2] = c[2]; }
  }
}
// short edge: crew proxies +Z (back, like the Qilin driver); muzzle flashes -X (Qilin minigun, RHS DShKM flash) - with +Z
// the flash model was turned 90 deg and burnt beside the PKP (in-game, 2026-11-16)
function addProxy(L, name, o, sels = [], edge = [0, 0, 1]) {
  const a = addPoint(L, o), b = addPoint(L, [o[0], o[1] + 2, o[2]]), c = addPoint(L, [o[0] + edge[0], o[1] + edge[1], o[2] + edge[2]]);
  const ni = L.N.length / 3; L.N.push(0, 1, 0);
  const idx = L.F.length; L.F.push({ fv: [[b, ni, 0, 0], [c, ni, 0, 0], [a, ni, 0, 0]], tex: '', mat: '' });
  for (const n of ['proxy:' + name, ...sels]) { const s = sel(L, n); s.faces.add(idx); [a, b, c].forEach(x => s.pts.add(x)); }
}
function finish(L) {
  const nP = L.P.length / 3, nF = L.F.length, tags = [];
  const prop = (k, v) => { const d = Buffer.alloc(128); d.write(k, 0, 'latin1'); d.write(v, 64, 'latin1'); tags.push({ active: 1, name: '#Property#', data: d }); };
  for (const [k, v] of L.props) prop(k, v);
  for (const [name, s] of L.sel) { const d = Buffer.alloc(nP + nF); for (const p of s.pts) d[p] = 1; for (const f of s.faces) d[nP + f] = 1; tags.push({ active: 1, name, data: d }); }
  if (L.mass) { const d = Buffer.alloc(nP * 4); for (let i = 0; i < nP; i++) d.writeFloatLE(L.mass[i], i * 4); tags.push({ active: 1, name: '#Mass#', data: d }); }
  if (nF && L.res < 1e4) { const parts = [Buffer.alloc(4)]; for (const f of L.F) { const b = Buffer.alloc(f.fv.length * 8); f.fv.forEach((v, k) => { b.writeFloatLE(v[2], k * 8); b.writeFloatLE(v[3], k * 8 + 4); }); parts.push(b); } tags.push({ active: 1, name: '#UVSet#', data: Buffer.concat(parts) }); }
  tags.push({ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) });
  const faces = L.F.map(f => { const v = f.fv.map(x => x.slice()); while (v.length < 4) v.push([0, 0, 0, 0]); return { n: f.fv.length, v, flags: 0, tex: f.tex, mat: f.mat }; });
  return { major: 28, minor: 256, flags: 0, points: Float32Array.from(L.P), pflags: new Uint32Array(nP), normals: Float32Array.from(L.N.length ? L.N : [0, 1, 0]), faces, tags, res: L.res };
}
// ---------- shapes ----------
function orient(mesh) {   // closed convex mesh: cross product pointing inward (like the Blender meshes after (x,z,y))
  const n = mesh.p.length / 3; const c = [0, 0, 0]; for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) c[k] += mesh.p[i * 3 + k] / n;
  const P = (i) => [mesh.p[i * 3], mesh.p[i * 3 + 1], mesh.p[i * 3 + 2]];
  mesh.f = mesh.f.map(f => { const [a, b, d] = f.map(P); const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
    const x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const o = [0, 1, 2].map(k => (a[k] + b[k] + d[k]) / 3 - c[k]); return (x[0] * o[0] + x[1] * o[1] + x[2] * o[2]) > 0 ? [f[0], f[2], f[1]] : f; });
  return mesh;
}
function cylinderX(c, r, w, seg) {   // axis along X, closed
  const p = [], f = [];
  for (const sx of [-w / 2, w / 2]) for (let i = 0; i < seg; i++) { const a = 2 * Math.PI * i / seg; p.push(c[0] + sx, c[1] + r * Math.cos(a), c[2] + r * Math.sin(a)); }
  const cA = p.length / 3; p.push(c[0] - w / 2, c[1], c[2]); const cB = p.length / 3; p.push(c[0] + w / 2, c[1], c[2]);
  for (let i = 0; i < seg; i++) { const j = (i + 1) % seg; f.push([i, j, seg + j], [i, seg + j, seg + i], [cA, j, i], [cB, seg + i, seg + j]); }
  return roundNormals(orient({ p, f }), [c[0] - w / 2, c[1], c[2]], [c[0] + w / 2, c[1], c[2]]);
}
function tube(a, b, r, seg) {        // closed cylinder from a to b (visual tubes of the PKP pintle)
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d), z = d.map(x => x / l);
  const t = Math.abs(z[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  const cr = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
  let x = cr(t, z); const xl = Math.hypot(...x); x = x.map(q => q / xl); const y = cr(z, x);
  const p = [], f = [];
  for (const e of [a, b]) for (let i = 0; i < seg; i++) { const g = 2 * Math.PI * i / seg; p.push(...[0, 1, 2].map(k => e[k] + r * (Math.cos(g) * x[k] + Math.sin(g) * y[k]))); }
  const cA = p.length / 3; p.push(...a); const cB = p.length / 3; p.push(...b);
  for (let i = 0; i < seg; i++) { const j = (i + 1) % seg; f.push([i, j, seg + j], [i, seg + j, seg + i], [cA, j, i], [cB, seg + i, seg + j]); }
  return roundNormals(orient({ p, f }), a, b);
}
function box(min, max) {
  const p = []; for (const x of [min[0], max[0]]) for (const y of [min[1], max[1]]) for (const z of [min[2], max[2]]) p.push(x, y, z);
  return orient({ p, f: [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]] });
}
const shift = (mesh, d) => ({ ...mesh, p: mesh.p.map((v, i) => v + d[i % 3]) });

// smooth side normals for a closed cylinder (caps stay flat); mesh.n holds outward normals per face corner
function roundNormals(mesh, a, b) {
  const d = [0, 1, 2].map(k => b[k] - a[k]), l = Math.hypot(...d), z = d.map(x => x / l), n = mesh.p.length / 3;
  mesh.n = mesh.f.flatMap(f => {
    const cap = f.some(i => i >= n - 2); // the last two points are the cap centres
    const end = f.includes(n - 2) ? -1 : 1;
    return f.flatMap(i => {
      if (cap) return z.map(x => x * end);
      const v = [0, 1, 2].map(k => mesh.p[i * 3 + k] - a[k]), t = v[0] * z[0] + v[1] * z[1] + v[2] * z[2];
      const r = v.map((x, k) => x - t * z[k]), m = Math.hypot(...r) || 1;
      return r.map(x => x / m);
    });
  });
  return mesh;
}

// ---------- RHS parts (MLOD faces -> mesh with selections) ----------
const pts = (Sl, re) => { const a = new Uint8Array(Sl.points.length / 3); for (const s of E.selections(Sl)) if (re.test(s.name)) s.pts.forEach(p => { a[p] = 1; }); return a; };
function rhsMesh(Sl, keep, xf, nf) {     // -> {p, f, n, uv, tex[], mat[]} in our convention (n = the donor's stored MLOD normal as is: addRhs writes it straight into L.N; negating it here flipped all RHS normals, fixed 2026-12-06)
  const map = new Map(), out = { p: [], f: [], n: [], uv: [], tex: [], mat: [], bone: [] };
  Sl.faces.forEach((f, i) => { const bone = keep(f, i); if (!bone) return;
    const vs = f.v.slice(0, f.n);
    out.f.push(vs.map(v => { if (!map.has(v[0])) { map.set(v[0], map.size); out.p.push(...xf(E.pt(Sl, v[0]))); } return map.get(v[0]); }));
    for (const v of vs) { const n = nf([0, 1, 2].map(k => Sl.normals[v[1] * 3 + k])); out.n.push(n[0], n[1], n[2]); out.uv.push(v[2], v[3]); }
    out.tex.push(f.tex); out.mat.push(f.mat); out.bone.push(bone); });
  return out;
}
function addRhs(L, r, extraSels = []) {   // per-face texture/material/bone
  let corner = 0;
  const base = L.P.length / 3; L.P.push(...r.p);
  r.f.forEach((f, fi) => {
    const fv = f.map(i => { const ni = L.N.length / 3; L.N.push(r.n[corner * 3], r.n[corner * 3 + 1], r.n[corner * 3 + 2]);
      const v = [base + i, ni, r.uv[corner * 2], r.uv[corner * 2 + 1]]; corner++; return v; });
    const idx = L.F.length; L.F.push({ fv, tex: r.tex[fi], mat: r.mat[fi] });
    for (const n of [r.bone[fi], ...extraSels]) { const s = sel(L, n); s.faces.add(idx); for (const x of fv) s.pts.add(x[0]); }
  });
}
const add3 = (a, b) => a.map((x, k) => x + b[k]);
// DShKM: RHS (x, y, z) + tD; dshkm_co faces (gun, box, cover) + elevating cradle -> otochlaven, tripod head -> otocvez
const DSH = E.read(path.join(TY, 'models/k4386_dshkm/rhs_dshkm/mlod/DShKM_mg.p3d'));
const tD = J.dshkm.t;
function dshkm(lodName) {
  const S = DSH.lods.find(l => l.name === lodName);
  const gun = pts(S, /^(otochlaven(_shake)?|magazine|ammo_belt|feedtray_cover|bullet\d+)$/i), trav = pts(S, /^otocvez$/i);
  return rhsMesh(S, (f) => { const vs = f.v.slice(0, f.n); if (/dshkm_co/i.test(f.tex)) return 'otochlaven';
    if (/tripod_dshk/i.test(f.tex)) return vs.every(v => gun[v[0]]) ? 'otochlaven' : vs.every(v => trav[v[0]] && !gun[v[0]]) ? 'otocvez' : null; return null; },
    (p) => add3(p, tD), (n) => n);
}
// PKP: RHS (x, y, z) -> (-z, y, x) + tP; bipod legs dropped
const PKPM = E.read(path.join(SRC, 'reference/rhs_pkp/PKP_mlod.p3d'));
const tP = J.pkp.t, pkpXf = (p) => [-p[2] + tP[0], p[1] + tP[1], p[0] + tP[2]];
function pkp(lodName) {
  const S = PKPM.lods.find(l => l.name === lodName); const bip = pts(S, /^bipod[lr]$/i);
  return rhsMesh(S, (f) => (!f.tex || f.v.slice(0, f.n).every(v => bip[v[0]])) ? null : 'otochlaven_pkp', pkpXf, (n) => [-n[2], n[1], n[0]]);
}
const RHS_LOD = { 0: 'res 1', 1: 'res 1', 2: 'res 2', 3: 'res 3', 4: 'res 4' };
// RHS points
const DSH_PIV = add3([0.001, 1.186, 0.087], tD), DSH_MUZ = add3([0.001, 1.280, -0.982], tD), DSH_KON = add3([0.001, 1.280, 0.121], tD);
const DSH_VIEW = add3([0.0, 1.417, 0.754], tD), DSH_NAB = [add3([0.001, 1.316, 0.219], tD), add3([0.001, 1.343, 0.231], tD)];
const RING_AXIS = [0, 0, 0.677 * K];
const PKP_MUZ = pkpXf([-0.727, 0.062, 0]), PKP_KON = pkpXf([-0.136, 0.062, 0]), PKP_EYE = pkpXf([0.162, 0.123, 0]), PKP_CRADLE = J.pkp.cradle;
const PKP_NAB = [pkpXf([0.002, 0.051, 0.001]), pkpXf([0.005, 0.043, -0.027])];

// ---------- named data ----------
const WH = Object.fromEntries(X.wheels.map(w => [w.name, w]));
const pt = X.points, bbMin = pt.bbox_min, bbMax = pt.bbox_max;
const S = J.seats;
function crewProxies(L) {
  if (!ARMED) {
    addProxy(L, '\\a3\\data_f\\proxies\\driver_offroad\\driver.001', S.driver.proxy);
    addProxy(L, '\\a3\\data_f\\proxies\\passenger_low01\\cargo.001', S.cargoL.proxy);       // FFV row 2 left
    addProxy(L, '\\a3\\data_f\\proxies\\passenger_low01\\cargo.002', S.cargoR.proxy);       // FFV row 2 right
    addProxy(L, '\\a3\\data_f\\proxies\\passenger_low01\\cargo.003', J.unarmed.front);      // FFV front right
    addProxy(L, '\\a3\\data_f\\proxies\\passenger_low01\\cargo.004', J.unarmed.stand);      // FFV standing in the ring
    return;
  }
  addProxy(L, '\\a3\\data_f\\proxies\\driver_offroad\\driver.001', S.driver.proxy);
  addProxy(L, '\\a3\\data_f\\proxies\\gunner_standup01\\gunner.001', S.gunner.proxy, ['otocvez']);       // DShKM (MainTurret)
  // PKP (seated, static). The proxy MODEL must exist: v1 used passenger_low01\gunner (no such p3d in data_f) and in game
  // the driver / DShKM / PKP poses came out swapped (2026-11-16); gunner_standup01\gunner exists (the Qilin uses it)
  addProxy(L, '\\a3\\data_f\\proxies\\gunner_standup01\\gunner.002', S.pkp.proxy);
  addProxy(L, '\\a3\\data_f\\proxies\\passenger_low01\\cargo.001', S.cargoL.proxy);                        // FFV row 2 left
  addProxy(L, '\\a3\\data_f\\proxies\\passenger_low01\\cargo.002', S.cargoR.proxy);                        // FFV row 2 right
}
function lights(L) {
  for (const [k, s] of [['l svetlo', 'light_1'], ['p svetlo', 'light_2'], ['l svetlo2', 'light_3'], ['p svetlo2', 'light_4']])
    addMesh(L, shift(X.lens[k], [0, 0, -0.002]), { ...MAT.head, sels: [s] });
  for (const k of ['tail_l', 'tail_r']) {   // ACH_Typhoon rule: one copy tail only (lights on), one tail + brake (braking)
    addMesh(L, shift(X.lens[k], [0, 0, 0.002]), { ...MAT.tail, sels: ['zadni svetlo'] });
    addMesh(L, shift(X.lens[k], [0, 0, 0.003]), { ...MAT.brake, sels: ['zadni svetlo', 'brzdove svetlo'] });
  }
  // reverse lights (2026-11-16): white emitting panel on the inner third of each tail lamp, over the red copies; bone
  // reverse_light is hidden by the gear animation (model.cfg), so it shows only in reverse. Two windings (both sides).
  const zr = Math.max(...['tail_l', 'tail_r'].flatMap(k => X.lens[k].p.filter((_, i) => i % 3 === 2))) + 0.004;
  for (const s of [1, -1]) {
    const x0 = s * 0.625, x1 = s * 0.70, y0 = 1.003, y1 = 1.055;
    addMesh(L, { p: [x0, y0, zr, x1, y0, zr, x1, y1, zr, x0, y1, zr], f: [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]] }, { ...MAT.reverse, sels: ['reverse_light'] });
  }
}
function pintle(L, seg) {   // own PKP pintle: arm from the source swing-arm bracket (static) + post and cradle (turn with the PKP)
  const P = J.pkpPintle;
  for (let i = 0; i < P.length; i++) addMesh(L, tube(P[i][0], P[i][1], i === 2 ? 0.022 : 0.018, seg), { ...MAT.metal, sels: i === 2 ? ['otocvez_pkp', 'zbytek'] : ['zbytek'] });
  const c = PKP_CRADLE;
  addMesh(L, box([c[0] - 0.035, c[1] - 0.035, c[2] - 0.05], [c[0] + 0.035, c[1] - 0.005, c[2] + 0.05]), { ...MAT.metal, sels: ['otocvez_pkp', 'zbytek'] });
}

// Wheel: only the tyre hides when the hit point is destroyed (wheel_X_Y_hide), the rim, disc and hub stay on wheel_X_Y
// (2026-12-26, in game: a destroyed wheel vanished whole). Source tyre reaches r 0.411, everything else r <= 0.238.
const RIM_R = 0.25;
function splitWheel(mesh, w) {
  const part = () => ({ p: mesh.p, f: [], n: [], uv: [] }), tyre = part(), rim = part();
  let c = 0;
  for (const f of mesh.f) {
    const out = f.some(i => Math.hypot(mesh.p[i * 3 + 1] - w.c[1], mesh.p[i * 3 + 2] - w.c[2]) > RIM_R) ? tyre : rim;
    out.f.push(f);
    out.n.push(...mesh.n.slice(c * 3, (c + f.length) * 3)); out.uv.push(...mesh.uv.slice(c * 2, (c + f.length) * 2));
    c += f.length;
  }
  if (!tyre.f.length || !rim.f.length) throw new Error('splitWheel: ' + w.name + ' tyre ' + tyre.f.length + ' rim ' + rim.f.length);
  return { tyre, rim };
}

// Driver's windscreen at half height (2026-12-26, user: it blocked the first-person view). Bottom edge stays on the hood;
// the sloped pane shrinks along its slope, the bolts (body islands on the pane) slide down with it, the lip keeps 60 %.
// Full width: the pane sits between the cage tubes.
const WS_K = 0.5, WS_BASE = [1.154, -1.115], WS_TOP = [1.330, -0.840];   // [y, z]
function shrinkWindscreen(parts) {
  const d = [WS_TOP[0] - WS_BASE[0], WS_TOP[1] - WS_BASE[1]], len = Math.hypot(...d), u = d.map(x => x / len), n = [u[1], -u[0]];
  const along = (y, z) => ((y - WS_BASE[0]) * u[0] + (z - WS_BASE[1]) * u[1]) / len;
  const slide = (p, i, t) => { const s = (1 - WS_K) * Math.max(t, 0) * len; p[i * 3 + 1] -= s * u[0]; p[i * 3 + 2] -= s * u[1]; };
  const g = parts.glass.p;
  for (let i = 0; i < g.length / 3; i++) {
    const y = g[i * 3 + 1], z = g[i * 3 + 2];
    if (y > WS_TOP[0] + 0.01) { slide(g, i, 1); g[i * 3 + 1] -= (y - WS_TOP[0]) * 0.4; }   // the upright lip
    else slide(g, i, along(y, z));
  }
  const m = parts.body, key = (i) => [0, 1, 2].map(k => m.p[i * 3 + k].toFixed(3)).join();
  const par = {}; const find = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; };
  for (let i = 0; i < m.p.length / 3; i++) { const k = key(i); par[k] = par[k] ?? k; }
  for (const f of m.f) for (const i of f) par[find(key(i))] = find(key(f[0]));
  const isl = new Map();
  for (const i of new Set(m.f.flat())) { const r = find(key(i)); if (!isl.has(r)) isl.set(r, []); isl.get(r).push(i); }
  let moved = 0;
  for (const ids of isl.values()) {
    const lo = [0, 1, 2].map(k => Math.min(...ids.map(i => m.p[i * 3 + k]))), hi = [0, 1, 2].map(k => Math.max(...ids.map(i => m.p[i * 3 + k])));
    const c = lo.map((v, k) => (v + hi[k]) / 2), t = along(c[1], c[2]), h = (c[1] - WS_BASE[0]) * n[0] + (c[2] - WS_BASE[1]) * n[1];
    // t > 0.1: the hood latch in the notch of the bottom edge stays
    if (c[0] > -0.14 && c[0] < 0.66 && t > 0.1 && t < 1.2 && Math.abs(h) < 0.05 && Math.max(...hi.map((v, k) => v - lo[k])) < 0.3) {
      for (const i of ids) slide(m.p, i, t);
      moved++;
    }
  }
  return moved;
}
console.log('windscreen: body islands moved per LOD', X.lods.map(l => shrinkWindscreen(l.parts)).join(' '));

// ---------- visual LODs ----------
const out = [];
function visual(res, li, proxies) {
  const Pp = X.lods[li].parts, L = lod(res);
  L.props.push(['lodnoshadow', '1'], ['autocenter', '0']);
  addMesh(L, Pp.body, { ...MAT.body, sels: ['camo1', 'zbytek'] });
  addMesh(L, Pp.ring, { ...MAT.body, sels: ['camo1', 'zbytek'] });
  addMesh(L, Pp.post, { ...MAT.body, sels: ARMED ? ['camo1', 'zbytek', 'otocvez'] : ['camo1', 'zbytek'] });
  addMesh(L, Pp.pkp_bracket, { ...MAT.body, sels: ['camo1', 'zbytek'] });
  if (Pp.steer) addMesh(L, Pp.steer, { ...MAT.body, sels: ['camo1', 'zbytek', 'drivewheel'] });   // turns with the steering (driver's hands on it)
  for (const w of X.wheels) {
    // one bone per vertex: tyre on the leaf wheel_X_Y_hide, rim on its parent wheel_X_Y (both at once got weight 200)
    if (Pp[w.name]) {
      const { tyre, rim } = splitWheel(Pp[w.name], w);
      addMesh(L, tyre, { ...MAT.body, sels: ['camo1', w.name + '_hide'] });
      addMesh(L, rim, { ...MAT.body, sels: ['camo1', w.name] });
    } else {
      addMesh(L, cylinderX(w.c, w.r, w.w, li === 3 ? 14 : 9), { ...MAT.wheelFar, sels: [w.name + '_hide'] });
      addMesh(L, cylinderX(w.c, 0.22, w.w * 0.8, li === 3 ? 10 : 7), { ...MAT.wheelFar, sels: [w.name] });
    }
  }
  if (ARMED) pintle(L, li <= 2 ? 16 : 8);
  if (ARMED && J.dshkmArm) addMesh(L, box(J.dshkmArm.min, J.dshkmArm.max), { ...MAT.metal, sels: ['otocvez', 'zbytek'] });   // DShKM arm in front of the ring
  const rl = RHS_LOD[li];
  if (ARMED) { addRhs(L, dshkm(rl), ['zbytek']); addRhs(L, pkp(li >= 4 ? 'res 4' : rl), ['zbytek']); }
  if (li <= 2) lights(L);
  if (Pp.cut) addMesh(L, Pp.cut, { ...MAT.cut, sels: ['camo2', 'zbytek'] });
  addMesh(L, Pp.glass, { ...MAT.glass, sels: ['glass1'] });
  if (proxies) {
    crewProxies(L);
    if (ARMED) {
    addProxy(L, '\\a3\\data_f\\proxies\\muzzle_flash\\mf_machinegun_m2_50.001', DSH_MUZ, ['zasleh'], [-1, 0, 0]);
    addProxy(L, '\\a3\\data_f\\proxies\\muzzle_flash\\mf_machinegun_m2_50.002', PKP_MUZ, ['zasleh_pkp'], [-1, 0, 0]);
    }
  }
  return L;
}
for (let i = 0; i < X.lods.length; i++) out.push(visual(X.lods[i].res, i, true));   // BIKI 2.1: proxies in every LOD where they are seen
for (const v of ['View Gunner', 'View Pilot', 'View Cargo']) out.push(visual(SPECIAL[v], 0, true));
// shadow buffer (Geometry sbsource=explicit): res 2 without glass, lights and proxies; closed shapes not required
{
  const Pp = X.lods[2].parts, L = lod(SPECIAL['Shadow 11000']); L.props.push(['autocenter', '0']);
  for (const k of ['body', 'ring', 'pkp_bracket', 'cut']) addMesh(L, Pp[k], { sels: [] });
  addMesh(L, Pp.post, { sels: ARMED ? ['otocvez'] : [] });
  if (ARMED && J.dshkmArm) addMesh(L, box(J.dshkmArm.min, J.dshkmArm.max), { sels: ['otocvez'] });
  for (const w of X.wheels) { const { tyre, rim } = splitWheel(Pp[w.name], w); addMesh(L, tyre, { sels: [w.name + '_hide'] }); addMesh(L, rim, { sels: [w.name] }); }
  if (ARMED) {
    const d = dshkm('res 3'); addRhs(L, { ...d, tex: d.tex.map(() => ''), mat: d.mat.map(() => '') });
    const p = pkp('res 3'); addRhs(L, { ...p, tex: p.tex.map(() => ''), mat: p.mat.map(() => '') });
  }
  out.push(L);
}
// ---------- Geometry (collision), mass lower and slightly rear (engine under the bed) ----------
const hullsGeo = X.hulls.geo.map(orient), hullsPhysx = X.hulls.physx.map(orient);
const comp = (i) => `Component${String(i + 1).padStart(2, '0')}`;
{
  const L = lod(SPECIAL.Geometry);
  L.props.push(['autocenter', '0'], ['canocclude', '0'], ['canbeoccluded', '1'], ['sbsource', 'explicit'], ['prefershadowvolume', '0']);
  hullsGeo.forEach((h, i) => addMesh(L, h, { sels: [comp(i)] }));
  // weights exp(-a*y + b*z + c*x^2 + d*z^2): a -> COM height, b -> COM z, c -> roll inertia, d -> pitch inertia.
  // 2026-11-30 (user: stiff steering + rollovers): was COM (0, 0.70, +0.20) with only a/b = 62 % on the rear axle
  // (Qilin 52 %) and inertia 30 % below Qilin (pitch/yaw/roll 7605/9041/2468 vs 11593/12853/3632) -> light front
  // (understeer) and fast roll. Now COM (0, 0.60, 0) = 56 % rear, pitch 8500 / roll 3200 (yaw comes out ~11100).
  const nP = L.P.length / 3, TGT = { y: 0.60, z: 0.00, roll: 3200, pitch: 8500 };
  const wts = (a, b, c, d) => { const w = []; for (let i = 0; i < nP; i++) { const x = L.P[i * 3], y = L.P[i * 3 + 1], z = L.P[i * 3 + 2]; w.push(Math.exp(-a * y + b * z + c * x * x + d * z * z)); } return w; };
  const stats = (w) => {
    const s = w.reduce((p, q) => p + q, 0), c = [0, 1, 2].map(k => w.reduce((q, wi, i) => q + wi * L.P[i * 3 + k], 0) / s), I = [0, 0, 0];
    for (let i = 0; i < nP; i++) { const dx = L.P[i * 3] - c[0], dy = L.P[i * 3 + 1] - c[1], dz = L.P[i * 3 + 2] - c[2], mm = w[i] / s * MASS; I[0] += mm * (dy * dy + dz * dz); I[1] += mm * (dx * dx + dz * dz); I[2] += mm * (dx * dx + dy * dy); }
    return { c, I };   // I = [pitch (about x), yaw (about y), roll (about z)]
  };
  const bis = (f, lo, hi, t) => { for (let j = 0; j < 60; j++) { const mid = (lo + hi) / 2; if (f(mid) < t) lo = mid; else hi = mid; } return (lo + hi) / 2; };
  let a = 0, b = 0, c = 0, d = 0;
  for (let it = 0; it < 20; it++) {
    a = bis(v => -stats(wts(v, b, c, d)).c[1], -5, 30, -TGT.y);
    b = bis(v => stats(wts(a, v, c, d)).c[2], -8, 8, TGT.z);
    c = bis(v => stats(wts(a, b, v, d)).I[2], -5, 10, TGT.roll);
    d = bis(v => stats(wts(a, b, c, v)).I[0], -3, 3, TGT.pitch);
  }
  const w = wts(a, b, c, d), st = stats(w);
  const sw = w.reduce((p, q) => p + q, 0); L.mass = w.map(x => x / sw * MASS);
  console.log('Geometry: %d pieces, mass %d kg, centre of mass (%s), inertia pitch/yaw/roll %s', hullsGeo.length, MASS, st.c.map(v => v.toFixed(2)).join(', '), st.I.map(v => v.toFixed(0)).join('/'));
  out.push(L);
}
{
  const L = lod(SPECIAL['Geometry PhysX']); L.props.push(['autocenter', '0']);
  hullsPhysx.forEach((h, i) => addMesh(L, h, { sels: [comp(i)] }));
  out.push(L);
}
// ---------- Memory ----------
{
  const L = lod(SPECIAL.Memory); L.props.push(['autocenter', '0']);
  const P = (name, p) => addPoint(L, p, [name]);
  for (const w of X.wheels) {
    const [x, y, z] = w.c, s = Math.sign(x);
    addPoint(L, [x, y, z], [w.name + '_axis']);   // one point: rotationX turns about the model X through it (Qilin)
    P(w.name + '_bound', [x + s * 0.0, y - w.r, z]);
    addPoint(L, [x, y, z], [w.name + '_steering_axis']); addPoint(L, [x, y + 0.3, z], [w.name + '_steering_axis']);
  }
  addPoint(L, [0, 0, 0], ['basic_damper_destruct_axis']); addPoint(L, [0, 1, 0], ['basic_damper_destruct_axis']);
  addPoint(L, X.steer.center, ['drivewheel_axis']); addPoint(L, X.steer.axis, ['drivewheel_axis']);   // steering column axis (rim normal)
  // lights (Qilin names: Light_N_pos / _dir), reverse lights (bone reverse_light, hidden by gear)
  P('Light_1_pos', pt['L svetlo']); P('Light_1_dir', pt['konec L svetlo']); P('Light_2_pos', pt['P svetlo']); P('Light_2_dir', pt['konec P svetlo']);
  P('Light_3_pos', pt['L svetlo2']); P('Light_3_dir', pt['konec L svetlo2']); P('Light_4_pos', pt['P svetlo2']); P('Light_4_dir', pt['konec P svetlo2']);
  for (const i of [1, 2]) { addPoint(L, pt[`reverse_light_${i}_pos`], [`reverse_light_${i}_pos`, 'reverse_light']); addPoint(L, pt[`reverse_light_${i}_dir`], [`reverse_light_${i}_dir`, 'reverse_light']); }
  // exhausts (engine under the bed, pipes out under the rear right), dust, slingload, bbox
  P('Exhaust_1_pos', [-0.45 * K, 0.42 * K, bbMax[2] - 0.12]); P('Exhaust_1_dir', [-0.45 * K, 0.38 * K, bbMax[2] + 0.5]);
  P('Exhaust_2_pos', [-0.55 * K, 0.42 * K, bbMax[2] - 0.12]); P('Exhaust_2_dir', [-0.55 * K, 0.38 * K, bbMax[2] + 0.5]);
  for (const [n, w] of [['dustfrontleft', 'wheel_1_1'], ['dustfrontright', 'wheel_2_1'], ['dustbackleft', 'wheel_1_2'], ['dustbackright', 'wheel_2_2']]) P(n, [WH[w].c[0], 0.03, WH[w].c[2]]);
  const top = 1.95 * K;
  P('slingloadcargo1', [0.75 * K, top, -0.45 * K]); P('slingloadcargo2', [-0.75 * K, top, -0.45 * K]); P('slingloadcargo3', [0.75 * K, top, 1.25 * K]); P('slingloadcargo4', [-0.75 * K, top, 1.25 * K]);
  P('bbox_1_1_pos', bbMin); P('bbox_1_2_pos', bbMax);
  // names inherited from Car / LSV_02 (vkit does not see inherited names): wheel tracks (P front / Z rear, wheel L / P,
  // edge L / P; left = +X, half width 0.125 as on the Qilin), sensors, task marker, circulum reference
  for (const [w, n] of [['wheel_1_1', 'PL'], ['wheel_2_1', 'PP'], ['wheel_1_2', 'ZL'], ['wheel_2_2', 'ZP']]) {
    P(`Stopa ${n}L`, [WH[w].c[0] + 0.125, 0.03, WH[w].c[2]]); P(`Stopa ${n}P`, [WH[w].c[0] - 0.125, 0.03, WH[w].c[2]]);
  }
  P('sensorPos', [0, top, 0]); P('TaskMarker_1_pos', [0, top, 0.1]); P('circulumReference', [0, 0.01, bbMax[2]]);
  // get in: driver left side, PKP gunner right side, DShKM gunner at the rear, row 2 at the sides behind the B pillars
  const side = WH.wheel_1_1.c[0] + 0.55, zDrv = S.driver.proxy[2], zRow2 = S.cargoL.proxy[2];
  P('pos driver', [side, 0.1, zDrv]); P('pos driver dir', [side - 0.2, 0.1, zDrv]);
  P('pos codriver', [-side, 0.1, zDrv]); P('pos codriver dir', [-side + 0.2, 0.1, zDrv]);
  P('pos cargo l', [side, 0.1, zRow2]); P('pos cargo l dir', [side - 0.2, 0.1, zRow2]);
  P('pos cargo r', [-side, 0.1, zRow2]); P('pos cargo r dir', [-side + 0.2, 0.1, zRow2]);
  P('pos gunner', [0, 0.1, bbMax[2] + 0.6]); P('pos gunner dir', [0, 0.1, bbMax[2] + 0.4]);
  if (ARMED) {
  // DShKM turret: traverse about the ring axis, elevation about the RHS osahlavne
  addPoint(L, [RING_AXIS[0], DSH_PIV[1] - 0.4, RING_AXIS[2]], ['osaveze', 'otocvez']); addPoint(L, [RING_AXIS[0], DSH_PIV[1], RING_AXIS[2]], ['osaveze', 'otocvez']);
  addPoint(L, [DSH_PIV[0] - 0.05, DSH_PIV[1], DSH_PIV[2]], ['osahlavne', 'otochlaven']); addPoint(L, [DSH_PIV[0] + 0.05, DSH_PIV[1], DSH_PIV[2]], ['osahlavne', 'otochlaven']);
  for (const [n, p] of [['usti hlavne', DSH_MUZ], ['konec hlavne', DSH_KON], ['gunnerview', DSH_VIEW], ['nabojnicestart', DSH_NAB[0]], ['nabojniceend', DSH_NAB[1]]]) addPoint(L, p, [n, 'otochlaven']);
  addPoint(L, DSH_MUZ, ['zasleh_axis', 'zasleh']); addPoint(L, add3(DSH_MUZ, [0, 0, -0.1]), ['zasleh_axis', 'zasleh']);
  // PKP turret: traverse about the pintle post, elevation about the cradle
  addPoint(L, [PKP_CRADLE[0], PKP_CRADLE[1] - 0.15, PKP_CRADLE[2]], ['osaveze_pkp', 'otocvez_pkp']); addPoint(L, PKP_CRADLE, ['osaveze_pkp', 'otocvez_pkp']);
  addPoint(L, [PKP_CRADLE[0] - 0.05, PKP_CRADLE[1], PKP_CRADLE[2]], ['osahlavne_pkp', 'otochlaven_pkp']); addPoint(L, [PKP_CRADLE[0] + 0.05, PKP_CRADLE[1], PKP_CRADLE[2]], ['osahlavne_pkp', 'otochlaven_pkp']);
  for (const [n, p] of [['usti hlavne_pkp', PKP_MUZ], ['konec hlavne_pkp', PKP_KON], ['gunnerview_pkp', PKP_EYE], ['nabojnicestart_pkp', PKP_NAB[0]], ['nabojniceend_pkp', PKP_NAB[1]]]) addPoint(L, p, [n, 'otochlaven_pkp']);
  addPoint(L, PKP_MUZ, ['zasleh_pkp_axis', 'zasleh_pkp']); addPoint(L, add3(PKP_MUZ, [0, 0, -0.1]), ['zasleh_pkp_axis', 'zasleh_pkp']);
  }
  out.push(L);
}
// ---------- LandContact ----------
{ const L = lod(SPECIAL.LandContact); L.props.push(['autocenter', '0']);
  for (const w of X.wheels) addPoint(L, [w.c[0], 0, w.c[2]], [w.name + '_damper_land']); out.push(L); }
// ---------- Fire Geometry hulls (used by HitPoints and Fire Geometry) ----------
// BIKI 10.3: components must not intersect. The source fuel box ran 6 cm into the engine box -> clipped 5.5 cm short of it.
const bounds = (h) => [0, 1, 2].map(k => { const v = h.p.filter((_, i) => i % 3 === k); return [Math.min(...v), Math.max(...v)]; });
const FIRE = { ...X.hulls.fire };
FIRE.fuel = { ...FIRE.fuel, p: FIRE.fuel.p.map((v, i) => i % 3 === 0 ? Math.min(v, bounds(FIRE.engine)[0][0] - 0.055) : v) };
function insideHull(h, p) {   // closed convex mesh, any winding
  const n = h.p.length / 3, c = [0, 1, 2].map(k => h.p.reduce((s, v, i) => i % 3 === k ? s + v : s, 0) / n);
  const V = (i) => [h.p[i * 3], h.p[i * 3 + 1], h.p[i * 3 + 2]];
  return h.f.every(f => {
    const [a, b, d] = f.map(V), u = [0, 1, 2].map(k => b[k] - a[k]), w = [0, 1, 2].map(k => d[k] - a[k]);
    const x = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...x);
    if (l < 1e-9) return true;
    const at = (q) => (x[0] * (q[0] - a[0]) + x[1] * (q[1] - a[1]) + x[2] * (q[2] - a[2])) / l;
    return at(p) * Math.sign(at(c)) >= -1e-4;
  });
}
// BIKI 10.3: hit points inside Fire Geometry (in the air they catch every blast). Grid ~0.6 m in the body hulls
// (thin plates: in their mid plane), not closer than the body radius to the engine / fuel points.
function bodyPoints(keepOff, radius = 0.45, step = 0.6) {
  const out = [];
  for (const key of ['floor', 'side_l', 'side_r', 'hood', 'roof', 'firewall', 'bed']) {
    const h = FIRE[key], axes = bounds(h).map(([lo, hi]) => {
      if (hi - lo < 0.05) return [(lo + hi) / 2];
      const n = Math.max(1, Math.round((hi - lo) / step));
      return Array.from({ length: n }, (_, i) => lo + (hi - lo) * (i + 0.5) / n);
    });
    for (const x of axes[0]) for (const y of axes[1]) for (const z of axes[2]) {
      const p = [x, y, z];
      if (insideHull(h, p) && keepOff.every(q => Math.hypot(x - q[0], y - q[1], z - q[2]) >= radius)) out.push(p);
    }
  }
  return out;
}
// ---------- HitPoints (Qilin names) ----------
function cloud(L, names, min, max, n = [3, 3, 3]) {
  for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++)
    addPoint(L, [0, 1, 2].map((a, ai) => min[a] + (max[a] - min[a]) * ([i, j, k][ai] + 0.5) / n[ai]), names);
}
{
  const L = lod(SPECIAL.HitPoints); L.props.push(['autocenter', '0']);
  for (const w of X.wheels) { const [x, y, z] = w.c; cloud(L, [w.name + '_steering'], [x - 0.1, y - 0.3, z - 0.3], [x + 0.1, y + 0.3, z + 0.3], [2, 3, 3]); }
  cloud(L, ['Engine_hitpoint'], [-0.4 * K, 0.35 * K, 1.1 * K], [0.4 * K, 0.68 * K, 1.8 * K], [3, 2, 4]);
  { const b = bounds(FIRE.fuel); cloud(L, ['Fuel_hitpoint'], b.map(r => r[0]), b.map(r => r[1]), [2, 2, 2]); }
  {
    const taken = ['Engine_hitpoint', 'Fuel_hitpoint'].flatMap(n => [...L.sel.get(n).pts]).map(i => [L.P[i * 3], L.P[i * 3 + 1], L.P[i * 3 + 2]]);
    const body = bodyPoints(taken);
    for (const p of body) addPoint(L, p, ['Body_hitpoint']);
    console.log('Body_hitpoint: %d points', body.length);
  }
  addPoint(L, pt['L svetlo'], ['light_1']); addPoint(L, pt['P svetlo'], ['light_2']); addPoint(L, pt['L svetlo2'], ['light_3']); addPoint(L, pt['P svetlo2'], ['light_4']);
  for (const i of [1, 2]) addPoint(L, pt[`reverse_light_${i}_pos`], ['reverse_light_hit']);
  // turrets (config Turrets/*/HitPoints, isTurret / isGun, after the vanilla APC_Tracked_01): points on the turret bones
  if (ARMED) {
  const A = J.dshkmArm;
  cloud(L, ['hit_dshkm_turret_point', 'otocvez'], [A.min[0], A.min[1], A.min[2]], [A.max[0], J.dshkm.head[1] + 0.12, A.max[2]], [2, 2, 3]);
  cloud(L, ['hit_dshkm_gun_point', 'otochlaven'], add3(DSH_PIV, [-0.06, -0.04, -0.75]), add3(DSH_PIV, [0.06, 0.14, 0.35]), [2, 2, 5]);
  cloud(L, ['hit_pkp_turret_point', 'otocvez_pkp'], add3(PKP_CRADLE, [-0.03, -0.15, -0.04]), add3(PKP_CRADLE, [0.03, 0.0, 0.04]), [1, 3, 1]);
  cloud(L, ['hit_pkp_gun_point', 'otochlaven_pkp'], add3(PKP_CRADLE, [-0.04, 0.02, -0.55]), add3(PKP_CRADLE, [0.04, 0.10, 0.40]), [1, 2, 5]);
  }
  out.push(L);
}
// ---------- View Geometry / Fire Geometry ----------
{ const L = lod(SPECIAL['View Geometry']); L.props.push(['autocenter', '0']); hullsGeo.forEach((h, i) => addMesh(L, h, { sels: [comp(i)] })); out.push(L); }
{
  const L = lod(SPECIAL['Fire Geometry']); L.props.push(['autocenter', '0']);
  let c = 0; const next = () => comp(c++);
  const FMAT = { floor: 'metal_plate', side_l: 'metal_plate', side_r: 'metal_plate', hood: 'metal', roof: 'metal_plate', firewall: 'metal_plate', engine: 'armour_plate_medium', bed: 'metal_plate', fuel: 'metal' };
  for (const [k, h] of Object.entries(FIRE)) addMesh(L, orient(h), { mat: PEN + FMAT[k] + '.rvmat', sels: [next()] });
  for (const w of X.wheels) addMesh(L, cylinderX(w.c, w.r, w.w, 12), { mat: PEN + 'tyre.rvmat', sels: [next()] });
  // guns: small solid boxes on their bones (stop bullets, take hits)
  if (ARMED) {
  const dB = (a, b) => box(a.map((x, k) => Math.min(x, b[k])), a.map((x, k) => Math.max(x, b[k])));
  addMesh(L, dB(add3(DSH_PIV, [-0.07, -0.1, -0.9]), add3(DSH_PIV, [0.07, 0.17, 0.5])), { mat: PEN + 'metal.rvmat', sels: [next(), 'otochlaven', 'hit_dshkm_gun'] });
  addMesh(L, dB(J.dshkmArm.min, [J.dshkmArm.max[0], J.dshkm.head[1] + 0.1, J.dshkmArm.max[2]]), { mat: PEN + 'metal.rvmat', sels: [next(), 'otocvez', 'hit_dshkm_turret'] });
  addMesh(L, dB(add3(PKP_CRADLE, [-0.04, 0.0, -0.6]), add3(PKP_CRADLE, [0.04, 0.12, 0.45])), { mat: PEN + 'metal.rvmat', sels: [next(), 'otochlaven_pkp', 'hit_pkp_gun'] });
  addMesh(L, dB(add3(PKP_CRADLE, [-0.03, -0.17, -0.03]), add3(PKP_CRADLE, [0.03, -0.005, 0.03])), { mat: PEN + 'metal.rvmat', sels: [next(), 'otocvez_pkp', 'hit_pkp_turret'] });
  }
  crewProxies(L);      // the crew can be shot only through their Fire Geometry proxies (ACH_Typhoon fire_proxies.js rule)
  out.push(L);
}

const model = { version: 257, lods: out.map(finish), tail: null };
m.write(model, OUT);
for (const L of model.lods) console.log('%s: %d points, %d faces, %d selections', m.lodName(L.res), L.points.length / 3, L.faces.length, L.tags.filter(t => !t.name.startsWith('#')).length);
console.log('written', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1) + ' MB');
