// Consistency of named selections: selected faces vs selected points (decompiler artifacts).
// usage: node check_selections.js <mlod.p3d> [lodName...]
'use strict';
const m = require('./mlod.js');
const M = m.read(process.argv[2]);
const only = process.argv.slice(3);
for (const L of M.lods) {
  if (only.length && !only.includes(L.name)) continue;
  const bad = [];
  for (const s of m.selections(L)) {
    if (!s.faces.length) continue; // point-only selections (memory, proxies without faces)
    const sp = new Set(s.pts);
    const fp = new Set(); s.faces.forEach(fi => { const f = L.faces[fi]; for (let k = 0; k < f.n; k++) fp.add(f.v[k][0]); });
    const facePtsMissing = [...fp].filter(p => !sp.has(p)).length;
    const strayPts = [...sp].filter(p => !fp.has(p)).length;
    if (facePtsMissing || strayPts) bad.push(`${s.name}: faces=${s.faces.length} pts=${s.pts.length} facePtsNotInSel=${facePtsMissing} selPtsNotOnFaces=${strayPts}`);
  }
  console.log(`[${L.name}] ${bad.length ? '\n  ' + bad.join('\n  ') : 'ok'}`);
}
