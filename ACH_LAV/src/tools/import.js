// Однократный перенос UK3CB LAV-25 в ACH_LAV: MLOD из ODOL, свои пути и имена, только нужные файлы.
// Запуск: node src/tools/import.js [--force]
// Без --force не трогает уже перенесённый аддон: после переноса config.cpp, model.cfg и MLOD правятся руками.
// Функции (addons/ACH_LAV/functions) написаны вручную, скрипт их не создаёт и не меняет.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const kit = '../../../_kit/lib/';
const M = require(kit + 'mlod.js');
const pbo = require(kit + 'pbo.js');
const { env, need } = require(kit + 'env.js');
const { readText } = require(kit + 'refs.js');

const ROOT = path.resolve(__dirname, '..', '..');                       // ACH_LAV
const ADDON = path.join(ROOT, 'addons', 'ACH_LAV');
const SOURCE = path.join(ROOT, 'src', 'source');                        // эталоны: MLOD и конфиг из исходного мода
const ORIG = path.resolve(ROOT, '..', '..', 'UK3CB_Factions_Vehicles_LAV');
const COMMON = 'T:\\Arma3\\Готовая сборка для AB\\ACH 141 Pack\\addons\\uk3cb_factions_vehicles_common.pbo';
const TMP = path.join(os.tmpdir(), 'ach_lav_import');

if (fs.existsSync(path.join(ADDON, 'config.cpp')) && !process.argv.includes('--force'))
  throw new Error('аддон уже перенесён; повторный перенос перепишет config.cpp, model.cfg и MLOD — только с --force');
need('cfgconvert', 'dep3d', 'hemtt');
for (const p of [ORIG, COMMON]) if (!fs.existsSync(p)) throw new Error('нет ' + p);
fs.rmSync(TMP, { recursive: true, force: true });

// ---------- пути ----------
const OWN = 'uk3cb_factions\\\\addons\\\\uk3cb_factions_vehicles\\\\apc\\\\uk3cb_factions_vehicles_lav\\\\';
const COM = 'uk3cb_factions\\\\addons\\\\uk3cb_factions_vehicles\\\\uk3cb_factions_vehicles_common\\\\';
const UI = {
  UK3CB_B_LAV25_US_DES: 'ACH_LAV_25_USMC_D', UK3CB_B_LAV25_US_WDL: 'ACH_LAV_25_USMC_WD', UK3CB_B_LAV25_HIDF: 'ACH_LAV_25_HIDF', UK3CB_B_LAV25_CW_US: 'ACH_LAV_25_CW',
  UK3CB_B_LAV25_HQ_US_DES: 'ACH_LAV_25HQ_USMC_D', UK3CB_B_LAV25_HQ_US_WDL: 'ACH_LAV_25HQ_USMC_WD', UK3CB_B_LAV25_HQ_HIDF: 'ACH_LAV_25HQ_HIDF', UK3CB_B_LAV25_HQ_CW_US: 'ACH_LAV_25HQ_CW',
};
// снаряжение лежит в ACH_LAV\equipment, а не в data: Binarize сортирует непрозрачные секции по пути, так порядок как в оригинале
// прицелы: имя в UK3CB Common -> наше (точка в имени p3d ломает класс в model.cfg)
const SCOPE = { 'LAV_7': 'ACH_LAV_scope_7', 'LAV_7_1.5x': 'ACH_LAV_scope_7_low', 'LAV_7_5x': 'ACH_LAV_scope_7_high', 'com2': 'ACH_LAV_scope_com' };
const SCOPES = Object.keys(SCOPE);
const scopeName = (n) => SCOPE[SCOPES.find(k => k.toLowerCase() === n.toLowerCase())];
const PATHS = [
  [new RegExp(OWN + 'uk3cb_lav25_hq\\.p3d', 'gi'), () => 'ACH_LAV\\ACH_LAV_25HQ.p3d'],
  [new RegExp(OWN + 'uk3cb_lav25\\.p3d', 'gi'), () => 'ACH_LAV\\ACH_LAV_25.p3d'],
  [new RegExp(OWN + 'data\\\\ui\\\\(UK3CB_B_LAV25\\w*)\\.jpg', 'gi'), (m, n) => `ACH_LAV\\data\\ui\\${UI[n] || n}.jpg`],
  [new RegExp(OWN, 'gi'), () => 'ACH_LAV\\'],
  [new RegExp(COM + 'equipment\\\\', 'gi'), () => 'ACH_LAV\\equipment\\'],
  [new RegExp(COM + 'data\\\\', 'gi'), () => 'ACH_LAV\\data\\scope\\'],
  [new RegExp(COM + 'anim\\\\uk3cb_', 'gi'), () => 'ACH_LAV\\anim\\ACH_LAV_'],
  [new RegExp(COM + 'uk3cb_2Dscope_(\\w+(?:\\.\\dx)?)(\\.p3d)?', 'gi'), (m, n) => `ACH_LAV\\${scopeName(n)}.p3d`],
];
const repath = (s) => PATHS.reduce((x, [re, f]) => x.replace(re, f), s);

