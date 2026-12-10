// K53949 shadow check, EXTERIOR (2026-11-15): outer body faces turned to the sun; fraction whose sun ray is blocked by the
// Shadow 10000 volume (includes normal shadows under overhangs; compare against the previous build). usage: node k53949_shadowcheck_skin.js <mlod.js> <p3d>
// exterior self-shadow: outer body faces turned to the sun; is the sun ray from the face blocked by the shadow volume?
const m = require(process.argv[2]); const M = m.read(process.argv[3]);
const S = M.lods.find(l => l.name === 'Shadow 10000'); const R = M.lods.find(l => l.name === 'res 0');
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
function blocked(p, d) { for (const pl of P) { let t0 = 0.003, t1 = 20; for (const q of pl) { const nn = q.n.map(x => x * pl.sign);
      const num = nn.reduce((t, v, j) => t + v * (p[j] - q.a[j]), 0), den = nn.reduce((t, v, j) => t + v * d[j], 0);
      if (Math.abs(den) < 1e-12) { if (num < 0) { t0 = 1; t1 = 0; break; } continue; }
      const t = -num / den; if (den > 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t); if (t0 > t1) break; }
    if (t0 <= t1) return true; } return false; }
const SUNS = [[0.25, 1, 0.15], [1, 0.45, 0.3], [-0.9, 0.6, -0.4]].map(v => { const l = Math.hypot(...v); return v.map(x => x / l); });
let n = 0, bad = 0; const where = {};
for (const f of R.faces) {
  if (!/K53949_body/i.test(f.tex)) continue;
  const ps = Array.from({ length: f.n }, (_, k) => m.pt(R, f.v[k][0])); const c = [0, 1, 2].map(j => ps.reduce((s, p) => s + p[j], 0) / f.n);
  const u = [0, 1, 2].map(j => ps[1][j] - ps[0][j]), v = [0, 1, 2].map(j => ps[2][j] - ps[0][j]);
  const x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const l = Math.hypot(...x); if (l < 1e-9) continue;
  const nv = x.map(q => -q / l); // visible-side normal
  // outer skin only: faces looking away from the vehicle axis (and not into the capsule)
  const ax = [c[0], c[1] - 1.6, 0]; const al = Math.hypot(...ax) || 1; if ((nv[0] * ax[0] + nv[1] * ax[1]) / al < 0.3) continue;
  for (const sd of SUNS) { if (nv[0] * sd[0] + nv[1] * sd[1] + nv[2] * sd[2] < 0.25) continue; n++;
    const p = c.map((q, j) => q + nv[j] * 0.002);
    if (blocked(p, sd)) { bad++; const k = `${c[1] > 2.5 ? 'roof' : Math.abs(c[0]) > 1.0 ? 'side' : c[2] < -1.4 ? 'hood/front' : 'other'} z${(Math.round(c[2] * 2) / 2).toFixed(1)}`; where[k] = (where[k] || 0) + 1; } }
}
console.log('outer faces x sun dirs facing the sun', n, 'self-shadowed', bad, (bad / n * 100).toFixed(1) + '%');
console.log(Object.entries(where).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([k, v]) => `${k}:${v}`).join('  '));
