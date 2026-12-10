// KamAZ-53949 "Typhoon-K": build the MLOD addons/ACH_Typhoon/ACH_Typhoon_K53949.p3d from the Blender export
// (src/blender/k53949_export.py -> src/models/k53949/export.json).
// Conventions are the ones of the K4386 MLOD (in-game tested): front = -Z, left = +X, up = +Y, ground y = 0;
// face vertex order as in Blender, normals stored inverted (as the decompiled/Object Builder MLODs have them), v = 1 - v.
// LODs: res 0..4, View Pilot, View Cargo, Shadow 10000 (closed convex volumes), Shadow 11000 (buffer), Geometry,
//       Geometry PhysX, Memory, LandContact, HitPoints, View Geometry, Fire Geometry.
// usage: node k53949_build.js <export.json> <out.p3d>
'use strict';
const fs = require('fs');
const m = require('./mlod.js');
const [, , IN, OUT] = process.argv;
const X = JSON.parse(fs.readFileSync(IN, 'utf8'));

const D = 'ACH_Typhoon\\data\\';
const MAT = {
  body: { tex: D + 'ACH_Typhoon_K53949_body_co.paa', mat: D + 'ACH_Typhoon_K53949_body.rvmat' },
  chassis: { tex: D + 'ACH_Typhoon_K53949_chassis_co.paa', mat: D + 'ACH_Typhoon_K53949_chassis.rvmat' },
  wheel: { tex: D + 'ACH_Typhoon_K53949_wheel_co.paa', mat: D + 'ACH_Typhoon_K53949_wheel.rvmat' },
  wheelFar: { tex: '#(argb,8,8,3)color(0.07,0.07,0.065,1,co)', mat: D + 'ACH_Typhoon_K53949_wheel.rvmat' },
  glass: { tex: D + 'ACH_Typhoon_K53949_glass_ca.paa', mat: D + 'ACH_Typhoon_K53949_glass.rvmat' },
};
const PEN = 'a3\\data_f\\penetration\\';
const MASS = 13700;
const SPECIAL = { 'View Pilot': 1.1e3, 'View Cargo': 1.2e3, 'Shadow 10000': 1e4, 'Shadow 11000': 1.1e4, Geometry: 1e13,
  'Geometry PhysX': 4e13, Memory: 1e15, LandContact: 2e15, HitPoints: 5e15, 'View Geometry': 6e15, 'Fire Geometry': 7e15 };

