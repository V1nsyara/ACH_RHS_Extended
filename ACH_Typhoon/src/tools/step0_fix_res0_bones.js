// Step 0: repair the bone selections of res 0 in the decompiled MLOD using the exact data from the ODOL.
// P3DDebinarizer rebuilds bone selections from the ODOL vertexBoneRef with 16-bit vertex indices, so in a LOD with
// more than 65535 vertices (res 0: 70867) vertex v >= 65536 lands on point v-65536: doors, dampers, steering, wheel
// hide/unhide and smokecap6 got points elsewhere on the body and lost their own. MLOD point i == ODOL vertex i
// (verified: 60169/60205 points of the unambiguous range agree; the 36 others are the removed sight).
// Input: reference/odol_res0_vertex_bones.json from tools/odol_vertex_bones.js.
// usage: node step0_fix_res0_bones.js <decompiled mlod.p3d> <odol_res0_vertex_bones.json> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, vbFile, outFile] = process.argv;
const VB = JSON.parse(require('fs').readFileSync(vbFile, 'utf8')).bones;
const M = E.read(inFile);
const L = M.lods.find(l => l.name === 'res 0');
const nP = L.points.length / 3;
if (VB.length !== nP) throw new Error(`vertex count mismatch: ODOL ${VB.length}, MLOD ${nP}`);
const boneSet = new Set(VB.flat().map(x => x[0].toLowerCase()));
const report = [];
for (const t of L.tags) {
  if (t.name.startsWith('#') || !boneSet.has(t.name.toLowerCase())) continue;
  let add = 0, rem = 0;
  for (let p = 0; p < nP; p++) {
    const hit = VB[p].find(x => x[0].toLowerCase() === t.name.toLowerCase());
    // MLOD weight byte: 0 = not selected, 1 = 100 %, b = (256 - b) / 255 ; ODOL weight 255 = 100 %
    const w = hit ? 256 - hit[1] : 0;
    if (w && !t.data[p]) add++; if (!w && t.data[p]) rem++;
    t.data[p] = w;
  }
  if (add || rem) report.push(`${t.name.padEnd(20)} +${add} -${rem}`);
}
console.log(`res 0 bone selections rebuilt from ODOL (${nP} vertices):\n` + (report.join('\n') || 'no changes'));

// ---- proxy bones, every LOD: the decompiler assigns proxies to the wrong bone (wheels: normal ones landed in
//      wheel_X_unhide = "show only when destroyed", damaged ones in wheel_X_hide). The ODOL proxy record has the bone.
const odolFile = process.argv[5];
if (odolFile) {
  const { reader } = require('./odol.js');
  const A = JSON.parse(require('fs').readFileSync(process.argv[6], 'utf8'));   // anims.json of that ODOL (skeleton, lod table offset)
  const b = require('fs').readFileSync(odolFile);
  let r = reader(b, A.end); const st = []; for (let i = 0; i < A.resolutions.length; i++) st.push(r.u32());
  const boneLC = new Set(A.bones.map(x => x.name.toLowerCase()));
  let fixed = 0;
  A.resolutions.forEach((res, li) => {
    const L2 = M.lods.find(l => Math.abs(l.res - res) <= Math.abs(res) * 1e-6 + 1e-9); if (!L2) return;
    r = reader(b, st[li]); const np = r.u32();
    const n2 = L2.points.length / 3;
    for (let i = 0; i < np; i++) {
      const name = r.asciiz(); r.o += 48; const seq = r.i32(); r.i32(); const bone = r.i32(); r.i32();
      const selName = ('proxy:' + name + '.' + String(seq).padStart(3, '0')).toLowerCase();
      const ps = L2.tags.find(t => t.name.toLowerCase() === selName); if (!ps) continue;
      const pts = []; for (let p = 0; p < n2; p++) if (ps.data[p]) pts.push(p);
      for (const t of L2.tags) if (!t.name.startsWith('#') && boneLC.has(t.name.toLowerCase())) for (const p of pts) t.data[p] = 0;
      if (bone >= 0) {
        const bn = A.bones[bone].name; let t = L2.tags.find(x => x.name.toLowerCase() === bn.toLowerCase());
        if (!t) { t = { active: 1, name: bn, data: Buffer.alloc(n2 + L2.faces.length) }; L2.tags.splice(L2.tags.findIndex(x => x.name.startsWith('#')), 0, t); }
        for (const p of pts) t.data[p] = 1;
      }
      fixed++;
    }
  });
  console.log(`proxy bones set from the ODOL proxy records: ${fixed} proxies in all LODs`);
}
E.write(M, outFile);
