// Связные куски объекта OBJ образца (сварка по положению), в координатах донора (z+0.32, y-0.04).
const fs = require('fs');
const [file, re] = [process.argv[2], new RegExp(process.argv[3])];
const V = [], F = []; let obj = '';
for (const l of fs.readFileSync(file, 'utf8').split('\n')) { const t = l.split(' '); if (t[0] === 'v') V.push(t.slice(1, 4).map(Number)); else if (t[0] === 'o') obj = t[1]; else if (t[0] === 'f' && re.test(obj)) F.push(t.slice(1).map(s => +s.split('/')[0] - 1)); }
const key = v => V[v].map(x => Math.round(x * 2000)).join(','); const id = new Map(), p = [];
const find = i => { while (p[i] !== i) i = p[i] = p[p[i]]; return i; };
const T = F.map(f => f.map(v => { const k = key(v); if (!id.has(k)) { id.set(k, p.length); p.push(p.length); } return id.get(k); }));
for (const t of T) for (const v of t) p[find(v)] = find(t[0]);
const C = new Map();
T.forEach((t, i) => { const r = find(t[0]); const c = C.get(r) || C.set(r, { n: 0, a: 0, lo: [9, 9, 9], hi: [-9, -9, -9] }).get(r); c.n++;
  const q = F[i].map(v => V[v]); const u = q[1].map((x, k) => x - q[0][k]), w = q[2].map((x, k) => x - q[0][k]); c.a += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2;
  for (const x of q) for (let k = 0; k < 3; k++) { const y = x[k] + [0, -0.04, 0.32][k]; c.lo[k] = Math.min(c.lo[k], y); c.hi[k] = Math.max(c.hi[k], y); } });
const L = [...C.values()];
console.log('треугольников', F.length, 'кусков', L.length, 'площадь', L.reduce((a, c) => a + c.a, 0).toFixed(1), 'м2');
const bars = L.filter(c => { const d = c.hi.map((x, k) => x - c.lo[k]).sort((a, b) => a - b); return d[2] > 0.3 && d[1] < 0.06; });
console.log('прутьев/планок (длина>0.3, сечение<6 см):', bars.length, 'суммарная длина', bars.reduce((a, c) => a + Math.max(...c.hi.map((x, k) => x - c.lo[k])), 0).toFixed(0), 'м');
console.log('крупные куски (площадь):');
for (const c of L.sort((a, b) => b.a - a.a).slice(0, +process.argv[4] || 12)) console.log(' t' + c.n, 'A' + c.a.toFixed(2), 'x', c.lo[0].toFixed(2), c.hi[0].toFixed(2), 'y', c.lo[1].toFixed(2), c.hi[1].toFixed(2), 'z', c.lo[2].toFixed(2), c.hi[2].toFixed(2));
