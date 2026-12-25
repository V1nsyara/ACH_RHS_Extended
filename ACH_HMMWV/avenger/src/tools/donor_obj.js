// LOD донора (MLOD от Dep3d) -> OBJ для замеров, с разбиением по костям; рядом JSON с точками Memory.
// node donor_obj.js <rhs|a2> <модель.p3d> "<имя LOD>" <выход.obj>
// Система OBJ: X влево, Y вверх, Z вперёд (как у экспорта образца). Объект = "<донор>|<узел>".
'use strict';
const fs = require('fs');
const path = require('path');
const M = require('../../../../_kit/lib/mlod.js');

// от самой глубокой кости к верхней: грань идёт в первую, где лежат все её точки
const BONES = {
  rhs: ['ach_hull_in', 'ach_hull', '2drtarp_2', '2drtarp_1', 'snorkel1', 'snorkel2', 'a2_antenna', 'a2_bft', 'a2_cip', 'antena1', 'antena2',
    'door_1', 'door_2', 'l_mirror', 'wheel_1', 'wheel_2', 'wheel_3', 'wheel_4', 'steeringwheel',
    'interior_wood', '2drcargocomplete', 'interior'],
  a2: ['stinger_01', 'stinger_02', 'otochlaven', 'otocvez', 'wheel_1_1_hide', 'wheel_2_1_hide', 'wheel_1_2_hide',
    'wheel_2_2_hide', 'drivewheel'],
};
const [donor, file, lodName, out] = process.argv.slice(2);
const model = M.read(file);
const L = model.lods.find(l => l.name === lodName);
if (!L) throw new Error('нет LOD ' + lodName);
const sels = M.selections(L);
const proxyFace = new Uint8Array(L.faces.length);
const proxies = [];
for (const s of sels) if (s.name.startsWith('proxy:')) {
  for (const f of s.faces) proxyFace[f] = 1;
  proxies.push({ name: s.name, pts: [...s.pts].map(p => [L.points[p * 3], L.points[p * 3 + 1], -L.points[p * 3 + 2]]) });
}
// у RHS часть узлов задана гранями, часть точками: берём и то и другое
const sets = BONES[donor].map(n => {
  const s = sels.find(x => x.name.toLowerCase() === n) || { pts: [], faces: [] };
  return [n, new Set(s.pts), new Set(s.faces)];
});
const groups = new Map();
L.faces.forEach((f, i) => {
  if (proxyFace[i] || /antiwater/i.test(f.tex + ' ' + f.mat)) return;
  const pts = f.v.slice(0, f.n).map(v => v[0]);
  const hit = sets.find(([, p, fs]) => fs.has(i) || (!fs.size && p.size && pts.every(q => p.has(q))));
  const k = hit ? hit[0] : 'hull';
  (groups.get(k) || groups.set(k, []).get(k)).push(f);
});
const lines = [];
for (let i = 0; i < L.points.length / 3; i++)
  lines.push(`v ${L.points[i * 3].toFixed(6)} ${L.points[i * 3 + 1].toFixed(6)} ${(-L.points[i * 3 + 2]).toFixed(6)}`);
for (const [name, faces] of groups) {
  lines.push(`o ${donor}|${name}`);
  let cur;
  for (const f of faces) {
    const m = f.tex ? path.win32.basename(f.tex).replace(/[^\w]+/g, '_') : 'none';
    if (m !== cur) { cur = m; lines.push('usemtl ' + m); }
    lines.push('f ' + f.v.slice(0, f.n).map(v => v[0] + 1).join(' '));
  }
}
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, lines.join('\n') + '\n');
const mem = model.lods.find(l => l.name === 'Memory');
const memory = {};
for (const s of M.selections(mem)) memory[s.name] = [...s.pts].map(p => [mem.points[p * 3], mem.points[p * 3 + 1], -mem.points[p * 3 + 2]]);
fs.writeFileSync(out.replace(/\.obj$/i, '.json'), JSON.stringify({ memory, proxies }, null, 1));
console.log([...groups].map(([k, v]) => k + ' ' + v.length).join(', '));
