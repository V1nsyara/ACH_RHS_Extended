// Видимый или теневой LOD корпуса -> OBJ для рендеров и проверок этапов 1 и 2 (X влево, Y вверх от земли, Z вперёд).
// node stage1_obj.js <p3d> "<LOD>" <выход.obj>
// Объекты: rhs, new (выделение ach_hull), rest (откидная опора, gun_rest), ach_ammo (боеукладка этапа 5) и по одному на каждую кость орудия и опор
// (выделения по точкам); прокси не выгружаются.
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const [IN, LOD, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage1_obj.js <p3d> "<LOD>" <out.obj>');
const L = M.read(IN).lods.find(l => l.name === LOD);
if (!L) throw new Error('нет LOD ' + LOD);
const sels = M.selections(L);
const faceSet = (re) => new Set(sels.filter(s => re.test(s.name)).flatMap(s => s.faces));
const proxy = faceSet(/^proxy:/), rest = faceSet(/^gun_rest$/), neu = faceSet(/^ach_hull$/);
// в тенях и столкновениях своих выделений нет: новые грани там узнаются только по опоре
const BONE = /^(ach_mount|ach_ammo|otocvez|otochlaven|recoil|handleelevw?|cyl_body|cyl_rod|platform(_legs)?|(jack|jack_leg|spade|spade_yaw|brace|brace_rod|step|step_plate)_[lr])$/;
const bones = sels.filter(s => BONE.test(s.name)).map(s => ({ name: s.name, pts: new Set(s.pts) }));
const lines = [];
for (let i = 0; i < L.points.length / 3; i++) { const p = M.pt(L, i); lines.push(`v ${p[0].toFixed(5)} ${(p[1] + 1.66).toFixed(5)} ${(-p[2]).toFixed(5)}`); }
const groups = { rhs: [], new: [], rest: [] };
for (const b of bones) groups[b.name] = [];
L.faces.forEach((f, i) => {
  if (proxy.has(i)) return;
  // порядок вершин как в MLOD: там он «по часовой» снаружи, разворот Z делает лицевую сторону лицевой для Blender
  const bone = bones.find(b => f.v.slice(0, f.n).every(v => b.pts.has(v[0])));
  groups[bone ? bone.name : rest.has(i) ? 'rest' : neu.has(i) ? 'new' : 'rhs'].push('f ' + f.v.slice(0, f.n).map(v => v[0] + 1).join(' '));
});
for (const [k, v] of Object.entries(groups)) if (v.length) lines.push('o hull|' + k, ...v);
fs.writeFileSync(OUT, lines.join('\n') + '\n');
console.log(LOD, Object.entries(groups).map(([k, v]) => `${k} ${v.length}`).join(', '));
