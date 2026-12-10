// Points shared by two bones that are not ancestor/descendant (Binarize: "vertices of bone A are shared with bone B").
// usage: node check_bones.js <p3d> <anims.json (skeleton source)>
'use strict';
const m = require('./mlod.js');
const M = m.read(process.argv[2]);
const J = JSON.parse(require('fs').readFileSync(process.argv[3], 'utf8'));
const parent = new Map(J.bones.map(b => [b.name.toLowerCase(), b.parent.toLowerCase()]));
const anc = (a) => { const s = new Set(); let x = parent.get(a); while (x) { s.add(x); x = parent.get(x); } return s; };
const related = (a, b) => anc(a).has(b) || anc(b).has(a);
for (const L of M.lods) {
  const S = m.selections(L).filter(s => parent.has(s.name.toLowerCase()) && s.pts.length);
  const owner = new Map(); const bad = new Map();
  for (const s of S) for (const p of s.pts) { const o = owner.get(p) || []; for (const q of o) if (!related(q, s.name.toLowerCase())) { const k = [q, s.name.toLowerCase()].sort().join(' + '); bad.set(k, (bad.get(k) || 0) + 1); } o.push(s.name.toLowerCase()); owner.set(p, o); }
  if (bad.size) console.log(`[${L.name}] ` + [...bad].map(([k, n]) => `${k}: ${n}`).join('; '));
}
console.log('done');
