// model.cfg M1129: кости и анимации корпуса — из RHS M1126 (то, что осталось в нашей модели), свои — миномёт, створки,
// M240B командира.
// node src/tools/stage6_modelcfg.js <model.cfg от Dep3d на rhsusf_m1126_m2.p3d> <наша модель.p3d> <выход model.cfg>
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../../_kit/lib/mlod.js');
const P = require('../models/mortar/pivots.json');

const [IN, P3D, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_modelcfg.js <rhs model.cfg> <model.p3d> <out model.cfg>');
const MODEL = path.basename(P3D, path.extname(P3D));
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

// кости CROWS, задних люков, их сидений и снятой антенны; свои otocvez / otochlaven / recoil заменяют одноимённые RHS
const DROP = /^(otocvez|otochlaven|otochlaven_shake|recoil|muzzleflash|smokeshell\d+|view_crows.*|vis_optic_(d_)?crows.*|acc_storm|hatch_left|hatch_right|cargoseat_[23]|gunner_stick.*|antenna_1(_\d)?)$/i;
const parent = new Map(rhsBones);
const used = rhsBones.map(b => b[0]).filter(n => !DROP.test(n) && have.has(n.toLowerCase()));
const keep = new Set(used);
for (const n of used) for (let p = parent.get(n); p; p = parent.get(p)) if (!DROP.test(p)) keep.add(p);     // родители нужны и пустыми
const bones = rhsBones.filter(([n]) => keep.has(n));
// свои кости. Видимое миномёта — в листьях (mortar_turn, mortar_gun): их прячут створки, прокси и точки Memory остаются
const OWN = [
  ['otocvez', ''], ['otochlaven', 'otocvez'], ['recoil', 'otochlaven'], ['mortar_turn', 'otocvez'], ['mortar_gun', 'otochlaven'],
  ['strut_low', 'otocvez'], ['strut_up', 'otochlaven'], ['gunnerview_bone', 'otocvez'], ['mortar_stowed', ''],
  ['mortar_hatch_l', ''], ['mortar_hatch_r', ''], ['mg_turret', ''], ['mg_gun', 'mg_turret'], ['zasleh_mg', 'mg_gun'],
];
bones.push(...OWN);
// кость карты BFT (если осталась в модели) — как у RHS ребёнок otocvez и должна идти после него
const bft = bones.findIndex(b => b[0] === 'bft_map_rot');
if (bft >= 0) { bones.splice(bft, 1); bones.push(['bft_map_rot', 'otocvez']); }
const bone = new Set(bones.map(b => b[0].toLowerCase()));
for (const [n] of OWN) if (!have.has(n.toLowerCase())) throw new Error('в модели нет выделения кости ' + n);

// анимации RHS: по оставшимся костям и осям, кроме снятой башни (у RHS там же висит лишнее от экрана BFT)
const anims = [];
const body = model.slice(model.indexOf('class Animations'));
const re = /class (\w+)\s*\{([^{}]*)\}/g;
const skipped = [];
let m;
while ((m = re.exec(body))) {
  const get = (k) => (m[2].match(new RegExp('\\b' + k + '\\s*=\\s*"?([^";\\r\\n]*)')) || [])[1];
  if (!get('type')) continue;
  const sel = (get('selection') || '').toLowerCase(), axis = (get('axis') || '').toLowerCase();
  if (/^(otocvez|otochlaven|otochlaven_shake|recoil)$/.test(sel) || !bone.has(sel) || (axis && !memory.has(axis))) { skipped.push(m[1]); continue; }
  anims.push({ name: m[1], text: m[2].split(/\r?\n/).map(s => s.trim()).filter(Boolean) });
}

const num = (v) => Math.round(v * 1e7) / 1e7;
const a = (name, props) => anims.push({ name, text: Object.entries(props).map(([k, v]) => `${k} = ${typeof v === 'string' ? '"' + v + '"' : num(v)};`) });
const PI2 = 2 * Math.PI, RAD = Math.PI / 180;
// source -> угол один к одному; sign = -1 для качания того, что смотрит назад
const turn = (name, type, source, selection, axis, sign = 1) => a(name, { type, source, selection, axis,
  minValue: -PI2, maxValue: PI2, angle0: -sign * PI2, angle1: sign * PI2 });

// ---------- миномёт ----------
// Источник mainGun — угол от позы модели (проверено по 81-мм миномёту RHS: ствол в модели на 44°, minElev 0,63 … maxElev 40,83).
// Ноль круга в модели смотрит вперёд (turret_home.js, походное положение - mainTurret 180°), поэтому знаки качания
// обычные, как у 81-мм миномёта RHS (проверить в игре).
turn('MainTurret', 'rotationY', 'mainTurret', 'otocvez', 'osaveze');
turn('MainGun', 'rotationX', 'mainGun', 'otochlaven', 'osahlavne');
a('recoil', { type: 'translation', source: 'recoil_source', selection: 'recoil', axis: 'osahlavne_recoil', minValue: 0.85, maxValue: 1, offset0: 0, offset1: 1 });
// камера наводчика качается отдельно от ствола
turn('gunner_camera', 'rotationX', 'camElev', 'gunnerview_bone', 'gunnerview_axis');
// телескопическая опора: нижняя часть (цилиндр на круге) и верхняя (шток на люльке) смотрят друг на друга.
// Угол опоры нелинеен по возвышению — кусочно-линейно, каждый отрезок отдельной анимацией (они складываются)
const TR = P.trunnion, mid = (k) => P[k].a.map((v, i) => (v + P[k].b[i]) / 2);
const LOW = mid('strut_low_axis'), UP = mid('strut_up_axis'), REST = P.rest.elevation;
const upAt = (el) => {
  const q = (el - REST) * RAD, back = -(UP[2] - TR[2]), up = UP[1] - TR[1];
  return [UP[0], up * Math.cos(q) + back * Math.sin(q) + TR[1], TR[2] - (back * Math.cos(q) - up * Math.sin(q))];
};
const lean = (p) => Math.atan2(-(p[2] - LOW[2]), p[1] - LOW[1]);           // + : верх опоры уходит назад
const swing = (el) => lean(upAt(el)) - lean(UP);
const KNOTS = [P.elevation_range[0], 53, 58.5, REST, 69.5, 74.5, 80, P.elevation_range[1]];
// при нуле круга вперёд (turret_home.js) углы rotationX обратны углам swing: низ поворачивается на -swing, верх — на
// -(swing + качание люльки)
const strut = { strut_low: (el) => swing(el), strut_up: (el) => swing(el) + (el - REST) * RAD };
const AXIS = { strut_low: 'mortar_strut_low_axis', strut_up: 'mortar_strut_up_axis' };
for (const [sel, f] of Object.entries(strut)) {
  for (let k = 0; k + 1 < KNOTS.length; k++) {
    const [e0, e1] = [KNOTS[k], KNOTS[k + 1]], d = f(e1) - f(e0), above = e0 >= REST;
    a(`${sel}_${k + 1}`, { type: 'rotationX', source: 'mainGun', selection: sel, axis: AXIS[sel],
      minValue: (e0 - REST) * RAD, maxValue: (e1 - REST) * RAD, angle0: above ? 0 : d, angle1: above ? -d : 0 });
  }
}
// ошибка ломаной против точной кинематики
let worst = 0;
for (let el = P.elevation_range[0]; el <= P.elevation_range[1]; el += 0.1) {
  for (const f of Object.values(strut)) {
    const k = Math.max(0, KNOTS.findIndex((e, i) => i && el <= e) - 1);
    const s = (el - KNOTS[k]) / (KNOTS[k + 1] - KNOTS[k]);
    worst = Math.max(worst, Math.abs(f(KNOTS[k]) * (1 - s) + f(KNOTS[k + 1]) * s - f(el)));
  }
}
// ---------- створки ----------
// один источник на обе: 0 — закрыты, 1 — раскрыты. Боевой миномёт виден только при раскрытых, иначе — походная копия
const H = 'ACH_Stryker_M1129_Hatches', OPEN = P.hatch_open_deg * RAD;
for (const side of ['l', 'r']) a(`mortar_hatch_${side}`, { type: 'rotation', source: H, selection: `mortar_hatch_${side}`, axis: `mortar_hatch_${side}_axis`, minValue: 0, maxValue: 1, angle0: 0, angle1: OPEN });
for (const sel of ['mortar_turn', 'mortar_gun', 'recoil', 'strut_low', 'strut_up'])
  a(`${sel}_stow`, { type: 'hide', source: H, selection: sel, minValue: 0, maxValue: 1, hideValue: 0, unHideValue: 0.99 });
a('mortar_stowed_hide', { type: 'hide', source: H, selection: 'mortar_stowed', minValue: 0, maxValue: 1, hideValue: 0.99 });
// ---------- пулемёт командира ----------
turn('mg_turret', 'rotationY', 'mg_turret', 'mg_turret', 'mg_turret_axis');
turn('mg_gun', 'rotationX', 'mg_gun', 'mg_gun', 'mg_gun_axis');
a('zasleh_mg_rot', { type: 'rotationZ', source: 'reload_mg', selection: 'zasleh_mg', axis: 'zasleh_mg_axis', sourceAddress: 'loop', minValue: 0, maxValue: 4, angle0: 0, angle1: PI2 });
// люки наводчика и заряжающего (2026-12-18): у turret animationSourceHatch = hatchGunner / hatchLoader, а анимации модели на них не было —
// движок отвечал "Unknown action TurnOut" (RPT 2026-12-18), и боты не вставали при спавне. Анимация-заглушка с нулевым углом делает источник известным
for (const s of ['hatchGunner', 'hatchLoader'])
  a('hatch_stub_' + s.toLowerCase(), { type: 'rotation', source: s, selection: 'hatch_commander', axis: 'hatch_commander_axis', minValue: 0, maxValue: 1, angle0: 0, angle1: 0 });
// источники карты BFT RHS существуют у машины, только если на них ссылается анимация модели (находка M1128)
for (const s of ['bft_map_scale', 'bft_map_move_x', 'bft_map_move_y'])
  a(s, { type: 'rotationY', source: s, selection: 'otocvez', axis: 'osaveze', minValue: -PI2, maxValue: PI2, angle0: 0, angle1: 0 });

const rhsSections = [...model.slice(model.indexOf('sections[]'), model.indexOf('};', model.indexOf('sections[]'))).matchAll(/"([^"]+)"/g)].map(x => x[1]);
const sections = [...new Set([...rhsSections.filter(s => have.has(s.toLowerCase())), 'camo_m1129', 'zasleh_mg'])];
const q = (l) => l.map(s => `"${s}"`).join(', ');
const out = `// M1129: сгенерировано src/tools/stage6_modelcfg.js (корпус — анимации RHS M1126)
class CfgSkeletons
{
	class ${MODEL}_skeleton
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
		skeletonName = "${MODEL}_skeleton";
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
console.log('опора: ломаная из %d отрезков, наибольшая ошибка %s°', KNOTS.length - 1, (worst / RAD).toFixed(3));
console.log('опора, угол низа по узлам: %s', KNOTS.map(e => `${e}°: ${(swing(e) / RAD).toFixed(2)}`).join(', '));
console.log('анимации RHS пропущены (%d): %s', skipped.length, skipped.join(' '));
