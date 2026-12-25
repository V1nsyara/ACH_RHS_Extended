// Замкнутость тени и геометрии: рёбра (по номерам точек), у которых число граней не 2 или обход совпадает.
// node closed.js <донор.p3d> <новый.p3d>
'use strict';
const M = require('../../../../_kit/lib/mlod.js');
const files = process.argv.slice(2);
for (const name of ['Shadow 10000', 'Shadow 10010', 'Geometry', 'Geometry PhysX', 'View Geometry', 'Fire Geometry']) {
  const out = files.map((file) => {
    const L = M.read(file).lods.find(l => l.name === name);
    const E = new Map();
    for (const f of L.faces) for (let k = 0; k < f.n; k++) {
      const a = f.v[k][0], b = f.v[(k + 1) % f.n][0];
      const key = a < b ? a + '_' + b : b + '_' + a;
      const e = E.get(key) || E.set(key, [0, 0]).get(key);
      e[a < b ? 0 : 1]++;
    }
    let open = 0, flip = 0;
    for (const [p, q] of E.values()) if (p + q !== 2) open++; else if (p !== 1) flip++;
    return `открытых ${open}, с обратным обходом ${flip}`;
  });
  console.log(name.padEnd(16), 'донор:', out[0], '| новый:', out[1]);
}
