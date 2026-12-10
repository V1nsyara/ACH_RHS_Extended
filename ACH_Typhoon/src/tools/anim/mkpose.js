// New gunner pose: upper body of the RHS DShKM_Gunner (hands on the grips), legs rebuilt: upright, feet side by side
// under the pelvis, flat on one floor. usage: node mkpose.js <in RHS BMTR> <out BMTR> [kneeBendDeg=8]
const fs = require('fs'); const S = require('./skel.js'); const B = require('./bmtr.js'); const F = require('./fk.js');
const [, , inF, outF, bendArg] = process.argv; const BEND = Number(bendArg || 8) * Math.PI / 180;
const r = B.read(inF); const names = r.names; const idx = Object.fromEntries(names.map((n, i) => [n.toLowerCase(), i]));
const G = F.globals(names, r.phases[0]);
const sub = (a, b) => a.map((x, k) => x - b[k]), add = (a, b) => a.map((x, k) => x + b[k]), sc = (a, s) => a.map(x => x * s);
const dot = (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2], len = (a) => Math.hypot(...a), nrm = (a) => sc(a, 1 / len(a));
const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const frame = (dir, lat) => { const d = nrm(dir); const l = nrm(sub(lat, sc(d, dot(lat, d)))); const f = cross(l, d); return [l, d, f]; };   // columns
const fromFrames = (Fn, Fb) => { const Rm = [0,1,2].map(i => [0,1,2].map(j => Fn[0][i]*Fb[0][j] + Fn[1][i]*Fb[1][j] + Fn[2][i]*Fb[2][j])); return Rm; };
const seg = (top, bottom, newTop, newBottom, lat) => {   // global matrix mapping the bind segment top->bottom onto newTop->newBottom
  const Rm = fromFrames(frame(sub(newBottom, newTop), lat), frame(sub(S.pivot[bottom], S.pivot[top]), [1, 0, 0]));
  const t = sub(newTop, F.app({ R: Rm, t: [0, 0, 0] }, S.pivot[top])); return { R: Rm, t };
};
const P = S.pivot; const L1 = len(sub(P.leftleg, P.leftupleg)), L2 = len(sub(P.leftfoot, P.leftleg));
const ANKLE_SOLE = 0.125;                                  // bind: ankle pivot -0.889, sole -1.02 (TemplateRTM Male.p3d)
// level the pelvis roll (RHS: left hip 2 cm lower) - only the pelvis bone turns, spine and arms keep their globals
const NG0 = { ...G };
{ const hl = F.app(G.pelvis, P.leftupleg), hr = F.app(G.pelvis, P.rightupleg), pc = F.app(G.pelvis, P.pelvis);
  const ang = -Math.atan2(hl[1] - hr[1], hl[0] - hr[0]); const c = Math.cos(ang), sn = Math.sin(ang);
  const Rz = { R: [[c, -sn, 0], [sn, c, 0], [0, 0, 1]], t: [0, 0, 0] };
  const T = (v) => ({ R: [[1,0,0],[0,1,0],[0,0,1]], t: v });
  NG0.pelvis = F.mul(F.mul(F.mul(T(pc), Rz), T(pc.map(x => -x))), G.pelvis);
  console.log('pelvis roll corrected by', (ang * 180 / Math.PI).toFixed(1), 'deg'); }
const hip = { left: F.app(NG0.pelvis, P.leftupleg), right: F.app(NG0.pelvis, P.rightupleg) };
const pel = F.app(NG0.pelvis, P.pelvis);
// feet: side by side, 0.13 out from the body centre line, under the pelvis (slightly ahead: the torso leans forward)
const footZ = pel[2] - 0.03, footX = { left: pel[0] + 0.13, right: pel[0] - 0.13 };
const dStraight = Math.sqrt(L1*L1 + L2*L2 + 2*L1*L2*Math.cos(BEND));
// common ankle height: the lower hip gets the requested bend
const ankY = Math.max(...['left', 'right'].map(s => { const dx = footX[s] - hip[s][0], dz = footZ - hip[s][2]; return hip[s][1] - Math.sqrt(dStraight*dStraight - dx*dx - dz*dz); }));
const NG = { ...NG0 };
for (const s of ['left', 'right']) {
  const H = hip[s], A = [footX[s], ankY, footZ]; const d = len(sub(A, H));
  const a = (L1*L1 - L2*L2 + d*d) / (2*d), h = Math.sqrt(Math.max(0, L1*L1 - a*a));
  const u = nrm(sub(A, H)); const fwd = nrm(sub([0, 0, -1], sc(u, dot([0, 0, -1], u))));   // knees go forward (-z)
  const K = add(add(H, sc(u, a)), sc(fwd, h));
  const lat = [1, 0, 0];
  const up = seg(s + 'upleg', s + 'leg', H, K, lat), lo = seg(s + 'leg', s + 'foot', K, A, lat);
  // foot: bind orientation (flat, toes forward), ankle at A
  const foot = { R: [[1,0,0],[0,1,0],[0,0,1]], t: sub(A, P[s + 'foot']) };
  NG[s + 'upleg'] = up; NG[s + 'uplegroll'] = up; NG[s + 'leg'] = lo; NG[s + 'legroll'] = lo; NG[s + 'foot'] = foot; NG[s + 'toebase'] = foot;
  console.log(s, 'hip', H.map(x => x.toFixed(3)).join(','), 'knee', K.map(x => x.toFixed(3)).join(','), 'ankle', A.map(x => x.toFixed(3)).join(','), 'd', d.toFixed(3));
}
const floor = ankY - ANKLE_SOLE;
console.log('floor (sole) y', floor.toFixed(3), 'feet centre x', ((footX.left + footX.right) / 2).toFixed(3), 'z', footZ.toFixed(3));
// write: locals for every bone, both phases identical
const loc = F.locals(names, NG);
const src = fs.readFileSync(inF); let o = 4; const u32 = () => { const v = src.readUInt32LE(o); o += 4; return v; };
u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (src[o]) o++; o++; } u32(); u32();
const headEnd = o; const nt = u32(); const tflag = src[o++]; if (tflag) throw 'compressed times';
o += nt * 4; const timesEnd = o;
const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00;
  const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };
const arr = Buffer.alloc(4 + 1 + names.length * 14); arr.writeUInt32LE(names.length, 0); arr[4] = 0;
loc.forEach((L, i) => { const q = L.q; const p = 5 + i * 14; q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2*k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2*k)); });
fs.writeFileSync(outF, Buffer.concat([src.slice(0, timesEnd), ...Array(r.phases.length).fill(arr)]));
console.log('wrote', outF);
