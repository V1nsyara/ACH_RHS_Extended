// Этап 6: скелет и классы моделей LAV-AD в model.cfg семейства ACH_LAV. Берёт model.cfg, пишет его копию с добавленным.
// node stage6_modelcfg.js <model.cfg семейства> <выход model.cfg>
// В addons ничего не пишется: на этапе 6 результат лежит в песочнице; на этапе 7 тот же скрипт даёт файл для addons.
// Скелет ACH_LAV_AD_Skeleton наследует ACH_LAV_25_Skeleton (его кости остаются, ODOL LAV-25 и HQ не меняются); классы ACH_LAV_AD_Stinger и
// ACH_LAV_AD_Hydra повторяют анимации корпуса LAV-25, но без анимаций его башни, десанта и кормовых люков, плюс анимации башни LAV-AD.
// Оси и пределы берутся из models/turret/axes.json (этапы 2–5), здесь не придумываются.
'use strict';
const fs = require('fs'), path = require('path');
const [IN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_modelcfg.js <model.cfg> <out model.cfg>');
const AX = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'models/turret/axes.json'), 'utf8'));
const TAU = 6.2831855;
const rad = (d) => +(d * Math.PI / 180).toFixed(7);
let text = fs.readFileSync(IN, 'utf8');
const NL = text.includes('\r\n') ? '\r\n' : '\n';
text = text.replace(/\r\n/g, '\n');

