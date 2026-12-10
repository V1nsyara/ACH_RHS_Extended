// Layout check for ACH_Chaborz_M6_DShKM (before any build): RHS DShKM + RHS PKP + posed mannequins in vehicle MLOD coords.
// Writes <out>_parts.p3d (guns, LOD "res 1"), <out>_men.p3d (mannequins) for ACH_Typhoon tools/export_obj.js, and
// <out>.json with every number (proxies, poses, checks, the PKP pintle for the preview).
// Coordinates: MLOD front = -Z, left = +X, up = +Y, ground y = 0 (= blender/chaborz_prep.py work coords (x, z, y)).
// usage: node layout.js <out base path>     (env TYPHOON = ACH_Typhoon/src)
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const TY = process.env.TYPHOON || path.join(__dirname, '../../../ACH_Typhoon/src');
const E = require(path.join(TY, 'tools/mlod_edit.js'));
const ANIM = path.join(TY, 'tools/anim');
const F = require(path.join(ANIM, 'fk.js')), B = require(path.join(ANIM, 'bmtr.js')), S = require(path.join(ANIM, 'skel.js'));
const SRC = path.join(__dirname, '..');
const OUT = process.argv[2];
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'chab_'));
const sub = (a, b) => a.map((x, k) => x - b[k]), add = (a, b) => a.map((x, k) => x + b[k]);
const globalsOf = (rtm) => { const r = B.read(rtm); return F.globals(r.names, r.phases[0]); };
const joint = (G, b) => F.app(G[b], S.pivot[b]);

// ---- measured on the source at scale 1.0 (blender raycasts / probe_islands.py, 2026-11-16), times K = chaborz_prep.py SCALE
const K = Number(process.env.SCALE || 1.10);
const k3 = (a) => a.map(x => x * K);
const RING = { axisZ: 0.677 * K, top: 1.821 * K, rOut: 0.48 * K };              // ring tube y 1.751..1.821, z 0.197..1.157
const POST = k3([0, 1.861, 0.242]);                                      // Kord pintle post top at the ring front (fork removed)
const SEATS = {                                                      // cushion top (y) and backrest front face (z)
  driver: { x: 0.30 * K, cushion: 0.585 * K, back: 0.012 * K },
  pkp: { x: -0.30 * K, cushion: 0.585 * K, back: 0.012 * K },
  cargoL: { x: 0.31 * K, cushion: 0.687 * K, back: 0.860 * K },
  cargoR: { x: -0.31 * K, cushion: 0.687 * K, back: 0.860 * K },
};
const BED_FLOOR = 0.72 * K;                                              // bed floor behind the 2nd row backrests (y 1.0..1.5)

// ---- output models ----
function emptyModel() {
  const M = E.read(path.join(SRC, 'reference/rhs_pkp/PKP_mlod.p3d'));
  M.lods[0].tags = M.lods[0].tags.filter(t => t.name !== '#SharpEdges#');     // Dep3d 2.0 tag, unknown to deleteInLod
  const L = E.copyLod(M.lods[0], () => false); L.tags = L.tags.filter(t => t.name.startsWith('#')); M.lods = [L]; return M;
}
const PARTS = emptyModel(), MEN = emptyModel();
const J = { scale: K, seats: {}, parts: {} };
function addFrom(dst, Sl, keep, xf, nf, tex, sel) {
  const map = new Map(), points = [], faces = [];
  Sl.faces.forEach((f, i) => {
    if (!keep(f, i)) return;
    const vs = f.v.slice(0, f.n);
    faces.push({ v: vs.map(v => { if (!map.has(v[0])) { map.set(v[0], points.length); points.push(xf(E.pt(Sl, v[0]))); } return map.get(v[0]); }),
      uv: vs.map(v => [v[2], v[3]]), n: Sl.normals.length ? vs.map(v => nf([0, 1, 2].map(k => Sl.normals[v[1] * 3 + k]))) : null,
      tex: tex || f.tex, mat: tex ? '' : f.mat, sels: [sel] });
  });
  E.appendGeometry(dst.lods[0], { points, faces });
  return faces.length;
}
const pointsOf = (Sl, re) => { const a = new Uint8Array(Sl.points.length / 3); for (const s of E.selections(Sl)) if (re.test(s.name)) s.pts.forEach(p => { a[p] = 1; }); return a; };