// ---------- LOD builder ----------
function lod(res) { return { res, P: [], N: [], F: [], sel: new Map(), props: [], mass: null }; }
function sel(L, name) { if (!L.sel.has(name)) L.sel.set(name, { pts: new Set(), faces: new Set() }); return L.sel.get(name); }
function addPoint(L, p, names = []) { const i = L.P.length / 3; L.P.push(p[0], p[1], p[2]); for (const n of names) sel(L, n).pts.add(i); return i; }
// mesh = {p, f, n?, uv?, g?}; opt = {tex, mat, sels[], faceSels(i)->[]}
function addMesh(L, mesh, opt) {
  // only the points used by faces (decimated / trimmed Blender meshes keep loose vertices)
  const used = new Map(); for (const f of mesh.f) for (const i of f) if (!used.has(i)) used.set(i, used.size);
  const base = L.P.length / 3; for (const i of used.keys()) L.P.push(mesh.p[i * 3], mesh.p[i * 3 + 1], mesh.p[i * 3 + 2]);
  let corner = 0;
  mesh.f.forEach((f, fi) => {
    if (f.length > 4) throw new Error('ngon');
    const fv = [];
    for (let k = 0; k < f.length; k++, corner++) {
      let nx, ny, nz;
      if (mesh.n) { nx = -mesh.n[corner * 3]; ny = -mesh.n[corner * 3 + 1]; nz = -mesh.n[corner * 3 + 2]; } else { nx = 0; ny = 1; nz = 0; }
      const ni = L.N.length / 3; L.N.push(nx, ny, nz);
      const u = mesh.uv ? mesh.uv[corner * 2] : 0, v = mesh.uv ? mesh.uv[corner * 2 + 1] : 0;
      fv.push([base + used.get(f[k]), ni, u, v]);
    }
    const idx = L.F.length;
    L.F.push({ fv, tex: opt.tex || '', mat: opt.mat || '' });
    const names = [...(opt.sels || []), ...(opt.faceSels ? opt.faceSels(fi) : [])];
    for (const n of names) { const s = sel(L, n); s.faces.add(idx); for (const x of fv) s.pts.add(x[0]); }
  });
  if (!mesh.n) fixNormals(L, L.F.length - mesh.f.length);
}
// flat normals (stored inverted) for generated meshes
function fixNormals(L, from) {
  for (let i = from; i < L.F.length; i++) {
    const f = L.F[i]; const p = f.fv.map(v => [L.P[v[0] * 3], L.P[v[0] * 3 + 1], L.P[v[0] * 3 + 2]]);
    const a = [p[1][0] - p[0][0], p[1][1] - p[0][1], p[1][2] - p[0][2]], b = [p[2][0] - p[0][0], p[2][1] - p[0][1], p[2][2] - p[0][2]];
    let c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const l = Math.hypot(...c) || 1; c = c.map(x => x / l);
    for (const v of f.fv) { L.N[v[1] * 3] = c[0]; L.N[v[1] * 3 + 1] = c[1]; L.N[v[1] * 3 + 2] = c[2]; }
  }
}
// proxy triangle: origin, origin + 2*up, origin + back (toward the backrest)
function addProxy(L, name, o, back) {
  const a = addPoint(L, o), b = addPoint(L, [o[0], o[1] + 2, o[2]]), c = addPoint(L, [o[0] + back[0], o[1] + back[1], o[2] + back[2]]);
  const ni = L.N.length / 3; L.N.push(0, 1, 0);
  const idx = L.F.length; L.F.push({ fv: [[b, ni, 0, 0], [c, ni, 0, 0], [a, ni, 0, 0]], tex: '', mat: '' });
  const s = sel(L, 'proxy:' + name); s.faces.add(idx); [a, b, c].forEach(x => s.pts.add(x));
}
function finish(L) {
  const nP = L.P.length / 3, nF = L.F.length;
  const tags = [];
  const prop = (k, v) => { const d = Buffer.alloc(128); d.write(k, 0, 'latin1'); d.write(v, 64, 'latin1'); tags.push({ active: 1, name: '#Property#', data: d }); };
  for (const [k, v] of L.props) prop(k, v);
  for (const [name, s] of L.sel) {
    const d = Buffer.alloc(nP + nF); for (const p of s.pts) d[p] = 1; for (const f of s.faces) d[nP + f] = 1;
    tags.push({ active: 1, name, data: d });
  }
  if (L.mass) { const d = Buffer.alloc(nP * 4); for (let i = 0; i < nP; i++) d.writeFloatLE(L.mass[i], i * 4); tags.push({ active: 1, name: '#Mass#', data: d }); }
  if (nF) {
    const parts = [Buffer.alloc(4)];
    for (const f of L.F) { const b = Buffer.alloc(f.fv.length * 8); f.fv.forEach((v, k) => { b.writeFloatLE(v[2], k * 8); b.writeFloatLE(v[3], k * 8 + 4); }); parts.push(b); }
    tags.push({ active: 1, name: '#UVSet#', data: Buffer.concat(parts) });
  }
  tags.push({ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) });
  const faces = L.F.map(f => {
    const v = f.fv.map(x => x.slice()); while (v.length < 4) v.push([0, 0, 0, 0]);
    return { n: f.fv.length, v, flags: 0, tex: f.tex, mat: f.mat };
  });
  return { major: 28, minor: 256, flags: 0, points: Float32Array.from(L.P), pflags: new Uint32Array(nP), normals: Float32Array.from(L.N.length ? L.N : [0, 1, 0]), faces, tags, res: L.res };
}

