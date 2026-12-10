// Проверка проёма: лучи сверху вниз внутри проёма не должны встречать ничего выше CEIL в броне, видимых LOD'ах и телах.
// Для брони дополнительно: вокруг проёма (полоса 6..20 см) крыша должна остаться.
// node opening_check.js <модель.p3d>
'use strict';
const M_ = require('../../../../ACH_Typhoon/src/tools/mlod.js');
const CEIL = 1.95, OPEN = { x: 0.84, z: [-3.05, -1.21] };
const m = M_.read(process.argv[2]);

function hits(L, x, Z) {                                   // высоты пересечений вертикали (x, Z) с гранями
  const out = [];
  const z = -Z;
  for (const f of L.faces) {
    const P = Array.from({ length: f.n }, (_, k) => M_.pt(L, f.v[k][0]));
    for (let t = 1; t + 1 < f.n; t++) {
      const [a, b, c] = [P[0], P[t], P[t + 1]];
      const d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2]);
      if (Math.abs(d) < 1e-9) continue;
      const u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d;
      const v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d;
      if (u >= 0 && v >= 0 && u + v <= 1) { out.push(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])); break; }
    }
  }
  return out;
}
const grid = [];
for (let x = -OPEN.x + 0.083; x <= OPEN.x - 0.08; x += 0.137) for (let Z = OPEN.z[0] + 0.083; Z <= OPEN.z[1] - 0.08; Z += 0.151) grid.push([x, Z]);
const around = [];
for (let Z = -2.9; Z <= -1.4; Z += 0.213) around.push([0.95, Z], [-0.95, Z]);
for (let x = -0.7; x <= 0.7; x += 0.233) around.push([x, -1.115], [x, -3.115]);
for (const L of m.lods) {
  const name = L.name;
  if (!/^res [123]$|^View (Gunner|Pilot|Cargo)$|^Fire Geometry$/.test(name)) continue;
  const blocked = grid.filter(([x, Z]) => hits(L, x, Z).some(y => y > CEIL && y < 2.6));
  let extra = '';
  if (name === 'Fire Geometry') {
    const open = around.filter(([x, Z]) => !hits(L, x, Z).some(y => y > 1.95 && y < 2.2));
    extra = `, вокруг проёма без крыши ${open.length} из ${around.length}` + (open.length ? ' ' + JSON.stringify(open.slice(0, 5).map(p => p.map(v => +v.toFixed(2)))) : '');
  }
  console.log('%s: перекрытых точек проёма %d из %d%s', name, blocked.length, grid.length, extra);
}
