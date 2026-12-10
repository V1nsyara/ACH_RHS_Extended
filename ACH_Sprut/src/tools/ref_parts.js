// Связные куски башни образца СДМ по узлам: что в СДМ новое по сравнению со «Спрут-СД» образца.
// Координаты донора (X влево, Y вверх, Z вперёд): образец + (0; -0,04; +0,32). Только чтение src/source.
// node ref_parts.js <src/source/obj> [выход.json]
'use strict';
const fs = require('fs'), path = require('path');
const [dir, out] = process.argv.slice(2);
const SHIFT = [0, -0.04, 0.32];

function load(file, meshRe) {
  const V = [], F = []; let obj = '';
  for (const l of fs.readFileSync(file, 'utf8').split('\n')) {
    const t = l.trim().split(/\s+/);
    if (t[0] === 'v') V.push(t.slice(1, 4).map((x, k) => +x + SHIFT[k]));
    else if (t[0] === 'o') obj = t[1];
    else if (t[0] === 'f') { const m = meshRe.exec(obj); if (m) F.push({ node: obj.split('|')[3] || obj.split('|')[2], mesh: obj.split('|')[2], v: t.slice(1).map((s) => +s.split('/')[0] - 1) }); }
  }
  return { V, F };
}

function pieces({ V, F }) {
  const key = (i) => V[i].map((x) => Math.round(x * 1000)).join(',');
  const par = new Map();
  const find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
  const fk = F.map((f) => f.v.map((i) => f.node + ':' + key(i)));
  for (const ks of fk) { for (const k of ks) if (!par.has(k)) par.set(k, k); for (const k of ks) par.set(find(k), find(ks[0])); }
  const m = new Map();
  F.forEach((f, i) => {
    const r = find(fk[i][0]);
    let c = m.get(r);
    if (!c) m.set(r, c = { node: f.node, mesh: f.mesh, n: 0, lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9], faces: [] });
    c.n++; c.faces.push(i);
    for (const v of f.v) for (let k = 0; k < 3; k++) { c.lo[k] = Math.min(c.lo[k], V[v][k]); c.hi[k] = Math.max(c.hi[k], V[v][k]); }
  });
  return [...m.values()];
}

const sdm = load(path.join(dir, 'turret_sdm.obj'), /\|01\|Turret_SDM\|/);
const sd = load(path.join(dir, 'turret_sd.obj'), /\|01\|Turret_SD\|/);
const A = pieces(sdm), B = pieces(sd);
const same = (a, b) => [0, 1, 2].every((k) => Math.abs(a.lo[k] - b.lo[k]) < 0.015 && Math.abs(a.hi[k] - b.hi[k]) < 0.015);
for (const a of A) a.isNew = !B.some((b) => same(a, b));
const f = (c) => `x ${c.lo[0].toFixed(2).padStart(5)}..${c.hi[0].toFixed(2).padStart(5)} y ${c.lo[1].toFixed(2)}..${c.hi[1].toFixed(2)} z ${c.lo[2].toFixed(2).padStart(5)}..${c.hi[2].toFixed(2).padStart(5)}`;
const nodes = [...new Set(A.map((c) => c.node))];
for (const n of nodes) {
  const list = A.filter((c) => c.node === n), fresh = list.filter((c) => c.isNew);
  const all = { lo: [0, 1, 2].map((k) => Math.min(...list.map((c) => c.lo[k]))), hi: [0, 1, 2].map((k) => Math.max(...list.map((c) => c.hi[k]))) };
  console.log(`\n== узел ${n}: кусков ${list.length} (новых ${fresh.length}), треугольников ${list.reduce((s, c) => s + c.n, 0)}; габарит ${f(all)}`);
  for (const c of fresh.sort((a, b) => b.n - a.n).slice(0, 45)) console.log(`   ${String(c.n).padStart(4)} ${f(c)}`);
}
const gone = B.filter((b) => !A.some((a) => same(a, b)));
console.log(`\n== есть только в «Спрут-СД» образца: ${gone.length} кусков`);
for (const c of gone.sort((a, b) => b.n - a.n).slice(0, 25)) console.log(`   ${String(c.n).padStart(4)} ${c.node.padEnd(12)} ${f(c)}`);
if (out) fs.writeFileSync(out, JSON.stringify({ shift: SHIFT, pieces: A.map((c) => ({ node: c.node, n: c.n, lo: c.lo, hi: c.hi, isNew: c.isNew, faces: c.faces })) }));
