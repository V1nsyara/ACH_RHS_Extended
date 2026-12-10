// Этап 6: model.cfg «Спрута-СДМ» = model.cfg этапа 1 + кости и анимации новых узлов.
// node stage6_modelcfg.js <model.cfg этапа 1> <выход model.cfg>
//  - кости: ach_pano_turret, ach_mod_turret (дети otocvez), ach_mod_gun (ребёнок ach_mod_turret), ach_armor (корень), ach_armor_turret (ребёнок otocvez);
//  - вращение головки панорамы и вилки модуля — от obsturret, качание пулемёта модуля — от obsgun (один командирский пост, как в этапе 2);
//  - скрытие брони: source = "user" (в config.cpp на этапе 7 — класс AnimationSources с теми же именами);
//  - колпачки труб: анимации smokecap_1..6_hide донора возвращены (колпачки у новых мортирок остались);
//  - sections[]: camo_ach.
'use strict';
const fs = require('fs');
const [IN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_modelcfg.js <model.cfg этапа 1> <выход>');
let s = fs.readFileSync(IN, 'latin1');
const CRLF = s.includes('\r\n');                          // файл Dep3d с \r\n: правим по \n и возвращаем прежние концы строк
s = s.replace(/\r\n/g, '\n');
const once = (what, re, fn) => { const m = re.exec(s); if (!m) throw new Error('model.cfg: не найдено ' + what); s = s.slice(0, m.index) + fn(m) + s.slice(m.index + m[0].length); };

// кости: после muzzleflash (родитель recoilhlaven) — родители идут раньше детей
once('muzzleflash в скелете', /(\t\t\t"muzzleflash", "recoilhlaven",\n)/, (m) => m[1] +
  '\t\t\t"ach_pano_turret", "otocvez",\n\t\t\t"ach_mod_turret", "otocvez",\n\t\t\t"ach_mod_gun", "ach_mod_turret",\n\t\t\t"ach_armor", "",\n\t\t\t"ach_armor_turret", "otocvez",\n');
once('camo3 в sections', /(\t\t\t"camo3",\n)/, (m) => m[1] + '\t\t\t"camo_ach",\n');

const rot = (name, type, source, sel, axis) => `\t\t\tclass ${name}
\t\t\t{
\t\t\t\ttype = "${type}";
\t\t\t\tsource = "${source}";
\t\t\t\tselection = "${sel}";
\t\t\t\taxis = "${axis}";
\t\t\t\tminValue = -6.2831855;
\t\t\t\tmaxValue = 6.2831855;
\t\t\t\tangle0 = -6.2831855;
\t\t\t\tangle1 = 6.2831855;
\t\t\t};
`;
const hide = (name, sel) => `\t\t\tclass ${name}
\t\t\t{
\t\t\t\ttype = "hide";
\t\t\t\tsource = "user";
\t\t\t\tselection = "${sel}";
\t\t\t\tminValue = 0;
\t\t\t\tmaxValue = 1;
\t\t\t\thideValue = 0.5;
\t\t\t};
`;
const cap = (k) => `\t\t\tclass smokecap_${k}_hide
\t\t\t{
\t\t\t\ttype = "hide";
\t\t\t\tsource = "smokecap_revolving_source";
\t\t\t\tselection = "smokecap${k}";
\t\t\t\tsourceAddress = "mirror";
\t\t\t\tminValue = -1;
\t\t\t\tmaxValue = 0;
\t\t\t\thideValue = 0.0000001;
\t\t\t};
`;
const add = '\t\t\t// ---- stage 6: new nodes (panorama head and module = one commander post, driven by obsturret / obsgun like the donor) ----\n' +
  rot('ach_pano_turret_rotate', 'rotationY', 'obsturret', 'ach_pano_turret', 'ach_pano_axis') +
  rot('ach_mod_turret_rotate', 'rotationY', 'obsturret', 'ach_mod_turret', 'ach_mod_axis') +
  rot('ach_mod_gun_elevate', 'rotationX', 'obsgun', 'ach_mod_gun', 'ach_mod_gun_axis') +
  '\t\t\t// ---- armour hide: source = "user", AnimationSources in config.cpp (stage 7) need classes with the same names ----\n' +
  hide('ach_armor_hide', 'ach_armor') + hide('ach_armor_turret_hide', 'ach_armor_turret') +
  '\t\t\t// ---- caps of the new smoke tubes: donor animations restored ----\n' + [1, 2, 3, 4, 5, 6].map(cap).join('');
const end = '\t\t};\n\t};\n};';
const at = s.lastIndexOf(end);
if (at < 0) throw new Error('model.cfg: не найден конец Animations');
s = s.slice(0, at) + add + s.slice(at);
fs.writeFileSync(OUT, CRLF ? s.replace(/\n/g, '\r\n') : s, 'latin1');
console.log('model.cfg записан:', OUT, '| добавлено анимаций 11, костей 5, секция camo_ach');