// ---- RHS DShKM on the ring post (DShKM_mg.p3d, rhs_heavyweapons; part split as ACH_Typhoon kord_merge.js) -------------
// RHS (x, y, z) -> MLOD (x, y, z) + tD: the tripod head bottom stands on the post. The gunner pose is ACH_Typhoon
// mkpose_upright.js (RHS hands on the grips, upright body) with DROP chosen so that the soles land on the bed floor.
const RHS_PIVOT = [0.001, 1.186, 0.087], RHS_HEAD = [0.001, 1.026, -0.051], RHS_PROXY = [-0.029, -0.005, 1.181];
// v2 (2026-11-16, in-game: the gunner left the frame when the ring turned): the gunner stands near the ring AXIS
// (pelvis PELVIS_BEHIND behind it, between the row-2 seat backs), so turning moves him little; the DShKM sits on a short
// arm in front of the ring (dshkmArm, turns with otocvez). v1 had the head on the ring post and the pelvis 0.52 m behind
// the axis: he orbited the axis and stood outside the roll cage at the sides.
const PELVIS_BEHIND = Number(process.env.PELVIS_BEHIND || 0.18);
const ty = POST[1] - RHS_HEAD[1];                        // head bottom at the post-top height
const SOLE0 = -0.053;                        // mkpose_upright: sole = SOLE0 - drop below the proxy (lefttoebase - 0.017)
const POSE = { lean: 6, reach: Number(process.env.REACH || 0.5), bend: 6, drop: +(RHS_PROXY[1] + ty + SOLE0 - BED_FLOOR).toFixed(3) };
const ANIM_OUT = path.join(SRC, 'models/m6_dshkm/anim'); fs.mkdirSync(ANIM_OUT, { recursive: true });
const gunnerRtm = path.join(ANIM_OUT, 'ACH_Chaborz_DShKM_Gunner.rtm');
cp.execFileSync('node', [path.join(ANIM, 'mkpose_upright.js'), path.join(TY, 'models/k4386_dshkm/anim/DShKM_Gunner_rhs.rtm'), gunnerRtm,
  POSE.lean, POSE.reach, POSE.bend, POSE.drop].map(String), { cwd: ANIM });
const G0 = globalsOf(gunnerRtm);
const tD = [POST[0] - RHS_HEAD[0], ty, RING.axisZ + PELVIS_BEHIND - RHS_PROXY[2] - joint(G0, 'pelvis')[2]];
const proxyD = add(RHS_PROXY, tD);
{ const head = add(RHS_HEAD, tD), front = RING.axisZ - RING.rOut;
  J.dshkmArm = { min: [-0.045, RING.top - 0.015, head[2] - 0.07], max: [0.045, head[1], front + 0.09] }; }
{
  const D = E.read(path.join(TY, 'models/k4386_dshkm/rhs_dshkm/mlod/DShKM_mg.p3d')); const DL = D.lods.find(l => l.name === 'res 1');
  const gun = pointsOf(DL, /^(otochlaven(_shake)?|magazine|ammo_belt|feedtray_cover|bullet\d+)$/i), trav = pointsOf(DL, /^otocvez$/i);
  const keep = (f) => { const vs = f.v.slice(0, f.n); if (/dshkm_co/i.test(f.tex)) return true;
    return /tripod_dshk/i.test(f.tex) && (vs.every(v => gun[v[0]]) || vs.every(v => trav[v[0]] && !gun[v[0]])); };
  J.parts.dshkm = addFrom(PARTS, DL, keep, p => add(p, tD), n => n, null, 'dshkm');
}
J.dshkm = { t: tD, pivot: add(RHS_PIVOT, tD), head: add(RHS_HEAD, tD), proxy: proxyD, muzzle: add([0, 1.280, -0.982], tD),
  pelvis: add(joint(G0, 'pelvis'), proxyD), sole: proxyD[1] + joint(G0, 'lefttoebase')[1] - 0.017, pose: POSE };

// ---- mannequins: ACH_Typhoon posemodel.js -> MLOD in proxy space ----
function pose(name, rtm) { const f = path.join(tmp, name + '.p3d');
  cp.execFileSync('node', [path.join(ANIM, 'posemodel.js'), rtm, f], { cwd: ANIM }); return E.read(f).lods[0]; }
