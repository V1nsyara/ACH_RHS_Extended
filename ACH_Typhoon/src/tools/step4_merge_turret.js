// Step 4: merge the procedural mortar turret (model/turret/turret.json from tools/blender/turret_export.py) into the MLOD.
//   res 0/1 <- detail 0 (baked texture), res 2/3/4 + View Pilot <- details 2/3/4/2 (plain-paint UV patch)
//   Geometry/PhysX/Fire Geometry <- convex hulls (+ mass back to 8000 kg), shadows 10000/10010 <- closed hulls,
//   shadows 11000/11010 <- res 2/4 meshes untextured, Memory <- axis_gun, konec/usti hlavne, gunnerview,
//   HitPoints <- new turret/gun clouds (old BM-30-D points removed).
// Turret part -> bone otocvez, gun part -> bone otochlaven; turret faces in hiddenSelection camo3.
// usage: node step4_merge_turret.js <in.p3d> <turret.json> <out.p3d>
'use strict';
const fs = require('fs');
const E = require('./mlod_edit.js');
const [, , inFile, jsonFile, outFile] = process.argv;
const J = JSON.parse(fs.readFileSync(jsonFile, 'utf8'));
const M = E.read(inFile);
const TEX = 'ach_2s41_drok\\data\\ach_2s41_turret_dirt_co.paa', MAT = 'ach_2s41_drok\\data\\ach_2s41_turret.rvmat';
const BONE = ['otocvez', 'otochlaven'];
const lod = (n) => M.lods.find(l => l.name === n);
const log = [];
const sub = (a, b) => a.map((x, k) => x - b[k]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = (a) => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };

// stored-normal convention of a LOD: +1 if stored normals point outward (cross product of this model points inward)
function normalSign(L) {
  let pos = 0, neg = 0;
  for (let i = 0; i < L.faces.length; i += 7) { const f = L.faces[i]; if (f.n < 3 || !f.tex) continue; const v = f.v.slice(0, 3).map(x => E.pt(L, x[0]));
    const g = cross(sub(v[1], v[0]), sub(v[2], v[0])).map(x => -x); const n = [0, 1, 2].map(k => L.normals[f.v[0][1] * 3 + k]); const d = dot(g, n); if (d > 0) pos++; else if (d < 0) neg++; }
  return pos >= neg ? 1 : -1;
}

function addVisual(L, mesh, textured) {
  const s = normalSign(L);
  const g = { points: mesh.verts, faces: mesh.faces.map(f => ({ v: f.v, uv: f.uv, n: f.n.map(n => n.map(x => x * s)),
    tex: textured ? TEX : '', mat: textured ? MAT : '', sels: textured ? [BONE[f.p], 'camo3'] : [BONE[f.p]] })) };
  // a point belongs to the bone of its faces (parts never share points)
  E.appendGeometry(L, g);
  log.push(`${L.name}: +${mesh.verts.length} points, +${mesh.faces.length} faces`);
}

let compN = 0;
const nextComp = (L) => { if (!compN) compN = 0; const used = E.selections(L).map(s => Number((s.name.match(/^component(\d+)$/i) || [0, 0])[1])); return `Component${String(Math.max(...used, 0) + 1).padStart(2, '0')}`; };
function addHulls(L, hulls, opts = {}) {
  for (const h0 of hulls) {
    let h = h0;
    if (opts.inset) { // shadow volumes must stay inside the visual surface (else self-shadow patches): pull every
      const c = [0, 1, 2].map(k => h.verts.reduce((a, v) => a + v[k], 0) / h.verts.length);   // vertex in per axis
      h = { ...h, verts: h.verts.map(v => v.map((x, k) => { const d = x - c[k]; return c[k] + Math.sign(d) * Math.max(Math.abs(d) - opts.inset, Math.abs(d) * 0.25); })) };
    }
    const sels = [BONE[h.part]];
    if (opts.components) sels.push(nextComp(L));
    if (opts.fire) sels.push(...(h.part ? ['zbran', 'hit_main_gun'] : ['vez', 'hit_main_turret']), ...(h.sight ? ['hit_mainsight'] : []));
    const g = { points: h.verts, faces: h.tris.map(t => ({ v: t, uv: null, n: null, tex: '', mat: opts.fire ? h.mat : '', sels })),
      mass: opts.mass ? h.verts.map(() => h.mass / h.verts.length) : null };
    E.appendGeometry(L, g);
  }
  log.push(`${L.name}: +${hulls.length} closed hulls`);
}

