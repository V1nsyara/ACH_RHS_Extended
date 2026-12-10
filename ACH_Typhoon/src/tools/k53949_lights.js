// KamAZ-53949: headlights and cabin lights (2026-11-15, user: "no headlights" + "interior white through the glass").
//  - Headlights: the K4386 Reflectors (inherited) need lit faces in the reflector selections "l svetlo" / "p svetlo"
//    (the engine shows them only while the light is on). The FBX has no such faces -> per lamp an emissive disc just in
//    front of the lens (4 lamps: big round lamp + small round lamp per side), headlight_emit.rvmat like the K4386.
//    Visual LODs res 0..4 and the view LODs. Memory "L/P svetlo" go 4 cm in front of the lamp rim (they were 1 cm).
//  - Cabin lights: the inherited reflectors "cabin" / "cargo_light_1" (blue, dayLight=1, hard limit 1.5 m) burnt
//    whenever the lights were on, because the K53949 had no "cabin_light" bone to hide them (K4386: model.cfg
//    cabinlights_hide, initPhase 1 = off, RHS "Toggle cabin lights" action). New Memory selection "cabinlights" holds
//    both lights and their direction points -> model_k53949.cfg bone + hide animation, config action.
// usage: node k53949_lights.js <in.p3d> <out.p3d>
'use strict';
const m = require('./mlod_edit.js');
const [, , IN, OUT] = process.argv;
const D = 'ACH_Typhoon\\data\\';
const LIT = { tex: '#(argb,8,8,3)color(1,0.96,0.86,1,co)', mat: D + 'headlight_emit.rvmat' };
// lamp centres (x, y) and disc radius, measured on res 0 (circle fits of the lamp rims, 2026-11-15)
// probe = radius searched for the front of the lamp: big lamps = the recessed lens inside the rim, small lamps = the
// whole (slightly tilted) cap, otherwise its edge stands in front of the disc
// v14 (2026-11-16, user: "the lenses still stick out"): the discs were flat at the most forward point within the probe
// radius -> R small sat 3.4 cm in front of its cap (the probe caught the rim), the big ones 1.5 cm in front of the domed
// lens. Now each disc vertex sits GAP in front of the lamp's own surface (ray along Z, most forward hit within +-NB
// radially, so the disc never dips behind a step), r = inside the rim / cap edge (profiles 2026-11-16: big lens+ring
// to r 0.09, rim front there; small cap to r 0.052, the tilted housing from 0.055).
const LAMPS = [
  { sel: 'l svetlo', c: [1.09, 1.435], r: 0.088, rim: 0.095 },   // left big
  { sel: 'l svetlo', c: [0.88, 1.39], r: 0.05, rim: 0.06 },      // left small
  { sel: 'p svetlo', c: [-1.03, 1.435], r: 0.088, rim: 0.095 },  // right big
  { sel: 'p svetlo', c: [-0.81, 1.39], r: 0.05, rim: 0.06 },     // right small
];
const GAP = 0.002, NB = 0.004;
const GRID = (n) => /^res [34]$/.test(n) ? [12, 2] : [24, 6]; // [segments, rings]; coarse in the far LODs
const VISUAL = /^res [0-4]$|^View (Pilot|Cargo)$/;

const A = m.read(IN);
const lod = (n) => { const L = A.lods.find(l => l.name === n); if (!L) throw new Error('no LOD ' + n); return L; };
// the lamp's own front surface: forward-facing triangles (visible side towards -Z) near the lamp axis
function lampTris(L, lamp) {
  const T = [];
  for (const f of L.faces) {
    const p = Array.from({ length: f.n }, (_, k) => m.pt(L, f.v[k][0]));
    if (p.some(q => q[2] < -3.1 || q[2] > -2.6)) continue;
    if (Math.min(...p.map(q => Math.hypot(q[0] - lamp.c[0], q[1] - lamp.c[1]))) > lamp.r + 0.03) continue;
    for (const t of (f.n === 4 ? [[0, 1, 2], [0, 2, 3]] : [[0, 1, 2]])) {
      const [a, b, c] = t.map(i => p[i]);
      const cz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); // stored normal z; visible = -cz
      const cr = Math.hypot((b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]), (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]), cz);
      if (cr < 1e-12 || cz / cr < 0.2) continue; // visible side not towards the front
      T.push([a, b, c]);
    }
  }
  return T;
}
// most forward hit of a ray along Z at (x, y)
function hitZ(T, x, y) {
  let z = Infinity;
  for (const [a, b, c] of T) {
    const d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]); if (Math.abs(d) < 1e-14) continue;
    const w0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d;
    const w1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d;
    const w2 = 1 - w0 - w1; if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
    z = Math.min(z, w0 * a[2] + w1 * b[2] + w2 * c[2]);
  }
  return z;
}
// disc vertex height: most forward lamp surface within +-NB radially (clamped to the disc), minus GAP
function surfZ(T, lamp, r, a, fb) {
  let z = Infinity;
  for (const dr of [-NB, -NB / 2, 0, NB / 2, NB]) for (const da of [-0.06, 0, 0.06]) {
    const rr = Math.min(lamp.r, Math.max(0, r + dr)), aa = a + da;
    z = Math.min(z, hitZ(T, lamp.c[0] + rr * Math.cos(aa), lamp.c[1] + rr * Math.sin(aa)));
  }
  return (isFinite(z) && Math.abs(z - fb) < 0.03 ? z : fb) - GAP;
}
const R0 = lod('res 0');
const z0 = LAMPS.map(l => hitZ(lampTris(R0, l), l.c[0], l.c[1]));
console.log('lamp centre z (res 0):', z0.map(z => z.toFixed(3)).join(', '));
if (z0.some(z => !isFinite(z))) throw new Error('lamp surface not found in res 0');

