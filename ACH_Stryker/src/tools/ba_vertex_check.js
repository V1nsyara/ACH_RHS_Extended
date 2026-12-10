// «Нет данных из игры»: вершины своих частей M1128 не должны массово совпадать с вершинами образца Broken Arrow.
// Совпадение файлов целиком проверяет vkit (noGameData в vehicle.json); это — дополнительная проверка геометрии,
// запускать после изменения башни или салона: node src/tools/ba_vertex_check.js   (код выхода 1 при совпадении)
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const SOURCE = path.join(ROOT, 'src', 'source', 'obj');
const walk = (d) => (fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap(e => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)])) : []);

// образец -> координаты замеров: сдвиг (0; -0,05; -0,10), MEASURE.md
const read = (f) => fs.readFileSync(f, 'utf8').split('\n').filter(l => l.startsWith('v ')).map(l => l.slice(2).split(' ').map(Number));
const grid = new Map(), CELL = 0.002;
const key = (p) => p.map(v => Math.floor(v / CELL)).join(',');
let sample = 0;
for (const f of walk(SOURCE).filter(f => /\.obj$/i.test(f)))
  for (const [x, y, z] of read(f)) { const p = [x, y - 0.05, z - 0.10]; const k = key(p); (grid.get(k) || grid.set(k, []).get(k)).push(p); sample++; }
const near = (p) => {
  const c = p.map(v => Math.floor(v / CELL));
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++)
    for (const q of grid.get([c[0] + i, c[1] + j, c[2] + k].join(',')) || []) if (Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) < 0.001) return true;
  return false;
};
if (!sample) console.log('образца в src/source/obj нет — проверка вершин пропущена');
for (const f of ['src/models/turret/turret.obj', 'src/models/interior/interior.obj']) {
  const v = read(path.join(ROOT, f)), hit = v.filter(near).length;
  console.log(`${path.basename(f)}: вершин ${v.length}, в 1 мм от вершин образца ${hit} (${(100 * hit / v.length).toFixed(2)} %)`);
  if (sample && hit / v.length > 0.02) { console.log('ВНИМАНИЕ: вершины массово совпадают с образцом'); process.exitCode = 1; }
}
