// LOD нашего LAV из MLOD -> OBJ для замеров, с разбиением по костям (в MLOD от Dep3d кости — только по точкам).
// node lav_obj.js <модель.p3d> "<имя LOD>" <выход.obj>
// Система OBJ: X влево, Y вверх, Z вперёд (как у экспорта образца). Объект = "lav|<узел>".
'use strict';
const fs = require('fs');
const path = require('path');
const M = require('../../../../_kit/lib/mlod.js');

// от самой глубокой кости к верхней: грань идёт в первую, где лежат все её точки
const BONES = ['zasleh_1', 'zasleh_cannon', 'recoilhlaven', 'otochlaven', 'otochlavenvelitele', 'otocvelitele',
  'hatch_commander', 'hatch_gunner', 'aerial_1', 'aerial_2', 'basket', 'damagevez', 'otocvez',
  'hatch_driver', 'top_hatch_left', 'top_hatch_right', 'rear_door_left', 'rear_door_right', 'front_panel',
  'sparewheel_1', 'sparewheel_2', 'sparewheel_3', 'cied', 'cied_pole', 'backpacks_front_left',
  'backpacks_front_right', 'backpacks_rear_left', 'backpacks_rear_right', 'shovels', 'tow_rope', 'tools',
  'jerrycan_left', 'jerrycan_right', 'camonet_roll'];

const [file, lodName, out] = process.argv.slice(2);
const L = M.read(file).lods.find(l => l.name === lodName);
if (!L) throw new Error('нет LOD ' + lodName);
const sels = M.selections(L);
const proxyFace = new Uint8Array(L.faces.length);
for (const s of sels) if (s.name.startsWith('proxy:')) for (const f of s.faces) proxyFace[f] = 1;
const sets = BONES.map(n => [n, new Set((sels.find(s => s.name.toLowerCase() === n) || { pts: [] }).pts)]);

const groups = new Map();
L.faces.forEach((f, i) => {
  if (proxyFace[i] || /antiwater/i.test(f.tex + ' ' + f.mat)) return;     // плоскость защиты от воды в игре невидима
  const pts = f.v.slice(0, f.n).map(v => v[0]);
  const hit = sets.find(([, s]) => s.size && pts.every(p => s.has(p)));
  const k = hit ? hit[0] : 'hull';
  (groups.get(k) || groups.set(k, []).get(k)).push(f);
});

const lines = [];
for (let i = 0; i < L.points.length / 3; i++)
  lines.push(`v ${L.points[i * 3].toFixed(6)} ${L.points[i * 3 + 1].toFixed(6)} ${(-L.points[i * 3 + 2]).toFixed(6)}`);
for (const [name, faces] of groups) {
  lines.push(`o lav|${name}`);
  let cur;
  for (const f of faces) {
    const m = f.tex ? path.win32.basename(f.tex).replace(/[^\w]+/g, '_') : 'none';
    if (m !== cur) { cur = m; lines.push('usemtl ' + m); }
    lines.push('f ' + f.v.slice(0, f.n).map(v => v[0] + 1).join(' '));
  }
}
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, lines.join('\n') + '\n');
console.log([...groups].map(([k, v]) => k + ' ' + v.length).join(', '));