for (const L of A.lods) {
  if (!VISUAL.test(L.name)) continue;
  if (L.tags.some(t => t.name === 'l svetlo')) throw new Error(L.name + ' already has l svetlo (run on the k53949_interior.js output)');
  const g = { points: [], faces: [] };
  const info = [];
  const [SEG, RINGS] = GRID(L.name);
  LAMPS.forEach((lamp, k) => {
    const T = lampTris(L, lamp);
    // polar grid: centre + RINGS rings of SEG points
    const base = g.points.length; let zmin = Infinity, zmax = -Infinity;
    const P = (r, a) => { const z = surfZ(T, lamp, r, a, z0[k]); zmin = Math.min(zmin, z); zmax = Math.max(zmax, z); return [lamp.c[0] + r * Math.cos(a), lamp.c[1] + r * Math.sin(a), z]; };
    g.points.push(P(0, 0));
    for (let i = 1; i <= RINGS; i++) for (let s = 0; s < SEG; s++) g.points.push(P(lamp.r * i / RINGS, 2 * Math.PI * s / SEG));
    const id = (i, s) => i === 0 ? base : base + 1 + (i - 1) * SEG + (s % SEG);
    const uv = (i) => { const p = g.points[i]; return [0.5 + (p[0] - lamp.c[0]) / (2 * lamp.r), 0.5 - (p[1] - lamp.c[1]) / (2 * lamp.r)]; };
    // seen from the front (-Z): stored normal = cross(p1-p0, p2-p0) must point +Z (inward), the convention of the whole model
    const tri = (v) => {
      const Q = v.map(i => g.points[i]);
      const cz = (Q[1][0] - Q[0][0]) * (Q[2][1] - Q[0][1]) - (Q[1][1] - Q[0][1]) * (Q[2][0] - Q[0][0]);
      const vv = cz > 0 ? v : [v[0], v[2], v[1]];
      g.faces.push({ v: vv, uv: vv.map(uv), n: vv.map(() => [0, 0, 1]), tex: LIT.tex, mat: LIT.mat, sels: [lamp.sel] });
    };
    for (let s = 0; s < SEG; s++) tri([id(0, 0), id(1, s), id(1, s + 1)]);
    for (let i = 1; i < RINGS; i++) for (let s = 0; s < SEG; s++) { tri([id(i, s), id(i + 1, s), id(i + 1, s + 1)]); tri([id(i, s), id(i + 1, s + 1), id(i, s + 1)]); }
    info.push(`${zmin.toFixed(3)}..${zmax.toFixed(3)}(${T.length}t)`);
  });
  m.appendGeometry(L, g);
  console.log(L.name.padEnd(11), `+${g.faces.length} lit faces, discs z ${info.join(' ')}`);
}

// Memory: light points in front of the rims; cabin_light selection = bone hiding both interior lights
{
  const L = lod('Memory'); const nP = L.points.length / 3;
  const sel = (n) => { const t = L.tags.find(x => x.name === n); if (!t) throw new Error('Memory has no ' + n); const p = []; for (let i = 0; i < nP; i++) if (t.data[i]) p.push(i); return p; };
  const R0 = lod('res 0');
  const rimZ = (l) => { let z = Infinity;
    for (let i = 0; i < R0.points.length / 3; i++) { const [x, y, pz] = m.pt(R0, i); if (pz > -3.1 && pz < -2.6 && Math.hypot(x - l.c[0], y - l.c[1]) < l.rim + 0.01) z = Math.min(z, pz); }
    return z; };
  for (const [s, e, lamp] of [['L svetlo', 'konec L svetla', LAMPS[0]], ['P svetlo', 'konec P svetla', LAMPS[2]]]) {
    const [i] = sel(s), [j] = sel(e);
    const old = m.pt(L, i), dir = m.pt(L, j).map((v, k) => v - old[k]);
    const p = [lamp.c[0], lamp.c[1], rimZ(lamp) - 0.04];
    for (let k = 0; k < 3; k++) { L.points[i * 3 + k] = p[k]; L.points[j * 3 + k] = p[k] + dir[k]; }
    console.log(`Memory ${s} -> ${p.map(v => v.toFixed(3)).join(',')}`);
  }
  const cab = [...sel('cabin_light'), ...sel('cabin_light_dir'), ...sel('cargo_light_1'), ...sel('cargo_light_1_dir')];
  m.setSelectionPoints(L, 'cabinlights', cab); // bone; the reflector positions keep their single-point selections
  console.log('Memory cabinlights bone:', cab.length, 'points');
}
// HitPoints: the light hit points follow the memory points
{
  const H = lod('HitPoints'), M = lod('Memory'); const nP = H.points.length / 3;
  for (const [s, ms] of [['l svetlo', 'L svetlo'], ['p svetlo', 'P svetlo']]) {
    const t = H.tags.find(x => x.name === s), mt = M.tags.find(x => x.name === ms);
    const mi = [...mt.data.subarray(0, M.points.length / 3)].findIndex(v => v);
    for (let i = 0; i < nP; i++) if (t.data[i]) for (let k = 0; k < 3; k++) H.points[i * 3 + k] = M.points[mi * 3 + k];
  }
}
m.write(A, OUT);
console.log('written', OUT);
