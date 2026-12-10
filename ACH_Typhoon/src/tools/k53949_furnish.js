// KamAZ-53949: furnishing of the crew compartment (2026-11-16, user: "the interior is still empty" -> chose equipment,
// handrails + ceiling lamps, wall lining; shown like the rest of the interior: res 0 + View Pilot + View Cargo).
//   1. LINING: every inner panel of the capsule (own body faces looking into the cabin, with a wall behind them) gets a copy
//      4 mm in front of it with the quilted liner texture (blender/k53949_lining.py), box-mapped UVs, LINING_TILE m per repeat.
//   2. HANDRAILS: two tubes under the ceiling above the aisle (x +-0.45) with brackets up to the ceiling; two ceiling lamps.
//      Own simple geometry, procedural colours, data/ACH_Typhoon_K53949_metal.rvmat / _lamp.rvmat (k53949_data.js).
//   3. EQUIPMENT: vanilla props merged as geometry (like the K4386 cab kit), textures stay at their a3\ paths:
//      src/reference/props_a3/*.p3d = Dep3d of the game ODOLs (structures_f(_epa), weapons_f). Rear corners by the door:
//      left - ammo box with a radio on it; right - fire extinguisher and a fuel can. Aisle and door stay free.
//   The cabin is in the shadow volume (liner prisms behind the panels, k53949_export.py); everything here is in front of the
//   panels, so it is shadowed too. build.js sorts the alpha faces (glass last), new faces may be appended.
// usage: node k53949_furnish.js <in.p3d (03_lights)> <props dir (src/reference/props_a3)> <out.p3d>
'use strict';
const path = require('path');
const m = require('./mlod_edit.js');
const [, , IN, PROPS, OUT] = process.argv;
const A = m.read(IN);
const TARGET = /^(res 0|View Pilot|View Cargo)$/;
const LINING_TILE = 0.5;
const P = 'ACH_Typhoon\\data\\';
const MET = { tex: '#(argb,8,8,3)color(0.16,0.16,0.15,1,co)', mat: P + 'ACH_Typhoon_K53949_metal.rvmat' };
const LENS = { tex: '#(argb,8,8,3)color(0.85,0.85,0.8,1,co)', mat: P + 'ACH_Typhoon_K53949_lamp.rvmat' };

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };

// ---------- ray caster over the own body/chassis faces of a LOD ----------
function caster(L) {
  const T = [];
  for (const f of L.faces) { if (!/K53949_(body|chassis)/i.test(f.tex)) continue;
    const p = Array.from({ length: f.n }, (_, k) => m.pt(L, f.v[k][0])); for (let k = 1; k + 1 < f.n; k++) T.push([p[0], p[k], p[k + 1]]); }
  return (o, d, max) => { let best = Infinity;
    for (const [a, b, c] of T) { const e1 = sub(b, a), e2 = sub(c, a), pv = cross(d, e2), det = dot(e1, pv); if (Math.abs(det) < 1e-12) continue;
      const inv = 1 / det, tv = sub(o, a), u = dot(tv, pv) * inv; if (u < 0 || u > 1) continue; const qv = cross(tv, e1), v = dot(d, qv) * inv; if (v < 0 || u + v > 1) continue;
      const t = dot(e2, qv) * inv; if (t > 1e-4 && t < best) best = t; }
    return best <= max ? best : null; };
}

