// Этап 6: model.cfg Avenger. Корпусные кости, секции и анимации берутся из model.cfg rhsusf_m998_2dr (Dep3d),
// свой скелет — чтобы не спорить с одноимённым скелетом RHS; анимации снятых деталей убираются; добавляются башня,
// ракеты, вспышка и антенны.
// node stage6_modelcfg.js <model.cfg RHS> <MLOD Avenger> <выход model.cfg>
// Оси и пределы — точки Memory из stage6_build.js и models/turret/axes.json.
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const [IN, MLOD, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_modelcfg.js <rhs model.cfg> <avenger.p3d> <out model.cfg>');
const CLASS = 'ACH_HMMWV_Avenger';
const text = fs.readFileSync(IN, 'utf8').replace(/\r\n/g, '\n');
const TAU = 6.2831855;

function matchBrace(s, open) {
  let d = 0;
  for (let i = open; i < s.length; i++) { if (s[i] === '{') d++; else if (s[i] === '}' && --d === 0) return i; }
  throw new Error('нет закрывающей скобки');
}
function list(name) {                                          // строки первого непустого массива name[] = {...}
  const all = [...text.matchAll(new RegExp(name + '\\[\\] =\\s*\\{([^}]*)\\}', 'g'))].map(m => [...m[1].matchAll(/"([^"]*)"/g)].map(q => q[1]));
  const found = all.find(a => a.length);
  if (!found) throw new Error('нет ' + name);
  return found;
}
const boneList = list('skeletonBones');
const skeleton = [];
for (let i = 0; i + 1 < boneList.length; i += 2) skeleton.push([boneList[i], boneList[i + 1]]);
const sections = list('sections');
const at = text.indexOf('class Animations');
const body = text.slice(text.indexOf('{', at) + 1, matchBrace(text, text.indexOf('{', at)));
const anims = [];
for (let re = /class (\w+)\s*\{/g, m; (m = re.exec(body));) {
  const close = matchBrace(body, m.index + m[0].length - 1);
  const inner = body.slice(m.index + m[0].length, close);
  const props = [...inner.matchAll(/(\w+)\s*=\s*([^;]+);/g)].map(q => [q[1], q[2].trim()]);
  anims.push({ name: m[1], props: Object.fromEntries(props) });
  re.lastIndex = close + 1;
}
const str = (v) => (v || '').replace(/^"|"$/g, '');

// ---------- какие кости живы: есть точки хоть в одном LOD (или у потомка) ----------
const model = M_.read(MLOD);
const present = new Set();
for (const L of model.lods) for (const s of M_.selections(L)) if (s.pts.length) present.add(s.name.toLowerCase());
const parents = new Map(skeleton.map(([b, p]) => [b.toLowerCase(), p.toLowerCase()]));
for (const b of [...present]) for (let p = parents.get(b); p; p = parents.get(p)) present.add(p);

// ---------- свои кости и анимации ----------
const OWN_BONES = [['otocvez', ''], ['otochlaven', 'otocvez'], ['zasleh', 'otochlaven'],
  ...Array.from({ length: 8 }, (_, i) => ['av_stg' + (i + 1), 'otochlaven']), ['aerial_1', 'otocvez'], ['aerial_2', 'otocvez']];
for (const [b] of OWN_BONES) if (parents.has(b)) throw new Error('кость уже есть у RHS: ' + b);

const q = (s) => '"' + s + '"';
const own = [];
const A = (name, props) => own.push({ name, props });
A('mainturret', { type: q('rotationY'), source: q('mainturret'), selection: q('otocvez'), axis: q('osaveze'), minValue: -TAU, maxValue: TAU, angle0: -TAU, angle1: TAU });
A('maingun', { type: q('rotationX'), source: q('maingun'), selection: q('otochlaven'), axis: q('osahlavne'), minValue: -TAU, maxValue: TAU, angle0: -TAU, angle1: TAU });
// вспышка: случайный поворот вокруг ствола (источник muzzle_rot_mg объявляется в config на этапе 7, как у RHS M2)
A('av_flash_rot', { type: q('rotationZ'), source: q('muzzle_rot_mg'), selection: q('zasleh'), axis: q('zaslehrot_axis'), sourceAddress: q('loop'), minValue: 0, maxValue: 4, angle0: 0, angle1: TAU });
// пуск по очереди из правого и левого блока. Источник config — source="ammo" (число патронов в магазине, wiki 07):
// труба с номером выстрела t скрыта, когда осталось не больше 8 − t
const ORDER = [1, 5, 2, 6, 3, 7, 4, 8];                        // av_stg1..4 — левый блок (x+), 5..8 — правый
ORDER.forEach((tube, i) => A(`av_stg_hide_${tube}`, { type: q('hide'), source: q('av_stinger_ammo'), selection: q('av_stg' + tube),
  minValue: 0, maxValue: 8, hideValue: 0, unHideValue: +((8 - i - 1 + 0.5) / 8).toFixed(5) }));
// антенны: качание как у антенн RHS, оси свои
for (const n of [1, 2]) {
  for (const a of anims.filter(a => str(a.props.selection) === 'antena' + n)) {
    const props = { ...a.props, selection: q('aerial_' + n), axis: q('aerial_' + n + '_' + str(a.props.axis).split('_')[1]) };
    A(`aerial_${n}_${str(a.props.axis).split('_')[1]}_${str(a.props.source)}`, props);
  }
}

const kept = [], dropped = [];
for (const a of anims) (present.has(str(a.props.selection).toLowerCase()) ? kept : dropped).push(a);
const memory = model.lods.find(l => l.name === 'Memory');
const memNames = new Set(M_.selections(memory).map(s => s.name.toLowerCase()));
for (const a of own) if (a.props.axis && !memNames.has(str(a.props.axis).toLowerCase())) throw new Error('нет оси в Memory: ' + a.props.axis);
for (const a of own) if (!present.has(str(a.props.selection))) throw new Error('у своей анимации пустая кость: ' + a.props.selection);

// ---------- вывод ----------
const lines = [
  '// Собрано ACH_HMMWV/avenger/src/tools/stage6_modelcfg.js из model.cfg rhsusf_m998_2dr (Dep3d). Руками не править.',
  'class CfgSkeletons', '{', '\tclass ACH_HMMWV_Avenger_Skeleton', '\t{', '\t\tisDiscrete = 1;', '\t\tskeletonInherit = "";', '\t\tskeletonBones[] =', '\t\t{',
  [...skeleton, ...OWN_BONES].map(([b, p]) => `\t\t\t"${b}", "${p}"`).join(',\n'),
  '\t\t};', '\t};', '};', '',
  'class CfgModels', '{', '\tclass Default', '\t{', '\t\tsectionsInherit = "";', '\t\tsections[] = {};', '\t\tskeletonName = "";', '\t};',
  `\tclass ${CLASS}: Default`, '\t{', '\t\tskeletonName = "ACH_HMMWV_Avenger_Skeleton";', '\t\tsections[] =', '\t\t{',
  [...sections, 'camo_av', 'zasleh'].map(s => `\t\t\t"${s}"`).join(',\n'),
  '\t\t};', '\t\tclass Animations', '\t\t{',
];
for (const a of [...kept, ...own]) {
  lines.push(`\t\t\tclass ${a.name}`, '\t\t\t{');
  for (const [k, v] of Object.entries(a.props)) lines.push(`\t\t\t\t${k} = ${v};`);
  lines.push('\t\t\t};');
}
lines.push('\t\t};', '\t};', '};', '');
fs.writeFileSync(OUT, lines.join('\n'));
console.log(`костей RHS ${skeleton.length} + своих ${OWN_BONES.length}; анимаций RHS оставлено ${kept.length}, убрано ${dropped.length} (${dropped.map(a => a.name).join(', ')}); своих ${own.length}`);
