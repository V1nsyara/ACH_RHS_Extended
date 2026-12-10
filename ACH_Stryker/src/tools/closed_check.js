// Замкнутость теней и выпуклость тел: сравнение до и после hull_build.js.
// node closed_check.js <до.p3d> <после.p3d>
'use strict';
const M_ = require('../../../ACH_Typhoon/src/tools/mlod.js');
const [before, after] = process.argv.slice(2);

function openEdges(L) {
  const key = (i) => M_.pt(L, i).map(x => Math.round(x * 1e4)).join(',');
  const e = new Map();
  for (const f of L.faces) for (let k = 0; k < f.n; k++) {
    const a = key(f.v[k][0]), b = key(f.v[(k + 1) % f.n][0]);
    if (a === b) continue;
    const id = a < b ? a + '|' + b : b + '|' + a;
    e.set(id, (e.get(id) || 0) + (a < b ? 1 : -1));
  }
  return [...e.values()].filter(v => v !== 0).length;
}
// тела: насколько точки выступают за плоскости граней своего тела (м)
function convexity(L) {
  const res = [];
  for (const s of M_.selections(L).filter(s => /^component\d+$/i.test(s.name))) {
    const set = new Set(s.pts);
    const faces = L.faces.filter(f => [...Array(f.n).keys()].every(k => set.has(f.v[k][0])));
    const P = s.pts.map(i => M_.pt(L, i));
    const c = [0, 1, 2].map(k => P.reduce((t, p) => t + p[k], 0) / P.length);
    let worst = 0;
    for (const f of faces) {
      const [a, b, d] = [0, 1, 2].map(k => M_.pt(L, f.v[k][0]));
      const u = b.map((x, k) => x - a[k]), v = d.map((x, k) => x - a[k]);
      let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const l = Math.hypot(...n);
      if (l < 1e-8) continue;
      n = n.map(x => x / l);
      if (n.reduce((t, x, k) => t + x * (c[k] - a[k]), 0) > 0) n = n.map(x => -x);
      for (const p of P) worst = Math.max(worst, n.reduce((t, x, k) => t + x * (p[k] - a[k]), 0));
    }
    res.push({ name: s.name, worst });
  }
  return res;
}

const A = M_.read(before), B = M_.read(after);
for (const L of B.lods) {
  const o = A.lods.find(x => x.name === L.name);
  if (!o || !L.faces.length) continue;
  if (/^Shadow|^res 1\d{10,}/.test(L.name)) console.log('%s: открытых рёбер было %d, стало %d', L.name, openEdges(o), openEdges(L));
  if (/Geometry/.test(L.name)) {
    const bad = (m) => convexity(m).filter(r => r.worst > 0.01);
    const now = bad(L);
    console.log('%s: невыпуклых тел было %d, стало %d%s', L.name, bad(o).length, now.length,
      now.length ? '  худшие: ' + now.sort((a, b) => b.worst - a.worst).slice(0, 6).map(r => `${r.name} ${r.worst.toFixed(3)}`).join(', ') : '');
    if (L.name === 'Geometry') {
      const mass = (m) => { const t = m.tags.find(x => x.name === '#Mass#').data; let s = 0; for (let i = 0; i < t.length; i += 4) s += t.readFloatLE(i); return Math.round(s); };
      console.log('масса: было %d кг, стало %d кг', mass(o), mass(L));
    }
  }
}