// ---------- 1. lining ----------
const Z0 = -1.15, Z1 = 2.43; // capsule (cab + compartment) along z
function lining(L, cast) {
  const g = { points: [], faces: [] }; let n = 0;
  for (const f of L.faces) {
    if (!/K53949_body/i.test(f.tex)) continue;
    const p = Array.from({ length: f.n }, (_, k) => m.pt(L, f.v[k][0]));
    const c = [0, 1, 2].map(j => p.reduce((s, q) => s + q[j], 0) / f.n);
    if (!(Math.abs(c[0]) < 1.32 && c[1] > 1.15 && c[1] < 2.85 && c[2] > Z0 && c[2] < Z1)) continue;
    const cr = cross(sub(p[1], p[0]), sub(p[2], p[0])); const area = Math.hypot(...cr) / 2; if (area < 0.002) continue;
    const nv = norm(mul(cr, -1));                 // visible side (stored normal convention: cross points inward)
    if (nv[1] > 0.5) continue;                     // floor / upward faces
    const C = [0, 1.9, Math.min(Math.max(c[2], Z0 + 0.6), Z1 - 0.6)];
    if (dot(nv, norm(sub(C, c))) < 0.55) continue; // must look into the capsule
    if (cast(sub(c, mul(nv, 0.001)), mul(nv, -1), 0.2) === null) continue; // a wall behind it (inner panel, not a loose part)
    const i0 = g.points.length; const ax = [Math.abs(nv[0]), Math.abs(nv[1]), Math.abs(nv[2])];
    const uvOf = (q) => ax[0] >= ax[1] && ax[0] >= ax[2] ? [q[2], -q[1]] : ax[1] >= ax[2] ? [q[0], q[2]] : [q[0], -q[1]];
    for (const q of p) g.points.push(add(q, mul(nv, 0.004)));
    g.faces.push({ v: p.map((_, k) => i0 + k), uv: p.map(q => uvOf(q).map(x => x / LINING_TILE)), n: p.map(() => mul(nv, -1)),
      tex: P + 'ACH_Typhoon_K53949_lining_co.paa', mat: P + 'ACH_Typhoon_K53949_lining.rvmat' }); n++;
  }
  if (n) m.appendGeometry(L, g);
  return `lining ${n} faces`;
}

// ---------- closed convex-ish parts (tubes, boxes), oriented so the stored normal (cross) points to the part centre ----------
function part(g, pts, quads, look) {
  const i0 = g.points.length; const cen = mul(pts.reduce(add, [0, 0, 0]), 1 / pts.length);
  for (const q of pts) g.points.push(q);
  for (let qd of quads) {
    const a = pts[qd[0]], b = pts[qd[1]], c = pts[qd[2]]; let cr = cross(sub(b, a), sub(c, a));
    const fc = mul(qd.map(i => pts[i]).reduce(add, [0, 0, 0]), 1 / qd.length);
    if (dot(cr, sub(cen, fc)) < 0) { qd = qd.slice().reverse(); cr = mul(cr, -1); }
    const nn = norm(cr);
    g.faces.push({ v: qd.map(i => i0 + i), uv: qd.map((_, k) => [k & 1, k >> 1]), n: qd.map(() => nn), tex: look.tex, mat: look.mat });
  }
}
function tube(g, a, b, r, seg = 8) { // cylinder from a to b, closed: smooth radial side normals, flat caps
  seg = Math.max(seg, r < 0.012 ? 10 : r < 0.03 ? 16 : 24); // 2026-12-04: rails looked faceted (flat face normals, 6-10 sides)
  const d = norm(sub(b, a)); const up = Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  const e1 = norm(cross(d, up)), e2 = cross(d, e1); const pts = [], rad = [];
  for (const end of [a, b]) for (let i = 0; i < seg; i++) { const t = 2 * Math.PI * i / seg; const q = add(mul(e1, Math.cos(t)), mul(e2, Math.sin(t))); pts.push(add(end, mul(q, r))); rad.push(q); }
  const i0 = g.points.length; const cen = mul(pts.reduce(add, [0, 0, 0]), 1 / pts.length);
  for (const q of pts) g.points.push(q);
  // stored normals point inward, like the face cross product
  const face = (ids, ns) => {
    const [p0, p1, p2] = ids.map(k => pts[k]);
    const fc = mul(ids.map(k => pts[k]).reduce(add, [0, 0, 0]), 1 / ids.length);
    if (dot(cross(sub(p1, p0), sub(p2, p0)), sub(cen, fc)) < 0) { ids = ids.slice().reverse(); ns = ns.slice().reverse(); }
    g.faces.push({ v: ids.map(k => i0 + k), uv: ids.map((_, k) => [k & 1, k >> 1]), n: ns, tex: MET.tex, mat: MET.mat });
  };
  for (let i = 0; i < seg; i++) { const ids = [i, (i + 1) % seg, seg + (i + 1) % seg, seg + i]; face(ids, ids.map(k => mul(rad[k], -1))); }
  for (let i = 1; i + 1 < seg; i++) { face([0, i, i + 1], [d, d, d]); face([seg, seg + i + 1, seg + i], [0, 1, 2].map(() => mul(d, -1))); }
}
function box(g, c, s, look) { // axis-aligned box, centre c, size s
  const pts = []; for (const dx of [-1, 1]) for (const dy of [-1, 1]) for (const dz of [-1, 1]) pts.push([c[0] + dx * s[0] / 2, c[1] + dy * s[1] / 2, c[2] + dz * s[2] / 2]);
  part(g, pts, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], look);
}

