// KamAZ-53949: exterior equipment (2026-11-17, user's choice: R-168 antennas, working 902V "Tucha" smoke launchers,
// entrenching tools + jerrycans, tow cable + shackles; parts from vanilla A3 / RHS AFRF, the rest procedural).
//   1. ANTENNAS: RHS Tigr whip antenna (rhs_tigr\antena.p3d, Dep3d copy in src/reference/props_ext) on both rear roof corners.
//   2. 902V: two blocks of 3 tubes on the front roof corners, fanned outward, 35 deg up (procedural, body paint = camo1 so
//      the schemes recolour them). Memory points smoke1..6 / smoke1_dir..6_dir at the muzzles: the fired handler
//      (functions/fn_smokeFired.sqf, same scheme as RHS_fnc_effectFiredSmokeLauncher) launches one shell per round there.
//   3. TOOLS: vanilla Shovel_F on the left rear wall, Axe_F + a procedural crowbar on the right one, with paint clamps.
//   4. JERRYCANS: vanilla CanisterFuel_F (olive) on the rear wall left and right of the stair recess, in paint holders.
//   5. TOW CABLE: a doubled steel cable lying on the roof (right side) in 3 clamps; it follows the roof by ray casts.
//   6. SHACKLES: lug + pin + bow, two at the front bumper and two at the rear one.
// Visual LODs: res 0-1 everything, res 2 antennas / 902V / jerrycans. Shadow 10000: closed boxes 1 cm inside the 902V
// blocks and the jerrycans (the rest is too thin to matter). Everything is placed by rays onto the own body/chassis
// faces of res 0 (walls are not exactly flat), so it sits on the surface.
// usage: node k53949_exterior.js <in.p3d (04_furnish)> <props dir (src/reference/props_ext)> <out.p3d>
'use strict';
const path = require('path');
const m = require('./mlod_edit.js');
const [, , IN, PROPS, OUT] = process.argv;
const A = m.read(IN);
const P = 'ACH_Typhoon\\data\\';
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };

// looks. PAINT samples one flat roof texel of the body texture (roof centre face, UV 0.513/0.606: green 40/41/36, tan
// 93/88/77), in camo1 so textureSources / hiddenSelections recolour it with the scheme; zbytek = damage of the body.
const PAINT = { tex: P + 'ACH_Typhoon_K53949_body_co.paa', mat: P + 'ACH_Typhoon_K53949_body.rvmat', sels: ['camo1', 'zbytek'], uv: [0.5131, 0.6056] };
const MET = { tex: '#(argb,8,8,3)color(0.16,0.16,0.15,1,co)', mat: P + 'ACH_Typhoon_K53949_metal.rvmat' };
const STEEL = { tex: '#(argb,8,8,3)color(0.24,0.23,0.21,1,co)', mat: P + 'ACH_Typhoon_K53949_metal.rvmat' };
const CAP = { tex: '#(argb,8,8,3)color(0.07,0.07,0.065,1,co)', mat: P + 'ACH_Typhoon_K53949_metal.rvmat' };
const uvOf = (look, k) => look.uv ? [look.uv[0] + ((k & 1) ? 0.003 : -0.003), look.uv[1] + ((k & 2) ? 0.003 : -0.003)] : [0, 0];

// ---------- ray caster over the own body/chassis faces of res 0 ----------
const R0 = A.lods.find(l => l.name === 'res 0');
const TRI = [];
for (const f of R0.faces) { if (!/K53949_(body|chassis)/i.test(f.tex)) continue;
  const p = Array.from({ length: f.n }, (_, k) => m.pt(R0, f.v[k][0])); for (let k = 1; k + 1 < f.n; k++) TRI.push([p[0], p[k], p[k + 1]]); }
function cast(o, d) { let best = Infinity;
  for (const [a, b, c] of TRI) { const e1 = sub(b, a), e2 = sub(c, a), pv = cross(d, e2), det = dot(e1, pv); if (Math.abs(det) < 1e-12) continue;
    const inv = 1 / det, tv = sub(o, a), u = dot(tv, pv) * inv; if (u < 0 || u > 1) continue; const qv = cross(tv, e1), v = dot(d, qv) * inv; if (v < 0 || u + v > 1) continue;
    const t = dot(e2, qv) * inv; if (t > 1e-4 && t < best) best = t; }
  return best; }
