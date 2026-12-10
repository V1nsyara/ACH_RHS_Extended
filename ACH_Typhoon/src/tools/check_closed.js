// Edge-manifold check of LODs that must be closed (shadow volumes, convex components).
// usage: node check_closed.js <p3d> [lodName...]  -> per LOD: open edges, non-manifold edges, wrongly oriented pairs
'use strict';
const m = require('./mlod.js');
const M = m.read(process.argv[2]);
const names = process.argv.slice(3);
for (const L of M.lods) {
  if (names.length ? !names.includes(L.name) : !(L.res >= 9999 && L.res < 12000)) continue;
  const proxy = new Set(); m.selections(L).filter(s => s.name.startsWith('proxy:')).forEach(s => s.faces.forEach(f => proxy.add(f)));
  const E = new Map();
  L.faces.forEach((f, fi) => { if (proxy.has(fi)) return; for (let k = 0; k < f.n; k++) { const a = f.v[k][0], b = f.v[(k + 1) % f.n][0];
    const key = a < b ? `${a}_${b}` : `${b}_${a}`; const e = E.get(key) || { fwd: 0, rev: 0 }; if (a < b) e.fwd++; else e.rev++; E.set(key, e); } });
  let open = 0, nonman = 0, flip = 0; const ex = [];
  for (const [k, e] of E) { const t = e.fwd + e.rev; if (t === 1) { open++; if (ex.length < 5) ex.push(k); } else if (t > 2) nonman++; else if (e.fwd !== 1) flip++; }
  console.log(`[${L.name} ${L.res}] faces=${L.faces.length - proxy.size} edges=${E.size} open=${open} nonManifold=${nonman} sameDirection=${flip}${ex.length ? ' e.g. ' + ex.map(k => k.split('_').map(p => m.pt(L, +p).map(c => c.toFixed(3)).join(',')).join('→')).join('; ') : ''}`);
}
