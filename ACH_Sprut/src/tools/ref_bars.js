// Разбор навесной брони образца на листы и прутья: ось, длина, сечение и плоскость каждого куска.
// Только замеры: числа переносятся в src/blender/shape вручную. Координаты донора (образец + (0; -0,04; +0,32)).
// node ref_bars.js <obj> <regex объекта> [--list <regex стороны: L|R|C>]
'use strict';
const fs = require('fs');
const [file, re] = process.argv.slice(2);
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

// главные оси куска (по вершинам): итерации степенным методом
function axes(P) {
  const c = [0, 1, 2].map((k) => P.reduce((s, p) => s + p[k], 0) / P.length);
  const C = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  for (const p of P) { const d = p.map((x, k) => x - c[k]); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) C[i][j] += d[i] * d[j]; }
  const eig = (M) => { let v = [0.57, 0.58, 0.59]; for (let it = 0; it < 80; it++) { const w = M.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]); const n = Math.hypot(...w) || 1; v = w.map((x) => x / n); } const w = M.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]); return { v, l: w[0] * v[0] + w[1] * v[1] + w[2] * v[2] }; };
  const a = eig(C);
  const D = C.map((r, i) => r.map((x, j) => x - a.l * a.v[i] * a.v[j]));
  const b = eig(D);
  const n = [a.v[1] * b.v[2] - a.v[2] * b.v[1], a.v[2] * b.v[0] - a.v[0] * b.v[2], a.v[0] * b.v[1] - a.v[1] * b.v[0]];
  const ext = (v) => { const s = P.map((p) => p.reduce((q, x, k) => q + (x - c[k]) * v[k], 0)); return [Math.min(...s), Math.max(...s)]; };
  const e = [a.v, b.v, n].map((v) => ({ v, r: ext(v) }));
  e.sort((x, y) => (y.r[1] - y.r[0]) - (x.r[1] - x.r[0]));
  return { c, e };
}

const list = [...groups.values()].map((faces) => {
  const ids = [...new Set(faces.flatMap((i) => F[i]))], P = ids.map((i) => V[i]);
  const lo = [0, 1, 2].map((k) => Math.min(...P.map((p) => p[k]))), hi = [0, 1, 2].map((k) => Math.max(...P.map((p) => p[k])));
  const { c, e } = axes(P);
  const len = e.map((x) => x.r[1] - x.r[0]);
  const a = e[0].v.map((x) => x * (e[0].v.reduce((s, y) => (Math.abs(y) > Math.abs(s) ? y : s), 0) < 0 ? -1 : 1));
  const mid = e.reduce((p, x) => p.map((q, k) => q + x.v[k] * (x.r[0] + x.r[1]) / 2), c.slice());
  const p0 = mid.map((x, k) => x - a[k] * len[0] / 2), p1 = mid.map((x, k) => x + a[k] * len[0] / 2);
  const kind = len[1] < 0.075 && len[0] > 0.12 ? 'прут' : len[2] < 0.06 && len[1] >= 0.075 ? 'лист' : 'тело';
  return { n: faces.length, lo, hi, len, p0, p1, normal: e[2].v, kind, mid };
});
const f = (p) => p.map((x) => x.toFixed(2).padStart(5)).join(' ');
const count = {}; for (const c of list) count[c.kind] = (count[c.kind] || 0) + 1;
console.log('кусков', list.length, count, 'треугольников', F.length);
const only = process.argv[4];
for (const [side, test] of [['левый борт (x>0,3)', (c) => c.mid[0] > 0.3], ['правый борт', (c) => c.mid[0] < -0.3], ['середина', (c) => Math.abs(c.mid[0]) <= 0.3]]) {
  if (only && !new RegExp(only).test(side)) continue;
  const S = list.filter(test);
  console.log(`\n=== ${side}: кусков ${S.length}`);
  console.log('-- листы');
  for (const c of S.filter((c) => c.kind === 'лист').sort((a, b) => b.len[0] * b.len[1] - a.len[0] * a.len[1]).slice(0, 25))
    console.log(`  ${String(c.n).padStart(3)} x ${c.lo[0].toFixed(2)}..${c.hi[0].toFixed(2)} y ${c.lo[1].toFixed(2)}..${c.hi[1].toFixed(2)} z ${c.lo[2].toFixed(2)}..${c.hi[2].toFixed(2)}  размеры ${c.len.map((x) => x.toFixed(3)).join('×')}  нормаль ${f(c.normal)}`);
  const bars = S.filter((c) => c.kind === 'прут');
  // прутья по направлению: семьи с общими длиной и ориентацией
  const fam = new Map();
  for (const c of bars) {
    const d = c.p1.map((x, k) => x - c.p0[k]), n = Math.hypot(...d), u = d.map((x) => Math.abs(x / n));
    const dir = u[0] > 0.9 ? 'вдоль X' : u[1] > 0.9 ? 'вдоль Y' : u[2] > 0.9 ? 'вдоль Z' : 'косой ' + u.map((x) => x.toFixed(1)).join('/');
    const k = `${dir} L=${c.len[0].toFixed(2)} s=${c.len[1].toFixed(3)}×${c.len[2].toFixed(3)}`;
    if (!fam.has(k)) fam.set(k, []); fam.get(k).push(c);
  }
  console.log(`-- прутья: ${bars.length}, семей ${fam.size}; суммарно ${bars.reduce((s, c) => s + c.len[0], 0).toFixed(1)} м`);
  for (const [k, g] of [...fam].sort((a, b) => b[1].length * b[1][0].len[0] - a[1].length * a[1][0].len[0]).slice(0, 40)) {
    console.log(`  ${k}  ×${g.length}`);
    console.log('      ' + g.slice(0, 14).map((c) => `(${c.mid.map((x) => x.toFixed(2)).join(' ')})`).join(' ') + (g.length > 14 ? ' …' : ''));
  }
  const rest = S.filter((c) => c.kind === 'тело');
  console.log(`-- прочие тела: ${rest.length}`);
  for (const c of rest.sort((a, b) => b.len[0] * b.len[1] - a.len[0] * a.len[1]).slice(0, 8))
    console.log(`  ${String(c.n).padStart(3)} x ${c.lo[0].toFixed(2)}..${c.hi[0].toFixed(2)} y ${c.lo[1].toFixed(2)}..${c.hi[1].toFixed(2)} z ${c.lo[2].toFixed(2)}..${c.hi[2].toFixed(2)}`);
}
