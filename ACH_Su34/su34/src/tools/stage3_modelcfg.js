// Этап 3: model.cfg аддона из донорского (Dep3d) model.cfg.
// node stage3_modelcfg.js
// Вход:  su34/models/donor/model.cfg   Выход: addons/ACH_Su34/model.cfg
// Что меняется относительно донора — в STAGE3.md, раздел «model.cfg».
'use strict';
const fs = require('fs'), path = require('path');
const { DX } = require('./stage5_wheels.js');
const ROOT = path.join(__dirname, '../..');
const src = fs.readFileSync(path.join(ROOT, 'models/donor/model.cfg'), 'utf8').replace(/\r\n/g, '\n');

// --- скелет -------------------------------------------------------------------------------------
const sk = /class Su34Skeleton[\s\S]*?skeletonBones\[\] =\s*\{([\s\S]*?)\};/.exec(src);
if (!sk) throw new Error('нет скелета донора');
const DEAD_BONES = ['3dhud', 'horizont_3', 'horizont_4', 'compass_3'];   // таких выделений в модели нет
const bones = [...sk[1].matchAll(/"([^"]*)",\s*"([^"]*)"/g)].map(m => [m[1], m[2]]).filter(b => !DEAD_BONES.includes(b[0]));
if (bones.length !== 91 - DEAD_BONES.length) throw new Error('костей донора: ' + bones.length);
bones.push(['canopy', ''], ['seat_l', ''], ['seat_r', ''], ['zasleh', ''],
  ['pilotcamera_h', ''], ['pilotcamera_v', 'pilotcamera_h'],
  ['ach_wso_turret', ''], ['ach_wso_gun', 'ach_wso_turret']);

// --- анимации -----------------------------------------------------------------------------------
const body = /class Animations\s*\{([\s\S]*)\n\t*\};\s*\};\s*\};\s*$/.exec(src)[1];
const anims = [...body.matchAll(/class (\w+)\s*\{([^{}]*)\};/g)].map(m => ({
  name: m[1], p: Object.fromEntries([...m[2].matchAll(/(\w+) = ([^;]*);/g)].map(x => [x[1], x[2]])),
}));
const by = (n) => { const a = anims.find(x => x.name === n); if (!a) throw new Error('нет анимации ' + n); return a; };
const set = (n, o) => Object.assign(by(n).p, Object.fromEntries(Object.entries(o).map(([k, v]) => [k, typeof v === 'string' ? `"${v}"` : String(v)])));
const drop = (n) => anims.splice(anims.indexOf(by(n)), 1);
const add = (name, o) => { anims.push({ name, p: {} }); set(name, o); };

for (const n of ['IndicatorCompass3', 'Horizon3Bank', '3dhudOn1', '3dhudOn2', '3dhudOn3', '3dhudOn4']) drop(n);

// рули: источники, которые клинят при повреждении узла (справочник 7.8)
set('AileronL', { source: 'aileronLeftDamaged' }); set('AileronR', { source: 'aileronRightDamaged' });
for (const s of ['F', 'B']) { set(`Elevator${s}L`, { source: 'elevatorLeftCenterDamaged' }); set(`Elevator${s}R`, { source: 'elevatorRightDamaged' }); }
set('RudderL', { source: 'rudderLeftCenterDamaged' }); set('RudderR', { source: 'rudderRightDamaged' });

// поворот носового колеса: источник в Arma 3 идёт -1..1 (T-50 и МиГ-29 RHS), угол — как у T-50, ±30°
set('FrontGearSteering', { minValue: -1, maxValue: 1, angle0: -0.5235988, angle1: 0.5235988 });

