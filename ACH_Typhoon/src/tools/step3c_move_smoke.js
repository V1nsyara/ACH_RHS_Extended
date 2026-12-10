// Step 3c: move the 902A smoke launchers onto the side walls of the future mortar turret, like the 2S41 reference
// (STL by vbertz, used for measurements only, scale 1:50): one row of 3 per side (upper tier), every tube turned
// outwards. The bracket rail is translated; each tube+cap is yawed about its own base, then translated.
// The launch memory points smokeN / smokeN_dir follow their tubes.
// usage: node step3c_move_smoke.js <in.p3d> <out.p3d> [wallX=0.565] [dy=0.10] [dz=0.09] [yawDeg=30]
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, outFile, wxA, dyA, dzA, yawA] = process.argv;
const WALL = Number(wxA || 0.565), DY = Number(dyA || 0.10), DZ = Number(dzA || 0.09), YAW = Number(yawA || 30) * Math.PI / 180;
const M = E.read(inFile);
const Mem = M.lods.find(l => l.name === 'Memory');
const memSel = E.selections(Mem);
const mp = (n) => { const s = memSel.find(x => x.name === n); return E.pt(Mem, s.pts[0]); };
const sub = (a, b) => a.map((x, k) => x - b[k]), add = (a, b) => a.map((x, k) => x + b[k]), mul = (a, s) => a.map(x => x * s);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a);

// tubes 1..6 from the memory points (muzzle + direction); base = muzzle - d * TUBE_LEN
const TUBE_LEN = 0.30, TUBE_R = 0.075;
const tubes = [1, 2, 3, 4, 5, 6].map(n => {
  const muzzle = mp(`smoke${n}`); const d0 = sub(mp(`smoke${n}_dir`), muzzle); const d = mul(d0, 1 / len(d0));
  return { n, muzzle, d, base: sub(muzzle, mul(d, TUBE_LEN)), side: Math.sign(muzzle[0]) };
});
// per-side translation: rail inner face (|x| min of the launcher block) goes to the turret wall
const R0 = M.lods.find(l => l.name === 'res 0');
const innerX = { 1: Infinity, '-1': Infinity };
R0.faces.forEach(f => { if (!/k4386_turret/.test(f.tex)) return; for (let k = 0; k < f.n; k++) { const p = E.pt(R0, f.v[k][0]); const s = Math.sign(p[0]); innerX[s] = Math.min(innerX[s], Math.abs(p[0])); } });
const T = (side) => [side * (WALL - innerX[side]), DY, DZ];
const yawAbout = (p, pivot, side) => { // turn the tube outwards: forward (-z) gains +x on the +x side
  const a = side * YAW, q = sub(p, pivot);
  return add(pivot, [q[0] * Math.cos(a) - q[2] * Math.sin(a), q[1], q[0] * Math.sin(a) + q[2] * Math.cos(a)]);
};
const xfTube = (t, p) => add(yawAbout(p, t.base, t.side), T(t.side));
const xfRail = (side, p) => add(p, T(side));
const log = [`inner x of the blocks: +x ${innerX[1].toFixed(3)}, -x ${innerX[-1].toFixed(3)} -> wall ${WALL}; dy ${DY}, dz ${DZ}, yaw ${(YAW * 180 / Math.PI).toFixed(0)} deg`];

for (const L of M.lods) {
  if (L.name === 'Memory') {
    for (const t of tubes) for (const n of [`smoke${t.n}`, `smoke${t.n}_dir`]) {
      const s = memSel.find(x => x.name === n); for (const p of s.pts) { const q = xfTube(t, E.pt(Mem, p)); L.points.set(q, p * 3); }
    }
    log.push('Memory: smoke1-6 and smoke1-6_dir moved with their tubes');
    continue;
  }
  if (!/^res/.test(L.name)) continue;
  const nP = L.points.length / 3; const S = E.selections(L);
  const capOf = new Int8Array(nP); S.forEach(s => { const m = s.name.match(/^smokecap(\d)$/); if (m) s.pts.forEach(p => { capOf[p] = Number(m[1]); }); });
  const launcher = new Uint8Array(nP); L.faces.forEach(f => { if (/k4386_turret/.test(f.tex)) for (let k = 0; k < f.n; k++) launcher[f.v[k][0]] = 1; });
  let nt = 0, nr = 0;
  const orig = Float32Array.from(L.points);
  for (let p = 0; p < nP; p++) {
    if (!launcher[p] && !capOf[p]) continue;
    const q = [orig[p * 3], orig[p * 3 + 1], orig[p * 3 + 2]];
    let tube = capOf[p] ? tubes[capOf[p] - 1] : null;
    if (!tube) for (const t of tubes) {
      if (Math.sign(q[0]) !== t.side) continue;
      const v = sub(q, t.base), s = dot(v, t.d); if (s < -0.02 || s > TUBE_LEN + 0.06) continue;
      if (len(sub(v, mul(t.d, s))) <= TUBE_R) { tube = t; break; }
    }
    const r = tube ? xfTube(tube, q) : xfRail(Math.sign(q[0]), q);
    L.points.set(r, p * 3); if (tube) nt++; else nr++;
  }
  log.push(`${L.name}: ${nt} tube/cap points turned+moved, ${nr} bracket points moved`);
}
E.write(M, outFile);
console.log(log.join('\n'));
