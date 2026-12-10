// Подбор сдвига образца (dz, dy) по профилям крыши и днища корпуса и сравнение задних стенок.
// node hull_fit.js <rhs res1.obj> <src/source/obj/hull.obj>
'use strict';
const fs = require('fs');

function tris(file, keep) {
  const V = [], T = [];
  let obj = '', mat = '';
  for (const l of fs.readFileSync(file, 'utf8').split('\n')) {
    const t = l.split(' ');
    if (t[0] === 'v') V.push(t.slice(1, 4).map(Number));
    else if (t[0] === 'o') obj = t[1];
    else if (t[0] === 'usemtl') mat = t[1];
    else if (t[0] === 'f' && keep(obj, mat)) {
      const c = t.slice(1).map(s => V[+s.split('/')[0] - 1]);
      for (let i = 1; i + 1 < c.length; i++) T.push([c[0], c[i], c[i + 1]]);
    }
  }
  if (!T.length) throw new Error('нет граней в ' + file);
  return T;
}
function hits(T, x, z) {                                   // все y пересечения вертикального луча
  const r = [];
  for (const [a, b, c] of T) {
    const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
    if (Math.abs(d) < 1e-9) continue;
    const u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d;
    const v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d;
    const w = 1 - u - v;
    if (u >= 0 && v >= 0 && w >= 0) r.push(u * a[1] + v * b[1] + w * c[1]);
  }
  return r;
}

const R = tris(process.argv[2], o => o.startsWith('rhs|camo1'));
// у образца меш Chassis — только верхняя палуба; низ корпуса лежит в SprutSDM под материалом RU_3SPRUT
const B = tris(process.argv[3], (o, m) => /^hull.01.Chassis./.test(o) || (/^hull.01.SprutSDM./.test(o) && /3SPRUT/.test(m)));
const xs = [0.23, 0.61, 1.07, -0.23, -0.61, -1.07];
const prof = (T, dz, dy, z) => xs.map(x => {
  const h = hits(T, x, z - dz);
  return h.length ? [Math.max(...h) + dy, Math.min(...h) + dy] : null;
});
const zs = [];
for (let z = -3.0; z <= 3.8; z += 0.05) zs.push(z);
const RP = zs.map(z => prof(R, 0, 0, z));
function score(dz, dy) {                                   // средняя по лучшим 80 % замеров и медиана
  const e = [];
  zs.forEach((z, i) => prof(B, dz, dy, z).forEach((q, j) => {
    const r = RP[i][j];
    if (q && r) e.push(Math.abs(q[0] - r[0]), Math.abs(q[1] - r[1]));
  }));
  e.sort((a, b) => a - b);
  const m = e.slice(0, Math.floor(e.length * 0.8));
  return [m.reduce((a, b) => a + b, 0) / m.length, e[Math.floor(e.length / 2)], e.length];
}
let best = [9];
for (let dz = 0.20; dz <= 0.62; dz += 0.02) {
  for (let dy = -0.10; dy <= 0.061; dy += 0.02) {
    const s = score(dz, dy);
    if (s[0] < best[0]) best = [s[0], +dz.toFixed(2), +dy.toFixed(2), s[1], s[2]];
  }
}
const [mean, dz, dy, median, n] = best;
console.log('лучший сдвиг: dz', dz, 'dy', dy, '| средняя (80 %)', mean.toFixed(4), 'медиана', median.toFixed(4), 'замеров', n);
console.log('z | крыша донор/СДМ (x=0,61) | днище донор/СДМ (x=0,23)');
for (let z = -3.0; z <= 3.8; z += 0.4) {
  const a = prof(R, 0, 0, z), b = prof(B, dz, dy, z);
  const f = (p, j, k) => (p[j] ? p[j][k].toFixed(2) : ' -  ');
  console.log(z.toFixed(1), f(a, 1, 0), f(b, 1, 0), ' ', f(a, 0, 1), f(b, 0, 1));
}
console.log('--- задний край палубы и днища');
for (const x of [0.23, 0.61, 1.07]) {
  for (const [name, T, z0, y0] of [['донор', R, 0, 0], ['СДМ', B, dz, dy]]) {
    let top = null, bot = null;
    for (let z = -3.7; z <= -2.0; z += 0.01) {
      const h = hits(T, x, z - z0).map(v => v + y0);
      if (top === null && h.some(v => v > 1.6)) top = z;
      if (bot === null && h.some(v => v < 0.8)) bot = z;
    }
    console.log('x', x, name, 'палуба с z', top && top.toFixed(2), 'днище с z', bot && bot.toFixed(2));
  }
}
