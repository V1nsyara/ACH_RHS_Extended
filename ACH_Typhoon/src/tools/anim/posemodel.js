// skin TemplateRTM Male.p3d (res 1) with a BMTR pose (phase 0) -> MLOD for render.js. usage: node posemodel.js <pose.rtm> <out.p3d>
const S = require('./skel.js'); const B = require('./bmtr.js'); const F = require('./fk.js'); const E = require(process.env.MLOD_EDIT || '../mlod_edit.js');
const r = B.read(process.argv[2]); const G = F.globals(r.names, r.phases[0]);
const M = E.read(process.env.MALE || require('path').join(__dirname, '../../models/k4386_dshkm/anim/Male.p3d')); const L = M.lods[0]; const nP = L.points.length / 3;
const tags = L.tags.filter(t => !t.name.startsWith('#') && G[t.name.toLowerCase()] && t.data.length >= nP);
const out = new Float32Array(L.points.length);
for (let i = 0; i < nP; i++) {
  const p = E.pt(L, i); let acc = [0, 0, 0], ws = 0;
  for (const t of tags) { const w = t.data[i]; if (!w) continue; const wf = w === 1 ? 1 : w / 255; const q = F.app(G[t.name.toLowerCase()], p); acc = acc.map((v, k) => v + q[k] * wf); ws += wf; }
  const q = ws ? acc.map(v => v / ws) : F.app(G.pelvis, p); out[i*3] = q[0]; out[i*3+1] = q[1]; out[i*3+2] = q[2];
}
L.points = out; M.lods = [L]; E.write(M, process.argv[3]); console.log('posed', nP, 'points, bones', tags.length);
