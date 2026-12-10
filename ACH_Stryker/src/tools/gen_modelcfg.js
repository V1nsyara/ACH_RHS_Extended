// model.cfg MGS: анимации колёс, салона водителя и света берутся из разобранной модели RHS M1126,
// башня, пулемёт командира, люки и навесная броня — свои.
// node gen_modelcfg.js <model.cfg от Dep3d> <src/models/model.cfg>   (потом merge_modelcfg.js)
'use strict';
const fs = require('fs');
const [, , IN, OUT] = process.argv;
const t = fs.readFileSync(IN, 'utf8');
// model.cfg от Dep3d: либо на всю папку rhsusf_stryker (несколько моделей), либо только на rhsusf_m1126_m2.p3d
const after = (i, ...marks) => Math.min(...marks.map(m => t.indexOf(m, i + 1)).filter(x => x > i), t.length);
const from = t.indexOf('class rhsusf_m1126_m2: Default');
if (from < 0) throw new Error('нет класса rhsusf_m1126_m2');
const model = t.slice(from, after(from, '\n\tclass rhsusf_'));
const sk0 = t.indexOf('class rhsusf_m1126_m2_skeleton'), sk1 = after(sk0, '\n\tclass rhsusf_', 'class CfgModels');
const rhsBones = [...t.slice(sk0, sk1).matchAll(/"([^"]*)",\s*"([^"]*)"/g)].map(m => [m[1], m[2]]);

// кости RHS, которые есть в нашей модели
const KEEP = /^(wheel_|drivewheel$|mph$|rpm$|prop_|dve_transform$|bft_map_rot$|lights$|cabin_light$|cargo_light|hatch_driver$|hatch_driver_hide$|vis_optic_d(vea|_driver|_dvea)|damagehide$)/;
const bones = rhsBones.filter(([n]) => KEEP.test(n) && !/damagehide/.test(n)).map(([n, p]) => [n, p === 'damagehide' ? '' : p]);
bones.push(
  ['otocvez', ''], ['otochlaven', 'otocvez'], ['recoil', 'otochlaven'], ['zasleh_coax', 'otochlaven'],
  ['cmdr_turret', 'otocvez'], ['cmdr_gun', 'cmdr_turret'], ['zasleh_cmdr', 'cmdr_gun'], ['cmdr_gunner', 'cmdr_turret'],
  ['armor_slat', ''], ['armor_trophy', ''],
);
const have = new Set(bones.map(b => b[0]));

// блоки анимаций RHS по выделению
const anims = [];
const re = /class (\w+)\s*\{([^{}]*)\}/g;
let m;
while ((m = re.exec(model.slice(model.indexOf('class Animations'))))) {
  const get = (k) => (m[2].match(new RegExp('\\b' + k + '\\s*=\\s*"?([^";\\r\\n]*)')) || [])[1];
  const sel = (get('selection') || '').toLowerCase();
  if (!get('type') || !have.has(sel)) continue;
  if (/^(otocvez|otochlaven|recoil)$/.test(sel)) continue;                 // свои
  anims.push({ name: m[1], text: m[2].split(/\r?\n/).map(s => s.trim()).filter(Boolean) });
}

const a = (name, props) => anims.push({ name, text: Object.entries(props).map(([k, v]) => `${k} = ${typeof v === 'string' ? '"' + v + '"' : v};`) });
const PI2 = 6.2831855;
const turn = (name, type, source, selection, axis, extra = {}) => a(name, { type, source, selection, axis,
  minValue: -PI2, maxValue: PI2, angle0: -PI2, angle1: PI2, ...extra });
