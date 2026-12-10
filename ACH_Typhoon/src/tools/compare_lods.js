// Compare two MLODs: faces per texture and per selection (counts), per LOD present in both.
// usage: node compare_lods.js <before.p3d> <after.p3d>
'use strict';
const m = require('./mlod.js');
const A = m.read(process.argv[2]), B = m.read(process.argv[3]);
const short = (s) => s.split('\\').pop() || '-';
const stats = (L) => {
  const tex = new Map(); L.faces.forEach(f => { const k = short(f.tex); tex.set(k, (tex.get(k) || 0) + 1); });
  const sel = new Map(); m.selections(L).forEach(s => sel.set(s.name, `${s.pts.length}/${s.faces.length}`));
  return { tex, sel };
};
for (const LA of A.lods) {
  const LB = B.lods.find(l => l.name === LA.name);
  if (!LB) { console.log(`[${LA.name}] removed`); continue; }
  const a = stats(LA), b = stats(LB); const d = [];
  for (const k of new Set([...a.tex.keys(), ...b.tex.keys()])) if (a.tex.get(k) !== b.tex.get(k)) d.push(`tex ${k}: ${a.tex.get(k) || 0} -> ${b.tex.get(k) || 0}`);
  for (const k of new Set([...a.sel.keys(), ...b.sel.keys()])) if (a.sel.get(k) !== b.sel.get(k)) d.push(`sel ${k}: ${a.sel.get(k) || '-'} -> ${b.sel.get(k) || '-'}`);
  console.log(`[${LA.name}]${d.length ? '\n  ' + d.join('\n  ') : ' unchanged'}`);
}
