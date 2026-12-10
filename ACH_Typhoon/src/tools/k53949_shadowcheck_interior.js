// K53949 shadow check, INTERIOR (2026-11-15): rays from eye points inside the vehicle (res 0) to the first visible surface;
// a hit on the own body/chassis/floor is 'lit' if a ray from it toward one of 3 suns does not cross the Shadow 10000 volume.
// Remaining lit points should be window light only. usage: node k53949_shadowcheck_interior.js <mlod.js> <p3d> [lod=res 0] [rays=300]
// What a passenger SEES: rays from eye points inside the vehicle (res 0) -> first hit; for hits on the K53949 body /
// chassis / floor, is the hit point inside the shadow volume (shadowed) or outside (lit = "засвет")?
const m = require(process.argv[2]); const M = m.read(process.argv[3]);
const S = M.lods.find(l => l.name === 'Shadow 10000'); const R = M.lods.find(l => l.name === (process.argv[4] || 'res 0'));
// --- shadow pieces / depth (as profile.js)
const nP = S.points.length / 3; const par = [...Array(nP).keys()]; const find = (x) => { while (par[x] !== x) x = par[x] = par[par[x]]; return x; };
for (const f of S.faces) for (let k = 1; k < f.n; k++) { const a = find(f.v[0][0]), b = find(f.v[k][0]); if (a !== b) par[b] = a; }
const pieces = new Map();
for (const f of S.faces) { const r = find(f.v[0][0]); if (!pieces.has(r)) pieces.set(r, []);
  const [a, b, c] = [0, 1, 2].map(k => m.pt(S, f.v[k][0])); const u = b.map((v, j) => v - a[j]), w = c.map((v, j) => v - a[j]);
  const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; const l = Math.hypot(...n); if (l < 1e-12) continue;
  pieces.get(r).push({ a, n: n.map(x => x / l) }); }
const P = [...pieces.values()];
for (const pl of P) { const c = [0, 0, 0]; pl.forEach(q => q.a.forEach((v, j) => c[j] += v / pl.length));
  const s = pl.reduce((acc, q) => acc + Math.sign(q.n.reduce((t, v, j) => t + v * (c[j] - q.a[j]), 0)), 0); pl.sign = s >= 0 ? 1 : -1; }
const depth = (p) => { let best = -1e9; for (const pl of P) { let d = 1e9; for (const q of pl) d = Math.min(d, pl.sign * q.n.reduce((t, v, j) => t + v * (p[j] - q.a[j]), 0)); best = Math.max(best, d); } return best; };
// --- triangles of the visible LOD (no proxies, no glass)
const T = [];
for (const f of R.faces) { if (!f.tex || /glass|_ca\.paa/i.test(f.tex)) continue;
  const p = Array.from({ length: f.n }, (_, k) => m.pt(R, f.v[k][0])); const own = /K53949_(body|chassis|floor|lining|metal|lamp)/i.test(f.tex);
  for (let k = 1; k + 1 < f.n; k++) T.push([p[0], p[k], p[k + 1], own]); }
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
function cast(o, d) { let best = 1e9, hit = null;
  for (const [a, b, c, own] of T) { const e1 = sub(b, a), e2 = sub(c, a), pv = cr(d, e2), det = dt(e1, pv); if (Math.abs(det) < 1e-12) continue;
    const inv = 1 / det, tv = sub(o, a), u = dt(tv, pv) * inv; if (u < 0 || u > 1) continue; const qv = cr(tv, e1), v = dt(d, qv) * inv; if (v < 0 || u + v > 1) continue;
    const t = dt(e2, qv) * inv; if (t > 0.02 && t < best) { best = t; hit = own; } }
  return hit === null ? null : { t: best, own: hit }; }
// sun-ray shadow test: blocked if the ray p + t*sun (t in 0.01..20) passes through any convex piece
const SUNS = [[0.25, 1, 0.15], [1, 0.45, 0.3], [-0.9, 0.6, -0.4]].map(v => { const l = Math.hypot(...v); return v.map(x => x / l); });
function blocked(p, d) { for (const pl of P) { let t0 = 0.0005, t1 = 20; for (const q of pl) { const nn = q.n.map(x => x * pl.sign);
      const num = nn.reduce((t, v, j) => t + v * (p[j] - q.a[j]), 0), den = nn.reduce((t, v, j) => t + v * d[j], 0);
      if (Math.abs(den) < 1e-12) { if (num < 0) { t0 = 1; t1 = 0; break; } continue; }
      const t = -num / den; if (den > 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t); if (t0 > t1) break; }
    if (t0 <= t1) return true; } return false; }
const eyes = { driver: [0.64, 2.25, -0.42], commander: [-0.63, 2.33, -0.5], troopL: [0.7, 2.25, 1.2], troopR: [-0.7, 2.25, 1.2], aisle: [0, 2.2, 0.6] };
const NR = +process.argv[5] || 400; const ga = Math.PI * (3 - Math.sqrt(5));
let tot = 0, lit = 0; const where = {};
for (const [name, o] of Object.entries(eyes)) { let n = 0, l = 0;
  for (let i = 0; i < NR; i++) { const y = 1 - (i + 0.5) / NR * 2, r = Math.sqrt(1 - y * y), th = ga * i; const d = [Math.cos(th) * r, y, Math.sin(th) * r];
    const h = cast(o, d); if (!h || !h.own) continue; const p = o.map((v, j) => v + d[j] * h.t); n++;
    if (SUNS.some(sd => !blocked(p, sd))) { l++; const k = `${p[0] > 0.9 ? '+x wall' : p[0] < -0.9 ? '-x wall' : p[1] > 2.4 ? 'ceiling' : p[1] < 1.3 ? 'floor' : 'other'} z${(Math.round(p[2] * 2) / 2).toFixed(1)}`; where[k] = (where[k] || 0) + 1; } }
  console.log(name.padEnd(10), 'own-surface hits', n, 'lit by some sun dir', l, (l / Math.max(n, 1) * 100).toFixed(1) + '%'); tot += n; lit += l; }
console.log('TOTAL', tot, 'lit', lit, (lit / tot * 100).toFixed(1) + '%');
console.log(Object.entries(where).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, v]) => `${k}:${v}`).join('  '));
