// Проверка корпуса после hull_build.js: «висящие» куски (ни с чем не соприкасаются) в видимых LOD'ах.
// node hull_check.js <до.p3d> <после.p3d> [LOD]
// Печатает куски, которые после правки ни с чем не касаются, а до правки касались (по текстуре и размеру).
'use strict';
const M_ = require('../../../ACH_Typhoon/src/tools/mlod.js');
const [before, after, lodName = 'res 1'] = process.argv.slice(2);
const GAP = Number(process.env.GAP) || 0.012;
const FLOOR = 1.45;                 // проверяется только то, что целиком выше: всё, что уходит ниже, считается закреплённым

function loose(file) {
  const L = M_.read(file).lods.find(l => l.name === lodName);
  const proxy = new Set(M_.selections(L).filter(s => s.name.startsWith('proxy:')).flatMap(s => s.faces));
  const faces = L.faces.map((f, i) => i).filter(i => !proxy.has(i));
  const key = (p) => M_.pt(L, p).map(x => Math.round(x * 1e4)).join(',');
  const parent = new Map();
  const find = (a) => { while (parent.get(a) !== a) { parent.set(a, parent.get(parent.get(a))); a = parent.get(a); } return a; };
  for (const i of faces) {
    const f = L.faces[i], ks = [];
    for (let k = 0; k < f.n; k++) ks.push(key(f.v[k][0]));
    for (const k of ks) if (!parent.has(k)) parent.set(k, k);
    for (const k of ks.slice(1)) parent.set(find(k), find(ks[0]));
  }
  const isl = new Map();
  for (const i of faces) { const r = find(key(L.faces[i].v[0][0])); (isl.get(r) || isl.set(r, []).get(r)).push(i); }
  // точки на поверхности каждого куска с шагом GAP, в пространственной сетке
  const grid = new Map(), cell = (p) => p.map(x => Math.floor(x / GAP));
  const samples = [...isl.values()].map((fs, id) => {
    const pts = [];
    for (const i of fs) {
      const f = L.faces[i];
      const P = Array.from({ length: f.n }, (_, k) => M_.pt(L, f.v[k][0]));
      for (let t = 1; t + 1 < f.n; t++) {
        const [a, b, c] = [P[0], P[t], P[t + 1]];
        const len = Math.max(Math.hypot(...b.map((x, k) => x - a[k])), Math.hypot(...c.map((x, k) => x - a[k])), Math.hypot(...c.map((x, k) => x - b[k])));
        const n = Math.max(1, Math.min(400, Math.ceil(len / (GAP * 0.8))));
        if (Math.max(a[1], b[1], c[1]) < FLOOR) continue;
        for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) { const y = a[1] + (b[1] - a[1]) * u / n + (c[1] - a[1]) * v / n; if (y >= FLOOR) pts.push(a.map((x, k) => x + (b[k] - x) * u / n + (c[k] - x) * v / n)); }
      }
    }
    for (const p of pts) { const k = cell(p).join(','); const s = grid.get(k); if (!s) grid.set(k, id); else if (s !== id) { if (typeof s === 'number') grid.set(k, new Set([s, id])); else s.add(id); } }
    const low = fs.some(i => { const f = L.faces[i]; for (let k = 0; k < f.n; k++) if (M_.pt(L, f.v[k][0])[1] < FLOOR) return true; return false; });
    return { id, faces: fs, pts, low };
  });
  // граф касаний -> куски, не связанные с самым большим
  const g = samples.map((_, i) => i);
  const fg = (a) => { while (g[a] !== a) { g[a] = g[g[a]]; a = g[a]; } return a; };
  for (const s of samples) for (const p of s.pts) {
    const c = cell(p);
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
      const v = grid.get(`${c[0] + dx},${c[1] + dy},${c[2] + dz}`);
      if (v === undefined) continue;
      for (const o of typeof v === 'number' ? [v] : v) if (o !== s.id) g[fg(o)] = fg(s.id);
    }
  }
  const base = samples.find(s => s.low);
  for (const s of samples) if (s.low) g[fg(s.id)] = fg(base.id);
  const size = new Map();
  for (const s of samples) size.set(fg(s.id), (size.get(fg(s.id)) || 0) + s.faces.length);
  const main = [...size].sort((a, b) => b[1] - a[1])[0][0];
  const groups = new Map();
  for (const s of samples) if (fg(s.id) !== main) { const k = fg(s.id); (groups.get(k) || groups.set(k, []).get(k)).push(s); }
  return [...groups.values()].map(list => {
    const lo = [9, 9, 9], hi = [-9, -9, -9];
    for (const s of list) for (const p of s.pts) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); }
    const faces = list.flatMap(s => s.faces);
    const tex = [...new Set(faces.map(i => L.faces[i].tex.split('\\').pop().replace(/^rhsusf_|_co\.paa$/g, '')))].slice(0, 3).join(',');
    return { faces: faces.length, tex, lo, hi, size: hi.map((x, k) => x - lo[k]) };
  });
}

const was = loose(before), now = loose(after);
const same = (a, b) => a.tex === b.tex && Math.abs(a.faces - b.faces) <= 2 && a.size.every((x, k) => Math.abs(x - b.size[k]) < 0.06);
const fresh = now.filter(n => !was.some(w => same(n, w)));
console.log('%s: отдельно висящих групп было %d, стало %d, из них новых %d', lodName, was.length, now.length, fresh.length);
for (const n of fresh.sort((a, b) => b.faces - a.faces))
  console.log('  граней %d  %s  x %s  y %s  zf %s', n.faces, n.tex, ...[0, 1, 2].map(k => (k === 2 ? [-n.hi[2], -n.lo[2]] : [n.lo[k], n.hi[k]]).map(v => v.toFixed(2)).join('..')));
