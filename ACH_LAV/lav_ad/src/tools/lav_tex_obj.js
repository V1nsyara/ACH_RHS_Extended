// LOD машины LAV из MLOD -> OBJ с UV, нормалями и текстурами (замеры краски и рендеры этапа 4).
// node lav_tex_obj.js <модель.p3d> "<имя LOD>" <выход.obj>
// Система замеров: X влево, Y вверх, Z вперёд; vn смотрят в видимую сторону; объект = "lav|<кость>".
// Рядом пишется <выход>.textures.json: материал OBJ -> путь текстуры.
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');

const BONES = ['zasleh_1', 'zasleh_cannon', 'recoilhlaven', 'otochlaven', 'otochlavenvelitele', 'otocvelitele',
  'hatch_commander', 'hatch_gunner', 'aerial_1', 'aerial_2', 'basket', 'damagevez', 'otocvez',
  'hatch_driver', 'top_hatch_left', 'top_hatch_right', 'rear_door_left', 'rear_door_right', 'front_panel',
  'sparewheel_1', 'sparewheel_2', 'sparewheel_3', 'cied', 'cied_pole', 'backpacks_front_left',
  'backpacks_front_right', 'backpacks_rear_left', 'backpacks_rear_right', 'shovels', 'tow_rope', 'tools',
  'jerrycan_left', 'jerrycan_right', 'camonet_roll'];

function exportLod(file, lodName, out) {
  const L = M.read(file).lods.find(l => l.name === lodName);
  if (!L) throw new Error('нет LOD ' + lodName);
  const mesh = G.fromLod(L);
  const names = new Map(mesh.selNames.map(n => [n.toLowerCase(), n]));
  const bones = BONES.filter(b => names.has(b)).map(b => [b, names.get(b)]);
  const groups = new Map();
  for (const f of mesh.faces) {
    if ([...f.sel].some(n => n.startsWith('proxy:')) || /antiwater/i.test(f.tex + ' ' + f.mat)) continue;
    const hit = bones.find(([, n]) => f.v.every(c => mesh.points[c.i].w[n]));
    const k = hit ? hit[0] : 'hull';
    (groups.get(k) || groups.set(k, []).get(k)).push(f);
  }
  const v = mesh.points.map(q => `v ${q.p[0].toFixed(6)} ${q.p[1].toFixed(6)} ${(-q.p[2]).toFixed(6)}`);
  const vt = [], vn = [], body = [], textures = {};
  for (const [bone, faces] of groups) {
    body.push(`o lav|${bone}`);
    let cur;
    for (const f of faces) {
      const m = f.tex ? path.win32.basename(f.tex).replace(/[^\w#]+/g, '_') : 'none';
      textures[m] = f.tex || '';
      if (m !== cur) { cur = m; body.push('usemtl ' + m); }
      body.push('f ' + f.v.map(c => {
        vt.push(`vt ${c.uvFace[0].toFixed(8)} ${(1 - c.uvFace[1]).toFixed(8)}`);
        vn.push(`vn ${(-c.n[0]).toFixed(5)} ${(-c.n[1]).toFixed(5)} ${c.n[2].toFixed(5)}`);   // MLOD хранит нормали внутрь
        return `${c.i + 1}/${vt.length}/${vn.length}`;
      }).join(' '));
    }
  }
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  fs.writeFileSync(out, v.concat(vt, vn, body).join('\n') + '\n');
  fs.writeFileSync(out.replace(/\.obj$/i, '') + '.textures.json', JSON.stringify(textures, null, 1));
  return [...groups].map(([k, a]) => k + ' ' + a.length).join(', ');
}

if (require.main === module) {
  const [file, lodName, out] = process.argv.slice(2);
  console.log(exportLod(file, lodName, out));
}
module.exports = { exportLod };