// ---------- generated shapes ----------
function cylinder(c, r, w, seg) { // axis along X, closed, triangles
  const p = [], f = [];
  for (const sx of [-w / 2, w / 2]) for (let i = 0; i < seg; i++) { const a = 2 * Math.PI * i / seg; p.push(c[0] + sx, c[1] + r * Math.cos(a), c[2] + r * Math.sin(a)); }
  const cA = p.length / 3; p.push(c[0] - w / 2, c[1], c[2]); const cB = p.length / 3; p.push(c[0] + w / 2, c[1], c[2]);
  for (let i = 0; i < seg; i++) {
    const j = (i + 1) % seg;
    f.push([i, j, seg + j], [i, seg + j, seg + i]);  // side
    f.push([cA, j, i]); f.push([cB, seg + i, seg + j]);
  }
  return orient({ p, f });
}
function box(min, max) {
  const p = []; for (const x of [min[0], max[0]]) for (const y of [min[1], max[1]]) for (const z of [min[2], max[2]]) p.push(x, y, z);
  const f = [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]];
  return orient({ p, f });
}
// make every triangle of a closed convex mesh wound like the Blender meshes become (cross product pointing inward)
function orient(mesh) {
  const n = mesh.p.length / 3; const c = [0, 0, 0]; for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) c[k] += mesh.p[i * 3 + k] / n;
  const P = (i) => [mesh.p[i * 3], mesh.p[i * 3 + 1], mesh.p[i * 3 + 2]];
  mesh.f = mesh.f.map(f => {
    const [a, b, d] = f.map(P); const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
    const x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const out = (a[0] + b[0] + d[0]) / 3 - c[0], oy = (a[1] + b[1] + d[1]) / 3 - c[1], oz = (a[2] + b[2] + d[2]) / 3 - c[2];
    return (x[0] * out + x[1] * oy + x[2] * oz) > 0 ? [f[0], f[2], f[1]] : f;
  });
  return mesh;
}
// Blender hulls come out with outward (right-handed) winding; after (x,z,y) they already point inward -> keep, but
// re-orient anyway so every closed piece is consistent.
const hullsGeo = X.hulls.geo.map(orient), hullsPhysx = X.hulls.physx.map(orient);
const glassHulls = Object.entries(X.hulls.glass).map(([k, h]) => [k, orient(h)]);

// ---------- named data ----------
const WH = Object.fromEntries(X.wheels.map(w => [w.name, w]));
const pt = X.points;
const bbMin = pt.bbox_min, bbMax = pt.bbox_max;
const PROXY_DRIVER = '\\a3\\data_f\\proxies\\hemtt\\driver.001';
const CARGO_MODELS = ['passenger_low01', 'passenger_generic01_foldhands', 'passenger_generic01_leanleft', 'passenger_generic01_leanright',
  'passenger_generic01_foldhands', 'passenger_generic01_leanleft', 'passenger_generic01_leanright'];
function proxies(L) {
  for (const s of X.seats) {
    if (s.name === 'driver') addProxy(L, PROXY_DRIVER, s.origin, s.back);
    else { const i = +s.name.slice(5); addProxy(L, `\\a3\\data_f\\proxies\\${CARGO_MODELS[i - 1]}\\cargo01.${String(i).padStart(3, '0')}`, s.origin, s.back); }
  }
}
const GLASS_SELS = (g) => (i) => [g[i]];