// faces with a point that has no bone weight are dropped (those points stay in the bind pose: T-pose fingertips, shards)
function addMan(name, M, t) {
  const nP = M.points.length / 3, w = new Uint8Array(nP);
  for (const tg of M.tags) if (!tg.name.startsWith('#') && S.parent[tg.name.toLowerCase()] !== undefined && tg.data.length >= nP)
    for (let i = 0; i < nP; i++) if (tg.data[i]) w[i] = 1;
  J.parts[name] = addFrom(MEN, M, (f) => f.v.slice(0, f.n).every(v => w[v[0]]), p => add(p, t), n => n, 'ach_mannequin.paa', 'man_' + name);
}
function seat(name, rtm, s, fixedT, dry) {
  const M = pose(name, rtm), G = globalsOf(rtm);
  const pel = joint(G, 'pelvis'); const nP = M.points.length / 3;
  let butt = 9, back = -9;
  for (let i = 0; i < nP; i++) { const p = E.pt(M, i);
    if (Math.abs(p[0] - pel[0]) < 0.2 && p[2] > pel[2] - 0.1 && p[2] < pel[2] + 0.25) butt = Math.min(butt, p[1]);
    if (Math.abs(p[0] - pel[0]) < 0.15 && p[1] > pel[1] + 0.15 && p[1] < pel[1] + 0.45 && p[2] < pel[2] + 0.35) back = Math.max(back, p[2]); }
  const t = fixedT || [s.x - pel[0], s.cushion - butt + 0.005, s.back - back - 0.015];
  if (dry) return t;
  addMan(name, M, t);
  const j = (b) => add(joint(G, b), t);
  J.seats[name] = { rtm: path.basename(rtm), proxy: t, pelvis: j('pelvis'), head: j('head'), lefthand: j('lefthand'), righthand: j('righthand'),
    lefttoe: j('lefttoebase') };
  return t;
}
// seated poses for the low seats: upper body of passenger_inside_7aim + legs of driver_lsv02 (tools/anim/seatpose.js)
const SEATPOSE = path.join(__dirname, 'anim/seatpose.js'), PO = path.join(SRC, 'reference/poses');
function seatPose(out, targets, extra = []) { const a = [SEATPOSE, path.join(PO, 'passenger_inside_7aim.rtm'), path.join(PO, 'driver_lsv02.rtm'), out, ...extra];
  if (targets) { const tf = path.join(tmp, 'targets.json'); fs.writeFileSync(tf, JSON.stringify(targets)); a.push('--targets', tf); }
  return cp.execFileSync('node', a).toString().trim().split(/\r?\n/); }
const lowRtm = path.join(ANIM_OUT, 'ACH_Chaborz_Passenger_Low.rtm'); seatPose(lowRtm);
seat('driver', path.join(PO, 'driver_lsv02.rtm'), SEATS.driver);
seat('cargoL', lowRtm, SEATS.cargoL);
seat('cargoR', lowRtm, SEATS.cargoR);

// ---- PKP gunner + RHS PKP (pkp_bis\PKP.p3d: barrel along -X, left = -Z, up = +Y -> MLOD (-z, y, x) + tP) ----------------
// The PKP is placed on the seated gunner: its right-wrist point (behind the pistol grip) at the aim pose's right wrist,
// barrel level and straight ahead. The left wrist is then solved onto the receiver by IK. Bipod legs dropped.
const PKP_WRIST_R = [0.17, -0.03, 0.0], PKP_WRIST_L = [-0.20, -0.02, -0.05];          // RHS PKP coords
// the PKP gunner sits 2 cm into the cushion and has the head tilted 10 deg down to the stock: the roof panel over the front
// seats leaves ~3 mm over an upright head (helmets add 3-4 cm)
const PKP_SINK = 0.02, PKP_HEAD_DEG = -10;
const tPkpPose = add(seat('pkp', lowRtm, SEATS.pkp, null, true), [0, -PKP_SINK, 0]);
const GL = globalsOf(lowRtm);
const wristR = add(joint(GL, 'righthand'), tPkpPose), wristL0 = add(joint(GL, 'lefthand'), tPkpPose);
const tP = [wristR[0] + PKP_WRIST_R[2], wristR[1] - PKP_WRIST_R[1], wristR[2] - PKP_WRIST_R[0]];
const pkpXf = (p) => [-p[2] + tP[0], p[1] + tP[1], p[0] + tP[2]];
{
  const P = E.read(path.join(SRC, 'reference/rhs_pkp/PKP_mlod.p3d')); const PL = P.lods.find(l => l.name === 'res 1');
  const bip = pointsOf(PL, /^bipod[lr]$/i);
  J.parts.pkp = addFrom(PARTS, PL, (f) => !f.v.slice(0, f.n).every(v => bip[v[0]]), pkpXf, n => [-n[2], n[1], n[0]], null, 'pkp');
}
J.pkp = { t: tP, muzzle: pkpXf([-0.727, 0.062, 0]), bore: pkpXf([0, 0.062, 0])[1], grip: pkpXf([0.10, -0.06, 0]),
  stockEnd: pkpXf([0.451, 0.02, 0]), boxBottom: pkpXf([-0.07, -0.13, 0])[1], wristR: pkpXf(PKP_WRIST_R), wristL: pkpXf(PKP_WRIST_L),
  cradle: pkpXf([-0.26, -0.02, 0]) };