// outermost surface coordinate along an axis over a footprint: axis 0 (x, sign = side), 1 (y, down from above), 2 (z)
// q = 1: outermost hit (walls: nothing of the part may cut into a protrusion); q < 1: that quantile (roof plates: a
// single bolt or eye in the footprint must not lift the whole plate)
function surface(axis, sign, samples, q = 1) {
  const hits = [];
  for (const s of samples) { const o = s.slice(); o[axis] = sign * 6; const d = [0, 0, 0]; d[axis] = -sign;
    const t = cast(o, d); if (t !== Infinity) hits.push(sign * (o[axis] - sign * t)); }
  if (!hits.length) throw new Error('no surface under ' + JSON.stringify(samples[0]));
  hits.sort((a, b) => a - b);
  return sign * hits[Math.min(hits.length - 1, Math.floor((hits.length - 1) * q + 1e-9))];
}
const grid = (fix, a0, a1, b0, b1, n = 4) => { const out = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) out.push(fix(a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * j / n)); return out; };

// ---------- geometry builders (stored normal points INTO the part, like k53949_furnish.js) ----------
function convex(g, pts, polys, look) {
  const i0 = g.points.length; const cen = mul(pts.reduce(add, [0, 0, 0]), 1 / pts.length);
  for (const q of pts) g.points.push(q);
  for (let qd of polys) {
    const a = pts[qd[0]], b = pts[qd[1]], c = pts[qd[2]]; let cr = cross(sub(b, a), sub(c, a));
    const fc = mul(qd.map(i => pts[i]).reduce(add, [0, 0, 0]), 1 / qd.length);
    if (dot(cr, sub(cen, fc)) < 0) { qd = qd.slice().reverse(); cr = mul(cr, -1); }
    const nn = norm(cr);
    g.faces.push({ v: qd.map(i => i0 + i), uv: qd.map((_, k) => uvOf(look, k)), n: qd.map(() => nn), tex: look.tex, mat: look.mat, sels: look.sels });
  }
}
function obox(g, c, ax, half, look) { // oriented box: centre, 3 unit axes, half sizes
  const pts = []; for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1])
    pts.push(add(c, add(mul(ax[0], sx * half[0]), add(mul(ax[1], sy * half[1]), mul(ax[2], sz * half[2])))));
  convex(g, pts, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], look);
}
const AX = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
// tube swept along a polyline: smooth radial normals, flat caps
function sweep(g, pathPts, r, look, seg = 10) {
  seg = Math.max(seg, r < 0.012 ? 10 : r < 0.03 ? 16 : r < 0.05 ? 24 : 32); // 2026-12-04: round parts get sides by radius
  const n = pathPts.length; const T = pathPts.map((p, i) => norm(sub(pathPts[Math.min(n - 1, i + 1)], pathPts[Math.max(0, i - 1)])));
  let e1 = norm(cross(T[0], Math.abs(T[0][1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]));
  const rings = [];
  for (let i = 0; i < n; i++) {
    if (i) { e1 = sub(e1, mul(T[i], dot(e1, T[i]))); e1 = norm(e1); } // parallel transport
    const e2 = cross(T[i], e1); const ring = [];
    for (let k = 0; k < seg; k++) { const t = 2 * Math.PI * k / seg; const rad = add(mul(e1, Math.cos(t)), mul(e2, Math.sin(t))); ring.push({ p: add(pathPts[i], mul(rad, r)), rad }); }
    rings.push(ring);
  }
  const i0 = g.points.length; rings.forEach(rg => rg.forEach(v => g.points.push(v.p)));
  const id = (i, k) => i0 + i * seg + (k % seg);
  for (let i = 0; i + 1 < n; i++) for (let k = 0; k < seg; k++) {
    let q = [id(i, k), id(i, k + 1), id(i + 1, k + 1), id(i + 1, k)]; let rads = [rings[i][k].rad, rings[i][(k + 1) % seg].rad, rings[i + 1][(k + 1) % seg].rad, rings[i + 1][k].rad];
    const P3 = q.map(j => g.points[j - 0 - 0]); const cr = cross(sub(P3[1], P3[0]), sub(P3[2], P3[0]));
    const out = rads.reduce(add, [0, 0, 0]);
    if (dot(cr, out) > 0) { q = q.slice().reverse(); rads = rads.slice().reverse(); } // cross must point inward
    g.faces.push({ v: q, uv: q.map((_, j) => uvOf(look, j)), n: rads.map(x => mul(x, -1)), tex: look.tex, mat: look.mat, sels: look.sels });
  }
  for (const [i, inward] of [[0, T[0]], [n - 1, mul(T[n - 1], -1)]]) {
    let q = Array.from({ length: seg }, (_, k) => id(i, k)); const P3 = q.slice(0, 3).map(j => g.points[j]);
    if (dot(cross(sub(P3[1], P3[0]), sub(P3[2], P3[0])), inward) < 0) q = q.reverse();
    const nn = norm(inward);
    for (let k = 1; k + 1 < seg; k++) { const t3 = [q[0], q[k], q[k + 1]]; g.faces.push({ v: t3, uv: t3.map((_, j) => uvOf(look, j)), n: t3.map(() => nn), tex: look.tex, mat: look.mat, sels: look.sels }); }
  }
}
const geo = () => ({ points: [], faces: [], pointSels: {} });

// ---------- props (LOD 0 of the Dep3d copies), placed by a 3x3 rotation + offset ----------
function prop(file, R, T) {
  const M = m.read(path.join(PROPS, file + '.p3d')); const L0 = M.lods[0];
  L0.tags = L0.tags.filter(t => t.name !== '#SharpEdges#');
  const area = (f) => { const p = [0, 1, 2].map(k => m.pt(L0, f.v[k][0])); return Math.hypot(...cross(sub(p[1], p[0]), sub(p[2], p[0]))); };
  const C = m.copyLod(L0, (i) => !!L0.faces[i].tex && area(L0.faces[i]) > 1e-8);
  C.tags = C.tags.filter(t => t.name.startsWith('#') && t.name !== '#Mass#');
  const rot = (v) => [0, 1, 2].map(r => R[r][0] * v[0] + R[r][1] * v[1] + R[r][2] * v[2]);
  for (let i = 0; i < C.points.length / 3; i++) { const q = add(rot([C.points[i * 3], C.points[i * 3 + 1], C.points[i * 3 + 2]]), T); C.points.set(q, i * 3); }
  for (let i = 0; i < C.normals.length / 3; i++) C.normals.set(rot([C.normals[i * 3], C.normals[i * 3 + 1], C.normals[i * 3 + 2]]), i * 3);
  return { file, C };
}
const det3 = (R) => R[0][0] * (R[1][1] * R[2][2] - R[1][2] * R[2][1]) - R[0][1] * (R[1][0] * R[2][2] - R[1][2] * R[2][0]) + R[0][2] * (R[1][0] * R[2][1] - R[1][1] * R[2][0]);
const I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];

