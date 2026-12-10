// Exact per-vertex bones of one ODOL LOD (v73): subSkeletonsToSkeleton table + vertexBoneRef array.
// Writes JSON { bones: [[boneName, weight], ...] per vertex }. Offsets of the two tables are found by structure.
// usage: node odol_vertex_bones.js <odol.p3d> <anims.json> <lodIndex> <out.json> [--vbr <offset>]
'use strict';
const fs = require('fs');
const { reader } = require('./odol.js');
const args = process.argv.slice(2);
const [file, animsFile, lodS, out] = args;
const b = fs.readFileSync(file);
const J = JSON.parse(fs.readFileSync(animsFile, 'utf8'));
const nLods = J.resolutions.length, li = Number(lodS);
let r = reader(b, J.end); const st = [], en = []; for (let i = 0; i < nLods; i++) st.push(r.u32()); for (let i = 0; i < nLods; i++) en.push(r.u32());
// LOD header: proxies, subSkeletonsToSkeleton
r = reader(b, st[li]);
const nProx = r.u32(); for (let i = 0; i < nProx; i++) { r.asciiz(); r.o += 48 + 16; }
const nSub = r.u32(); const sub2skel = []; for (let i = 0; i < nSub; i++) sub2skel.push(r.i32());
// vertexBoneRef: the last big compressed array of the LOD before the neighbour refs; located by scanning for
// "u32 n followed by an LZO block that decodes to n*12 bytes of valid AnimationRTWeight records"
const vi = args.indexOf('--vbr');
let vbr = null;
const tryAt = (p) => {
  try { const rr = reader(b, p); const n = rr.u32(); if (n < 3 || n > 1e6) return null; const d = rr.compressed(n * 12);
    let ok = true, used = 0;
    for (let i = 0; i < n && ok; i++) { const ns = d.readInt32LE(i * 12); if (ns < 0 || ns > 4) ok = false; else { if (ns) used++; for (let k = 0; k < ns; k++) if (d[i * 12 + 4 + k * 2] >= nSub) ok = false; } }
    return ok && used > 0 ? { at: p, n, d, end: rr.o } : null; } catch (e) { return null; }
};
if (vi >= 0) vbr = tryAt(Number(args[vi + 1]));
else for (let p = en[li] - 5; p > st[li] && !vbr; p--) { if (b.readUInt32LE(p) > 0 && b.readUInt32LE(p) < 1e6) vbr = tryAt(p); }
if (!vbr) throw new Error('vertexBoneRef not found');
const res = [];
for (let i = 0; i < vbr.n; i++) {
  const ns = vbr.d.readInt32LE(i * 12); const list = [];
  for (let k = 0; k < ns; k++) { const s = vbr.d[i * 12 + 4 + k * 2], w = vbr.d[i * 12 + 5 + k * 2]; list.push([J.bones[sub2skel[s]].name, w]); }
  res.push(list);
}
fs.writeFileSync(out, JSON.stringify({ lod: li, subSkeletons: sub2skel.map(i => J.bones[i].name), vertexBoneRef: vbr.at, bones: res }));
const withBones = res.filter(l => l.length).length;
console.log(`LOD ${li}: ${nSub} subskeleton bones, vertexBoneRef @${vbr.at}: ${vbr.n} vertices, ${withBones} with bones`);
