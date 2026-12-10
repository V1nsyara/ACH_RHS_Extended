// Видимый LOD из MLOD -> OBJ для рендеров этапа 1: объект на кость ходовой, гусеницы отдельно, остальное — hull.
// Координаты как у mlod_obj.js (z -> -z). Кости у MLOD от Dep3d заданы точками, поэтому mlod_obj.js не годится.
// node gear_obj.js <модель.p3d> "<LOD>" <выход.obj> <тег>
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');

const [file, lodName, out, tag = 'a'] = process.argv.slice(2);
const L = m.read(file).lods.find((l) => l.name === lodName);
if (!L) throw new Error('нет LOD ' + lodName);
const sels = m.selections(L);
const nP = L.points.length / 3;
const bones = sels.filter((s) => /^(kol[lp]\d|kolo[lp]\d)$/.test(s.name));
const track = sels.filter((s) => /^pasoffset[lp]$/.test(s.name));
const proxy = new Set(sels.filter((s) => s.name.startsWith('proxy:')).flatMap((s) => s.faces));
const group = L.faces.map((f, i) => {
  if (proxy.has(i) || /antiwater/i.test(f.tex + f.mat)) return null;
  const all = (t) => f.v.slice(0, f.n).every((v) => t.data[v[0]]);
  const b = bones.find((s) => all(s.tag));
  if (b) return b.name;
  const t = track.find((s) => s.tag.data[nP + i] || all(s.tag));
  return t ? t.name : 'hull';
});
const mats = new Map();
const matName = (tex) => { const k = tex ? path.win32.basename(tex).replace(/[^\w]+/g, '_') : 'none'; mats.set(k, tex); return k; };
const lines = ['mtllib ' + path.basename(out).replace(/\.obj$/i, '.mtl')];
for (let i = 0; i < nP; i++) lines.push(`v ${L.points[i * 3].toFixed(6)} ${L.points[i * 3 + 1].toFixed(6)} ${(-L.points[i * 3 + 2]).toFixed(6)}`);
for (let i = 0; i < L.normals.length / 3; i++) lines.push(`vn ${(-L.normals[i * 3]).toFixed(5)} ${(-L.normals[i * 3 + 1]).toFixed(5)} ${L.normals[i * 3 + 2].toFixed(5)}`);
let vt = 0;
for (const g of [...new Set(group.filter(Boolean))]) {
  lines.push(`o ${tag}|${g}`);
  let cur;
  L.faces.forEach((f, i) => {
    if (group[i] !== g) return;
    const mn = matName(f.tex);
    if (mn !== cur) { cur = mn; lines.push('usemtl ' + mn); }
    const c = [];
    for (let k = 0; k < f.n; k++) { const [p, n, u, v] = f.v[k]; lines.push(`vt ${u.toFixed(6)} ${(1 - v).toFixed(6)}`); c.push(`${p + 1}/${++vt}/${n + 1}`); }
    lines.push('f ' + c.join(' '));
  });
}
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, lines.join('\n') + '\n');
fs.writeFileSync(out.replace(/\.obj$/i, '.mtl'), [...mats.keys()].map((k) => `newmtl ${k}\n`).join(''));
fs.writeFileSync(out.replace(/\.obj$/i, '.textures.json'), JSON.stringify(Object.fromEntries(mats), null, 1));
console.log(path.basename(out), 'граней', group.filter(Boolean).length);