const log = [];
const parts = { hi: geo(), mid: geo() }; // hi: res 0-1 only; mid: res 0-2
const props = { hi: [], mid: [] };
const memory = geo(); const shadowBoxes = [], shadowTubes = [];

// 1. antennas: base on the roof at the rear corners
for (const s of [1, -1]) {
  const x = 0.92 * s, z = 2.55; const y = surface(1, 1, grid((a, b) => [a, 0, b], x - 0.05, x + 0.05, z - 0.05, z + 0.05, 2), 0.7);
  props.mid.push(prop('rhs_tigr_antena', I3, [x, y, z])); log.push(`antenna x${x} roof ${y.toFixed(3)}`);
}

// 2. 902V blocks: base plate on the roof, cradle, 3 tubes 35 deg up fanned 12/27/42 deg outward; caps on the muzzles
const EL = 35 * Math.PI / 180, TUBE_L = 0.30, TUBE_R = 0.048;
const muzzles = [];
for (const s of [1, -1]) {
  const bx = 0.80 * s, bz = -0.78;
  const y = surface(1, 1, grid((a, b) => [a, 0, b], bx - 0.19, bx + 0.19, bz - 0.12, bz + 0.12, 4), 0.7);
  obox(parts.mid, [bx, y + 0.012, bz], AX, [0.19, 0.012, 0.12], PAINT);              // base plate
  obox(parts.mid, [bx, y + 0.06, bz + 0.07], AX, [0.17, 0.036, 0.035], PAINT);       // cradle (rear)
  const blockLo = [bx - 0.21, y, bz - 0.30], blockHi = [bx + 0.21, y + 0.27, bz + 0.12];
  [12, 27, 42].forEach((azDeg, k) => {
    const az = azDeg * Math.PI / 180; const d = [s * Math.sin(az) * Math.cos(EL), Math.sin(EL), -Math.cos(az) * Math.cos(EL)];
    const base = [bx + s * (k - 1) * 0.115, y + 0.085, bz + 0.07];
    const tip = add(base, mul(d, TUBE_L));
    sweep(parts.mid, [base, tip], TUBE_R, PAINT, 12);
    sweep(parts.mid, [add(tip, mul(d, -0.004)), add(tip, mul(d, 0.012))], TUBE_R + 0.004, CAP, 12); // smoke cap
    obox(parts.mid, add(base, [0, -0.045, 0.01]), AX, [0.03, 0.045, 0.03], PAINT);    // stand under the breech
    muzzles.push({ s, k, p: add(tip, mul(d, 0.03)), d });
    // v18: one prism per tube, 8 mm inside it. v17 had a box around the whole fan: it cast box-shaped shadows onto the
    // roof where there is only air between the tubes.
    shadowTubes.push([add(base, mul(d, 0.008)), add(tip, mul(d, -0.008)), TUBE_R - 0.008]);
  });
  log.push(`902V x${bx} roof ${y.toFixed(3)}`);
}
// memory: smoke1..6 alternate left/right, outer tube last
const order = []; for (const k of [0, 1, 2]) for (const s of [1, -1]) order.push(muzzles.find(q => q.s === s && q.k === k));
order.forEach((q, i) => {
  const j = memory.points.length; memory.points.push(q.p, add(q.p, q.d));
  memory.pointSels[`smoke${i + 1}`] = [j]; memory.pointSels[`smoke${i + 1}_dir`] = [j + 1];
});