// ---------- 2. handrails + lamps ----------
function rails(L, cast) {
  const g = { points: [], faces: [] }; const ceil = (x, z) => { const t = cast([x, 2.3, z], [0, 1, 0], 0.8); return t === null ? 2.67 : 2.3 + t; };
  const RAIL_Y = 2.56, ZA = 0.05, ZB = 2.25;
  for (const x of [0.45, -0.45]) {
    tube(g, [x, RAIL_Y, ZA], [x, RAIL_Y, ZB], 0.016, 10);
    for (const z of [ZA + 0.05, 0.8, 1.5, ZB - 0.05]) tube(g, [x, RAIL_Y, z], [x, ceil(x, z) + 0.005, z], 0.012, 6);
  }
  for (const z of [0.6, 1.65]) { const y = ceil(0, z); box(g, [0, y - 0.022, z], [0.12, 0.04, 0.32], MET); box(g, [0, y - 0.044, z], [0.10, 0.006, 0.28], LENS); }
  m.appendGeometry(L, g);
  return `rails/lamps ${g.faces.length} faces`;
}

// ---------- 3. vanilla props ----------
const PLACE = [ // file, rotation about y (deg), position of the model origin (MLOD)
  // v12 (user: "extinguisher and can are in the textures"): the rear corners are taken by the model's own box (left, top 1.65)
  // and the sloped wheel-arch housing (right); found with a down-ray map. Now: the free 0.4 m floor strip between the cab
  // seats and the first troop seats (z -0.15..0.25, floor 1.141 + mat) for the box/radio (left) and the can (right);
  // the extinguisher right of the rear door on the troop floor (1.192 + mat)
  ['AmmoBox_F', 90, [0.70, 1.146 - 0.014, 0.05]],
  ['PortableLongRangeRadio_F', 20, [0.66, 1.146 - 0.014 + 0.604, 0.04]],
  ['CanisterFuel_F', 0, [-0.65, 1.146 + 0.184, 0.06]],
  ['FireExtinguisher_F', 90, [-0.55, 1.197, 2.15]],
];
const props = PLACE.map(([file, deg, pos]) => {
  const M = m.read(path.join(PROPS, file + '.p3d')); const L0 = M.lods[0]; // most detailed visual LOD
  L0.tags = L0.tags.filter(t => t.name !== '#SharpEdges#');               // Dep3d writes it; normals are already final
  const area = (f) => { const p = [0, 1, 2].map(k => m.pt(L0, f.v[k][0])); return Math.hypot(...cross(sub(p[1], p[0]), sub(p[2], p[0]))); };
  // no proxies / untextured helpers; no zero-area slivers (4 in the vanilla AmmoBox_F: Binarize "very small normal")
  const C = m.copyLod(L0, (i) => !!L0.faces[i].tex && area(L0.faces[i]) > 1e-8);
  C.tags = C.tags.filter(t => t.name.startsWith('#') && t.name !== '#Mass#');
  const a = deg * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a);
  const rot = (x, z) => [x * ca + z * sa, -x * sa + z * ca];
  for (let i = 0; i < C.points.length / 3; i++) { const [x, z] = rot(C.points[i * 3], C.points[i * 3 + 2]);
    C.points[i * 3] = x + pos[0]; C.points[i * 3 + 1] += pos[1]; C.points[i * 3 + 2] = z + pos[2]; }
  for (let i = 0; i < C.normals.length / 3; i++) { const [x, z] = rot(C.normals[i * 3], C.normals[i * 3 + 2]); C.normals[i * 3] = x; C.normals[i * 3 + 2] = z; }
  return { file, C };
});

