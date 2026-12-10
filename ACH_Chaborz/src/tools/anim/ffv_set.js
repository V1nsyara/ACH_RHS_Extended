// Own FFV set for the low Chaborz seats (user's decision 2026-11-16): every RTM of the vanilla passenger_inside_7 set
// (Helicopters DLC, cargoposes_f_heli) with the legs of driver_lsv02 (feet forward, 0.22 m below the pelvis).
//   Per frame: the donor's leg globals (upleg .. toebase) are moved so that each hip joint matches the frame's hip
//   (world space, like seatpose.js); every other bone keeps its frame. Written as BMTR v5, arrays uncompressed.
//   Config: the passenger_inside_7 states/actions copied from cargoposes_f_heli with the name ACH_Chaborz_FFV_Low
//   (written to <out>/ffv_moves.hpp, included by config.cpp).
// usage: node ffv_set.js <cargoposes_f_heli.cpp (derapped)> <cargoposes_f_heli.pbo> <driver_lsv02.rtm> <out anim dir> <out hpp>
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const AN = process.env.TYPHOON_ANIM || path.join(__dirname, '../../../../ACH_Typhoon/src/tools/anim');
const S = require(path.join(AN, 'skel.js')), B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js'));
const [CPP, PBO, DONOR, OUTDIR, HPP] = process.argv.slice(2);
const NEW = 'ACH_Chaborz_FFV_Low';
const P = S.pivot;
const sub = (a, b) => a.map((x, k) => x - b[k]);
const T = (v) => ({ R: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: v });
const J = (G, b) => F.app(G[b], P[b]);
const LEG = ['upleg', 'uplegroll', 'leg', 'legroll', 'foot', 'toebase'];
const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };

const rd = B.read(DONOR); const GD = F.globals(rd.names, rd.phases[0]);
function convert(src, dst) {
  const r = B.read(src);
  const buf = fs.readFileSync(src); let o = 4; const u32 = () => { const v = buf.readUInt32LE(o); o += 4; return v; };
  u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (buf[o]) o++; o++; } u32(); u32();
  const head = buf.slice(0, o);                                     // up to the times array
  const tArr = Buffer.alloc(5 + r.times.length * 4); tArr.writeUInt32LE(r.times.length, 0); r.times.forEach((t, i) => tArr.writeFloatLE(t, 5 + i * 4));
  const parts = [head, tArr];
  let drop = 0;
  for (const ph of r.phases) {
    const G = F.globals(r.names, ph); const NG = { ...G };
    for (const s of ['left', 'right']) {
      const D = T(sub(J(G, s + 'upleg'), J(GD, s + 'upleg')));
      for (const b of LEG) NG[s + b] = F.mul(D, GD[s + b]);
    }
    drop = J(NG, 'pelvis')[1] - J(NG, 'lefttoebase')[1];
    const loc = F.locals(r.names, NG);
    const arr = Buffer.alloc(5 + r.names.length * 14); arr.writeUInt32LE(r.names.length, 0);
    loc.forEach((L, i) => { const p = 5 + i * 14; L.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
    parts.push(arr);
  }
  fs.writeFileSync(dst, Buffer.concat(parts));
  const check = B.read(dst); if (check.phases.length !== r.phases.length) throw new Error('phase count ' + dst);
  return { phases: r.phases.length, drop };
}

// ---- config: states + actions of passenger_inside_7 from the derapped cargoposes_f_heli config ----
const cfg = fs.readFileSync(CPP, 'utf8');
function block(start) { let d = 0, i = cfg.indexOf('{', start); for (let j = i; j < cfg.length; j++) { if (cfg[j] === '{') d++; else if (cfg[j] === '}' && --d === 0) return cfg.slice(start, cfg.indexOf(';', j) + 1); } }
const classes = (re) => { const out = []; for (const m of cfg.matchAll(re)) out.push(block(m.index)); return out; };
const actions = classes(/^\t\tclass passenger_inside_7[A-Za-z]*Actions\b.*$/gm);
const states = classes(/^\t\tclass passenger_inside_7_[A-Za-z_]+\b.*$/gm);
const files = new Set(); for (const s of states) for (const m of s.matchAll(/file="([^"]+)"/g)) files.add(m[1]);
fs.mkdirSync(OUTDIR, { recursive: true });
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ffv_'));
const map = {};
for (const f of files) {
  const base = path.basename(f.replace(/\\/g, '/'));
  const src = path.join(tmp, base);
  cp.execFileSync('hemtt', ['utils', 'pbo', 'extract', PBO, 'anim\\' + base, src], { stdio: 'ignore' });
  if (!fs.existsSync(src)) throw new Error('not in pbo: ' + base);
  const outName = base.replace(/^passenger_inside_7/i, 'ACH_Chaborz_FFV_Low');
  const r = convert(src, path.join(OUTDIR, outName));
  map[f] = `\\ACH_Chaborz\\anim\\${outName}`;
  console.log(`${base} -> ${outName}: ${r.phases} phases, toe ${r.drop.toFixed(3)} below the pelvis`);
}
// file paths first (they contain passenger_inside_7 too: renaming them first left vanilla folders with our file names,
// '...anim\ach_chaborz_ffv_low*.rtm not found' in game, 2026-11-16), then the class names
const rename = (s) => s.replace(/file="([^"]+)"/g, (m, f) => `file="${map[f] || f}"`).replace(/passenger_inside_7/g, NEW);
const hpp = `// generated by src/tools/anim/ffv_set.js from cargoposes_f_heli (passenger_inside_7) - do not edit by hand
class CfgMovesBasic
{
\t// vanilla declares DefaultDie HERE (CfgMovesBasic root); declared inside States it became an empty States::DefaultDie
\t// and broke every death state inheriting it (RHS KIA_*: 'No entry ...connectFrom' at game start, 2026-11-16)
\tclass DefaultDie;
\tclass ManActions
\t{
\t\t${NEW}="${NEW}_Idle";
\t\tACH_Chaborz_PKP_Gunner="ACH_Chaborz_PKP_Gunner";
\t\tACH_Chaborz_DShKM_Gunner="ACH_Chaborz_DShKM_Gunner";
\t\tACH_Chaborz_Driver="ACH_Chaborz_Driver";
\t};
\tclass Actions
\t{
\t\tclass FFV_BaseActions;
${actions.map(rename).join('\n')}
\t};
};
class CfgMovesMaleSdr: CfgMovesBasic
{
\tclass States
\t{
\t\tclass cargo_base;
\t\tclass cargo_base_idle;
\t\tclass cargo_basepistol;
\t\tclass cargo_base_idle_pistol;
\t\tclass cargo_basebinoc;
\t\tclass AmovPpneMstpSrasWrflDnon_AmovPpneMstpSrasWpstDnon;
\t\tclass AmovPpneMstpSrasWrflDnon_AmovPpneMstpSrasWpstDnon_end;
\t\tclass AmovPpneMstpSrasWpstDnon_AmovPpneMstpSrasWrflDnon;
\t\tclass AmovPpneMstpSrasWpstDnon_AmovPpneMstpSrasWrflDnon_end;
\t\tclass AmovPercMstpSrasWrflDnon_AwopPercMstpSoptWbinDnon;
\t\tclass AmovPercMstpSrasWrflDnon_AwopPercMstpSoptWbinDnon_end;
\t\tclass AwopPercMstpSoptWbinDnon_AmovPercMstpSrasWrflDnon;
\t\tclass AwopPercMstpSoptWbinDnon_AmovPercMstpSrasWrflDnon_end;
\t\tclass AmovPercMstpSrasWpstDnon_AwopPercMstpSoptWbinDnon;
\t\tclass AmovPercMstpSrasWpstDnon_AwopPercMstpSoptWbinDnon_end;
\t\tclass AwopPercMstpSoptWbinDnon_AmovPercMstpSrasWpstDnon;
\t\tclass AwopPercMstpSoptWbinDnon_AmovPercMstpSrasWpstDnon_end;
\t\tclass driver_lsv_02;
\t\tclass RHS_DShKM_Gunner;
\t\t// ANCHOR - must stay the FIRST new state of this block (2026-11-16, in game): without a new class before them, every
\t\t// crew action got the NEXT state of this file (animationState: driver -> ach_chaborz_dshkm_gunner, PKP ->
\t\t// ach_chaborz_driver, DShKM -> ach_chaborz_ffv_low_aim); the build before, with one extra new class here, was right.
\t\t// Not referenced by any action; a valid seated state so that nothing breaks if it is ever used.
\t\tclass ACH_Chaborz_Anchor: driver_lsv_02
\t\t{
\t\t\tfile="\\ACH_Chaborz\\anim\\ACH_Chaborz_Driver.rtm";
\t\t};
\t\t// seated PKP gunner: passenger_inside_7aim torso + driver_lsv02 legs + arm IK onto the PKP (tools/anim/seatpose.js)
\t\tclass ACH_Chaborz_PKP_Gunner: driver_lsv_02
\t\t{
\t\t\tfile="\\ACH_Chaborz\\anim\\ACH_Chaborz_PKP_Gunner.rtm";
\t\t\t// death = the inherited driver_lsv02_kia: the pose sits in the RTM where driver_lsv02 sits, the proxy is moved by
\t\t\t// the opposite vector (tools/anim/kia_align.js); before that the dead gunner sank into the seat (2026-11-17)
\t\t};
\t\t// driver: driver_lsv02 with the wrists on the Chaborz steering wheel rim (tools/driver_pose.js)
\t\tclass ACH_Chaborz_Driver: driver_lsv_02
\t\t{
\t\t\tfile="\\ACH_Chaborz\\anim\\ACH_Chaborz_Driver.rtm";
\t\t};
\t\t// standing DShKM gunner (ACH_Typhoon mkpose_upright.js, drop solved for the bed floor)
\t\tclass ACH_Chaborz_DShKM_Gunner: RHS_DShKM_Gunner
\t\t{
\t\t\tfile="\\ACH_Chaborz\\anim\\ACH_Chaborz_DShKM_Gunner.rtm";
\t\t\t// death = vanilla gunner_lsv02_kia (pose aligned to gunner_lsv02 by tools/anim/kia_align.js) instead of the RHS
\t\t\t// connectTo Static_Dead (lying behind a ground tripod: he lay in the air over the bed, 2026-11-17)
\t\t\tconnectTo[]={};
\t\t\tinterpolateTo[]={"gunner_lsv02_kia",1};
\t\t};
${states.map(rename).join('\n')}
\t\t// NO NEW STATE CLASSES after this point (or anywhere in this block besides the ones above): two own KIA states added
\t\t// here shifted the states of the mods loaded after us by one (RHS Tigr / ACH_Typhoon gunners played the NEXT class,
\t\t// a KIA pose; in game 2026-11-17). Same engine effect as the ANCHOR note; mechanism unknown.
\t};
};
`;
fs.writeFileSync(HPP, hpp.replace(/\r?\n/g, '\r\n'));
console.log(`${files.size} RTM, ${actions.length} action classes, ${states.length} states -> ${HPP}`);