// ---------- разбор ----------
function matchBrace(s, open) {                                 // индекс закрывающей скобки
  let d = 0;
  for (let i = open; i < s.length; i++) { if (s[i] === '{') d++; else if (s[i] === '}' && --d === 0) return i; }
  throw new Error('нет закрывающей скобки');
}
function classBody(s, header) {                                // { start, end } тела класса по заголовку
  const at = s.indexOf(header);
  if (at < 0) throw new Error('нет ' + header);
  const open = s.indexOf('{', at), close = matchBrace(s, open);
  return { at, open, close, end: s.indexOf(';', close) + 1 };
}
function blocks(body) {                                        // классы первого уровня: [{ name, text }]
  const out = [];
  const re = /\n(\t+)class (\w+)[^\n{]*\n\1\{/g;
  let m;
  while ((m = re.exec(body))) {
    const open = m.index + m[0].length - 1, close = matchBrace(body, open), end = body.indexOf(';', close) + 1;
    out.push({ name: m[2], text: body.slice(m.index + 1, end), depth: m[1].length });
    re.lastIndex = end;
  }
  return out;
}
const field = (t, k) => (new RegExp('\\b' + k + ' = "([^"]*)"', 'i').exec(t) || [])[1];

// ---------- класс LAV-25: что наследуется ----------
const lav = classBody(text, 'class ACH_LAV_25: Default');
const lavText = text.slice(lav.at, lav.end);
const animBody = classBody(lavText, 'class Animations');
const anims = blocks(lavText.slice(animBody.open + 1, animBody.close));
const sectionsText = /sections\[\] =\s*\{([^}]*)\}/.exec(lavText)[1];
const sections = [...sectionsText.matchAll(/"([^"]+)"/g)].map(m => m[1]).filter(s => s !== 'zasleh_1');
if (!sections.includes('camo_ad')) sections.push('camo_ad');

// анимации башни LAV-25, десанта и кормовых люков в LAV-AD не нужны (башня своя, десанта нет)
const DROP_SEL = new Set(['otocvez', 'otochlaven', 'otocvelitele', 'otochlavenvelitele', 'hatch_gunner', 'hatch_commander', 'damagevez', 'recoilhlaven',
  'top_hatch_left', 'top_hatch_right', 'cargo_05', 'cargo_06', 'zasleh_1', 'basket', 'aerial_1', 'aerial_2']);
const kept = [], dropped = [];
for (const b of anims) {
  const sel = (field(b.text, 'selection') || '').toLowerCase();
  (DROP_SEL.has(sel) ? dropped : kept).push(b);
}
// тела антенн LAV-25 — образец для трёх своих антенн
const aerialSrc = anims.filter(b => field(b.text, 'selection') === 'aerial_1');
const aerialAds = [];
for (const n of [1, 2, 3]) for (const b of aerialSrc) aerialAds.push(b.text.replace(/aerial_1/g, 'aerial_' + n));

// ---------- новые анимации ----------
const T = '\t\t\t';
function anim(name, props) {
  const lines = Object.entries(props).map(([k, v]) => `${T}\t${k} = ${typeof v === 'string' ? '"' + v + '"' : v};`);
  return `${T}class ${name}\n${T}{\n${lines.join('\n')}\n${T}};`;
}
const gun = AX.gun.limits_deg;
const rot = (name, selection, axis, source, a0, a1, min = -TAU, max = TAU) =>
  anim(name, { type: 'rotation', source, selection, axis, minValue: min, maxValue: max, angle0: a0, angle1: a1 });
const rotX = (name, selection, axis, source, a0, a1) =>
  anim(name, { type: 'rotationX', source, selection, axis, minValue: -TAU, maxValue: TAU, angle0: a0, angle1: a1 });
const common = [
  anim('mainturret', { type: 'rotationY', source: 'mainturret', selection: 'otocvez', axis: 'osaveze', minValue: -TAU, maxValue: TAU, angle0: -TAU, angle1: TAU }),
  rotX('maingun', 'otochlaven', 'osahlavne', 'maingun', -TAU, TAU),
  rotX('ad_link', 'ad_link', 'ad_link_axis', 'maingun', -TAU, TAU),               // передняя рамка: угол равен углу орудия
  rotX('ad_rod', 'ad_rod', 'ad_rod_axis', 'maingun', TAU, -TAU),                  // тяги: минус угол орудия (в оси родителя), чтобы не вращаться
  anim('obsturret', { type: 'rotationY', source: 'obsturret', selection: 'otocvelitele', axis: 'osavelitele', minValue: -TAU, maxValue: TAU, angle0: -TAU, angle1: TAU }),
  rotX('obsgun', 'otochlavenvelitele', 'otocvelitele', 'obsgun', -TAU, TAU),
  // люки: ось записана так, что положительный угол открывает (наружный край наводчика, передний край командира вверх)
  anim('hatchgunner', { type: 'rotation', source: 'hatchgunner', selection: 'hatch_gunner', axis: 'hatch_gunner_axis', minValue: 0, maxValue: 1, angle0: 0, angle1: rad(AX.hatch_gunner.open_deg) }),
  anim('hatchcommander', { type: 'rotation', source: 'hatchcommander', selection: 'hatch_commander', axis: 'hatch_commander_axis', minValue: 0, maxValue: 1, angle0: 0, angle1: rad(AX.hatch_commander.open_deg) }),
  // прокси в люке: наводчик переезжает на (0,15; 0,18; 0), командир поднимается на 0,08 — одна ось-вектор на каждого
  anim('seat_gunner', { type: 'translation', source: 'hatchgunner', selection: 'ad_seat_g', axis: 'ad_seat_g_axis', minValue: 0, maxValue: 1, offset0: 0, offset1: 1 }),
  anim('seat_commander', { type: 'translation', source: 'hatchcommander', selection: 'ad_seat_c', axis: 'ad_seat_c_axis', minValue: 0, maxValue: 1, offset0: 0, offset1: 1 }),
  // вращение блока стволов: источник config `revolving` = доля остатка магазина (1 полный, 0 пустой; так же у образца BI Test_Heli_01, angle1 = 'rad 2000*43').
  // 8400 градусов на магазин: 12° на выстрел у HEI (700) и 28° у AP (300), меньше половины шага блока из 5 стволов (36°), чтобы вращение не казалось обратным
  anim('ad_barrels', { type: 'rotation', source: 'ad_barrels_spin', selection: 'ad_barrels', axis: 'ad_barrels_axis', minValue: 0, maxValue: 1, angle0: 0, angle1: rad(8400) }),
];
// пропадание труб после пуска (этап 7: источник — остаток патронов, а не доля израсходованного).
// Источник config `source = "ammo"` даёт число патронов в магазине оружия (так у RHS: at14_ammo_source у БМД, min 1 / max 2). Труба t (с 1) скрыта,
// пока осталось не больше N − t патронов: фаза = остаток / N (maxValue = N), скрыта на [0; (N − t + 0,5) / N). Заряжен полный магазин — видны все трубы.
function hides(prefix, source, bones) {
  const N = bones.length;
  return bones.map((b, i) => anim(`${prefix}_hide_${i + 1}`, { type: 'hide', source, selection: b, minValue: 0, maxValue: N, hideValue: 0, unHideValue: +((N - i - 0.5) / N).toFixed(5) }));
}
const stg = (from, to) => Array.from({ length: to - from + 1 }, (_, i) => 'ad_stg' + (from + i));
const VARIANTS = {
  Stinger: [...hides('ad_stg', 'ad_stinger_ammo', stg(1, 8))],
  Hydra: [...hides('ad_stg', 'ad_stinger_ammo', stg(1, 4)), ...hides('ad_rkt', 'ad_rocket_ammo', Array.from({ length: 19 }, (_, i) => 'ad_rkt' + (i + 1)))],
};

function modelClass(variant) {
  const all = [...kept.map(b => b.text), ...aerialAds, ...common, ...VARIANTS[variant]];
  const sec = sections.map(s => `\t\t\t"${s}"`).join(',\n');
  return `\tclass ACH_LAV_AD_${variant}: Default\n\t{\n\t\tskeletonName = "ACH_LAV_AD_Skeleton";\n\t\tsections[] =\n\t\t{\n${sec}\n\t\t};\n\t\tclass Animations\n\t\t{\n${all.join('\n')}\n\t\t};\n\t};\n`;
}

// ---------- скелет ----------
const bones = [];
const B = (b, p) => bones.push(`\t\t\t"${b}", "${p}"`);
B('ad_link', 'otocvez');
B('ad_barrels', 'otochlaven');
B('ad_rod', 'otochlaven');
for (let i = 1; i <= 8; i++) B('ad_stg' + i, 'otochlaven');
for (let i = 1; i <= 19; i++) B('ad_rkt' + i, 'otochlaven');
B('aerial_3', 'otocvez');
B('ad_seat_g', 'otocvez');
B('ad_seat_c', 'otocvez');
const skeleton = `\tclass ACH_LAV_AD_Skeleton: Default\n\t{\n\t\tisDiscrete = 1;\n\t\tskeletonInherit = "ACH_LAV_25_Skeleton";\n\t\tskeletonBones[] =\n\t\t{\n${bones.join(',\n')}\n\t\t};\n\t};\n`;

// ---------- вставка (повторный запуск заменяет прежнее) ----------
for (const re of [/\tclass ACH_LAV_AD_Skeleton: Default\n\t\{[\s\S]*?\n\t\};\n/, /\tclass ACH_LAV_AD_Stinger: Default\n\t\{[\s\S]*?\n\t\};\n/, /\tclass ACH_LAV_AD_Hydra: Default\n\t\{[\s\S]*?\n\t\};\n/]) text = text.replace(re, '');
const hq = classBody(text, 'class ACH_LAV_25HQ_Skeleton');
text = text.slice(0, hq.end) + '\n' + skeleton + text.slice(hq.end);
const sc = text.indexOf('\tclass ACH_LAV_scope_7: Default');
text = text.slice(0, sc) + modelClass('Stinger') + modelClass('Hydra') + text.slice(sc);
fs.writeFileSync(OUT, text.replace(/\n/g, NL));
console.log(`оставлено анимаций LAV-25: ${kept.length}, убрано: ${dropped.length} (${dropped.map(b => b.name).join(', ')}); добавлено своих: ${common.length + aerialAds.length}; Stinger +${VARIANTS.Stinger.length}, Hydra +${VARIANTS.Hydra.length}`);