turn('MainTurret', 'rotationY', 'mainTurret', 'otocvez', 'osaveze');
turn('MainGun', 'rotationX', 'mainGun', 'otochlaven', 'osahlavne');
// откат (2026-12-01, тест в игре): источник reload после выстрела = 1 и идёт к 0 за reloadTime (как у M1A1 RHS: minValue 0.85, maxValue 1).
// Ось osahlavne_recoil направлена назад, поэтому offset1 = +1 — ствол сразу назад на полный ход и возвращается за последние 15 % перезарядки.
// Раньше стояли две анимации на 0…0,05 и 0,05…0,5 (расчёт на источник 0 -> 1): ствол откатывался в конце перезарядки
a('recoil', { type: 'translation', source: 'recoil_source', selection: 'recoil', axis: 'osahlavne_recoil', minValue: 0.85, maxValue: 1, offset0: 0, offset1: 1 });
turn('cmdr_turret', 'rotationY', 'cmdr_turret', 'cmdr_turret', 'cmdr_turret_axis');
turn('cmdr_gun', 'rotationX', 'cmdr_gun', 'cmdr_gun', 'cmdr_gun_axis');
turn('cmdr_gunner', 'rotationY', 'cmdr_turret', 'cmdr_gunner', 'cmdr_turret_axis');
// стрелок командира вместе с углом пулемёта чуть смещается по высоте (как weapon_gunner_translation у M1127)
a('cmdr_gunner_lift', { type: 'translation', source: 'cmdr_gun', selection: 'cmdr_gunner', axis: 'basic_damper_destruct_axis',
  minValue: -1, maxValue: 1, offset0: 0.45, offset1: -0.45 });
for (const [n, bone, src] of [['zasleh_coax', 'zasleh_coax', 'reload_coax'], ['zasleh_cmdr', 'zasleh_cmdr', 'reload_cmdr']]) {
  a(n + '_rot', { type: 'rotationZ', source: src, selection: bone, axis: bone + '_axis', sourceAddress: 'loop', minValue: 0, maxValue: 4, angle0: 0, angle1: PI2 });
}
// комплект виден при источнике 1: скрыт от 0, снова показан с 0,5
for (const k of ['armor_slat', 'armor_trophy'])
  a(k + '_hide', { type: 'hide', source: 'ach_' + k, selection: k, minValue: 0, maxValue: 1, hideValue: 0, unHideValue: 0.5 });

const sections = ['camo1', 'camo2', 'glass', 'zbytek', 'light_l', 'light_r', 'light_back', 'light_brake', 'vis_optic_dvea',
  'vis_optic_driver1', 'vis_optic_driver2', 'vis_optic_driver3', 'bft_screen', 'cargo_light_1', 'cabin_light', 'zasleh_coax', 'zasleh_cmdr'];
const q = (l) => l.map(s => `"${s}"`).join(', ');
const out = `// MGS: сгенерировано src/tools/gen_modelcfg.js (колёса и салон — анимации RHS M1126)
class CfgSkeletons
{
	class ACH_Stryker_MGS_skeleton
	{
		isDiscrete = 1;
		skeletonInherit = "";
		skeletonBones[] = {
${bones.map(([n, p]) => `			"${n}", "${p}"`).join(',\n')}
		};
	};
};
class CfgModels
{
	class Default
	{
		sectionsInherit = "";
		sections[] = {};
		skeletonName = "";
	};
	class ACH_Stryker_M1128_M2: Default
	{
		skeletonName = "ACH_Stryker_MGS_skeleton";
		sections[] = { ${q(sections)} };
		class Animations
		{
${anims.map(x => `			class ${x.name}\n			{\n${x.text.map(l => '				' + l).join('\n')}\n			};`).join('\n')}
		};
	};
	class ACH_Stryker_M1128_MK19: ACH_Stryker_M1128_M2 {};
};
`;
fs.writeFileSync(OUT, out);
console.log('кости', bones.length, 'анимации', anims.length, [...new Set(anims.map(x => (x.text.find(l => l.startsWith('source')) || '').split('"')[1]))].join(' '));
console.log('оси', [...new Set(anims.map(x => ((x.text.find(l => /^axis/.test(l)) || '').split('"')[1])).filter(Boolean))].join(' | '));