// ---------- 4. (v12) gear-lever console of the K4386 cab: one-sided plate, its back was see-through -> back faces ----------
function consoleBack(L) {
  const g = { points: [], faces: [] };
  for (const f of L.faces) {
    if (!/K53949_dash\.rvmat/i.test(f.mat)) continue;
    const p = Array.from({ length: f.n }, (_, k) => m.pt(L, f.v[k][0])); const c = mul(p.reduce(add, [0, 0, 0]), 1 / f.n);
    if (!(c[0] > 0.18 && c[0] < 0.38 && c[1] < 1.5 && c[2] > -1.4 && c[2] < -0.35)) continue;
    const i0 = g.points.length; const rev = [...Array(f.n).keys()].reverse();
    for (const k of rev) g.points.push(p[k]);
    const nn = norm(cross(sub(p[rev[1]], p[rev[0]]), sub(p[rev[2]], p[rev[0]])));
    g.faces.push({ v: rev.map((_, j) => i0 + j), uv: rev.map(k => [f.v[k][2], f.v[k][3]]), n: rev.map(() => nn), tex: f.tex, mat: f.mat, sels: ['camo2'] });
  }
  if (g.faces.length) m.appendGeometry(L, g);
  return `console back ${g.faces.length}`;
}

// ---------- 5. (v12) rear lights: tail/brake (red, "zadni svetlo" + "brzdove svetlo", config selectionBackLights /
// selectionBrakeLights) and reverse (white lens + emissive disc in "reverse_light", Memory bone hidden unless gear < 0,
// model.cfg) on the flat lower rear panels (z 2.682, x +-0.95..1.25, orange reflectors at y ~1.1 stay free) ----------
const REAR_Z = 2.682, LAMP_Y = 0.93;
function disc(g, c, r, look, sels, seg = 14) { // facing +z (visible side) -> stored normal (cross) must point -z
  const i0 = g.points.length; g.points.push(c);
  for (let i = 0; i < seg; i++) { const t = 2 * Math.PI * i / seg; g.points.push([c[0] + r * Math.cos(t), c[1] + r * Math.sin(t), c[2]]); }
  for (let i = 0; i < seg; i++) {
    let tri = [i0, i0 + 1 + i, i0 + 1 + (i + 1) % seg];
    const P3 = tri.map(k => g.points[k]); if (cross(sub(P3[1], P3[0]), sub(P3[2], P3[0]))[2] > 0) tri = [tri[0], tri[2], tri[1]];
    g.faces.push({ v: tri, uv: tri.map(() => [0.5, 0.5]), n: tri.map(() => [0, 0, -1]), tex: look.tex, mat: look.mat, sels });
  }
}
const RED = { tex: '#(argb,8,8,3)color(0.55,0.03,0.02,1,co)', mat: P + 'ACH_Typhoon_K53949_lamp.rvmat' };
const WLENS = { tex: '#(argb,8,8,3)color(0.75,0.75,0.72,1,co)', mat: P + 'ACH_Typhoon_K53949_lamp.rvmat' };
const WEMIT = { tex: '#(argb,8,8,3)color(1,0.97,0.9,1,co)', mat: P + 'headlight_emit.rvmat' };
function rearLights(L) {
  const g = { points: [], faces: [] };
  for (const s of [1, -1]) {
    box(g, [s * 1.10, LAMP_Y, REAR_Z + 0.015], [0.26, 0.10, 0.03], MET);
    // v13: like the K4386: the engine HIDES the brake faces unless braking, so a face in both selections only lit when
    // braking (user: "no rear position lights"). Static red lens + tail-only copy + brake copy (both selections), 0.5 mm apart
    disc(g, [s * 1.16, LAMP_Y, REAR_Z + 0.0305], 0.034, RED, []);
    disc(g, [s * 1.16, LAMP_Y, REAR_Z + 0.0310], 0.034, RED, ['zadni svetlo']);
    disc(g, [s * 1.16, LAMP_Y, REAR_Z + 0.0315], 0.034, RED, ['zadni svetlo', 'brzdove svetlo']);
    disc(g, [s * 1.04, LAMP_Y, REAR_Z + 0.0305], 0.030, WLENS, []);
    disc(g, [s * 1.04, LAMP_Y, REAR_Z + 0.0315], 0.026, WEMIT, ['reverse_light']);
  }
  m.appendGeometry(L, g);
  return `rear lights ${g.faces.length}`;
}
function rearLightMemory(L) { // move the reflector points to the white lamps; bone selection = pos + dir points
  const pts = [];
  for (const [i, s] of [[1, 1], [2, -1]]) for (const [suf, p] of [['pos', [s * 1.04, LAMP_Y, REAR_Z + 0.04]], ['dir', [s * 1.04, LAMP_Y - 0.05, REAR_Z + 0.6]]]) {
    const sel = m.selections(L).find(x => x.name.toLowerCase() === `reverse_light_${i}_${suf}`);
    if (!sel || sel.pts.length !== 1) throw new Error('Memory: no reverse_light_' + i + '_' + suf);
    L.points.set(p, sel.pts[0] * 3); pts.push(sel.pts[0]);
  }
  m.setSelectionPoints(L, 'reverse_light', pts);
  return 'reverse_light bone: 4 points (pos + dir)';
}