// стойки: вместо высоты altRadar — ход подвески PhysX. Фаза damper: 0 — вытянута (maxDroop), 1 — обжата (maxCompression).
// Основные: maxDroop 0,40, maxCompression 0,20, ход 0,60 м = 1,5 длины оси (0,40 м) — это весь ход донора.
for (const [s, w] of [['L', 'wheel_2_1'], ['R', 'wheel_2_2']]) {
  set('MainGearDamper_' + s, { source: `damper_${w.slice(6)}_source`, minValue: 0, maxValue: 1, offset0: 0, offset1: -1.5 });
  set('MainGearStabil2_' + s, { source: `damper_${w.slice(6)}_source`, minValue: 0, maxValue: 1, angle0: 0, angle1: -0.43633232 });
}
// Передняя: maxDroop 0,05, maxCompression 0,15; на стоянке фаза 0,25 — положение модели. Ось вверх, 0,24 м.
set('FrontGearDamper', { source: 'damper_1_1_source', minValue: 0.25, maxValue: 1, offset0: 0, offset1: 0.625 });
set('FrontGearStabil', { source: 'damper_1_1_source', minValue: 0.25, maxValue: 1, angle0: 0, angle1: 0.21816616 });

// этап 5: основные стойки вынесены наружу под новую колею, и при уборке колёса выглядывали бы из-под створок.
// Кость-родитель gear_2_x_in на уборке сдвигает всю стойку обратно внутрь на тот же вынос (gear_obj.js ... up).
for (const [s, n] of [['L', '2_1'], ['R', '2_2']]) {
  const at = bones.findIndex(b => b[0] === `gear_${n}_axis`);
  bones[at][1] = `gear_${n}_in`;
  bones.splice(at, 0, [`gear_${n}_in`, '']);
  add('MainGearIn_' + s, { type: 'translation', source: 'gear', selection: `gear_${n}_in`, axis: `gear_${n}_in_axis`, minValue: 0.2, maxValue: 0.75, offset0: 0, offset1: +DX.toFixed(3) });
}

// колёса: вращение своего колеса PhysX, полный оборот
for (const w of ['1_1', '2_1', '2_2', '3_1', '3_2']) set('Wheel_' + w, { source: `wheel_${w}_source`, minValue: 0, maxValue: 1, angle0: 0, angle1: -6.2831855 });

set('damageHideWheel_3_2', { selection: 'wheel_3_2' });          // у донора опечатка: wheel_3_1

// этап 6: сопла по размеру образца открыты в покое, на оборотах сходятся на 0,08 м по радиусу (как на максимале
// у АЛ-31Ф). У донора было наоборот: закрытое в покое, с оборотами раскрывалось. Ось створки 0,24 м, смотрит
// внутрь от своей стороны. maxValue 1 ограничивает ход при любых оборотах.
for (const n of ['ExhaustUp', 'ExhaustDown', 'ExhaustLeft', 'ExhaustRight']) set(n, { minValue: 0, maxValue: 1, offset0: 0, offset1: 0.3333 });

// катапульта
const hide = (selection, source, v) => ({ type: 'hide', source, selection, minValue: 0, maxValue: 1, hideValue: v });
add('canopy_hide', hide('canopy', 'canopy_hide', 0.001));
add('seat_l_hide', hide('seat_l', 'seat_l_hide', 0.001));
add('seat_r_hide', hide('seat_r', 'seat_r_hide', 0.001));
add('damageHideCanopy', hide('canopy', 'damage', 1));            // раньше остекление скрывала кость damagehide

// вспышка пушки: случайный поворот вокруг оси ствола на каждый выстрел
add('muzzle_flash_rot', { type: 'rotation', source: 'muzzle_flash_source', selection: 'zasleh', begin: 'chamber_1', end: 'chamber_1_dir', sourceAddress: 'loop', minValue: 0, maxValue: 1, angle0: 0, angle1: 6.2831855 });

