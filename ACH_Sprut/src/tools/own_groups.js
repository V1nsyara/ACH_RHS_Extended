// Этап 6: группы своих тел для коллизии (Geometry, PhysX, Fire Geometry) и для расчёта ослабления экранами.
// Группа = одна выпуклая оболочка: [id, кость, отбор тел]. Координаты тел — донора (z вперёд).
'use strict';
const L = require('./own_lib.js');

const side = (b) => { const bb = L.bbox(b.pts); return (bb.mn[0] + bb.mx[0]) / 2 > 0 ? 'l' : 'r'; };     // левый борт — +X
const clean = (n) => n.replace(/^bolt_/, '');

const GROUPS = [];
const add = (id, bone, test, extra = []) => GROUPS.push({ id, bone, test, extra });
for (const s of ['l', 'r']) {
  add('glacis_' + s, 'ach_armor', (b) => b.bone === 'ach_armor' && /^glacis_/.test(clean(b.name)) && side(b) === s);
  add('cage_' + s, 'ach_armor', (b) => b.bone === 'ach_armor' && !/^(glacis_|nose_|skirt_nose)/.test(clean(b.name)) && side(b) === s);
}
add('nose', 'ach_armor', (b) => b.bone === 'ach_armor' && /^(nose_|skirt_nose)/.test(clean(b.name)));
for (const s of ['l', 'r']) for (const f of ['cheek', 'fence', 'side'])
  add(f + '_' + s, 'ach_armor_turret', (b) => b.bone === 'ach_armor_turret' && clean(b.name).startsWith(f + '_') && side(b) === s);
add('pano_base', 'otocvez', (b) => b.bone === 'otocvez' && /pano/.test(b.name));
add('pano_head', 'ach_pano_turret', (b) => b.bone === 'ach_pano_turret');
add('mod_base', 'otocvez', (b) => b.bone === 'otocvez' && /(^mod_|_mod_|wire_module)/.test(b.name));
add('mod_yoke', 'ach_mod_turret', (b) => b.bone === 'ach_mod_turret');
add('mod_gun', 'ach_mod_gun', (b) => b.bone === 'ach_mod_gun');      // к ним в build добавляются точки ПКТ

module.exports = { GROUPS, side, clean };