// ---------- модели: ODOL -> MLOD ----------
const dep = (inDir, outDir) => cp.execFileSync(env().dep3d, [inDir, '-o', outDir, '--rvmat'], { stdio: 'ignore' });
const inLav = path.join(TMP, 'in_lav'), inScope = path.join(TMP, 'in_scope');
fs.mkdirSync(inLav, { recursive: true });
for (const f of ['uk3cb_lav25.p3d', 'uk3cb_lav25_hq.p3d']) fs.copyFileSync(path.join(ORIG, f), path.join(inLav, f));
for (const s of SCOPES) pbo.extract(COMMON, `uk3cb_2Dscope_${s}.p3d`, path.join(inScope, `uk3cb_2Dscope_${s}.p3d`));
dep(inLav, path.join(TMP, 'mlod_lav'));
dep(inScope, path.join(TMP, 'mlod_scope'));

const MODELS = [
  ['mlod_lav/uk3cb_lav25.p3d', 'ACH_LAV_25.p3d'],
  ['mlod_lav/uk3cb_lav25_hq.p3d', 'ACH_LAV_25HQ.p3d'],
  ...SCOPES.map(s => [`mlod_scope/uk3cb_2Dscope_${s}.p3d`, `${SCOPE[s]}.p3d`]),
];
fs.mkdirSync(ADDON, { recursive: true });
fs.mkdirSync(path.join(SOURCE, 'mlod'), { recursive: true });
const wanted = new Set();                                               // пути внутри ACH_LAV\, на которые есть ссылки
const want = (p) => { const m = /^\\?ach_lav\\(.+)$/i.exec(p.trim()); if (m && /\.[a-z0-9]{2,5}$/i.test(m[1]) && !/\.p3d$/i.test(m[1])) wanted.add(m[1]); };
for (const [from, to] of MODELS) {
  const file = path.join(TMP, from);
  fs.copyFileSync(file, path.join(SOURCE, 'mlod', to));                 // эталон порядка граней: до замены путей
  const model = M.read(file);
  // готовый теневой буфер выбрасывается: Binarize строит его сам, иначе в ODOL два одинаковых (wiki 04)
  model.lods = model.lods.filter(L => L.name !== 'Shadow 11020');
  for (const L of model.lods) for (const f of L.faces) { f.tex = repath(f.tex || ''); f.mat = repath(f.mat || ''); want(f.tex); want(f.mat); }
  M.write(model, path.join(ADDON, to));
}

