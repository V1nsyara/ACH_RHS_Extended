// Step 5 model tweaks:
//  * gunner screen camera (RenderTargets gunner_display: PIP0_pos / PIP0_dir) moved from the removed BM-30-D sight
//    to the new sight box (memory point gunnerview), looking along the barrel; both stay on bone otochlaven
//  * unit insignia quad (selection "clan", was on the cut rear locker) re-created on the left side of the crew
//    compartment, between the small window and the rear edge; tex/mat/UV/vertex order copied from the source quad
// usage: node step5_model_tweaks.js <in.p3d> <source mlod with the original clan quad> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, srcFile, outFile] = process.argv;
const M = E.read(inFile), SRC = E.read(srcFile);
const log = [];
// ---- PIP0
const Mem = M.lods.find(l => l.name === 'Memory'); const S = E.selections(Mem);
const one = (n) => S.find(s => s.name.toLowerCase() === n).pts[0];
const gv = E.pt(Mem, one('gunnerview'));
Mem.points.set([gv[0], gv[1], gv[2] + 0.02], one('pip0_pos') * 3);
Mem.points.set([gv[0], gv[1], gv[2] - 0.44], one('pip0_dir') * 3);
log.push(`PIP0_pos/dir -> gunnerview ${gv.map(x => x.toFixed(3)).join(', ')} (looking -Z along the barrel)`);
// ---- clan quad
const RECT = { x: 1.1773, y0: 1.72, y1: 2.04, z0: 0.70, z1: 1.02 };   // outer wall x = 1.1743 there
for (const ln of ['res 0', 'res 1', 'res 2']) {
  const Ls = SRC.lods.find(l => l.name === ln), Ld = M.lods.find(l => l.name === ln);
  const cs = E.selections(Ls).find(s => s.name === 'clan'); if (!cs || !cs.faces.length) continue;
  const f = Ls.faces[cs.faces[0]]; const P = f.v.slice(0, f.n).map(v => E.pt(Ls, v[0]));
  const ys = P.map(p => p[1]), zs = P.map(p => p[2]); const [ya, yb, za, zb] = [Math.min(...ys), Math.max(...ys), Math.min(...zs), Math.max(...zs)];
  const pts = P.map(p => [RECT.x, RECT.y0 + (p[1] - ya) / (yb - ya) * (RECT.y1 - RECT.y0), RECT.z0 + (p[2] - za) / (zb - za) * (RECT.z1 - RECT.z0)]);
  const nrm = f.v.slice(0, f.n).map(v => [0, 1, 2].map(k => Ls.normals[v[1] * 3 + k]));
  E.appendGeometry(Ld, { points: pts, faces: [{ v: pts.map((_, i) => i), uv: f.v.slice(0, f.n).map(v => [v[2], v[3]]), n: nrm, tex: f.tex, mat: f.mat, sels: ['clan'] }] });
  log.push(`${ln}: clan quad ${(RECT.z1 - RECT.z0).toFixed(2)} x ${(RECT.y1 - RECT.y0).toFixed(2)} m at x ${RECT.x}`);
}
E.write(M, outFile);
console.log(log.join('\n'));
