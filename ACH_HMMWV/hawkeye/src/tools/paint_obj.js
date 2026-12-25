// Этап 4: видимый LOD с UV, нормалями и текстурами -> OBJ для рендеров. Вершины — все точки LOD по порядку, объекты —
// те же узлы, что у stage1_obj.js (rhs, new, rest, боеукладка ach_ammo и по кости), поэтому кинематика этапа 2 (stage2_kin.py) читает
// этот же файл. Система замеров: X влево, Y вверх от земли, Z вперёд; vn смотрят наружу.
// node paint_obj.js <p3d> "<LOD>" <выход.obj>   (рядом <выход>.textures.json: материал OBJ -> путь текстуры)
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { BONE } = require('./paint_parts.js');

const [IN, LOD, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node paint_obj.js <p3d> "<LOD>" <out.obj>');
const L = M.read(IN).lods.find(l => l.name === LOD);
if (!L) throw new Error('нет LOD ' + LOD);
const mesh = G.fromLod(L);
const bones = mesh.selNames.filter(n => BONE.test(n) && n !== 'ach_hull' && n !== 'gun_rest');
const all = (f, n) => f.v.every(c => mesh.points[c.i].w[n]);
const node = (f) => bones.find(n => all(f, n)) || (all(f, 'ach_ammo') && 'ach_ammo') || (all(f, 'gun_rest') ? 'rest' : all(f, 'ach_hull') ? 'new' : 'rhs');
const v = mesh.points.map(q => `v ${q.p[0].toFixed(5)} ${(q.p[1] + 1.66).toFixed(5)} ${(-q.p[2]).toFixed(5)}`);
const vt = [], vn = [], textures = {}, groups = new Map();
for (const f of mesh.faces) {
  if ([...f.sel].some(n => n.startsWith('proxy:'))) continue;
  const name = node(f);
  const m = f.tex ? path.win32.basename(f.tex).replace(/[^\w#]+/g, '_') : 'none';
  textures[m] = f.tex || '';
  const g = groups.get(name) || groups.set(name, []).get(name);
  g.push([m, 'f ' + f.v.map(c => {
    vt.push(`vt ${c.uvFace[0].toFixed(8)} ${(1 - c.uvFace[1]).toFixed(8)}`);
    vn.push(`vn ${(-c.n[0]).toFixed(5)} ${(-c.n[1]).toFixed(5)} ${c.n[2].toFixed(5)}`);
    return `${c.i + 1}/${vt.length}/${vn.length}`;
  }).join(' ')]);
}
const body = [];
for (const [name, faces] of groups) {
  body.push('o hull|' + name);
  let cur;
  for (const [m, line] of faces) { if (m !== cur) { cur = m; body.push('usemtl ' + m); } body.push(line); }
}
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
fs.writeFileSync(OUT, v.concat(vt, vn, body).join('\n') + '\n');
fs.writeFileSync(OUT.replace(/\.obj$/i, '') + '.textures.json', JSON.stringify(textures, null, 1));
console.log(LOD, [...groups].map(([k, a]) => k + ' ' + a.length).join(', '));
