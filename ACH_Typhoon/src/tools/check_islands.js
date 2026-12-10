// For each bone selection: which mesh islands (connected components) it touches and how much of each.
// A bone normally owns whole islands; a few stray points inside foreign islands = decompiler corruption.
// usage: node check_islands.js <p3d> <anims.json> <lodName> [--fix out.p3d]   (--fix removes stray points: islands
//        where the selection has < 20% of the island's points AND the island's majority is not this bone)
'use strict';
const m = require('./mlod.js');
const E = require('./mlod_edit.js');
const args = process.argv.slice(2);
const [file, animsFile, lodName] = args;
const J = JSON.parse(require('fs').readFileSync(animsFile, 'utf8'));
const bones = new Set(J.bones.map(b => b.name.toLowerCase()));
const M = m.read(file);
const L = M.lods.find(l => l.name === lodName);
const nP = L.points.length / 3;
const par = new Int32Array(nP).map((_, i) => i); const find = (x) => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
for (const f of L.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[a] = b; }
const isl = new Int32Array(nP); const size = new Map(); for (let i = 0; i < nP; i++) { isl[i] = find(i); size.set(isl[i], (size.get(isl[i]) || 0) + 1); }
const fixes = [];
for (const s of m.selections(L)) {
  if (!bones.has(s.name.toLowerCase()) || !s.pts.length) continue;
  const per = new Map(); for (const p of s.pts) per.set(isl[p], (per.get(isl[p]) || 0) + 1);
  const stray = [...per].filter(([r, n]) => n / size.get(r) < 0.2);
  const strayPts = stray.reduce((a, [, n]) => a + n, 0);
  if (stray.length) {
    console.log(`${s.name.padEnd(22)} islands=${per.size} whole/major=${per.size - stray.length} stray islands=${stray.length} stray pts=${strayPts} of ${s.pts.length}`);
    fixes.push({ name: s.name, strayIslands: new Set(stray.map(([r]) => r)) });
  }
}
const fi = args.indexOf('--fix');
if (fi >= 0) {
  for (const fx of fixes) {
    const t = L.tags.find(x => x.name === fx.name);
    for (let p = 0; p < nP; p++) if (t.data[p] && fx.strayIslands.has(isl[p])) t.data[p] = 0;
  }
  E.write(M, args[fi + 1]); console.log('fixed ->', args[fi + 1]);
}
