// KamAZ-53949: driver's cab from the K4386 (user's decision 2026-11-13: "cab + repaint", detailed only in the view LODs
// like the K4386; outside the own simplified interior stays).
//   The K4386 cab kit = its View Pilot faces with the vanilla interior textures (Tempest dashboard/steering wheel,
//   Ifrit board + seats, Strider details) and the MFD with needles. Not taken: troop compartment (Marid adds,
//   selection hull_hit), turret controls / turret needle (the K4386 is unarmed, those are BM-30-D leftovers),
//   K4386 body faces (walls), mirrors / r2t screens (r2t 5 becomes a black screen: no RenderTargets here).
//   Placement: shifted by D, so the kit floor lies on the K-53949 cab floor (0.89 -> 1.12) and its dashboard top on
//   the windscreen bottom (1.77 -> 2.00 vs 1.97); both cabs have the same proportions (floor/screen/roof 0.88/1.36 m).
//   Driver and commander proxies move with the kit (same place relative to seat, wheel, pedals as in the K4386).
// LODs:
//   View Pilot / View Cargo: own dashboard, steering wheel, pedals, front seats removed (islands inside the cab box),
//                            the whole kit added.
//   res 0 (v4):              like the view LODs (whole cab + troop seats): the 3rd-person camera shows res 0.
//   res 1:                   own front seats + steering wheel replaced by the kit seats + steering wheel;
//                            own troop seats replaced by the K4386 Marid seats (v3).
//   res 2:                   own troop seats removed (v3); res 3..4 have no interior. Proxies move in every LOD.
//   Memory:                  axes of the steering wheel and the MFD needles (drivewheel_axis, mfd_driver_*_axis).
// usage: node k53949_interior.js <in.p3d> <ACH_Typhoon_K4386.p3d (MLOD)> <out.p3d>
'use strict';
const m = require('./mlod_edit.js');
const [, , IN, K43, OUT] = process.argv;
const D = [0, 0.23, 0.77];
const KIT_TEX = /truck_03_int|truck_03_alpha|mrap_02_int|mrap_03_|k4386_mfd_co|r2t\(rendertarget5|color\(0,0,0,1\.0,co\)/i;
const DROP_SEL = ['turret_control_x', 'turret_control_y', 'mfd_driver_main_gun', 'mfd_dmg_tur_turret', 'hull_hit'];
const KEEP_SEL = ['drivewheel', 'mfd_driver_hide', 'mfd_driver_fuel', 'mfd_driver_speed', 'mfd_driver_water', 'mfd_driver_rpm',
  'mfd_driver_hull_dir', 'mfd_dmg_engine', 'mfd_dmg_fuel', 'mfd_dmg_wheels'];
const MEM_SEL = ['drivewheel_axis', 'mfd_driver_speed_axis', 'mfd_driver_rpm_axis', 'mfd_driver_water_axis', 'mfd_driver_fuel_axis',
  'mfd_driver_hull_dir_axis'];
const PROXIES = { driver: 'hemtt\\driver.001', codriver: 'passenger_low01\\cargo01.001' };
// v3 (2026-11-14, user: "interior is empty" -> "K4386 seats 3+3, detailed only in the view LODs"):
// troop compartment = the 6 Marid seats of the K4386 (apc_tracked_02_int_adds), 3 along each side facing each other.
// Shift: K4386 troop floor 0.88 -> K-53949 1.19; row centred in the compartment (behind the cab seats .. rear door).
// The own 6 troop seats go (views and res 0/1: the passengers sit on the new seats everywhere they are visible), and the
// cargo proxies 2..7 are replaced by the K4386 ones (positions + poses).
// v9: y 0.23 (was 0.31): the real floor is 1.11 under the whole interior; "1.19" were the bottoms of the own seats that
// this script removes -> the Marid seats hung 8 cm above the floor
const DT = [0, 0.23, 1.0];
const TROOP_TEX = /apc_tracked_02_int_adds/i;
// v5 (2026-11-14, in-game test of v4):
//  - "dashboard empty, monitors in the air": the K4386 dashboard housing / centre console / commander's shelf are K4386
//    body-textured faces -> taken too, in selection camo2 (config: K4386 body textures of the same scheme);
//  - "white seat edging / interior white through the glass": the vanilla _vp rvmats glow (emmisive 0.25 / 0.1, made for
//    dark cabs) -> own copies without glow (data/ACH_Typhoon_K53949_int_*.rvmat, k53949_data.js), Ifrit seats darker;
//  - "driver sits too close": driver seat + proxy 6 cm back and 3 cm down.
// v6: z up to -1.0 (was -0.65): the K4386 cab floor plate (x +-0.78, up to z -0.69) became a 0.3 m step between the seats
const DASH_LO = [-1.15, 0.85, -2.24], DASH_HI = [1.11, 1.85, -1.0];
const MAT_REMAP = {
  'mrap_02_int_base_vp.rvmat': 'ACH_Typhoon_K53949_int_mrap02_base.rvmat', 'mrap_02_int_board_vp.rvmat': 'ACH_Typhoon_K53949_int_mrap02_board.rvmat',
  'mrap_03_det_int_vp.rvmat': 'ACH_Typhoon_K53949_int_mrap03_det.rvmat', 'mrap_03_int_vp.rvmat': 'ACH_Typhoon_K53949_int_mrap03.rvmat' };
const DADJ = [0, -0.11, 0.06]; // v6: driver was still higher than the wheel (hands above the rim) -> 8 cm lower
// v6: troop rows 0.25 m further apart (each toward its wall): the K-53949 compartment walls are at |x| ~1.17, the
// Marid seat backs were at 0.84 -> knees of the facing passengers met in the aisle
const TROOP_OUT = 0.25;
const BS = String.fromCharCode(92);
function remapMats(L) { let n = 0; for (const f of L.faces) { const b = f.mat.split(BS).pop().toLowerCase(); if (MAT_REMAP[b]) { f.mat = 'ACH_Typhoon' + BS + 'data' + BS + MAT_REMAP[b]; n++; } } return n; }

const A = m.read(IN), K = m.read(K43);
const lod = (M, n) => { const L = M.lods.find(l => l.name === n); if (!L) throw new Error('no LOD ' + n); return L; };
const centroid = (L, f) => { const c = [0, 0, 0]; for (let k = 0; k < f.n; k++) { const p = m.pt(L, f.v[k][0]); for (let j = 0; j < 3; j++) c[j] += p[j] / f.n; } return c; };
const inside = (s, lo, hi) => [0, 1, 2].every(j => s.mn[j] >= lo[j] && s.mx[j] <= hi[j]);
const selPts = (L, name) => { const t = L.tags.find(x => x.name === name); return t ? t.data.subarray(0, L.points.length / 3) : null; };

// ---------- kit ----------
const VP43 = lod(K, 'View Pilot');
const drop = DROP_SEL.map(n => selPts(VP43, n)).filter(Boolean);
const kit = m.copyLod(VP43, (i) => {
  const f = VP43.faces[i]; if (!KIT_TEX.test(f.tex)) return false;
  for (const d of drop) { let all = true; for (let k = 0; k < f.n; k++) if (!d[f.v[k][0]]) { all = false; break; } if (all) return false; }
  return true;
});
kit.tags = kit.tags.filter(t => t.name.startsWith('#') ? t.name !== '#Mass#' : KEEP_SEL.includes(t.name));
for (let i = 0; i < kit.points.length / 3; i++) for (let j = 0; j < 3; j++) kit.points[i * 3 + j] += D[j];
for (const f of kit.faces) if (/r2t\(/i.test(f.tex)) f.tex = '#(argb,8,8,3)color(0,0,0,1,co)';
console.log('kit materials remapped (no glow):', remapMats(kit));
// driver seat (Ifrit seat islands on the driver side) back/down with the driver proxy
{
  const mv = new Set();
  kit.faces.forEach(f => { if (!/mrap_02_int_base/i.test(f.tex)) return; const c = centroid(kit, f);
    if (c[0] > 0.33 && c[0] < 0.95 && c[2] > -1.76 + D[2] && c[2] < -0.99 + D[2] && c[1] < 2.2 + D[1]) for (let k = 0; k < f.n; k++) mv.add(f.v[k][0]); });
  for (const i of mv) for (let j = 0; j < 3; j++) kit.points[i * 3 + j] += DADJ[j];
  console.log('driver seat points moved', mv.size);
}
// dashboard housing (K4386 body faces) -> camo2
{
  const src = m.copyLod(VP43, (i) => /k4386_body/i.test(VP43.faces[i].tex));
  const keep = new Uint8Array(src.faces.length); let ni = 0;
  for (const s of islands(src)) if (inside(s, DASH_LO, DASH_HI) && Math.abs(s.c[0]) <= 1.06) { ni++; for (const fi of s.faces) keep[fi] = 1; }
  const dash = m.copyLod(src, (i) => keep[i] === 1);
  dash.tags = dash.tags.filter(t => t.name.startsWith('#') && t.name !== '#Mass#');
  const nP = dash.points.length / 3, nF = dash.faces.length;
  dash.tags.splice(0, 0, { active: 1, name: 'camo2', data: Buffer.alloc(nP + nF, 1) });
  // v9: own matte material (the K4386 body rvmat made the dashboard glossy black with "water" reflections)
  for (const f of dash.faces) f.mat = 'ACH_Typhoon\\data\\ACH_Typhoon_K53949_dash.rvmat';
  for (let i = 0; i < nP; i++) for (let j = 0; j < 3; j++) dash.points[i * 3 + j] += D[j];
  m.mergeInto(kit, dash);
  console.log('dashboard housing', ni, 'islands', nF, 'faces (camo2)');
}
console.log('kit faces', kit.faces.length, 'points', kit.points.length / 3, 'selections', kit.tags.filter(t => !t.name.startsWith('#')).map(t => t.name).join(','));
// seats + steering wheel only (for res 0/1)
const wheelPts = selPts(kit, 'drivewheel');
const small = m.copyLod(kit, (i) => {
  const f = kit.faces[i];
  let all = true; for (let k = 0; k < f.n; k++) if (!wheelPts[f.v[k][0]]) { all = false; break; }
  if (all) return true;
  if (!/mrap_02_int_base/i.test(f.tex)) return false;
  const c = centroid(kit, f);
  return c[2] > -1.76 + D[2] && c[2] < -0.99 + D[2] + DADJ[2] && Math.abs(c[0]) > 0.33 && Math.abs(c[0]) < 0.95 && c[1] < 2.2 + D[1];
});
console.log('seats + steering wheel faces', small.faces.length);
// troop seats
const troop = m.copyLod(VP43, (i) => TROOP_TEX.test(VP43.faces[i].tex));
troop.tags = troop.tags.filter(t => t.name.startsWith('#') && t.name !== '#Mass#');
for (let i = 0; i < troop.points.length / 3; i++) {
  for (let j = 0; j < 3; j++) troop.points[i * 3 + j] += DT[j];
  troop.points[i * 3] += Math.sign(troop.points[i * 3]) * TROOP_OUT;
}
// v16 (2026-11-17, user: "legs of the troopers are under the floor"): the v9 "real floor 1.11" was the UNDERSIDE of the
// floor (the v12 mat fix found it). The top of the floor (mat) steps: 1.146 in front of z 0.65, 1.197 behind; the Marid
// seat bases stood at 1.111 -> seats with their passengers sunk 3.5 / 8.6 cm, feet under the mat. K4386: seat base =
// floor 0.88, proxy 0.41-0.45 above it. Each seat (island) and its proxy are lifted to the floor under it.
const FLOOR_STEP_Z = 0.7, SEAT_BASE = 0.88 + DT[1];
const rowLift = (z) => (z < FLOOR_STEP_Z ? 1.146 : 1.197) - SEAT_BASE;
{
  const nP = troop.points.length / 3; const par = [...Array(nP).keys()];
  const find = (x) => { while (par[x] !== x) x = par[x] = par[par[x]]; return x; };
  for (const f of troop.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[b] = a; }
  const zs = new Map(); for (let i = 0; i < nP; i++) { const r = find(i); const e = zs.get(r) || [0, 0]; e[0] += troop.points[i * 3 + 2]; e[1]++; zs.set(r, e); }
  const used = new Set(troop.faces.flatMap(f => f.v.map(v => v[0])));
  for (let i = 0; i < nP; i++) { if (!used.has(i)) continue; const e = zs.get(find(i)); troop.points[i * 3 + 1] += rowLift(e[0] / e[1]); }
  console.log('troop seat lift: front', rowLift(0).toFixed(3), 'rear', rowLift(1).toFixed(3));
}
console.log('troop seats faces', troop.faces.length);
// K4386 troop proxies 2..7 (triangles, shifted)
const troopProxies = [];
for (const t of VP43.tags) {
  const mm = /^proxy:.*cargo01\.00([2-7])$/i.exec(t.name); if (!mm) continue;
  const nP = VP43.points.length / 3; const pts = []; for (let i = 0; i < nP; i++) if (t.data[i]) pts.push(i);
  const fi = VP43.faces.findIndex(f => f.n === 3 && [0, 1, 2].every(k => pts.includes(f.v[k][0])));
  if (pts.length !== 3 || fi < 0) throw new Error('bad K4386 proxy ' + t.name);
  const f = VP43.faces[fi];
  const P3 = [0, 1, 2].map(k => m.pt(VP43, f.v[k][0]).map((v, j) => v + DT[j]));
  const side = Math.sign(P3[0][0] + P3[1][0] + P3[2][0]);
  for (const q of P3) q[0] += side * TROOP_OUT;
  const lift = rowLift((P3[0][2] + P3[1][2] + P3[2][2]) / 3); for (const q of P3) q[1] += lift;  // v16
  troopProxies.push({ name: t.name, points: P3, tex: f.tex, mat: f.mat });
}
if (troopProxies.length !== 6) throw new Error('expected 6 K4386 troop proxies, got ' + troopProxies.length);
function replaceTroopProxies(L) {
  const own = L.tags.filter(t => /^proxy:.*cargo01\.00[2-7]$/i.test(t.name)); if (!own.length) return null;
  const nP = L.points.length / 3, delF = new Uint8Array(L.faces.length), delP = new Uint8Array(nP);
  for (const t of own) { for (let i = 0; i < nP; i++) if (t.data[i]) delP[i] = 1; for (let i = 0; i < L.faces.length; i++) if (t.data[nP + i]) delF[i] = 1; }
  L.faces.forEach((f, i) => { if (!delF[i] && f.n === 3 && [0, 1, 2].every(k => delP[f.v[k][0]])) delF[i] = 1; });
  m.deleteInLod(L, delF, delP);
  m.dropTags(L, own.map(t => t.name));
  m.appendGeometry(L, { points: troopProxies.flatMap(p => p.points),
    faces: troopProxies.map((p, k) => ({ v: [k * 3, k * 3 + 1, k * 3 + 2], tex: p.tex, mat: p.mat, sels: [p.name] })) });
  return `troop proxies ${own.length} -> ${troopProxies.length}`;
}

// ---------- islands of a LOD (points welded by position) ----------
function islands(L) {
  const nP = L.points.length / 3, key = new Map(), weld = new Int32Array(nP);
  for (let i = 0; i < nP; i++) { const k = [0, 1, 2].map(j => Math.round(L.points[i * 3 + j] * 1e4)).join(','); if (!key.has(k)) key.set(k, i); weld[i] = key.get(k); }
  const par = new Int32Array(nP).map((_, i) => i);
  const find = (x) => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
  L.faces.forEach(f => { if (!f.tex && !f.mat) return; const r0 = find(weld[f.v[0][0]]); for (let k = 1; k < f.n; k++) { const r = find(weld[f.v[k][0]]); if (r !== r0) par[r] = r0; } });
  const comp = new Map();
  L.faces.forEach((f, fi) => {
    if (!f.tex && !f.mat) return; // proxies have neither
    const r = find(weld[f.v[0][0]]); let c = comp.get(r);
    if (!c) { c = { faces: [], mn: [1e9, 1e9, 1e9], mx: [-1e9, -1e9, -1e9] }; comp.set(r, c); }
    c.faces.push(fi);
    for (let k = 0; k < f.n; k++) { const p = m.pt(L, f.v[k][0]); for (let j = 0; j < 3; j++) { c.mn[j] = Math.min(c.mn[j], p[j]); c.mx[j] = Math.max(c.mx[j], p[j]); } }
  });
  return [...comp.values()].map(c => ({ ...c, c: [0, 1, 2].map(j => (c.mn[j] + c.mx[j]) / 2) }));
}
const RULES = {
  // whole cab furniture: dashboard, steering wheel + column, gauge hood, pedals, levers, front seats + pedestals
  cab: (s) => inside(s, [-1.15, 0.75, -1.45], [1.20, 2.45, -0.20]) && Math.abs(s.c[0]) <= 1.0,
  // front seats + pedestals + steering wheel only
  seats: (s) => inside(s, [-1.05, 0.75, -1.15], [1.05, 2.45, -0.20]) && Math.abs(s.c[0]) >= 0.2 && Math.abs(s.c[0]) <= 1.0 &&
    (s.mn[1] < 1.3 || (s.c[0] > 0.3 && s.mn[1] > 1.5 && s.mx[1] < 2.2 && s.faces.length > 30)),
  // own troop seats (6, 0.73 m boxes) and their small brackets on the floor
  troop: (s) => inside(s, [-1.05, 1.10, -0.15], [1.05, 2.50, 2.35]) && Math.abs(s.c[0]) >= 0.2 && Math.abs(s.c[0]) <= 1.0 &&
    (s.mx[1] - s.mn[1] > 0.9 || s.mx[1] < 1.3),
};
function removeIslands(L, rule) {
  const del = new Uint8Array(L.faces.length); let n = 0, ni = 0;
  for (const s of islands(L)) if (rule(s)) { ni++; for (const fi of s.faces) { del[fi] = 1; n++; } }
  m.deleteInLod(L, del, new Uint8Array(L.points.length / 3).fill(1));
  return `${ni} islands / ${n} faces removed`;
}

// ---------- proxies: driver and commander follow the kit ----------
function proxyOrigin(L, name) { // right-angle vertex of the proxy triangle
  const t = L.tags.find(x => x.name.startsWith('proxy:') && x.name.toLowerCase().endsWith(name.toLowerCase())); if (!t) return null;
  const nP = L.points.length / 3; const pts = []; for (let i = 0; i < nP; i++) if (t.data[i]) pts.push(i);
  if (pts.length !== 3) throw new Error(`${L.name} ${t.name}: ${pts.length} points`);
  const P = pts.map(i => m.pt(L, i)); let best = 0, bd = 1e9;
  for (let k = 0; k < 3; k++) { const a = P[k], b = P[(k + 1) % 3], c = P[(k + 2) % 3]; const u = b.map((v, j) => v - a[j]), w = c.map((v, j) => v - a[j]);
    const d = Math.abs(u[0] * w[0] + u[1] * w[1] + u[2] * w[2]) / Math.hypot(...u) / Math.hypot(...w); if (d < bd) { bd = d; best = k; } }
  return { tag: t, pts, origin: P[best] };
}
const target = {};
for (const [k, n] of Object.entries(PROXIES)) { const o = proxyOrigin(VP43, n); target[k] = o.origin.map((v, j) => v + D[j] + (k === 'driver' ? DADJ[j] : 0)); }
console.log('proxy targets', JSON.stringify(target));

// ---------- floor mat (v9, 2026-11-15, user: "the floor looks like a toy", reference RHS Tigr) ----------
// The model's own floor (5 big faces at y 1.11 under the whole interior) gets a copy 5 mm above it with a tiled
// procedural rubber-stud mat (blender/k53949_floor.py), planar UVs, FLOOR_TILE m per texture repeat.
const FLOOR_TILE = 0.6;
function addFloor(L) {
  const g = { points: [], faces: [] };
  for (const f of L.faces) {
    if (!/K53949_(body|chassis)/i.test(f.tex)) continue;
    const p = Array.from({ length: f.n }, (_, k) => m.pt(L, f.v[k][0])); const c = [0, 1, 2].map(j => p.reduce((s, q) => s + q[j], 0) / f.n);
    if (!(Math.abs(c[0]) < 1.15 && c[2] > -1.45 && c[2] < 2.42 && c[1] > 1.05 && c[1] < 1.25)) continue;
    const u = [0, 1, 2].map(j => p[1][j] - p[0][j]), v = [0, 1, 2].map(j => p[2][j] - p[0][j]);
    const x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const l = Math.hypot(...x);
    // v12 fix: the floor is seen from ABOVE, i.e. the stored normal (cross product) points DOWN. v9/v11 took the faces
    // with the cross product up = the underside at 1.11 -> the mat lay under the real floor (1.14 cab / 1.19 troops), facing down
    if (l < 1e-9 || x[1] / l > -0.95) continue;
    const i0 = g.points.length;
    for (const q of p) g.points.push([q[0], q[1] + 0.005, q[2]]);
    g.faces.push({ v: p.map((_, k) => i0 + k), uv: p.map(q => [q[0] / FLOOR_TILE, q[2] / FLOOR_TILE]), n: p.map(() => [0, -1, 0]),
      tex: 'ACH_Typhoon\\data\\ACH_Typhoon_K53949_floor_co.paa', mat: 'ACH_Typhoon\\data\\ACH_Typhoon_K53949_floor.rvmat' });
  }
  if (g.faces.length) m.appendGeometry(L, g);
  return `floor mat ${g.faces.length} faces`;
}

// ---------- apply ----------
for (const L of A.lods) {
  const msg = [];
  // v4 (2026-11-14, user: "third-person view"): res 0 gets the whole detailed interior too (3rd-person camera = res 0)
  if (L.name === 'View Pilot' || L.name === 'View Cargo' || L.name === 'res 0') {
    msg.push(removeIslands(L, (s) => RULES.cab(s) || RULES.troop(s)));
    m.mergeInto(L, kit); m.mergeInto(L, troop); msg.push(`+${kit.faces.length} kit +${troop.faces.length} troop faces`);
  }
  if (L.name === 'res 1') {
    msg.push(removeIslands(L, (s) => RULES.seats(s) || RULES.troop(s)));
    m.mergeInto(L, small); m.mergeInto(L, troop); msg.push(`+${small.faces.length} seat/wheel +${troop.faces.length} troop faces`);
  }
  if (L.name === 'res 2') msg.push(removeIslands(L, RULES.troop)); // far LOD: old seats would stand where nobody sits
  if (/^res [01]$|^View (Pilot|Cargo)$/.test(L.name)) msg.push(addFloor(L));
  if (/^res [0-4]$|^View (Pilot|Cargo)$/.test(L.name)) { const r = replaceTroopProxies(L); if (r) msg.push(r); }
  for (const [k, n] of Object.entries(PROXIES)) {
    const o = proxyOrigin(L, n); if (!o) continue;
    const d = target[k].map((v, j) => v - o.origin[j]);
    for (const i of o.pts) for (let j = 0; j < 3; j++) L.points[i * 3 + j] += d[j];
    msg.push(`${k} moved ${d.map(v => v.toFixed(3)).join(',')}`);
  }
  if (L.name === 'Memory') {
    const M43 = lod(K, 'Memory'); const points = [], pointSels = {};
    for (const n of MEM_SEL) {
      const sp = selPts(M43, n); if (!sp) throw new Error('K4386 memory has no ' + n);
      pointSels[n] = [];
      for (let i = 0; i < sp.length; i++) if (sp[i]) { pointSels[n].push(points.length); points.push(m.pt(M43, i).map((v, j) => v + D[j])); }
    }
    m.appendGeometry(L, { points, faces: [], pointSels });
    msg.push(`+${points.length} memory points`);
  }
  if (msg.length) console.log(L.name.padEnd(12), msg.join('; '), `-> ${L.faces.length} faces`);
}
m.write(A, OUT);
console.log('written', OUT);