// ---------- model.cfg ----------
let modelCfg = fs.readFileSync(path.join(TMP, 'mlod_lav', 'model.cfg'), 'utf8');
fs.writeFileSync(path.join(SOURCE, 'model_dep3d.cfg'), modelCfg);
modelCfg = modelCfg.replace(/UK3CB_LAV25_HQ_Skeleton/gi, 'ACH_LAV_25HQ_Skeleton').replace(/UK3CB_LAV25_Skeleton/gi, 'ACH_LAV_25_Skeleton')
  .replace(/\bclass uk3cb_lav25_hq\b/gi, 'class ACH_LAV_25HQ').replace(/\bclass uk3cb_lav25\b/gi, 'class ACH_LAV_25')
  .replace(/^\/\/ model\.cfg rebuilt[^\n]*\n\/\/[^\n]*\n/, '// Из ODOL (Dep3d) при переносе UK3CB LAV-25; дальше правится руками.\n');
const scopeCls = SCOPES.map(s => `\tclass ${SCOPE[s]}: Default\n\t{\n\t\tskeletonName = "";\n\t\tsections[] = {};\n\t};\n`).join('');
const end = modelCfg.lastIndexOf('};');                                 // конец CfgModels — последний блок файла
modelCfg = modelCfg.slice(0, end) + scopeCls + modelCfg.slice(end);
fs.writeFileSync(path.join(ADDON, 'model.cfg'), modelCfg);

// ---------- config.cpp ----------
const derap = (bin) => { fs.mkdirSync(TMP, { recursive: true }); const f = path.join(TMP, 'derap.cpp'); cp.execFileSync(env().cfgconvert, ['-txt', '-dst', f, bin], { stdio: 'ignore' }); return fs.readFileSync(f, 'utf8'); };
const text = derap(path.join(ORIG, 'config.bin'));
fs.writeFileSync(path.join(SOURCE, 'config_uk3cb.cpp'), text);
const lines = text.split(/\r?\n/);