// ---------- 6. (v12) glass on the headlights: the emissive discs ("l svetlo" / "p svetlo", k53949_lights.js) get a clear
// lens 12 mm in front; alpha texture -> sorted with the glass by build.js (sort_alpha) ----------
const LENS_GLASS = { tex: '#(argb,8,8,3)color(0.92,0.94,0.95,0.22,ca)', mat: P + 'ACH_Typhoon_K53949_glass.rvmat' };
function headlightGlass(L) {
  const sels = m.selections(L).filter(s => /^[lp] svetlo$/i.test(s.name)); const faces = new Set(sels.flatMap(s => s.faces));
  const g = { points: [], faces: [] };
  for (const fi of faces) {
    const f = L.faces[fi]; if (!/headlight_emit/i.test(f.mat)) continue;
    const p = Array.from({ length: f.n }, (_, k) => m.pt(L, f.v[k][0])); const cr = cross(sub(p[1], p[0]), sub(p[2], p[0])); if (Math.hypot(...cr) < 1e-10) continue;
    const vis = norm(mul(cr, -1)); const i0 = g.points.length;
    // v13: 4 mm (12 mm: the tilted small-lamp lens hung in the air); v14: 2 mm, the lit faces now follow the lens surface
    for (const q of p) g.points.push(add(q, mul(vis, 0.002)));
    g.faces.push({ v: p.map((_, k) => i0 + k), uv: p.map(() => [0.5, 0.5]), n: p.map(() => mul(vis, -1)), tex: LENS_GLASS.tex, mat: LENS_GLASS.mat });
  }
  if (g.faces.length) m.appendGeometry(L, g);
  return `headlight glass ${g.faces.length}`;
}

for (const L of A.lods) {
  const msg = [];
  if (TARGET.test(L.name)) {
    const cast = caster(L); msg.push(lining(L, cast), rails(L, cast), consoleBack(L));
    for (const { file, C } of props) m.mergeInto(L, C);
    msg.push(`props ${props.map(p => p.file + ':' + p.C.faces.length).join(' ')}`);
  }
  if (/^(res [0-4]|View Pilot|View Cargo)$/.test(L.name)) msg.push(rearLights(L), headlightGlass(L));
  if (L.name === 'Memory') msg.push(rearLightMemory(L));
  if (msg.length) console.log(L.name.padEnd(11), msg.join('; '), `-> ${L.faces.length} faces`);
}
m.write(A, OUT);
console.log('written', OUT);
