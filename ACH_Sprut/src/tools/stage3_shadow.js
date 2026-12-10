// Этап 3: сколько треугольников будет стоить тень своих деталей (замер по OBJ этапа 3, сама тень — этап 6).
// Варианты: «всё как есть»; «упрощённая» — без болтов, стёкол, проводов и мелочи до 6 см, пруток — коробка,
// круглое тело — не больше 44 треугольников; «решётки пластинами» — вдобавок каждая секция горизонтальных
// прутьев одной стороны заменяется половиной прутьев (через один).
// node stage3_shadow.js <new.obj> [выход.json]
'use strict';
const fs = require('fs');
const [file, out] = process.argv.slice(2);
const V = [], objs = new Map();
let cur;
for (const l of fs.readFileSync(file, 'utf8').split('\n')) {
  const t = l.trim().split(/\s+/);
  if (t[0] === 'v') V.push(t.slice(1, 4).map(Number));
  else if (t[0] === 'o') { cur = { name: t[1], tris: 0, ids: new Set() }; objs.set(t[1], cur); }
  else if (t[0] === 'f') { const f = t.slice(1).map((s) => +s.split('/')[0] - 1); cur.tris += f.length - 2; f.forEach((i) => cur.ids.add(i)); }
}
const SMALL = /\|(bolt_|glass_|wire_)|optic|clasp|hinge|knob|handle|rib_link|ear_link|eye_link|lug/;
const SLAT = /\|(slat_bar|nose_bar|fence_bar|side_bar|cheek_bar|slat_front_bar)/;
const total = { all: 0, simple: 0, halved: 0 }, byBone = {};
const seen = {};
for (const o of objs.values()) {
  const P = [...o.ids].map((i) => V[i]);
  const size = [0, 1, 2].map((k) => Math.max(...P.map((p) => p[k])) - Math.min(...P.map((p) => p[k])));
  const bone = o.name.split('|')[0];
  const b = byBone[bone] || (byBone[bone] = { all: 0, simple: 0, halved: 0 });
  let simple = 0;
  if (!SMALL.test(o.name) && Math.max(...size) >= 0.06) simple = /bar|post/.test(o.name) ? 12 : Math.min(o.tris, 44);
  let halved = simple;
  const m = SLAT.exec(o.name);
  if (m) { seen[bone + m[1]] = (seen[bone + m[1]] || 0) + 1; if (seen[bone + m[1]] % 2 === 0) halved = 0; }
  for (const [k, v] of [['all', o.tris], ['simple', simple], ['halved', halved]]) { b[k] += v; total[k] += v; }
}
console.log('кость'.padEnd(20), 'всё'.padStart(7), 'упрощ.'.padStart(7), 'через 1'.padStart(8));
for (const [k, v] of Object.entries(byBone)) console.log(k.padEnd(20), String(v.all).padStart(7), String(v.simple).padStart(7), String(v.halved).padStart(8));
console.log('итого'.padEnd(20), String(total.all).padStart(7), String(total.simple).padStart(7), String(total.halved).padStart(8));
if (out) fs.writeFileSync(out, JSON.stringify({ total, byBone }, null, 1));
