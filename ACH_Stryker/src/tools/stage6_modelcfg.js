// model.cfg M1128: кости и анимации корпуса — из RHS M1126 (то, что осталось в нашей модели), башня, пулемёт
// командира, люк наводчика и вспышки — свои.
// node stage6_modelcfg.js <model.cfg от Dep3d на rhsusf_m1126_m2.p3d> <наша модель.p3d> <выход model.cfg>
'use strict';
const fs = require('fs');
const M = require('../../../ACH_Typhoon/src/tools/mlod.js');

const [IN, P3D, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_modelcfg.js <rhs model.cfg> <model.p3d> <out model.cfg>');
const MODEL = 'ACH_Stryker_M1128_M2';
const t = fs.readFileSync(IN, 'utf8');
const from = t.indexOf('class rhsusf_m1126_m2: Default');
if (from < 0) throw new Error('нет класса rhsusf_m1126_m2');
const end = t.indexOf('\n\tclass rhsusf_', from + 1);
const model = t.slice(from, end < 0 ? t.length : end);
const sk0 = t.indexOf('class rhsusf_m1126_m2_skeleton');
const rhsBones = [...t.slice(sk0, t.indexOf('};', t.indexOf('skeletonBones', sk0))).matchAll(/"([^"]*)",\s*"([^"]*)"/g)].map(m => [m[1], m[2]]);

// выделения нашей модели
const src = M.read(P3D);
const have = new Set();
for (const L of src.lods) for (const tag of L.tags) if (!tag.name.startsWith('#')) have.add(tag.name.toLowerCase());
const memory = new Set(src.lods.find(l => l.name === 'Memory').tags.filter(x => !x.name.startsWith('#')).map(x => x.name.toLowerCase()));

// кости CROWS и всего, чего у M1128 нет; свои кости башни заменяют одноимённые RHS
const DROP = /^(otocvez|otochlaven|otochlaven_shake|recoil|muzzleflash|smokeshell\d+|view_crows|vis_optic_(d_)?(crows|comperiscope)|acc_storm|acc_duke|cargoseat_\d|hatch_front|hatch_commander|gunner_stick)/;
const parent = new Map(rhsBones);
const used = rhsBones.map(b => b[0]).filter(n => !DROP.test(n) && have.has(n.toLowerCase()));
const keep = new Set(used);
for (const n of used) for (let p = parent.get(n); p; p = parent.get(p)) if (!DROP.test(p)) keep.add(p);     // родители нужны и пустыми
const bones = rhsBones.filter(([n]) => keep.has(n));
bones.push(['otocvez', ''], ['otochlaven', 'otocvez'], ['recoil', 'otochlaven'], ['zasleh_coax', 'otochlaven'],
  ['cmdr_turret', 'otocvez'], ['cmdr_gun', 'cmdr_turret'], ['zasleh_cmdr', 'cmdr_gun'], ['hatch_gunner', 'otocvez'], ['hatch_commander', 'otocvez']);
// карта BFT переехала в корзину башни: кость экрана — ребёнок otocvez и должна идти после него
const bft = bones.findIndex(b => b[0] === 'bft_map_rot');
if (bft >= 0) { bones.splice(bft, 1); bones.push(['bft_map_rot', 'otocvez']); }
const bone = new Set(bones.map(b => b[0].toLowerCase()));

// анимации RHS: по оставшимся костям и осям, кроме башни (у RHS там же висит лишнее от экрана BFT)
const anims = [];
const body = model.slice(model.indexOf('class Animations'));
const re = /class (\w+)\s*\{([^{}]*)\}/g;
const skipped = [];
let m;
while ((m = re.exec(body))) {
  const get = (k) => (m[2].match(new RegExp('\\b' + k + '\\s*=\\s*"?([^";\\r\\n]*)')) || [])[1];
  if (!get('type')) continue;
  const sel = (get('selection') || '').toLowerCase(), axis = (get('axis') || '').toLowerCase();
  if (/^(otocvez|otochlaven|recoil)$/.test(sel)) { skipped.push(m[1]); continue; }
  if (/^hatch_commander/.test(m[1].toLowerCase())) { skipped.push(m[1]); continue; }     // своя анимация крышки командира ниже (источник hatchCommander)
  if (!bone.has(sel) || (axis && !memory.has(axis))) { skipped.push(m[1]); continue; }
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
// 2026-12-02: источник анимации существует у машины, только если на него ссылается анимация модели. У RHS это пустышки BFT (угол 0)
// на otocvez; мы их пропускали, и animationSourcePhase "BFT_Map_Scale" давал 0 -> «делитель нуля» в rhs_bft_update (проверено: все hit = 0, источник 0)
for (const s of ['bft_map_scale', 'bft_map_move_x', 'bft_map_move_y']) a(s, { type: 'rotationY', source: s, selection: 'otocvez', axis: 'osaveze', minValue: -6.2831855, maxValue: 6.2831855, angle0: 0, angle1: 0 });
turn('cmdr_turret', 'rotationY', 'cmdr_turret', 'cmdr_turret', 'cmdr_turret_axis');
turn('cmdr_gun', 'rotationX', 'cmdr_gun', 'cmdr_gun', 'cmdr_gun_axis');
// люк наводчика открывается вверх и к борту на 100°. Знак выведен по люкам RHS: поворот идёт по правилу правой руки
// вокруг направления от первой точки оси ко второй в координатах MLOD (в игре ещё не проверено)
a('hatch_gunner', { type: 'rotation', source: 'hatchGunner', selection: 'hatch_gunner', axis: 'hatch_gunner_axis', minValue: 0, maxValue: 1, angle0: 0, angle1: -1.745 });
// крышка командира: в модели лежит открытой (источник 1 — командир снаружи), закрывается поворотом на 180° вверх и вперёд через ось петли
// (направление первая точка -> вторая = +X в MLOD, правило правой руки: из открытого положения вверх — отрицательный угол; не проверено в игре)
a('hatch_commander', { type: 'rotation', source: 'hatchCommander', selection: 'hatch_commander', axis: 'hatch_commander_axis', minValue: 0, maxValue: 1, angle0: -Math.PI, angle1: 0 });
for (const [n, source] of [['zasleh_coax', 'reload_coax'], ['zasleh_cmdr', 'reload_cmdr']])
  a(n + '_rot', { type: 'rotationZ', source, selection: n, axis: n + '_axis', sourceAddress: 'loop', minValue: 0, maxValue: 4, angle0: 0, angle1: PI2 });

const rhsSections = [...model.slice(model.indexOf('sections[]'), model.indexOf('};', model.indexOf('sections[]'))).matchAll(/"([^"]+)"/g)].map(x => x[1]);
const sections = [...new Set([...rhsSections.filter(s => have.has(s.toLowerCase())), 'camo_turret', 'zasleh_coax', 'zasleh_cmdr'])];
const q = (l) => l.map(s => `"${s}"`).join(', ');
const out = `// M1128: сгенерировано src/tools/stage6_modelcfg.js (корпус — анимации RHS M1126)
class CfgSkeletons
{
	class ACH_Stryker_M1128_skeleton
	{
		isDiscrete = 1;
		skeletonInherit = "";
		skeletonBones[] = {
${bones.map(([n, p]) => `			"${n}", "${keep.has(p) || bone.has(p.toLowerCase()) ? p : ''}"`).join(',\n')}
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
	class ${MODEL}: Default
	{
		skeletonName = "ACH_Stryker_M1128_skeleton";
		sections[] = { ${q(sections)} };
		class Animations
		{
${anims.map(x => `			class ${x.name}\n			{\n${x.text.map(l => '				' + l).join('\n')}\n			};`).join('\n')}
		};
	};
};
`;
fs.writeFileSync(OUT, out);
console.log('кости', bones.length, '| анимации', anims.length, '| разделы', sections.length);
console.log('анимации RHS пропущены (%d): %s', skipped.length, skipped.join(' '));