// ------------------------------------------------------------------ visual LODs
for (const [ln, key, tex] of [['res 0', '0', true], ['res 1', '0', true], ['res 2', '2', true], ['res 3', '3', true], ['res 4', '4', true], ['View Pilot', '2', true]]) addVisual(lod(ln), J.res[key], tex);
// ------------------------------------------------------------------ geometry LODs
const G = lod('Geometry');
const massBefore = (() => { const t = G.tags.find(x => x.name === '#Mass#'); let s = 0; for (let i = 0; i < G.points.length / 3; i++) s += t.data.readFloatLE(i * 4); return s; })();
addHulls(G, J.hulls.geometry, { components: true, mass: true });
const massAfter = (() => { const t = G.tags.find(x => x.name === '#Mass#'); let s = 0; for (let i = 0; i < G.points.length / 3; i++) s += t.data.readFloatLE(i * 4); return s; })();
log.push(`Geometry mass ${massBefore.toFixed(1)} -> ${massAfter.toFixed(1)} kg`);
addHulls(lod('Geometry PhysX'), J.hulls.physx, { components: true });
addHulls(lod('Fire Geometry'), J.hulls.fire, { components: true, fire: true });
addHulls(lod('Shadow 10000'), J.hulls.shadow0, { inset: 0.015 });
addHulls(lod('Shadow 10010'), J.hulls.shadow10, { inset: 0.015 });
addVisual(lod('Shadow 11000'), J.res['2'], false);
addVisual(lod('Shadow 11010'), J.res['4'], false);
// ------------------------------------------------------------------ memory
const Mem = lod('Memory');
for (const [name, m] of Object.entries(J.memory)) {
  const idx = m.pts.map((_, i) => i); const ps = { [name]: idx }; for (const b of m.bones) ps[b] = idx;
  E.appendGeometry(Mem, { points: m.pts, faces: [], pointSels: ps });
}
log.push(`Memory: + ${Object.keys(J.memory).join(', ')}`);
// ------------------------------------------------------------------ hitpoints
const H = lod('HitPoints');
const OLD = ['vez', 'zbran', 'otocvez', 'otochlaven', 'hit_main_turret_point', 'hit_main_gun_point', 'mainsight'];
{
  const S = E.selections(H); const nP = H.points.length / 3; const del = new Uint8Array(nP);
  const inOld = new Uint8Array(nP); S.filter(s => OLD.includes(s.name)).forEach(s => s.pts.forEach(p => { inOld[p] = 1; }));
  const inOther = new Uint8Array(nP); S.filter(s => !OLD.includes(s.name)).forEach(s => s.pts.forEach(p => { inOther[p] = 1; }));
  for (let p = 0; p < nP; p++) if (inOld[p] && !inOther[p]) del[p] = 1;
  const r = E.deleteInLod(H, new Uint8Array(H.faces.length), del); E.dropTags(H, ['mainsight']);
  const t = J.hitpoints.turret, gp = J.hitpoints.gun;
  E.appendGeometry(H, { points: t.concat(gp), faces: [], pointSels: {
    vez: t.map((_, i) => i), otocvez: t.map((_, i) => i), hit_main_turret_point: t.map((_, i) => i),
    zbran: gp.map((_, i) => t.length + i), otochlaven: gp.map((_, i) => t.length + i), hit_main_gun_point: gp.map((_, i) => t.length + i) } });
  log.push(`HitPoints: -${r.removedPoints} old turret points, +${t.length} turret, +${gp.length} gun`);
}
E.write(M, outFile);
console.log(log.join('\n'));
