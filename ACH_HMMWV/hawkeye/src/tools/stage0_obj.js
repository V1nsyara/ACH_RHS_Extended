// Этап 0: LOD из MLOD (Dep3d) -> OBJ с разбиением по узлам; рядом JSON с точками Memory и прокси.
// node stage0_obj.js <m1152|m119> <модель.p3d> "<имя LOD>" <выход.obj>
// Система OBJ: X влево, Y вверх от земли, Z вперёд, метры. Объект = «<модель>|<узел>».
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../../_kit/lib/mlod.js');

// от самой глубокой кости к верхней: грань идёт в первую, где лежат все её точки
const BONES = {
  m1152: ['sparewheel', 'm1152_tent', 'm1152_bench', 'm1152_top', 'supply', 'iff_kit2',
    'antena1_4', 'antena1_3', 'antena1_2', 'antena1', 'antena2_4', 'antena2_3', 'antena2_2', 'antena2', 'antennas',
    'bft_antenna', 'snorkel', 'dwf_kit', 'wheel_1_1_hide', 'wheel_1_2_hide', 'wheel_2_1_hide', 'wheel_2_2_hide',
    'door_lf', 'door_rf', 'drivewheel', 'camo11'],
  m119: ['muzzleflash', 'handleelev', 'handleelevw', 'recoil', 'links', 'otochlaven', 'otocvez', 'plate',
    'wheel_1_1', 'wheel_1_2', 'base'],
};
// M1152 в ODOL отцентрован: земля (нижняя точка колеса) на y = -1,66
const GROUND = { m1152: 1.66, m119: 0 };

const [kind, file, lodName, out] = process.argv.slice(2);
const dy = GROUND[kind];
const model = M.read(file);
const L = model.lods.find(l => l.name === lodName);
if (!L) throw new Error('нет LOD ' + lodName);
const P = (lod, i) => [lod.points[i * 3], lod.points[i * 3 + 1] + dy, -lod.points[i * 3 + 2]];
const sels = M.selections(L);
const proxyFace = new Uint8Array(L.faces.length);
const proxies = [];
for (const s of sels) if (s.name.startsWith('proxy:')) {
  for (const f of s.faces) proxyFace[f] = 1;
  const v = [...s.pts].map(p => P(L, p));
  // начало прокси — вершина прямого угла; короткий катет — «вперёд», длинный — «вверх»
  const d = (a, b) => [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const len = a => Math.hypot(...a);
  const o = [0, 1, 2].map(k => [k, Math.abs(d(v[k], v[(k + 1) % 3]).reduce((t, x, i) => t + x * d(v[k], v[(k + 2) % 3])[i], 0))])
    .sort((a, b) => a[1] - b[1])[0][0];
  const e = [d(v[o], v[(o + 1) % 3]), d(v[o], v[(o + 2) % 3])].sort((a, b) => len(a) - len(b));
  const unit = a => a.map(x => +(x / len(a)).toFixed(4));
  proxies.push({ name: s.name.replace(/^proxy:/, ''), pos: v[o].map(x => +x.toFixed(3)), fwd: unit(e[0]), up: unit(e[1]) });
}
const sets = BONES[kind].map(n => {
  const s = sels.find(x => x.name.toLowerCase() === n) || { pts: [], faces: [] };
  return [n, new Set(s.pts), new Set(s.faces)];
});
const groups = new Map();
L.faces.forEach((f, i) => {
  if (proxyFace[i] || /antiwater/i.test(f.tex + ' ' + f.mat)) return;
  const pts = f.v.slice(0, f.n).map(v => v[0]);
  const hit = sets.find(([, p, fs_]) => fs_.has(i) || (!fs_.size && p.size && pts.every(q => p.has(q))));
  const k = hit ? hit[0] : 'hull';
  (groups.get(k) || groups.set(k, []).get(k)).push(f);
});
const lines = [];
for (let i = 0; i < L.points.length / 3; i++) lines.push('v ' + P(L, i).map(x => x.toFixed(6)).join(' '));
for (const [name, faces] of groups) {
  lines.push(`o ${kind}|${name}`);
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
for (const s of M.selections(mem)) memory[s.name.toLowerCase()] = [...s.pts].map(p => P(mem, p).map(x => +x.toFixed(4)));
fs.writeFileSync(out.replace(/\.obj$/i, '.json'), JSON.stringify({ memory, proxies }, null, 1));
console.log([...groups].map(([k, v]) => k + ' ' + v.length).join(', '));
for (const p of proxies) console.log(p.name, p.pos.join(' '), 'вперёд', p.fwd.join(' '), 'вверх', p.up.join(' '));