// 3. tools. Shovel on the left rear wall: model x (width) -> up, y (thickness) -> out (+x), z -> z. R = (x,y,z) -> (y,-x,z)
{
  const yc = 1.92, zc = 1.96;
  const xw = surface(0, 1, grid((a, b) => [0, a, b], yc - 0.14, yc + 0.14, zc - 0.5, zc + 0.53, 6));
  const R = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]]; if (det3(R) !== 1) throw new Error('shovel R');
  props.hi.push(prop('Shovel_F', R, [xw + 0.032 + 0.004, yc, zc]));
  for (const z of [zc - 0.36, zc + 0.30]) obox(parts.hi, [xw + 0.035, yc, z], AX, [0.035, 0.03, 0.015], PAINT);
  log.push(`shovel wall x ${xw.toFixed(3)}`);
}
// Axe on the right rear wall: model x (length) -> z, y (thickness) -> out (-x), z (blade width) -> down. R = (x,y,z) -> (-y,-z,x)
{
  const yc = 1.97, zc = 1.95; // top 2.09: under the rear side window
  const xw = -surface(0, -1, grid((a, b) => [0, a, b], yc - 0.12, yc + 0.12, zc - 0.43, zc + 0.6, 6)); // |x| of the wall
  const R = [[0, -1, 0], [0, 0, -1], [1, 0, 0]]; if (det3(R) !== 1) throw new Error('axe R');
  props.hi.push(prop('Axe_F', R, [-(xw + 0.002 + 0.004), yc, zc]));
  for (const z of [zc - 0.05, zc + 0.42]) obox(parts.hi, [-(xw + 0.03), yc + 0.005, z], AX, [0.03, 0.03, 0.015], PAINT);
  // crowbar under it: 1.1 m bar, flat claw bent 25 deg at the rear end
  const yb = 1.785, xb = -surface(0, -1, grid((a, b) => [0, a, b], yb - 0.02, yb + 0.02, 1.35, 2.5, 6)), x0 = -(xb + 0.018);
  const a = [x0, yb, 1.40], b = [x0, yb, 2.40], c = [x0 - 0.035, yb, 2.40 + 0.075];
  sweep(parts.hi, [a, b], 0.014, MET, 8); sweep(parts.hi, [b, c], 0.012, MET, 8);
  for (const z of [1.62, 2.22]) obox(parts.hi, [-(xb + 0.02), yb, z], AX, [0.02, 0.025, 0.015], PAINT);
  log.push(`axe + crowbar wall x ${(-xw).toFixed(3)}`);
}

