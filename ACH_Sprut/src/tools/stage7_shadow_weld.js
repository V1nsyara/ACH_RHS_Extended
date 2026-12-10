// Шаг сборки vkit (vehicle.json, steps): закрывает рёбра теней, открытые по индексам вершин.
// Binarize ругается «Opposite edge … shadow geometry is not closed», хотя `vkit check` (сварка по положению) тени считает замкнутыми:
// соседние свои тела теней держат вершины в 2–6 мм друг от друга, но не общими. Здесь концы открытых рёбер
// сводятся в одну вершину (ближайшую в допуске), вырожденные грани и осиротевшие точки убираются.
// Правит только копию модели в песочнице; MLOD в addons не меняется.
'use strict';
const path = require('path');
const kit = path.resolve(__dirname, '..', '..', '..', '_kit', 'lib');
const M = require(path.join(kit, 'mlod_edit.js'));

const TOL = 0.006; // м

function openEdges(L) {
  const set = new Set();
  for (const f of L.faces) for (let k = 0; k < f.n; k++) set.add(f.v[k][0] + ',' + f.v[(k + 1) % f.n][0]);
  const out = [];
  for (const key of set) { const [a, b] = key.split(',').map(Number); if (!set.has(b + ',' + a)) out.push([a, b]); }
  return out;
}

function weldLod(L) {
  const before = openEdges(L).length;
  if (!before) return null;
  const nP = L.points.length / 3;
  const P = (i) => [L.points[i * 3], L.points[i * 3 + 1], L.points[i * 3 + 2]];
  const dist = (a, b) => { const p = P(a), q = P(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); };
  // индекс точек по сетке
  const cell = (p) => p.map(x => Math.round(x / TOL));
  const grid = new Map();
  for (let i = 0; i < nP; i++) { const k = cell(P(i)).join(','); (grid.get(k) || grid.set(k, []).get(k)).push(i); }
  const near = (i) => {
    const c = cell(P(i)), r = [];
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++)
      for (const j of grid.get(`${c[0] + dx},${c[1] + dy},${c[2] + dz}`) || []) if (j !== i && dist(i, j) < TOL) r.push(j);
    return r;
  };
  const map = Int32Array.from({ length: nP }, (_, i) => i);
  const root = (i) => { while (map[i] !== i) i = map[i]; return i; };
  const ends = new Set(openEdges(L).flat());
  for (const i of [...ends].sort((a, b) => a - b)) {
    const cand = near(i).map(root).filter(j => j !== root(i));
    if (cand.length) { const j = Math.min(root(i), ...cand); const ri = root(i); for (const c of [ri, ...cand]) if (c !== j) map[c] = j; }
  }
  const delFace = new Uint8Array(L.faces.length);
  let welded = 0;
  for (let i = 0; i < nP; i++) if (root(i) !== i) welded++;
  L.faces.forEach((f, fi) => {
    for (let k = 0; k < f.n; k++) f.v[k][0] = root(f.v[k][0]);
    if (f.n === 3 && (f.v[0][0] === f.v[1][0] || f.v[1][0] === f.v[2][0] || f.v[0][0] === f.v[2][0])) delFace[fi] = 1;
  });
  const del = M.deleteInLod(L, delFace, new Uint8Array(nP).fill(1));
  const after = openEdges(L).length;
  return { before, after, welded, removedFaces: del.removedFaces, removedPoints: del.removedPoints };
}

// fn(файл) для steps
function weld(file) {
  const m = M.read(file);
  const out = [];
  for (const L of m.lods) {
    if (!L.name.startsWith('Shadow')) continue;
    const r = weldLod(L);
    if (r) out.push(`${L.name}: открытых рёбер ${r.before} → ${r.after}, сварено точек ${r.welded}, убрано граней ${r.removedFaces}, точек ${r.removedPoints}`);
  }
  if (out.length) M.write(m, file);
  return out;
}

module.exports = { weld, weldLod, openEdges };
