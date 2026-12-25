// Этап 0: состав MLOD (LOD, выделения, прокси, свойства, Memory, масса) для замеров.
// node stage0_dump.js <модель.p3d> <выход.json>
// Координаты в выходе: X влево, Y вверх, Z вперёд (MLOD с развёрнутым Z).
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const [file, out] = process.argv.slice(2);
const model = M.read(file);
const r3 = v => Math.round(v * 1000) / 1000;
const pt = (L, i) => [r3(L.points[i * 3]), r3(L.points[i * 3 + 1]), r3(-L.points[i * 3 + 2])];
const box = (L, ids) => {
  if (!ids.length) return null;
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (const i of ids) pt(L, i).forEach((v, k) => { mn[k] = Math.min(mn[k], v); mx[k] = Math.max(mx[k], v); });
  return [mn, mx];
};
const res = { lods: [] };
for (const L of model.lods) {
  const sels = M.selections(L);
  const all = [...Array(L.points.length / 3).keys()];
  const lod = {
    name: L.name, points: L.points.length / 3, faces: L.faces.length,
    tris: L.faces.reduce((s, f) => s + f.n - 2, 0), box: box(L, all),
    props: M.props(L),
    proxies: [], sels: [],
    textures: [...new Set(L.faces.map(f => f.tex + ' | ' + f.mat))].sort(),
  };
  for (const s of sels) {
    if (s.name.startsWith('proxy:')) lod.proxies.push({ name: s.name, pts: s.pts.map(i => pt(L, i)) });
    else lod.sels.push({ name: s.name, p: s.pts.length, f: s.faces.length, box: box(L, s.pts) });
  }
  const mass = L.tags.find(t => t.name === '#Mass#');
  if (mass) {
    let m = 0; const c = [0, 0, 0];
    for (let i = 0; i < mass.data.length / 4; i++) {
      const w = mass.data.readFloatLE(i * 4); m += w;
      pt(L, i).forEach((v, k) => { c[k] += v * w; });
    }
    lod.mass = r3(m); lod.com = c.map(v => r3(v / m));
  }
  if (L.name === 'Memory') lod.memory = Object.fromEntries(sels.map(s => [s.name, s.pts.map(i => pt(L, i))]));
  res.lods.push(lod);
}
fs.writeFileSync(out, JSON.stringify(res, null, 1));
for (const l of res.lods) console.log(l.name.padEnd(22), String(l.points).padStart(7), String(l.tris).padStart(7), 'proxy', l.proxies.length, 'sel', l.sels.length, l.mass ? 'mass ' + l.mass : '');