// этап 11: факел форсажа, как на МиГ-29СМ RHS — виден от afterburner_source, хвост вытягивается, развёртка крутится
bones.push(['ach_ab', ''], ['ach_ab_l', 'ach_ab'], ['ach_ab_l_end', 'ach_ab_l'], ['ach_ab_r', 'ach_ab'], ['ach_ab_r_end', 'ach_ab_r']);
add('ach_ab_hide', { type: 'hide', source: 'afterburner_source', selection: 'ach_ab', minValue: 0, maxValue: 1, hideValue: 0, unHideValue: 0.1 });
add('ach_ab_dead', hide('ach_ab', 'damage', 1));
for (const s of ['l', 'r']) {
  add(`ach_ab_${s}_spin`, { type: 'rotationZ', source: 'time', selection: `ach_ab_${s}`, axis: `ach_ab_${s}_axis`, sourceAddress: 'loop', minValue: 0, maxValue: 0.2, angle0: 0, angle1: 6.2831855 });
  add(`ach_ab_${s}_grow`, { type: 'translation', source: 'afterburner_source', selection: `ach_ab_${s}_end`, axis: `ach_ab_${s}_axis`, minValue: 0, maxValue: 1, offset0: 1, offset1: 0 });
}

// камеры: как в образце BI Test_Plane_01 (pilotCamera) и у турелей (mainTurret / mainGun)
const R = 6.2831855;
add('PilotCamera_H', { type: 'rotationY', source: 'pilotCameraRotX', selection: 'pilotcamera_h', axis: 'pilotcamera_roth_axis', minValue: -R, maxValue: R, angle0: -R, angle1: R });
add('PilotCamera_V', { type: 'rotationX', source: 'pilotCameraRotY', selection: 'pilotcamera_v', axis: 'pilotcamera_rotv_axis', minValue: -R, maxValue: R, angle0: R, angle1: -R });
// имена анимаций = body и gun турели в config.cpp (BIKI, Turret Config Reference), иначе «Turret body not found»
add('ach_wso_turret', { type: 'rotationY', source: 'ach_wso_turret_source', selection: 'ach_wso_turret', axis: 'ach_wso_turret_axis', minValue: -R, maxValue: R, angle0: -R, angle1: R });
add('ach_wso_gun', { type: 'rotationX', source: 'ach_wso_gun_source', selection: 'ach_wso_gun', axis: 'ach_wso_gun_axis', minValue: -R, maxValue: R, angle0: -R, angle1: R });

for (const a of anims) {
  const s = a.p.selection.slice(1, -1);
  if (!bones.some(b => b[0].toLowerCase() === s.toLowerCase())) throw new Error(`${a.name}: нет кости ${s}`);
  if (a.p.source === '"altRadar"' && a.name !== 'IndicatorAltRad1') throw new Error('остался altRadar: ' + a.name);
}

const SECTIONS = ['zbytek', 'clan', 'clan_sign', 'camo1', 'camo2', 'number_l1', 'number_l2', 'number_r1', 'number_r2',
  'canopy', 'seat_l', 'seat_r', 'zasleh', 'l svetlo', 'p svetlo', 'podsvit pristroju'];
const list = (a, ind) => a.map(s => `${ind}"${s}"`).join(',\n');
const out = `// ACH_Su34: собран su34/src/tools/stage3_modelcfg.js из model.cfg донора (Dep3d). Руками не править.

class CfgSkeletons
{
	class Default
	{
		isDiscrete = 1;
		skeletonInherit = "";
		skeletonBones[] = {};
	};
	class ACH_Su34_Skeleton: Default
	{
		isDiscrete = 0;
		skeletonInherit = "";
		skeletonBones[] =
		{
${bones.map(b => `			"${b[0]}", "${b[1]}"`).join(',\n')}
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
	class ACH_Su34_wreck: Default
	{
		sections[] = {"zbytek", "camo1", "camo2"};
	};
	class ACH_Su34: Default
	{
		skeletonName = "ACH_Su34_Skeleton";
		sections[] =
		{
${list(SECTIONS, '\t\t\t')}
		};
		class Animations
		{
${anims.map(a => `			class ${a.name}\n			{\n${Object.entries(a.p).map(([k, v]) => `				${k} = ${v};`).join('\n')}\n			};`).join('\n')}
		};
	};
};
`;
fs.writeFileSync(path.join(ROOT, '../addons/ACH_Su34/model.cfg'), out.replace(/\n/g, '\r\n'));
console.log(`костей ${bones.length}, анимаций ${anims.length}, секций ${SECTIONS.length}`);
