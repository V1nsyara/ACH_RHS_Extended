// LOD из MLOD -> OBJ в системе координат экспорта Broken Arrow (X влево, Y вверх, Z вперёд),
// чтобы накладывать модели RHS на модель из игры.
// node mlod_obj.js <модель.p3d> "<имя LOD>" <выход.obj> [имя объекта]
// MLOD: X влево, Y вверх, нос в -Z. Переход: z -> -z, порядок вершин грани сохраняется
// (отражение само меняет обход), нормали MLOD смотрят внутрь и разворачиваются.
// Объект OBJ = "<имя>|<выделение>": грань идёт в самое маленькое выделение, где она есть.
'use strict';
const fs = require('fs');
const path = require('path');
const M = require('../../../ACH_Typhoon/src/tools/mlod.js');

const [file, lodName, out, prefix = 'rhs'] = process.argv.slice(2);
const L = M.read(file).lods.find(l => l.name === lodName);
if (!L) throw new Error('нет LOD ' + lodName);

const sels = M.selections(L).filter(s => s.faces.length && !s.name.startsWith('proxy:'))
  // комплектации брони (armor_*) старше остальных выделений: иначе в превью их не скрыть
  .sort((a, b) => (/^armor_/.test(b.name) - /^armor_/.test(a.name)) || a.faces.length - b.faces.length);
const owner = new Array(L.faces.length).fill('rest');
const taken = new Uint8Array(L.faces.length);
for (const s of sels) for (const f of s.faces) if (!taken[f]) { taken[f] = 1; owner[f] = s.name; }
const proxyFace = new Uint8Array(L.faces.length);
for (const s of M.selections(L)) if (s.name.startsWith('proxy:')) for (const f of s.faces) proxyFace[f] = 1;

const mtl = new Map();
const matName = (tex) => {
  const k = tex ? path.win32.basename(tex).replace(/[^\w]+/g, '_') : 'none';
  mtl.set(k, tex);
  return k;
};
const lines = ['mtllib ' + path.basename(out).replace(/\.obj$/i, '.mtl')];
for (let i = 0; i < L.points.length / 3; i++)
  lines.push(`v ${L.points[i * 3].toFixed(6)} ${L.points[i * 3 + 1].toFixed(6)} ${(-L.points[i * 3 + 2]).toFixed(6)}`);
for (let i = 0; i < L.normals.length / 3; i++)       // нормали MLOD направлены внутрь
  lines.push(`vn ${(-L.normals[i * 3]).toFixed(5)} ${(-L.normals[i * 3 + 1]).toFixed(5)} ${L.normals[i * 3 + 2].toFixed(5)}`);
const groups = new Map();
L.faces.forEach((f, i) => { if (!proxyFace[i]) (groups.get(owner[i]) || groups.set(owner[i], []).get(owner[i])).push(f); });
let vt = 0;
for (const [name, faces] of groups) {
  lines.push(`o ${prefix}|${name}`);
  let cur;
  for (const f of faces) {
    const m = matName(f.tex);
    if (m !== cur) { cur = m; lines.push('usemtl ' + m); }
    const corners = [];
    for (let k = 0; k < f.n; k++) {
      const [p, n, u, v] = f.v[k];
      lines.push(`vt ${u.toFixed(6)} ${(1 - v).toFixed(6)}`);
      corners.push(`${p + 1}/${++vt}/${n + 1}`);
    }
    lines.push('f ' + corners.join(' '));
  }
}
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, lines.join('\n') + '\n');
fs.writeFileSync(out.replace(/\.obj$/i, '.mtl'), [...mtl].map(([k, t]) => `newmtl ${k}\n# ${t}\n`).join(''));
fs.writeFileSync(out.replace(/\.obj$/i, '.textures.json'), JSON.stringify(Object.fromEntries(mtl), null, 1));
console.log(path.basename(out), 'faces', L.faces.length - proxyFace.reduce((a, b) => a + b, 0), 'objects', groups.size);
