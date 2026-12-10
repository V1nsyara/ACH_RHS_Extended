// Дымовые мортирки веером (2026-12-04, окончательная v1): оси 16 труб = направлениям вылета, как у RHS (±13°, 25°, 49°, 63°, подъём 16°).
// То же записано в blender/turret/turret.py (smoke), а этот скрипт один раз повернул трубы в готовом turret.obj с развёрткой, чтобы не
// перезапекать атлас: каждая труба повёрнута вокруг своего основания на пластине. Повторный запуск ничего не меняет (трубы уже по оси).
// node smoke_fan.js            (правит src/models/turret/turret.obj и pivots.json на месте)
'use strict';
const fs = require('fs'), path = require('path');
const T = path.join(__dirname, '..', 'models', 'turret');
const objFile = path.join(T, 'turret.obj'), pivFile = path.join(T, 'pivots.json');
const rad = (a) => a * Math.PI / 180;
const add = (a, b) => a.map((v, i) => v + b[i]), sub = (a, b) => a.map((v, i) => v - b[i]), sc = (a, s) => a.map(v => v * s);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a), nrm = (a) => sc(a, 1 / len(a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dirOf = (yaw, pitch) => [Math.sin(rad(yaw)) * Math.cos(rad(pitch)), Math.sin(rad(pitch)), Math.cos(rad(yaw)) * Math.cos(rad(pitch))];

// как в turret.py: две пластины на сторону (центр, рыскание, прежний тангаж), на каждой 2 колонки (u) по 2 трубы (v).
// Колонки 63° короче на 3,5 см: с полной длиной правая пара доставала до M2 и поворот пулемёта влево падал с 9° до 6°
const PLATES = [{ c: [0.345, 2.468, 0.462], yaw: 0, pitch: 25, col: [13, 25], len: [0.205, 0.205] }, { c: [0.338, 2.428, 0.212], yaw: 42, pitch: 22, col: [49, 63], len: [0.205, 0.17] }];
const PITCH = 16, LEN0 = 0.205;
const tubes = [];
for (const side of [1, -1]) for (const p of PLATES) {
  const c = [side * p.c[0], p.c[1], p.c[2]], ya = rad(side * p.yaw), pi = rad(p.pitch);
  const right = [Math.cos(ya), 0, -Math.sin(ya)], up = [-Math.sin(ya) * Math.sin(pi), Math.cos(pi), -Math.cos(ya) * Math.sin(pi)];
  for (const u of [-0.033, 0.033]) for (const v of [-0.034, 0.034]) {
    const outer = side * u > 0 ? 1 : 0;
    tubes.push({ a: add(c, add(sc(right, u), sc(up, v))), from: dirOf(side * p.yaw, p.pitch), to: dirOf(side * p.col[outer], PITCH), len: p.len[outer] });
  }
}

const lines = fs.readFileSync(objFile, 'utf8').split('\n');
const V = [], N = [];
lines.forEach((l, i) => { if (l.startsWith('v ')) V.push(i); else if (l.startsWith('vn ')) N.push(i); });
const use = tubes.map(() => ({ v: new Set(), n: new Set() })), other = { v: new Set(), n: new Set() };
let cur = other;
for (const l of lines) {
  if (l.startsWith('o ')) { const m = l.match(/smoke_tube_(\d\d)/); cur = m ? use[Number(m[1])] : other; }
  else if (l.startsWith('f ')) for (const c of l.trim().split(/\s+/).slice(1)) { const p = c.split('/'); cur.v.add(Number(p[0]) - 1); if (p[2]) cur.n.add(Number(p[2]) - 1); }
}
const vec = (i) => lines[i].trim().split(/\s+/).slice(1, 4).map(Number);
let moved = 0;
tubes.forEach((t, k) => {
  const u = use[k];
  if (!u.v.size) throw new Error('нет трубы ' + k);
  for (const i of u.v) if (other.v.has(i)) throw new Error('общие вершины у трубы ' + k);
  for (const i of u.n) if (other.n.has(i)) throw new Error('общие нормали у трубы ' + k);
  const pts = [...u.v].map(i => vec(V[i]));
  const mid = [0, 1, 2].map(j => (Math.min(...pts.map(p => p[j])) + Math.max(...pts.map(p => p[j]))) / 2);
  const axisDir = nrm(sub(mid, t.a));
  if (len(sub(axisDir, t.to)) < 0.08) return;                       // уже повёрнута
  if (len(sub(axisDir, t.from)) > 0.08) throw new Error(`труба ${k}: ось не там, где ждали (${axisDir.map(x => x.toFixed(2))})`);
  const ax = cross(t.from, t.to), s = len(ax), cs = dot(t.from, t.to), w = nrm(ax);
  const rot = (p) => add(add(sc(p, cs), sc(cross(w, p), s)), sc(w, dot(w, p) * (1 - cs)));
  const short = (p) => add(p, sc(t.to, dot(p, t.to) * (t.len / LEN0 - 1)));          // укоротить вдоль новой оси
  for (const i of u.v) lines[V[i]] = 'v ' + add(t.a, short(rot(sub(vec(V[i]), t.a)))).map(x => x.toFixed(5)).join(' ');
  for (const i of u.n) lines[N[i]] = 'vn ' + rot(vec(N[i])).map(x => x.toFixed(5)).join(' ');
  moved++;
});
fs.writeFileSync(objFile, lines.join('\n'));
const piv = JSON.parse(fs.readFileSync(pivFile, 'utf8'));
piv.smoke = tubes.map(t => ({ pos: add(t.a, sc(t.to, t.len)).map(x => +x.toFixed(4)), dir: t.to.map(x => +x.toFixed(4)) }));
fs.writeFileSync(pivFile, JSON.stringify(piv, null, 1) + '\n');
console.log('повёрнуто труб:', moved, 'из', tubes.length);