// блок класса: [первая, последняя] строка; поиск с позиции from в пределах to
function block(L, name, from = 0, to = L.length) {
  const re = new RegExp('^\\t*class ' + name + '\\s*(:\\s*\\w+)?\\s*$', 'i');
  for (let i = from; i < to; i++) {
    if (!re.test(L[i]) || !/^\t*\{\s*$/.test(L[i + 1])) continue;
    const ind = L[i].match(/^\t*/)[0];
    for (let j = i + 2; j < L.length; j++) if (L[j] === ind + '};') return [i, j];
  }
  return null;
}
const must = (L, name, from, to) => { const b = block(L, name, from, to); if (!b) throw new Error('в конфиге нет class ' + name); return b; };

// состояния и действия экипажа
const STATES = [   // [исходное, наше]; порядок = порядок в нашем States
  ['UK3CB_LAV25_Driver', 'ACH_LAV_Driver'], ['UK3CB_LAV25_Driver_out', 'ACH_LAV_Driver_out'],
  ['UK3CB_LAV25_Gunner', 'ACH_LAV_Gunner'], ['UK3CB_LAV25_Gunner_out', 'ACH_LAV_Gunner_out'], ['UK3CB_LAV25_Gunner2', 'ACH_LAV_Gunner2'],
  ['UK3CB_LAV25_Commander', 'ACH_LAV_Commander'], ['UK3CB_LAV25_commander_out', 'ACH_LAV_Commander_out'],
  ['UK3CB_LAV25_CommanderIn', 'ACH_LAV_CommanderIn'], ['UK3CB_LAV25_GPMG_CommanderIn', 'ACH_LAV_GPMG_CommanderIn'],
  ['UK3CB_LAV25_Cargo_Rear', 'ACH_LAV_Cargo_Rear'], ['UK3CB_LAV25_Cargo_FFV_Rear', 'ACH_LAV_Cargo_FFV_Rear'],
  ['UK3CB_LAVHQ_Cargo_Rear', 'ACH_LAV_HQ_Cargo_Rear'], ['UK3CB_LAVHQ_BatCom_FFV', 'ACH_LAV_HQ_BatCom_FFV'],
  ['UK3CB_LAVHQ_RadioOp_FFV', 'ACH_LAV_HQ_RadioOp_FFV'], ['UK3CB_LAVHQ_Commander', 'ACH_LAV_HQ_Commander'],
];
const KIA = [
  ['UK3CB_KIA_LAV25_Driver', 'ACH_LAV_KIA_Driver'], ['UK3CB_KIA_LAV25_Gunner', 'ACH_LAV_KIA_Gunner'], ['UK3CB_KIA_LAV25_Gunner2', 'ACH_LAV_KIA_Gunner2'],
  ['UK3CB_KIA_LAV25_Commander', 'ACH_LAV_KIA_Commander'], ['UK3CB_LAV25_Cargo_Rear_KIA', 'ACH_LAV_KIA_Cargo_Rear'],
];
const NAMES = new Map([...STATES, ...KIA].map(([a, b]) => [a.toLowerCase(), b]));
NAMES.set('uk3cb_kia_lav25_gunner2', 'ACH_LAV_KIA_Gunner2');

const CLASSES = [
  ['UK3CB_B_LAV25_HQ_US_DES', 'ACH_LAV_25HQ_USMC_D'], ['UK3CB_B_LAV25_HQ_US_WDL', 'ACH_LAV_25HQ_USMC_WD'], ['UK3CB_B_LAV25_HQ_HIDF', 'ACH_LAV_25HQ_HIDF'], ['UK3CB_B_LAV25_HQ_CW_US', 'ACH_LAV_25HQ_CW'],
  ['UK3CB_B_LAV25_US_DES', 'ACH_LAV_25_USMC_D'], ['UK3CB_B_LAV25_US_WDL', 'ACH_LAV_25_USMC_WD'], ['UK3CB_B_LAV25_HIDF', 'ACH_LAV_25_HIDF'], ['UK3CB_B_LAV25_CW_US', 'ACH_LAV_25_CW'],
  ['UK3CB_LAV25_Base_EH', 'ACH_LAV_EH'], ['UK3CB_LAV25_Base', 'ACH_LAV_Base'], ['UK3CB_LAV25_HQ', 'ACH_LAV_25HQ_Base'], ['UK3CB_LAV25', 'ACH_LAV_25_Base'],
  ['uk3cb_weap_m242bc_lav', 'ACH_LAV_weap_M242'], ['uk3cb_weap_m240_lav', 'ACH_LAV_weap_M240C'], ['uk3cb_weap_m240veh', 'ACH_LAV_weap_M240veh'],
  ['uk3cb_m240_(\\d+)Rnd_762x51_(green|red|yellow)', 'ACH_LAV_$1Rnd_762x51_$2'],
  ['RscOptics_LAV_GUN', 'RscOptics_ACH_LAV_Gun'], ['RscOptics_LAV', 'RscOptics_ACH_LAV'],
  ['UK3CB_Factions_Vehicles_LAV25_fnc_animateAntenna', 'ACH_LAV_fnc_animateAntenna'],
  ['UK3CB_Factions_Vehicles_fnc_disable_randomize', 'ACH_LAV_fnc_disableRandomize'],
  ['uk3cb_enable_randomisation', 'ACH_LAV_enableRandomisation'], ['uk3cb_enable_TI', 'ACH_LAV_enableTI'],
  ['UK3CB_LAV25_Engine_(\\w+)', 'ACH_LAV_Engine_$1'],
];
function rename(s) {
  s = repath(s).replace(/\buk3cb_(kia_)?lav(25|hq)_\w+/gi, (w) => NAMES.get(w.toLowerCase()) || w);
  for (const [a, b] of CLASSES) s = s.replace(new RegExp('\\b' + a + '\\b', 'gi'), b);
  return s;
}

function movesBlock(from) {
  const [s, e] = must(lines, from[0], 0, movesEnd);
  return lines.slice(s, e + 1);
}
const movesEnd = lines.findIndex(l => /^class CfgPatches/.test(l));
const anchor = ['\t\t// Неиспользуемое состояние первым новым классом блока: без него позы сдвигаются на одно (wiki 08, Чаборз)',
  '\t\tclass ACH_LAV_Anchor: Crew', '\t\t{', '\t\t\tfile="\\ACH_LAV\\anim\\ACH_LAV_lav25_driver.rtm";', '\t\t};'];
const states = [];
for (const pair of [...KIA, ...STATES]) {
  let b = movesBlock(pair);
  if (pair[0] === 'UK3CB_LAV25_Cargo_Rear_KIA') {                      // у исходного родитель — состояние BMP-2 из UK3CB
    const file = b.find(l => /^\t*file=/.test(l));
    b = ['\t\tclass UK3CB_LAV25_Cargo_Rear_KIA: DefaultDie', '\t\t{', '\t\t\tactions="DeadActions";', file,
      '\t\t\tconnectTo[]=', '\t\t\t{', '\t\t\t\t"Unconscious",', '\t\t\t\t0.1', '\t\t\t};', '\t\t\tspeed=0.5;', '\t\t\tlooped=0;', '\t\t\tterminal=1;', '\t\t\tsoundEnabled=0;', '\t\t};'];
  }
  states.push(...b);
}
const moves = [
  'class CfgMovesBasic', '{', '\tclass DefaultDie;', '\tclass ManActions', '\t{',
  ...STATES.map(([, n]) => `\t\t${n}="${n}";`),
  '\t};', '};', 'class CfgMovesMaleSdr: CfgMovesBasic', '{', '\tclass States', '\t{', '\t\tclass Crew;', ...anchor, ...states, '\t};', '};',
];

const patches = `class CfgPatches
{
	class ACH_LAV
	{
		name="ACH LAV-25";
		author="3 Commando Brigade";
		units[]=
		{
			"ACH_LAV_25_USMC_D","ACH_LAV_25_USMC_WD","ACH_LAV_25_HIDF","ACH_LAV_25_CW",
			"ACH_LAV_25HQ_USMC_D","ACH_LAV_25HQ_USMC_WD","ACH_LAV_25HQ_HIDF","ACH_LAV_25HQ_CW"
		};
		weapons[]={"ACH_LAV_weap_M242","ACH_LAV_weap_M240C","ACH_LAV_weap_M240veh"};
		requiredVersion=0.1;
		requiredAddons[]=
		{
			"A3_Armor_F_Beta","A3_Soft_F",
			"rhs_main","rhs_optics","rhs_c_heavyweapons",
			"rhsusf_main","rhsusf_c_heavyweapons","rhsusf_c_weapons","rhsusf_c_troops",
			"rhsgref_main","rhsgref_c_troops"
		};
	};
};
class CfgFunctions
{
	class ACH_LAV
	{
		class ACH_LAV
		{
			file="\\ACH_LAV\\functions";
			class initVehicle {};
			class init25 {};
			class init25HQ {};
			class addCargoHatches {};
			class getInOut {};
			class waterLoop {};
			class animateAntenna {};
			class disableRandomize {};
			class showRandomItems {};
		};
	};
};`.split('\n');

// всё от Rsc* до CfgVehicles — прицелы и внешние объявления
const uiStart = lines.findIndex(l => /^class RscControlsGroup/.test(l));
const vehStart = lines.findIndex(l => /^class CfgVehicles/.test(l));
const wpnStart = lines.findIndex(l => /^class CfgWeapons/.test(l));
let veh = lines.slice(vehStart, wpnStart);
const drop = (L, name) => { let b; while ((b = block(L, name))) L.splice(b[0], b[1] - b[0] + 1); };
for (const c of ['UK3CB_B_LAV25_AAF', 'UK3CB_B_LAV25_HQ_AAF']) { must(veh, c); drop(veh, c); }
// раскраски только видимых машин и олива
const KEEP = ['DES', 'WDL', 'MDC_S', 'OLI'];
for (let from = 0, b; (b = block(veh, 'TextureSources', from)); from = b[0] + 1) {
  const inner = veh.slice(b[0], b[1]);
  const all = inner.filter(l => /^\t{3}class \w+\s*$/.test(l)).map(l => l.trim().split(' ')[1]);
  for (const name of all.filter(n => !KEEP.includes(n))) {
    const end = block(veh, 'TextureSources', b[0]);
    const x = must(veh, name, end[0], end[1]);
    veh.splice(x[0], x[1] - x[0] + 1);
  }
}
veh = veh.filter(l => !/^\t*DLC="UK3CB_Factions_Vehicles";/.test(l));
// обработчики: вместо Extended_* (CBA) — обычные EventHandlers
{
  const base = must(veh, 'UK3CB_LAV25_Base');
  const eh = must(veh, 'EventHandlers', base[0], base[1]);
  veh.splice(eh[0], eh[1] - eh[0] + 1,
    '\t\tclass EventHandlers: EventHandlers', '\t\t{', '\t\t\tclass ACH_LAV_EH', '\t\t\t{',
    '\t\t\t\thandleDamage="_this call rhs_fnc_duke_destruction";',
    '\t\t\t\tgetIn="[_this select 0, _this select 1] call ACH_LAV_fnc_getInOut";',
    '\t\t\t\tgetOut="[_this select 0, _this select 1] call ACH_LAV_fnc_getInOut";',
    '\t\t\t};', '\t\t};');
  for (const [cls, fn] of [['UK3CB_LAV25', 'init25'], ['UK3CB_LAV25_HQ', 'init25HQ']]) {
    const b = must(veh, cls);
    if (block(veh, 'EventHandlers', b[0], b[1])) throw new Error(cls + ': EventHandlers уже есть');
    veh.splice(b[1], 0, '\t\tclass EventHandlers: EventHandlers', '\t\t{', '\t\t\tclass ACH_LAV_Init', '\t\t\t{',
      `\t\t\t\tinit="_this call ACH_LAV_fnc_${fn}";`, '\t\t\t};', '\t\t};');
  }
}
veh = veh.map(l => l.replace(/\(call CBA_fnc_currentUnit\)/g, "(missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', player])"));

// оружие: два класса из LAV и спаренный M240 из UK3CB Common
const comCfg = path.join(TMP, 'common_config.bin');
pbo.extract(COMMON, 'config.bin', comCfg);
const com = derap(comCfg).split(/\r?\n/);
const weapons = lines.slice(wpnStart);
const cw = must(com, 'CfgWeapons', com.findIndex(l => /^class CfgWeapons/.test(l)));
const veh240 = must(com, 'uk3cb_weap_m240veh', cw[0], cw[1]);
const wEnd = weapons.lastIndexOf('};');
weapons.splice(wEnd, 0, '\tclass rhs_weap_m240veh;', ...com.slice(veh240[0], veh240[1] + 1));

// магазины и боеприпасы M240 из UK3CB Common
const colors = ['green', 'red', 'yellow'];
const mags = ['class CfgMagazines', '{', '\tclass rhs_mag_762x51_M240_200;', '\tclass rhs_mag_762x51_M240_1200;', '\tclass rhs_mag_1100Rnd_762x51_M240;'];
const comMag = com.findIndex(l => /^class CfgMagazines/.test(l));
for (const n of [200, 1100, 1200]) for (const c of colors) {
  const b = must(com, `uk3cb_m240_${n}Rnd_762x51_${c}`, comMag);
  mags.push(...com.slice(b[0], b[1] + 1));
}
mags.push('};');
const comAmmo = com.findIndex(l => /^class CfgAmmo/.test(l));
const ammo = ['class CfgAmmo', '{', '\tclass rhs_ammo_762x51_M80A1EPR_Ball;'];
for (const c of ['Green', 'Red', 'Yellow']) { const b = must(com, 'UK3CB_762x51_Ball_' + c, comAmmo); ammo.push(...com.slice(b[0], b[1] + 1)); }
ammo.push('};');

const head = ['// ACH_LAV: LAV-25 и LAV-25 HQ. Основа — UK3CB Factions LAV (3 Commando Brigade), перенесено с разрешения автора.',
  '// Первичный вариант создан src/tools/import.js, дальше правится руками.'];
const rest = [...patches, ...lines.slice(uiStart, vehStart), ...veh, ...weapons, ...mags, ...ammo].map(rename)
  .map(l => l.replace(/\bUK3CB_762x51_Ball_(green|red|yellow)\b/gi, (m, c) => 'ACH_LAV_762x51_Ball_' + c[0].toUpperCase() + c.slice(1).toLowerCase()));
const config = [...head, ...moves.map(rename), ...rest];
fs.writeFileSync(path.join(ADDON, 'config.cpp'), config.join('\r\n') + '\r\n');
const left = config.map((l, i) => [i + 1, l]).filter(([, l]) => /uk3cb|CBA_fnc/i.test(l));
console.log(`config.cpp: строк ${config.length}, остатков UK3CB/CBA: ${left.length}`);
left.slice(0, 40).forEach(([i, l]) => console.log(`  ${i}: ${l.trim()}`));

// ---------- файлы по ссылкам ----------
for (const l of config) for (const m of l.matchAll(/"([^"]*)"/g)) want(m[1]);
const uiBack = new Map(Object.entries(UI).map(([a, b]) => [b.toLowerCase() + '.jpg', a + '.jpg']));
function source(inner) {                       // откуда взять файл ACH_LAV\<inner>: путь на диске | null
  const p = inner.split('\\'), name = p[p.length - 1];
  const fromCom = (rel) => { const hit = pbo.list(COMMON).get(rel.toLowerCase()); if (!hit) return null; const f = path.join(TMP, 'com', hit); if (!fs.existsSync(f)) pbo.extract(COMMON, hit, f); return f; };
  if (/^equipment\\/i.test(inner)) return fromCom('equipment\\' + name);
  if (/^data\\scope\\/i.test(inner)) return fromCom('data\\' + name);
  if (/^anim\\/i.test(inner)) return fromCom('anim\\' + name.replace(/^ACH_LAV_/i, 'uk3cb_'));
  const orig = path.join(ORIG, ...p.slice(0, -1), uiBack.get(name.toLowerCase()) || name);
  return fs.existsSync(orig) ? orig : null;
}
const queue = [...wanted], done = new Set(), missing = [];
let bytes = 0;
while (queue.length) {
  const inner = queue.shift();
  if (done.has(inner.toLowerCase()) || /^functions(\\|$)/i.test(inner)) continue;
  done.add(inner.toLowerCase());
  const from = source(inner);
  if (!from) { missing.push(inner); continue; }
  const to = path.join(ADDON, ...inner.split('\\'));
  fs.mkdirSync(path.dirname(to), { recursive: true });
  if (/\.rvmat$/i.test(inner)) {
    const t = repath(readText(from));
    fs.writeFileSync(to, t, 'latin1');
    for (const m of t.matchAll(/"([^"]*)"/g)) { const x = /^\\?ach_lav\\(.+\.[a-z0-9]{2,5})$/i.exec(m[1]); if (x) queue.push(x[1]); }
  } else fs.copyFileSync(from, to);
  bytes += fs.statSync(to).size;
}
console.log(`файлов по ссылкам: ${done.size - missing.length}, ${(bytes / 1048576).toFixed(1)} МБ; не найдено: ${missing.length}`);
missing.forEach(x => console.log('  ' + x));