// 4. jerrycans on the rear wall, left and right of the stair recess, in paint holders (shelf, posts, strap)
for (const s of [1, -1]) {
  const cx = 0.86 * s, yb = 1.70; const cxm = -0.054; // can model: x -0.249..0.140 (spout side), y -0.184..0.365, z -0.067..0.097
  const zw = surface(2, 1, grid((a, b) => [a, b, 0], cx - 0.2, cx + 0.2, yb, yb + 0.55, 4));
  const z0 = zw + 0.004;                                  // can back
  props.mid.push(prop('CanisterFuel_F', I3, [cx - cxm, yb + 0.184, z0 + 0.067]));
  const zf = z0 + 0.164;                                  // can front
  obox(parts.mid, [cx, yb - 0.008, z0 + 0.09], AX, [0.215, 0.008, 0.095], PAINT);          // shelf
  for (const e of [-1, 1]) obox(parts.mid, [cx + e * 0.215, yb + 0.25, z0 + 0.09], AX, [0.008, 0.26, 0.095], PAINT); // posts
  obox(parts.mid, [cx, yb + 0.33, zf + 0.004], AX, [0.223, 0.018, 0.004], PAINT);         // strap
  shadowBoxes.push([[cx - 0.17, yb + 0.01, z0 + 0.01], [cx + 0.17, yb + 0.5, zf - 0.01]]);
  log.push(`jerrycan x${cx} rear wall z ${zw.toFixed(3)}`);
}

// 5. tow cable on the roof, right side: doubled cable (two strands 12 cm apart, round ends), following the roof
{
  const xc = -0.68, hw = 0.06, z0 = 0.85, z1 = 2.25, r = 0.012; const pts = [];
  for (let z = z0; z <= z1 + 1e-6; z += 0.05) pts.push([xc + hw, z]);
  for (let k = 1; k < 8; k++) { const t = Math.PI * k / 8; pts.push([xc + hw * Math.cos(t), z1 + hw * Math.sin(t)]); }
  for (let z = z1; z >= z0 - 1e-6; z -= 0.05) pts.push([xc - hw, z]);
  for (let k = 1; k < 8; k++) { const t = Math.PI + Math.PI * k / 8; pts.push([xc + hw * Math.cos(t), z0 + hw * Math.sin(t)]); }
  pts.push(pts[0]);
  const path3 = pts.map(([x, z]) => [x, surface(1, 1, [[x, 0, z]]) + r + 0.002, z]);
  sweep(parts.hi, path3, r, STEEL, 8);
  for (const z of [1.0, 1.55, 2.1]) { const y = surface(1, 1, grid((a, b) => [a, 0, b], xc - 0.1, xc + 0.1, z - 0.02, z + 0.02, 2));
    obox(parts.hi, [xc, y + 0.018, z], AX, [0.1, 0.018, 0.018], PAINT); }
  log.push(`tow cable ${path3.length} points`);
}

// 6. shackles: lug on the bumper face, pin across, bow hanging out-and-down
function shackle(g, p, out) {
  obox(g, add(p, mul(out, 0.035)), AX, [0.0125, 0.03, 0.035], PAINT);                      // lug
  const pc = add(p, mul(out, 0.05));
  sweep(g, [add(pc, [-0.055, 0, 0]), add(pc, [0.055, 0, 0])], 0.011, MET, 8);               // pin
  const dd = norm(add(mul(out, 0.6), [0, -0.8, 0])); const path3 = [];
  for (let i = 0; i <= 4; i++) path3.push(add(pc, add([-0.04, 0, 0], mul(dd, 0.05 * i / 4))));
  const c = add(pc, mul(dd, 0.05));
  for (let k = 1; k < 10; k++) { const t = Math.PI - Math.PI * k / 10; path3.push(add(c, add([0.04 * Math.cos(t), 0, 0], mul(dd, 0.04 * Math.sin(t))))); }
  for (let i = 4; i >= 0; i--) path3.push(add(pc, add([0.04, 0, 0], mul(dd, 0.05 * i / 4))));
  sweep(g, path3, 0.011, MET, 8);
}
for (const [zs, xs] of [[-1, 0.55], [1, 0.85]]) for (const s of [1, -1]) {
  const x = xs * s; const hits = [];
  for (let y = 0.70; y <= 1.20 + 1e-6; y += 0.01) { const t = cast([x, y, zs * 6], [0, 0, -zs]); if (t !== Infinity) hits.push([y, zs * 6 - zs * t]); }
  if (!hits.length) throw new Error('no bumper at x ' + x);
  // middle of the band where the bumper face is outermost (within 1 cm)
  const zo = Math.max(...hits.map(h => zs * h[1])); const band = hits.filter(h => zs * h[1] > zo - 0.01).map(h => h[0]);
  const y = band[Math.floor(band.length / 2)]; const t = cast([x, y, zs * 6], [0, 0, -zs]); const z = zs * 6 - zs * t;
  shackle(parts.hi, [x, y, z], [0, 0, zs]); log.push(`shackle ${zs < 0 ? 'front' : 'rear'} x${x} y ${y.toFixed(2)} z ${z.toFixed(3)}`);
}

