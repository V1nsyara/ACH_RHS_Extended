// Static seated pose for the low Chaborz seats: upper body of one pose + legs of another (+ optional arm IK onto grips).
//   Legs: the donor's leg globals (upleg .. toebase) moved so that each hip joint matches the upper pose (world space,
//   no rotation) - e.g. driver_lsv02 legs (feet forward, 0.22 below the pelvis) under a passenger_inside_7aim torso.
//   Arms (--targets file.json {"right":[x,y,z],"left":[x,y,z]} in pose space = wrist positions): the hands + fingers turn
//   by the rotation that takes the old right->left wrist line onto the new one, move onto the targets, and the arm chains
//   are solved by 2-bone IK with the old elbow direction (same scheme as ACH_Typhoon tools/anim/mkpose_upright.js).
// usage: node seatpose.js <upper BMTR> <leg donor BMTR> <out BMTR> [--targets t.json] [--head deg]
//   (env TYPHOON_ANIM = ACH_Typhoon/src/tools/anim: skel.js, bmtr.js, fk.js and their data)
'use strict';
const fs = require('fs'), path = require('path');
const AN = process.env.TYPHOON_ANIM || path.join(__dirname, '../../../../ACH_Typhoon/src/tools/anim');
const S = require(path.join(AN, 'skel.js')), B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js'));
const args = process.argv.slice(2); const opt = (k) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : null; };
const [upF, legF, outF] = args;
const P = S.pivot;
const sub = (a, b) => a.map((x, k) => x - b[k]), add = (a, b) => a.map((x, k) => x + b[k]), sc = (a, s) => a.map(x => x * s);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a), nrm = (a) => sc(a, 1 / len(a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const T = (v) => ({ R: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: v });
const rotAxis = (ax, ang) => { const [x, y, z] = nrm(ax), c = Math.cos(ang), s = Math.sin(ang), C = 1 - c;
  return { R: [[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]], t: [0, 0, 0] }; };
const rotBetween = (a, b) => { a = nrm(a); b = nrm(b); const ax = cross(a, b); const sn = len(ax), cs = dot(a, b); return sn < 1e-9 ? T([0, 0, 0]) : rotAxis(ax, Math.atan2(sn, cs)); };
const about = (M, p) => F.mul(F.mul(T(p), M), T(sc(p, -1)));
const rotV = (M, v) => F.app({ R: M.R, t: [0, 0, 0] }, v);
const J = (G, b) => F.app(G[b], P[b]);

const ru = B.read(upF), rd = B.read(legF);
const GU = F.globals(ru.names, ru.phases[0]), GD = F.globals(rd.names, rd.phases[0]);
const names = ru.names.map(n => n.toLowerCase());
const NG = { ...GU };

// ---- legs ----
for (const s of ['left', 'right']) {
  const D = T(sub(J(GU, s + 'upleg'), J(GD, s + 'upleg')));
  for (const b of ['upleg', 'uplegroll', 'leg', 'legroll', 'foot', 'toebase']) NG[s + b] = F.mul(D, GD[s + b]);
}
// ---- arms ----
const tgtF = opt('targets');
if (tgtF) {
  const tg = JSON.parse(fs.readFileSync(tgtF, 'utf8'));
  const W = { left: J(GU, 'lefthand'), right: J(GU, 'righthand') };
  const Rh = rotBetween(sub(W.left, W.right), sub(tg.left, tg.right));
  for (const sd of ['left', 'right']) {
    const M = F.mul(T(tg[sd]), F.mul(Rh, T(sc(W[sd], -1))));        // old wrist -> rotate -> new wrist
    for (const b of names) if (b.startsWith(sd + 'hand')) NG[b] = F.mul(M, GU[b]);
    const Lup = len(sub(P[sd + 'forearm'], P[sd + 'arm'])), Lfo = len(sub(P[sd + 'hand'], P[sd + 'forearm']));
    const Sn = J(GU, sd + 'arm'), Er = J(GU, sd + 'forearm'), Hn = tg[sd];
    const d = Math.min(len(sub(Hn, Sn)), (Lup + Lfo) * 0.999), u = nrm(sub(Hn, Sn));
    const a = (Lup * Lup - Lfo * Lfo + d * d) / (2 * d), h = Math.sqrt(Math.max(0, Lup * Lup - a * a));
    const ur = nrm(sub(W[sd], Sn)); const poleR = sub(sub(Er, Sn), sc(ur, dot(sub(Er, Sn), ur)));
    const pole = nrm(sub(poleR, sc(u, dot(poleR, u)))); const En = add(add(Sn, sc(u, a)), sc(pole, h));
    const R1 = rotBetween(sub(Er, Sn), sub(En, Sn));
    const upM = F.mul(T(Sn), F.mul(R1, T(sc(Sn, -1))));
    const R2 = rotBetween(rotV(R1, sub(W[sd], Er)), sub(Hn, En));
    const foM = F.mul(T(En), F.mul(F.mul(R2, R1), T(sc(Er, -1))));
    NG[sd + 'arm'] = F.mul(upM, GU[sd + 'arm']); NG[sd + 'armroll'] = F.mul(upM, GU[sd + 'armroll']);
    NG[sd + 'forearm'] = F.mul(foM, GU[sd + 'forearm']); NG[sd + 'forearmroll'] = F.mul(foM, GU[sd + 'forearmroll']);
    const gap = len(sub(F.app(NG[sd + 'forearm'], P[sd + 'hand']), Hn));
    console.log(`${sd}: wrist ${W[sd].map(x => x.toFixed(3))} -> ${Hn.map(x => x.toFixed(3))}, reach ${(len(sub(Hn, Sn)) / (Lup + Lfo)).toFixed(2)}, wrist gap ${gap.toFixed(4)}`);
  }
}
const headDeg = Number(opt('head') || 0);
if (headDeg) { const M = about(rotAxis([1, 0, 0], headDeg * Math.PI / 180), J(GU, 'neck1')); for (const b of names) if (b === 'head' || b.startsWith('face_') || /^(eye|cheek|nose|lip|jaw|zig|ear|corr|tongue|eyebrow|forehead|neck_|chin|headcutscene)/.test(b)) NG[b] = F.mul(M, GU[b]); }
const pel = J(NG, 'pelvis'), toe = J(NG, 'lefttoebase');
console.log(`pelvis ${pel.map(x => x.toFixed(3))}  toe ${toe.map(x => x.toFixed(3))}  drop ${(pel[1] - toe[1]).toFixed(3)}`);

// ---- write one static frame for every phase (layout of ACH_Typhoon mkpose.js) ----
const loc = F.locals(ru.names, NG);
const src = fs.readFileSync(upF); let o = 4; const u32 = () => { const v = src.readUInt32LE(o); o += 4; return v; };
u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (src[o]) o++; o++; } u32(); u32();
const head = src.slice(0, o);   // up to the times array; the times are rewritten uncompressed (driver_lsv02 has them LZO)
const tArr = Buffer.alloc(5 + ru.times.length * 4); tArr.writeUInt32LE(ru.times.length, 0); ru.times.forEach((t, i) => tArr.writeFloatLE(t, 5 + i * 4));
const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };
const arr = Buffer.alloc(5 + ru.names.length * 14); arr.writeUInt32LE(ru.names.length, 0);
loc.forEach((L, i) => { const p = 5 + i * 14; L.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
fs.writeFileSync(outF, Buffer.concat([head, tArr, ...Array(ru.phases.length).fill(arr)]));
console.log('wrote', outF);
