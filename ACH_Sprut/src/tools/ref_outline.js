// Контур плоского куска образца (рамка кронштейна, лист): внешняя граница и окна самой большой грани-плоскости.
// Только замеры: размеры переносятся в src/blender/shape вручную. Координаты донора (образец + (0; -0,04; +0,32)).
// node ref_outline.js <obj> <regex объекта> <x0,x1,y0,y1,z0,z1 — коробка центров кусков> [макс. кусков]
'use strict';
const fs = require('fs');
const [file, re, boxArg, limit = '8'] = process.argv.slice(2);
if (!boxArg) throw new Error('node ref_outline.js <obj> <regex> <x0,x1,y0,y1,z0,z1> [кусков]');
const box = boxArg.split(',').map(Number);
const SHIFT = [0, -0.04, 0.32];
const V = [], F = []; let obj = '';
for (const l of fs.readFileSync(file, 'utf8').split('\n')) {
  const t = l.trim().split(/\s+/);
  if (t[0] === 'v') V.push(t.slice(1, 4).map((x, k) => +x + SHIFT[k]));
  else if (t[0] === 'o') obj = t[1];
  else if (t[0] === 'f' && new RegExp(re).test(obj)) F.push(t.slice(1).map((s) => +s.split('/')[0] - 1));
}
const key = (i) => V[i].map((x) => Math.round(x * 2000)).join(',');
const par = new Map();
const find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
const fk = F.map((f) => f.map(key));
for (const ks of fk) { for (const k of ks) if (!par.has(k)) par.set(k, k); for (const k of ks) par.set(find(k), find(ks[0])); }
const groups = new Map();
fk.forEach((ks, i) => { const r = find(ks[0]); if (!groups.has(r)) groups.set(r, []); groups.get(r).push(i); });

const sub = (a, b) => a.map((x, k) => x - b[k]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a.reduce((s, x, k) => s + x * b[k], 0);
let shown = 0;
for (const faces of groups.values()) {
  const ids = faces.flatMap((i) => F[i]);
  const lo = [0, 1, 2].map((k) => Math.min(...ids.map((i) => V[i][k]))), hi = [0, 1, 2].map((k) => Math.max(...ids.map((i) => V[i][k])));
  const mid = lo.map((x, k) => (x + hi[k]) / 2);
  if (![0, 1, 2].every((k) => mid[k] >= box[2 * k] && mid[k] <= box[2 * k + 1])) continue;
  if (shown++ >= +limit) break;
  // плоскости куска: грани с одной нормалью и смещением; берём самую большую по площади
  const planes = new Map();
  for (const i of faces) {
    const [a, b, c] = F[i].map((j) => V[j]);
    const n = cross(sub(b, a), sub(c, a)), area = Math.hypot(...n) / 2;
    if (area < 1e-9) continue;
    const u = n.map((x) => x / (2 * area));
    const k = u.map((x) => Math.round(x * 25)).join(',') + '|' + Math.round(dot(u, a) * 300);
    const p = planes.get(k) || planes.set(k, { n: u, area: 0, faces: [] }).get(k);
    p.area += area; p.faces.push(i);
  }
  const best = [...planes.values()].sort((a, b) => b.area - a.area)[0];
  const edges = new Map();
  for (const i of best.faces) for (let j = 0; j < F[i].length; j++) {
    const a = F[i][j], b = F[i][(j + 1) % F[i].length], k = [key(a), key(b)].sort().join('/');
    if (edges.has(k)) edges.delete(k); else edges.set(k, [a, b]);
  }
  const next = new Map(); for (const [a, b] of edges.values()) next.set(key(a), [a, b]);
  const loops = [];
  while (next.size) {
    let [k, [a]] = next.entries().next().value; const loop = [];
    while (next.has(k)) { const [p, q] = next.get(k); next.delete(k); loop.push(p); k = key(q); }
    loops.push(loop);
  }
  const f2 = (x) => x.toFixed(3);
  console.log(`\nкусок: граней ${faces.length}; x ${f2(lo[0])}..${f2(hi[0])} y ${f2(lo[1])}..${f2(hi[1])} z ${f2(lo[2])}..${f2(hi[2])}; плоскость: нормаль ${best.n.map((x) => x.toFixed(2)).join(' ')}, граней ${best.faces.length}`);
  for (const loop of loops) console.log('  контур ' + loop.map((i) => `(${V[i].map(f2).join(' ')})`).join(' '));
}
