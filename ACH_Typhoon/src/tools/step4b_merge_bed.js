// Step 4b: merge the rear-platform kit (model/bed/bed.json from tools/blender/bed_export.py) into the MLOD.
//   res 0/1 <- detail 0 (baked texture), res 2/3/4 <- details 2/3/4 (flat-colour UV patches)
//   Fire Geometry <- convex hulls (equipment box, ZIP box, crate stack, jerrycans), shadows 10000/10010 <- closed
//   hulls (inset), shadows 11000/11010 <- res 2/4 meshes untextured.
// The kit is static (no bones); textured faces go into hiddenSelection camo4 (own texture, 4 camo variants).
// usage: node step4b_merge_bed.js <in.p3d> <bed.json> <out.p3d>
'use strict';
const fs = require('fs');
const E = require('./mlod_edit.js');
const [, , inFile, jsonFile, outFile] = process.argv;
const J = JSON.parse(fs.readFileSync(jsonFile, 'utf8'));
const M = E.read(inFile);
const TEX = 'ach_2s41_drok\\data\\ach_2s41_bed_dirt_co.paa', MAT = 'ach_2s41_drok\\data\\ach_2s41_turret.rvmat';
const lod = (n) => M.lods.find(l => l.name === n);
const log = [];
const sub = (a, b) => a.map((x, k) => x - b[k]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

function normalSign(L) {   // +1 if stored normals point outward (the cross product of this model points inward)
  let pos = 0, neg = 0;
  for (let i = 0; i < L.faces.length; i += 7) { const f = L.faces[i]; if (f.n < 3 || !f.tex) continue; const v = f.v.slice(0, 3).map(x => E.pt(L, x[0]));
    const g = cross(sub(v[1], v[0]), sub(v[2], v[0])).map(x => -x); const n = [0, 1, 2].map(k => L.normals[f.v[0][1] * 3 + k]); const d = dot(g, n); if (d > 0) pos++; else if (d < 0) neg++; }
  return pos >= neg ? 1 : -1;
}
function addVisual(L, mesh, textured) {
  const s = normalSign(L);
  E.appendGeometry(L, { points: mesh.verts, faces: mesh.faces.map(f => ({ v: f.v, uv: f.uv, n: f.n.map(n => n.map(x => x * s)),
    tex: textured ? TEX : '', mat: textured ? MAT : '', sels: textured ? ['camo4'] : [] })) });
  log.push(`${L.name}: +${mesh.verts.length} points, +${mesh.faces.length} faces`);
}
const nextComp = (L) => { const used = E.selections(L).map(s => Number((s.name.match(/^component(\d+)$/i) || [0, 0])[1])); return `Component${String(Math.max(...used, 0) + 1).padStart(2, '0')}`; };
function addHulls(L, hulls, opts = {}) {
  for (const h0 of hulls) {
    let h = h0;
    if (opts.inset) {   // shadow volumes stay inside the visual surface
      const c = [0, 1, 2].map(k => h.verts.reduce((a, v) => a + v[k], 0) / h.verts.length);
      h = { ...h, verts: h.verts.map(v => v.map((x, k) => { const d = x - c[k]; return c[k] + Math.sign(d) * Math.max(Math.abs(d) - opts.inset, Math.abs(d) * 0.25); })) };
    }
    const sels = opts.components ? [nextComp(L)] : [];
    E.appendGeometry(L, { points: h.verts, faces: h.tris.map(t => ({ v: t, uv: null, n: null, tex: '', mat: opts.fire ? h.mat : '', sels })), mass: null });
  }
  log.push(`${L.name}: +${hulls.length} closed hulls`);
}

for (const [ln, key] of [['res 0', '0'], ['res 1', '0'], ['res 2', '2'], ['res 3', '3'], ['res 4', '4']]) addVisual(lod(ln), J.res[key], true);
addHulls(lod('Fire Geometry'), J.hulls.fire, { components: true, fire: true });
addHulls(lod('Shadow 10000'), J.hulls.shadow0, { inset: 0.012 });
addHulls(lod('Shadow 10010'), J.hulls.shadow10, { inset: 0.012 });
addVisual(lod('Shadow 11000'), J.res['2'], false);
addVisual(lod('Shadow 11010'), J.res['4'], false);
E.write(M, outFile);
console.log(log.join('\n'));