// preview pintle (own geometry in the build): from the end of the source swing arm on the dash (x -0.30, top 1.113,
// z -0.715) out to the PKP line, forward under the gas block, up to the cradle
{ const y = 1.09 * K, c = J.pkp.cradle;
  J.pkpPintle = [[[-0.29 * K, y, -0.715 * K], [c[0], y, -0.715 * K]], [[c[0], y, -0.715 * K], [c[0], y, c[2]]], [[c[0], y, c[2]], [c[0], c[1] - 0.03, c[2]]]]; }
const pkpRtm = path.join(ANIM_OUT, 'ACH_Chaborz_PKP_Gunner.rtm');
J.pkpPoseLog = seatPose(pkpRtm, { right: sub(J.pkp.wristR, tPkpPose), left: sub(J.pkp.wristL, tPkpPose) }, ['--head', String(PKP_HEAD_DEG)]);
seat('pkp', pkpRtm, SEATS.pkp, tPkpPose);
addMan('gunner', pose('gunner', gunnerRtm), proxyD);
J.seats.gunner = { rtm: path.basename(gunnerRtm), proxy: proxyD, pelvis: J.dshkm.pelvis, head: add(joint(G0, 'head'), proxyD),
  lefthand: add(joint(G0, 'lefthand'), proxyD), righthand: add(joint(G0, 'righthand'), proxyD) };
// ---- unarmed variant ACH_Chaborz_M6 (2026-11-16): front passenger = FFV low on the PKP seat fit (same torso as the PKP
// pose, sunk 2 cm: roof clearance), standing FFV passenger in the ring = vanilla vehicle_passenger_stand_2 (Qilin), soles
// on the floor, pelvis PELVIS_BEHIND behind the ring axis like the DShKM gunner ----
{
  const GS = globalsOf(path.join(PO, 'vehicle_passenger_stand_2aim.rtm'));
  const pel = joint(GS, 'pelvis'), sole = Math.min(joint(GS, 'lefttoebase')[1], joint(GS, 'righttoebase')[1]) - 0.017;
  const stand = [-pel[0], BED_FLOOR - sole, RING.axisZ + PELVIS_BEHIND - pel[2]];
  J.unarmed = { front: tPkpPose, stand, standHead: add(joint(GS, 'head'), stand) };
  addMan('u_stand', pose('u_stand', path.join(PO, 'vehicle_passenger_stand_2aim.rtm')), stand);
}
J.check = {
  gunnerSoleVsBed: J.dshkm.sole - BED_FLOOR,
  gunnerPelvisBehindRingAxis: J.dshkm.pelvis[2] - RING.axisZ,
  gunnerPelvisAboveRingTop: J.dshkm.pelvis[1] - RING.top,
  pkpLeftWristMovedByIK: Math.hypot(...sub(wristL0, J.pkp.wristL)),
  pkpBoreAboveSource: J.pkp.bore - 1.165 * K,
};
const r3 = (o) => JSON.parse(JSON.stringify(o, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v));
fs.writeFileSync(OUT + '.json', JSON.stringify(r3(J), null, 1));
E.write(PARTS, OUT + '_parts.p3d'); E.write(MEN, OUT + '_men.p3d');
console.log(JSON.stringify(r3({ parts: J.parts, check: J.check, dshkm: J.dshkm, pkp: J.pkp })));