// ---------- visual LODs ----------
const out = [];
const visual = (res, li, withProxies) => {
  const E = X.lods[li].parts, L = lod(res);
  L.props.push(['lodnoshadow', '1'], ['autocenter', '0']);
  addMesh(L, E.body, { ...MAT.body, sels: ['camo1', 'zbytek'] });
  addMesh(L, E.chassis, { ...MAT.chassis, sels: ['zbytek'] });
  addMesh(L, E.glass, { ...MAT.glass, faceSels: GLASS_SELS(E.glass.g) });
  for (const w of X.wheels) {
    if (E[w.name]) addMesh(L, E[w.name], { ...MAT.wheel, sels: [w.name] });
    else addMesh(L, cylinder(w.c, w.r, w.w, li === 3 ? 14 : 9), { ...MAT.wheelFar, sels: [w.name] });
  }
  if (withProxies) proxies(L);
  return L;
};
for (let i = 0; i < X.lods.length; i++) out.push(visual(X.lods[i].res, i, i <= 2));
out.push(visual(SPECIAL['View Pilot'], 0, true));
out.push(visual(SPECIAL['View Cargo'], 0, true));

// shadow volume: closed convex body pieces + wheel cylinders
{
  const L = lod(SPECIAL['Shadow 10000']); L.props.push(['autocenter', '0']);
  // v5: own inset volume (export.py shadow_pieces); the collision hulls shadowed the vehicle itself
  for (const h of (X.hulls.shadow ? X.hulls.shadow.map(orient) : hullsGeo)) addMesh(L, h, {});
  for (const w of X.wheels) addMesh(L, cylinder(w.c, w.r * 0.97, w.w * 0.9, 12), { sels: [w.name] });
  out.push(L);
}
// shadow buffer: res 2 geometry without glass and proxies
{
  const E = X.lods[2].parts, L = lod(SPECIAL['Shadow 11000']); L.props.push(['autocenter', '0']);
  addMesh(L, E.body, {}); addMesh(L, E.chassis, {});
  for (const w of X.wheels) addMesh(L, E[w.name], { sels: [w.name] });
  out.push(L);
}
// Geometry: convex hull pieces, mass on points (lower points heavier -> lower centre of mass)
function components(L, hulls, extraSels = () => []) {
  hulls.forEach((h, i) => addMesh(L, h, { sels: [`Component${String(i + 1).padStart(2, '0')}`, ...extraSels(i, h)] }));
}
{
  const L = lod(SPECIAL.Geometry);
  L.props.push(['autocenter', '0'], ['canocclude', '0'], ['canbeoccluded', '1'], ['prefershadowvolume', '1']);
  components(L, hullsGeo);
  const nP = L.P.length / 3; const w = []; let ymax = 0; for (let i = 0; i < nP; i++) ymax = Math.max(ymax, L.P[i * 3 + 1]);
  for (let i = 0; i < nP; i++) w.push(1.6 - L.P[i * 3 + 1] / ymax);
  // shift the centre of mass to COM_Z (front engine: a bit ahead of the middle between the axles)
  const COM_Z = (X.wheels[0].c[2] + X.wheels[1].c[2]) / 2 - 0.15;
  const comz = (a) => { let s = 0, t = 0; for (let i = 0; i < nP; i++) { const q = w[i] * Math.max(0.05, 1 + a * L.P[i * 3 + 2]); s += q * L.P[i * 3 + 2]; t += q; } return s / t; };
  let lo = -0.3, hi = 0.3; for (let it = 0; it < 60; it++) { const mid = (lo + hi) / 2; if (comz(mid) > COM_Z) hi = mid; else lo = mid; }
  const a = (lo + hi) / 2; for (let i = 0; i < nP; i++) w[i] *= Math.max(0.05, 1 + a * L.P[i * 3 + 2]);
  const sw = w.reduce((a, b) => a + b, 0); L.mass = w.map(x => x / sw * MASS);
  const com = [0, 1, 2].map(k => L.mass.reduce((s, mm, i) => s + mm * L.P[i * 3 + k], 0) / MASS);
  console.log('Geometry: %d pieces, mass %d kg, centre of mass (%s)', hullsGeo.length, MASS, com.map(v => v.toFixed(2)).join(', '));
  out.push(L);
}
{
  const L = lod(SPECIAL['Geometry PhysX']); L.props.push(['autocenter', '0']);
  components(L, hullsPhysx);
  let ymin = 1e9; for (let i = 0; i < L.P.length / 3; i++) ymin = Math.min(ymin, L.P[i * 3 + 1]);
  console.log('Geometry PhysX: %d pieces, lowest point %s m', hullsPhysx.length, ymin.toFixed(3));
  out.push(L);
}

