// Upright gunner pose (v10, 2026-11-15; user: straighten the gunner like the RHS M1151 MCTAGS gunner):
//   hands + fingers = RHS DShKM_Gunner globals (on the spade grips); torso upright with a slight forward lean; the whole
//   body moved towards the gun until the arms reach with bent elbows (2-bone IK shoulder -> hand, RHS elbow direction,
//   RHS arm twist kept); legs straight, feet side by side under the hips, flat.
// v11: [drop] lowers the whole body under the grips (user: the gunner stood too high; the M1151 gunner holds the grips at
// shoulder height and stands deep in the hatch) - the arms rise to the grips, the floor drops with the feet.
// usage: node mkpose_upright.js <RHS BMTR> <out BMTR> [leanDeg=8] [reach=0.85 of the arm length] [kneeBendDeg=6] [drop=0]
'use strict';
const fs = require('fs'); const S = require('./skel.js'); const B = require('./bmtr.js'); const F = require('./fk.js');
const [, , inF, outF, leanA, reachA, bendA, dropA] = process.argv; const DROP = Number(dropA || 0);
const LEAN = Number(leanA || 8) * Math.PI / 180, REACH = Number(reachA || 0.85), BEND = Number(bendA || 6) * Math.PI / 180;
const r = B.read(inF); const names = r.names.map(n => n.toLowerCase()); const G = F.globals(r.names, r.phases[0]); const P = S.pivot;
const sub = (a, b) => a.map((x, k) => x - b[k]), add = (a, b) => a.map((x, k) => x + b[k]), sc = (a, s) => a.map(x => x * s);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a), nrm = (a) => sc(a, 1 / len(a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const T = (v) => ({ R: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: v });
const rotAxis = (ax, ang) => { const [x, y, z] = nrm(ax), c = Math.cos(ang), s = Math.sin(ang), C = 1 - c;
  return { R: [[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]], t: [0, 0, 0] }; };
const rotBetween = (a, b) => { a = nrm(a); b = nrm(b); const ax = cross(a, b); const sn = len(ax), cs = dot(a, b); return sn < 1e-9 ? T([0, 0, 0]) : rotAxis(ax, Math.atan2(sn, cs)); };
const about = (M, p) => F.mul(F.mul(T(p), M), T(sc(p, -1)));   // M around point p
const rel = (A, Bm) => F.mul(F.inv(A), Bm);
const rotV = (M, v) => F.app({ R: M.R, t: [0, 0, 0] }, v);

const PEL_Y = F.app(G.pelvis, P.pelvis)[1] - DROP;
// body frame: upright, leaning forward (top towards -z) by LEAN around the pelvis pivot, placed at (0, PEL_Y, z)
const body = (z) => F.mul(T([0, PEL_Y, z]), rotAxis([1, 0, 0], -LEAN));
const H = { left: F.app(G.lefthand, P.lefthand), right: F.app(G.righthand, P.righthand) };
const Lup = len(sub(P.leftforearm, P.leftarm)), Lfo = len(sub(P.lefthand, P.leftforearm));
const meanReach = (z) => ['left', 'right'].reduce((s, sd) => s + len(sub(F.app(body(z), P[sd + 'arm']), H[sd])), 0) / 2;
// bisection on z (the shoulders are behind the hands: reach grows with z)
let lo = -0.4, hi = 0.6; for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (meanReach(m) > REACH * (Lup + Lfo)) hi = m; else lo = m; }
const z = (lo + hi) / 2, Bd = body(z);
console.log(`body z ${z.toFixed(3)} (RHS pelvis z ${F.app(G.pelvis, P.pelvis)[2].toFixed(3)}), lean ${(LEAN * 180 / Math.PI).toFixed(0)} deg`);

const NG = {};
for (const b of ['pelvis', 'spine', 'spine1', 'spine2', 'spine3', 'neck', 'neck1', 'leftshoulder', 'rightshoulder']) NG[b] = Bd;
NG.head = F.mul(about(rotAxis([1, 0, 0], -0.12), F.app(Bd, P.head)), Bd);     // look a little down along the gun
for (const b of ['weapon', 'launcher']) NG[b] = F.mul(Bd, rel(G.spine1, G[b]));
NG.camera = F.mul(Bd, rel(G.pelvis, G.camera));
for (const b of names) if (/hand/.test(b)) NG[b] = G[b];                          // hands + fingers stay on the grips

for (const sd of ['left', 'right']) {
  const Sn = F.app(Bd, P[sd + 'arm']), Hn = H[sd];
  const Sr = F.app(G[sd + 'arm'], P[sd + 'arm']), Er = F.app(G[sd + 'forearm'], P[sd + 'forearm']);
  const d = len(sub(Hn, Sn)), u = nrm(sub(Hn, Sn));
  const a = (Lup * Lup - Lfo * Lfo + d * d) / (2 * d), h = Math.sqrt(Math.max(0, Lup * Lup - a * a));
  const ur = nrm(sub(Hn, Sr)); const poleR = sub(sub(Er, Sr), sc(ur, dot(sub(Er, Sr), ur)));       // RHS elbow offset off its S-H line
  const pole = nrm(sub(poleR, sc(u, dot(poleR, u)))); const En = add(add(Sn, sc(u, a)), sc(pole, h));
  const R1 = rotBetween(sub(Er, Sr), sub(En, Sn));
  const upM = F.mul(T(Sn), F.mul(R1, T(sc(Sr, -1))));
  const R2 = rotBetween(rotV(R1, sub(Hn, Er)), sub(Hn, En));
  const foM = F.mul(T(En), F.mul(F.mul(R2, R1), T(sc(Er, -1))));
  NG[sd + 'arm'] = F.mul(upM, G[sd + 'arm']); NG[sd + 'armroll'] = F.mul(upM, G[sd + 'armroll']);
  NG[sd + 'forearm'] = F.mul(foM, G[sd + 'forearm']); NG[sd + 'forearmroll'] = F.mul(foM, G[sd + 'forearmroll']);
  const elbowGap = len(sub(F.app(NG[sd + 'arm'], P[sd + 'forearm']), En)), wristGap = len(sub(F.app(NG[sd + 'forearm'], P[sd + 'hand']), Hn));
  console.log(`${sd}: shoulder ${Sn.map(x => x.toFixed(3))} elbow ${En.map(x => x.toFixed(3))} hand ${Hn.map(x => x.toFixed(3))} reach ${(d / (Lup + Lfo)).toFixed(2)} gaps elbow ${elbowGap.toFixed(4)} wrist ${wristGap.toFixed(4)}`);
}

// legs: straight, feet side by side under the hips, flat
const L1 = len(sub(P.leftleg, P.leftupleg)), L2 = len(sub(P.leftfoot, P.leftleg)); const ANKLE_SOLE = 0.125;
const frame = (dir, lat) => { const dd = nrm(dir); const l = nrm(sub(lat, sc(dd, dot(lat, dd)))); return [l, dd, cross(l, dd)]; };
const seg = (top, bottom, nT, nB) => { const Fn = frame(sub(nB, nT), [1, 0, 0]), Fb = frame(sub(P[bottom], P[top]), [1, 0, 0]);
  const Rm = [0, 1, 2].map(i => [0, 1, 2].map(j => Fn[0][i] * Fb[0][j] + Fn[1][i] * Fb[1][j] + Fn[2][i] * Fb[2][j])); return { R: Rm, t: sub(nT, rotV({ R: Rm }, P[top])) }; };
const hip = { left: F.app(Bd, P.leftupleg), right: F.app(Bd, P.rightupleg) }; const pel = F.app(Bd, P.pelvis);
const footZ = pel[2] - 0.03, footX = { left: pel[0] + 0.13, right: pel[0] - 0.13 };
const dS = Math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(BEND));
const ankY = Math.max(...['left', 'right'].map(s => { const dx = footX[s] - hip[s][0], dz = footZ - hip[s][2]; return hip[s][1] - Math.sqrt(dS * dS - dx * dx - dz * dz); }));
for (const s of ['left', 'right']) {
  const Hh = hip[s], A = [footX[s], ankY, footZ]; const d = len(sub(A, Hh));
  const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
  const u = nrm(sub(A, Hh)); const fw = nrm(sub([0, 0, -1], sc(u, dot([0, 0, -1], u)))); const K = add(add(Hh, sc(u, a)), sc(fw, h));
  const upL = seg(s + 'upleg', s + 'leg', Hh, K), loL = seg(s + 'leg', s + 'foot', K, A), foot = T(sub(A, P[s + 'foot']));
  Object.assign(NG, { [s + 'upleg']: upL, [s + 'uplegroll']: upL, [s + 'leg']: loL, [s + 'legroll']: loL, [s + 'foot']: foot, [s + 'toebase']: foot });
}
const floor = ankY - ANKLE_SOLE;
// footprint: bind foot spans z -0.155..0.146 around the ankle pivot z 0.083 -> centre 0.078 ahead of the ankle
console.log(`FLOOR ${floor.toFixed(3)} FEET_X ${pel[0].toFixed(3)} FEET_Z ${(footZ - 0.078).toFixed(3)}  (relative to the proxy; z: - = forward)`);
for (const b of names) if (!NG[b]) { console.log('missing global', b); NG[b] = G[b]; }

const loc = F.locals(r.names, NG);
const src = fs.readFileSync(inF); let o = 4; const u32 = () => { const v = src.readUInt32LE(o); o += 4; return v; };
u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (src[o]) o++; o++; } u32(); u32();
const nt = u32(); if (src[o++]) throw new Error('compressed times'); o += nt * 4; const timesEnd = o;
const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };
const arr = Buffer.alloc(5 + r.names.length * 14); arr.writeUInt32LE(r.names.length, 0);
loc.forEach((L, i) => { const p = 5 + i * 14; L.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
fs.writeFileSync(outF, Buffer.concat([src.slice(0, timesEnd), ...Array(r.phases.length).fill(arr)])); console.log('wrote', outF);
