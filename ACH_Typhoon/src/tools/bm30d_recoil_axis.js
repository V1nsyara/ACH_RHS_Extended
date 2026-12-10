// BM-30-D: restore the recoil axis of the 2A72. In the decompiled Memory LOD the recoil axis points collapsed into
// one point, but the ODOL keeps the exact axis vector of anim "2a42recoil": (-0.002, 0, -0.200), offset1 = -1
// -> 0.2 m backwards. Two memory points recoil_axis_begin/_end (end = begin + vector) are added; model.cfg uses them.
// usage: node bm30d_recoil_axis.js <in.p3d> <anims.json (armed ODOL)> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, animsFile, outFile] = process.argv;
const A = JSON.parse(require('fs').readFileSync(animsFile, 'utf8'));
const i = A.anims.findIndex(a => a.name === '2a42recoil'); const dir = A.anims2bones[0][i].axisDir;
const M = E.read(inFile); const Mem = M.lods.find(l => l.name === 'Memory');
const S = E.selections(Mem); const src = S.find(s => s.name === 'recoil_axis') || S.find(s => s.name === 'recoil');
if (!src) throw new Error('no recoil point in Memory');
const b = E.pt(Mem, src.pts[0]); const e = b.map((x, k) => x + dir[k]);
E.dropTags(Mem, ['recoil_axis_begin', 'recoil_axis_end']);
E.appendGeometry(Mem, { points: [b, e], faces: [], pointSels: { recoil_axis_begin: [0], recoil_axis_end: [1] } });
E.write(M, outFile);
console.log(`recoil axis: begin ${b.map(x => x.toFixed(3))} end ${e.map(x => x.toFixed(3))} (from ${src.name}, ODOL vector ${dir.map(x => x.toFixed(4))})`);