// ---------- Memory ----------
{
  const L = lod(SPECIAL.Memory); L.props.push(['autocenter', '0']);
  const P = (name, p) => addPoint(L, p, [name]);
  for (const w of X.wheels) {
    const [x, y, z] = w.c, s = Math.sign(x);
    addPoint(L, [x - s * 0.05, y, z], [w.name + '_axis']); addPoint(L, [x + s * 0.05, y, z], [w.name + '_axis']);
    P(w.name + '_bound', [x, y - w.r, z]);
    addPoint(L, [x, y + 0.15, z], ['posun ' + w.name]); addPoint(L, [x, y - 0.15, z], ['posun ' + w.name]);
    addPoint(L, [x, y, z], [w.name + '_steering_axis']); addPoint(L, [x, y + 0.3, z], [w.name + '_steering_axis']);
  }
  const drv = X.seats.find(s => s.name === 'driver').origin, cod = X.seats.find(s => s.name === 'cargo1').origin;
  const side = WH.wheel_1_1.c[0] + WH.wheel_1_1.w / 2 + 0.55;
  P('pos driver', [side, 0.2, drv[2]]); P('pos driver dir', [side - 0.15, 0.2, drv[2]]);
  P('pos codriver', [-side, 0.2, cod[2]]); P('pos codriver dir', [-side + 0.15, 0.2, cod[2]]);
  P('pos cargo', [0, 0.2, bbMax[2] + 0.6]); P('pos cargo dir', [0, 0.2, bbMax[2] + 0.45]);
  for (const k of ['L svetlo', 'konec L svetla', 'P svetlo', 'konec P svetla', 'reverse_light_1_pos', 'reverse_light_1_dir', 'reverse_light_2_pos', 'reverse_light_2_dir']) P(k, pt[k]);
  for (const k of ['reverse_light_1_pos', 'reverse_light_2_pos']) addPoint(L, pt[k], ['reverse_light']);
  const roof = pt.roof_inner[1];
  P('cabin_light', [0, roof - 0.05, drv[2]]); P('cabin_light_dir', [0, roof - 0.6, drv[2]]);
  P('cargo_light_1', [0, roof - 0.05, 1.3]); P('cargo_light_1_dir', [0, roof - 0.6, 1.3]);
  const front = bbMin[2];
  P('engine_smoke', [0, 1.85, front + 0.9]); addPoint(L, [0.35, 1.75, front + 0.6], ['engine_smoke2', 'engine_smoke']);
  addPoint(L, [-0.35, 1.75, front + 1.2], ['engine_smoke3', 'engine_smoke2', 'engine_smoke']);
  P('exhaust_pos', [-1.0, 0.45, WH.wheel_2_1.c[2] + 0.9]); P('exhaust_dir', [-1.6, 0.3, WH.wheel_2_1.c[2] + 0.9]);
  for (const [n, w] of [['dustfrontleft', 'wheel_1_1'], ['dustfrontright', 'wheel_2_1'], ['dustbackleft', 'wheel_1_2'], ['dustbackright', 'wheel_2_2']]) P(n, [WH[w].c[0], 0.03, WH[w].c[2] + 0.4]);
  const top = bbMax[1];
  P('slingloadcargo1', [1.0, top, -1.0]); P('slingloadcargo2', [-1.0, top, -1.0]); P('slingloadcargo3', [1.0, top, 2.2]); P('slingloadcargo4', [-1.0, top, 2.2]);
  P('BBox_1_1_pos', bbMin); P('BBox_1_2_pos', bbMax);
  out.push(L);
}
// ---------- LandContact ----------
{
  const L = lod(SPECIAL.LandContact); L.props.push(['autocenter', '0']);
  for (const w of X.wheels) addPoint(L, [w.c[0], 0, w.c[2]], [w.name + '_damper_land']);
  out.push(L);
}
// ---------- HitPoints ----------
function cloud(L, names, min, max, n = [3, 3, 3]) {
  for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++)
    addPoint(L, [0, 1, 2].map((a, ai) => min[a] + (max[a] - min[a]) * ([i, j, k][ai] + 0.5) / n[ai]), names);
}
{
  const L = lod(SPECIAL.HitPoints); L.props.push(['autocenter', '0']);
  for (const w of X.wheels) { const [x, y, z] = w.c; cloud(L, [w.name + '_steering'], [x - 0.12, y - 0.35, z - 0.35], [x + 0.12, y + 0.35, z + 0.35], [2, 3, 3]); }
  const front = bbMin[2];
  cloud(L, ['motor', 'hit_engine_point'], [-0.55, 1.0, front + 0.35], [0.55, 1.7, front + 1.25], [3, 3, 4]);
  cloud(L, ['palivo', 'hit_fuel_point'], [-1.05, 0.75, -0.6], [-0.8, 1.05, 0.4], [2, 2, 3]);
  cloud(L, ['hit_hull_point'], [-0.9, 1.3, -0.9], [0.9, 2.4, 2.4], [3, 3, 6]);
  cloud(L, ['karoserie'], [bbMin[0] + 0.3, 1.0, bbMin[2] + 0.3], [bbMax[0] - 0.3, 2.5, bbMax[2] - 0.3], [2, 2, 4]);
  for (const [k, h] of glassHulls) {
    const n = h.p.length / 3; const c = [0, 1, 2].map(a => { let s = 0; for (let i = 0; i < n; i++) s += h.p[i * 3 + a]; return s / n; });
    addPoint(L, c, [k.replace(/_[lr]$/, '')]);
  }
  addPoint(L, pt['L svetlo'], ['l svetlo', 'light_l']); addPoint(L, pt['P svetlo'], ['p svetlo', 'light_r']);
  addPoint(L, pt.reverse_light_1_pos, ['reverse_light_hit']); addPoint(L, pt.reverse_light_2_pos, ['reverse_light_hit']);
  out.push(L);
}
// ---------- View Geometry / Fire Geometry ----------
{
  const L = lod(SPECIAL['View Geometry']); L.props.push(['autocenter', '0']);
  components(L, hullsGeo); out.push(L);
}
{
  const L = lod(SPECIAL['Fire Geometry']); L.props.push(['autocenter', '0']);
  let c = 0; const comp = () => `Component${String(++c).padStart(2, '0')}`;
  const front = bbMin[2];
  hullsGeo.forEach((h, i) => {
    let zmin = 1e9; for (let k = 2; k < h.p.length; k += 3) zmin = Math.min(zmin, h.p[k]);
    const extra = zmin < front + 1.3 ? ['hit_engine'] : [];
    addMesh(L, h, { mat: PEN + 'armour.rvmat', sels: [comp(), 'hit_hull', ...extra] });
  });
  for (const [k, h] of glassHulls) addMesh(L, h, { mat: PEN + 'glass_armored.rvmat', sels: [comp(), k.replace(/_[lr]$/, '')] });
  for (const w of X.wheels) addMesh(L, cylinder(w.c, w.r, w.w, 12), { mat: PEN + 'tyre_armored.rvmat', sels: [comp(), w.name + '_hide'] });
  addMesh(L, box([-1.05, 0.75, -0.6], [-0.8, 1.05, 0.4]), { mat: PEN + 'metal_plate.rvmat', sels: [comp(), 'hit_fuel'] });
  out.push(L);
}

const model = { version: 257, lods: out.map(finish), tail: null };
m.write(model, OUT);
for (const L of model.lods) console.log('%s: %d points, %d faces, %d selections', m.lodName(L.res), L.points.length / 3, L.faces.length, L.tags.filter(t => !t.name.startsWith('#')).length);
console.log('written', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1) + ' MB');
