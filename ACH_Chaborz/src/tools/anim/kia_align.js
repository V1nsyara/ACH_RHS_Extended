// KIA alignment of the PKP and DShKM gunners (2026-11-17), run once after tools/layout.js.
// Death of vehicle crew = the terminal state in interpolateTo/connectTo of the current state (the engine and ACE
// ace_common_fnc_getDeathAnim). The vanilla static KIA poses fit their own alive pose in proxy space: driver_lsv02_kia
// keeps the pelvis/legs of driver_lsv02, gunner_lsv02_kia slumps the gunner_lsv02 stance over the gun.
// NEW STATE CLASSES ARE NOT AN OPTION: two own KIA states at the end of our States block shifted the states of the mods
// loaded after us by one (RHS Tigr / ACH_Typhoon gunners played the next class = a KIA pose, in game 2026-11-17).
// So the alive pose is moved inside its RTM and the proxy by the opposite vector (world pose unchanged), until the
// vanilla KIA pose lands where it should:
//   PKP gunner: pose - dP, proxy + dP, dP = driver proxy - PKP proxy (x 0; front seats mirrored) -> driver_lsv02_kia
//               sits like the dead driver in his seat (inherited from driver_lsv_02);
//   DShKM gunner: pose - dD, proxy + dD, dD = our pelvis - gunner_lsv02 pelvis (x/z), our sole - its sole (y)
//               -> gunner_lsv02_kia (config: interpolateTo, connectTo {} instead of the RHS Static_Dead).
// Rewrites both RTMs in <anim dir> and the proxies in layout.json (marked kiaAligned: a second run is refused).
// usage: node kia_align.js <layout.json> <reference/poses dir> <anim dir>
'use strict';
const fs = require('fs'), path = require('path');
const AN = process.env.TYPHOON_ANIM || path.join(__dirname, '../../../../ACH_Typhoon/src/tools/anim');
const S = require(path.join(AN, 'skel.js')), B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js'));
const [LAY, PO, ANIM] = process.argv.slice(2);
const L = JSON.parse(fs.readFileSync(LAY, 'utf8'));
if (L.kiaAligned) { console.error('layout.json is already KIA-aligned (run tools/layout.js first)'); process.exit(1); }
const T = (v) => ({ R: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: v });
const J = (G, b) => F.app(G[b], S.pivot[b]);
const sub = (a, b) => a.map((x, k) => x - b[k]), add = (a, b) => a.map((x, k) => x + b[k]), neg = (a) => a.map(x => -x);
const glob = (f) => { const r = B.read(f); return F.globals(r.names, r.phases[r.phases.length - 1]); };
const sole = (G) => Math.min(J(G, 'lefttoebase')[1], J(G, 'righttoebase')[1]);
const r3 = (a) => a.map(x => x.toFixed(3)).join(', ');
const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };

// static pose (last phase of f) moved by d, written in place over all phases (times rewritten uncompressed)
function shift(f, d) {
  const r = B.read(f); const G = F.globals(r.names, r.phases[r.phases.length - 1]);
  const NG = {}; for (const b in G) NG[b] = F.mul(T(d), G[b]);
  const loc = F.locals(r.names, NG);
  const buf = fs.readFileSync(f); let o = 4; const u32 = () => { const v = buf.readUInt32LE(o); o += 4; return v; };
  u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (buf[o]) o++; o++; } u32(); u32();
  const head = buf.slice(0, o);
  const tArr = Buffer.alloc(5 + r.times.length * 4); tArr.writeUInt32LE(r.times.length, 0); r.times.forEach((t, i) => tArr.writeFloatLE(t, 5 + i * 4));
  const arr = Buffer.alloc(5 + r.names.length * 14); arr.writeUInt32LE(r.names.length, 0);
  loc.forEach((Lc, i) => { const p = 5 + i * 14; Lc.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); Lc.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
  fs.writeFileSync(f, Buffer.concat([head, tArr, ...Array(r.phases.length).fill(arr)]));
  const GC = glob(f); const err = Math.hypot(...sub(J(GC, 'head'), J(NG, 'head')));
  if (err > 0.005) throw new Error(`${f}: read-back error ${err}`);
  return GC;
}

// ---- PKP gunner ----
const pkpF = path.join(ANIM, 'ACH_Chaborz_PKP_Gunner.rtm');
const dP = sub(L.seats.driver.proxy, L.seats.pkp.proxy); dP[0] = 0;
const GP = shift(pkpF, neg(dP));
L.seats.pkp.proxy = add(L.seats.pkp.proxy, dP);
const GK = glob(path.join(PO, 'driver_lsv02_kia.rtm'));
console.log(`PKP: proxy +[${r3(dP)}]  alive pelvis world ${r3(add(J(GP, 'pelvis'), L.seats.pkp.proxy))} (was ${r3(L.seats.pkp.pelvis)})` +
  `  KIA pelvis ${r3(add(J(GK, 'pelvis'), L.seats.pkp.proxy))}, toe ${r3(add(J(GK, 'lefttoebase'), L.seats.pkp.proxy))}`);
// ---- DShKM gunner ----
const dshF = path.join(ANIM, 'ACH_Chaborz_DShKM_Gunner.rtm');
const GA = glob(dshF), GV = glob(path.join(PO, 'gunner_lsv02.rtm'));
const pa = J(GA, 'pelvis'), pv = J(GV, 'pelvis');
const dD = [pa[0] - pv[0], sole(GA) - sole(GV), pa[2] - pv[2]];
const GD = shift(dshF, neg(dD));
L.seats.gunner.proxy = add(L.seats.gunner.proxy, dD); L.dshkm.proxy = add(L.dshkm.proxy, dD);
const GX = glob(path.join(PO, 'gunner_lsv02_kia.rtm')), w = (G, b) => r3(add(J(G, b), L.seats.gunner.proxy));
console.log(`DShKM: proxy +[${r3(dD)}]  alive pelvis world ${w(GD, 'pelvis')} (was ${r3(L.seats.gunner.pelvis)})` +
  `  KIA pelvis ${w(GX, 'pelvis')}, hands ${w(GX, 'lefthand')} / ${w(GX, 'righthand')}, sole ${(sole(GX) + L.seats.gunner.proxy[1]).toFixed(3)}`);

L.kiaAligned = { pkp: dP.map(x => +x.toFixed(3)), dshkm: dD.map(x => +x.toFixed(3)) };
fs.writeFileSync(LAY, JSON.stringify(L, null, 1));