// ---------- write into the LODs ----------
function shadowConvex(L, v, polys) { // closed convex piece, triangles; winding like the existing pieces of this LOD
  const g = geo(); const c = mul(v.reduce(add, [0, 0, 0]), 1 / v.length);
  g.points.push(...v);
  for (const q of polys) for (let k = 1; k + 1 < q.length; k++) {
    let tri = [q[0], q[k], q[k + 1]]; const cr = cross(sub(v[tri[1]], v[tri[0]]), sub(v[tri[2]], v[tri[0]])); const fc = mul(add(add(v[tri[0]], v[tri[1]]), v[tri[2]]), 1 / 3);
    if ((dot(cr, sub(c, fc)) > 0) !== SHADOW_INWARD) tri = [tri[0], tri[2], tri[1]];
    g.faces.push({ v: tri, n: tri.map(() => [0, 1, 0]), tex: '', mat: '' });
  }
  m.appendGeometry(L, g);
}
function shadowBox(L, lo, hi) {
  const v = []; for (const x of [lo[0], hi[0]]) for (const y of [lo[1], hi[1]]) for (const z of [lo[2], hi[2]]) v.push([x, y, z]);
  shadowConvex(L, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]);
}
function shadowPrism(L, a, b, r, seg = 8) {
  const d = norm(sub(b, a)); const e1 = norm(cross(d, Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), e2 = cross(d, e1); const v = [];
  for (const end of [a, b]) for (let i = 0; i < seg; i++) { const t = 2 * Math.PI * i / seg; v.push(add(end, add(mul(e1, r * Math.cos(t)), mul(e2, r * Math.sin(t))))); }
  const polys = [Array.from({ length: seg }, (_, i) => i), Array.from({ length: seg }, (_, i) => seg + i)];
  for (let i = 0; i < seg; i++) polys.push([i, (i + 1) % seg, seg + (i + 1) % seg, seg + i]);
  shadowConvex(L, v, polys);
}
// orientation of the existing shadow pieces: cross of a face vs. the direction to its piece's centre
const S = A.lods.find(l => l.name === 'Shadow 10000');
const SHADOW_INWARD = (() => { // first 12 faces of the LOD belong to the first piece (k53949_build adds piece by piece)
  const nP = S.points.length / 3; const par = [...Array(nP).keys()]; const find = (x) => { while (par[x] !== x) x = par[x] = par[par[x]]; return x; };
  for (const f of S.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[b] = a; }
  const r0 = find(S.faces[0].v[0][0]); const pts = []; for (let i = 0; i < nP; i++) if (find(i) === r0) pts.push(m.pt(S, i));
  const c = mul(pts.reduce(add, [0, 0, 0]), 1 / pts.length); let inw = 0;
  for (const f of S.faces) { if (find(f.v[0][0]) !== r0) continue; const p = [0, 1, 2].map(k => m.pt(S, f.v[k][0]));
    inw += Math.sign(dot(cross(sub(p[1], p[0]), sub(p[2], p[0])), sub(c, p[0]))); }
  return inw > 0;
})();
for (const L of A.lods) {
  const msg = [];
  if (/^res [01]$/.test(L.name)) { for (const g of [parts.hi, parts.mid]) if (g.faces.length) m.appendGeometry(L, JSON.parse(JSON.stringify(g)));
    for (const p of [...props.hi, ...props.mid]) m.mergeInto(L, p.C); msg.push(`parts ${parts.hi.faces.length + parts.mid.faces.length} faces, props ${props.hi.length + props.mid.length}`); }
  if (L.name === 'res 2') { m.appendGeometry(L, JSON.parse(JSON.stringify(parts.mid))); for (const p of props.mid) m.mergeInto(L, p.C); msg.push(`parts ${parts.mid.faces.length} faces, props ${props.mid.length}`); }
  if (L.name === 'Memory') { m.appendGeometry(L, memory); msg.push(`smoke1..6 (+_dir): ${memory.points.length} points`); }
  if (L.name === 'Shadow 10000') { for (const [lo, hi] of shadowBoxes) shadowBox(L, lo, hi); for (const [a, b, r] of shadowTubes) shadowPrism(L, a, b, r);
    msg.push(`${shadowBoxes.length} boxes + ${shadowTubes.length} tube prisms (pieces ${SHADOW_INWARD ? 'inward' : 'outward'} wound)`); }
  if (msg.length) console.log(L.name.padEnd(13), msg.join('; '), `-> ${L.faces.length} faces`);
}
console.log(log.join('\n'));
m.write(A, OUT);
console.log('written', OUT);
