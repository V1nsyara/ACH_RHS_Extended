// Этап 7: конфиг Hawkeye сам с собой, со скриптами и с моделью. Чего не видит vkit check: дыры дальностей, пределы в скрипте,
// число текстур против hiddenSelections, источники анимаций, боекомплект против стоек.
// node stage7_check.js <рабочая папка> [config.cpp до правки: тогда ещё и сверка классов Avenger]
'use strict';
const fs = require('fs'), path = require('path');
const FAMILY = path.join(__dirname, '../../..'), ADDON = path.join(FAMILY, 'addons/ACH_HMMWV');
const cfg = require(path.join(FAMILY, '../_kit/lib/cfg.js'));
const [WORK, BEFORE] = process.argv.slice(2);
if (!WORK) throw new Error('node stage7_check.js <рабочая папка> [старый config.cpp]');
const AXES = JSON.parse(fs.readFileSync(path.join(__dirname, '../models/axes.json'), 'utf8'));
let bad = 0;
const check = (name, ok, detail) => { if (!ok) bad++; console.log((ok ? 'PASS ' : 'FAIL ') + name + ' — ' + detail); };
const conv = (f, d) => { const w = path.join(WORK, d); fs.mkdirSync(w, { recursive: true }); return cfg.convert(f, w); };
const root = conv(path.join(ADDON, 'config.cpp'), 'cfg'), models = conv(path.join(ADDON, 'model.cfg'), 'model');
const at = (r, ...p) => p.reduce((c, n) => c && cfg.child(c, n), r);
const get = (c, k) => { const e = c && [...c.props].find(([n]) => n.toLowerCase() === k.toLowerCase()); return e && e[1]; };
// значение с наследованием внутри одного раздела
const inh = (sec, name, k) => { for (let c = cfg.child(sec, name); c; c = c.base && cfg.child(sec, c.base)) { const v = get(c, k); if (v !== undefined) return v; } };
const watch = fs.readFileSync(path.join(ADDON, 'functions/fn_hkWatch.sqf'), 'utf8'), fired = fs.readFileSync(path.join(ADDON, 'functions/fn_hkFired.sqf'), 'utf8');

const veh = at(root, 'CfgVehicles'), base = at(veh, 'ACH_HMMWV_Hawkeye_Base'), gun = at(base, 'Turrets', 'MainTurret');
const weapon = at(root, 'CfgWeapons', 'ACH_HMMWV_Hawkeye_Howitzer'), mags = at(root, 'CfgMagazines');

// ---------- заряды: навесной огонь 45°…maxElev без дыр ----------
const V = 810, g = 9.80665, maxElev = +get(gun, 'maxElev');
const span = (c) => { const h = (V * c) ** 2 / g; return [h * Math.sin(2 * maxElev * Math.PI / 180), h]; };
const modes = get(weapon, 'modes').map(String);
const charge = (m) => +get(cfg.child(weapon, m), 'artilleryCharge');
const player = modes.filter(m => /^Charge/.test(m)), ai = modes.filter(m => /^AI/.test(m));
const S = player.map(m => span(charge(m)));
check('Дальности игрока без дыр', S.every((s, i) => !i || s[0] <= S[i - 1][1]), S.map(s => s.map(v => (v / 1000).toFixed(2)).join('–')).join(', ') + ' км');
const A = ai.map(m => ['minRange', 'midRange', 'maxRange'].map(k => +get(cfg.child(weapon, m), k)));
check('Режимы ИИ: заряды те же, дальности внутри баллистики и без дыр', ai.length === player.length && ai.every((m, i) => charge(m) === charge(player[i]) && A[i][0] >= S[i][0] && A[i][2] <= S[i][1] && A[i][0] < A[i][1] && A[i][1] < A[i][2] && (!i || A[i][0] <= A[i - 1][2])), A.map(r => r.join('/')).join(', '));

// ---------- боекомплект ----------
const own = get(gun, 'magazines').map(String), counts = own.map(m => +inh(mags, m, 'count'));
const total = counts.reduce((a, b) => a + b, 0);
check('Магазины', total === 14 && own.join() === get(weapon, 'magazines').join(), `${counts.join(' + ')} = ${total}, на стойках 14 (STAGE5.md); список орудия тот же`);
check('Магазины и ACE', own.every(m => Number(inh(mags, m, 'ace_artillerytables_airFriction') ?? 1) === 0 && +inh(at(root, 'CfgAmmo'), String(inh(mags, m, 'ammo')), 'ace_rearm_caliber') === 105), 'сопротивление воздуха 0, калибр 105');
check('Одно орудие у наводчика', get(gun, 'weapons').length === 1 && +get(gun, 'primaryGunner') === 1, 'условие таблиц ACE');

// ---------- пределы скрипта против конфига ----------
const lim = [...watch.matchAll(/setTurretLimits \[\[1\], (-?\d+), (-?\d+), (-?\d+), (-?\d+)/g)].map(m => m.slice(1).map(Number));
const full = ['minTurn', 'maxTurn', 'minElev', 'maxElev'].map(k => +get(gun, k));
check('Пределы fn_hkWatch', lim.some(l => l.join() === full.join()) && lim.every(l => l[0] >= full[0] && l[1] <= full[1] && l[2] >= full[2] && l[3] <= full[3]) && lim.some(l => l.join() === [full[0], full[1], 1, full[3]].join()), `config ${full.join('/')}; скрипт ${[...new Set(lim.map(l => l.join('/')))].join(', ')}`);

// ---------- выделения и текстуры ----------
const sel = get(base, 'hiddenSelections').map(String), n = sel.indexOf('BFT_screen');
const sets = [['ACH_HMMWV_Hawkeye_USArmy_WD', 'rhs_woodland'], ['ACH_HMMWV_Hawkeye_USArmy_D', 'rhs_desert']];
check('Окраски', n === sel.length - 1 && sets.every(([c, s]) => {
  const src = at(base, 'textureSources', s), t = get(src, 'textures').map(String), h = get(at(veh, c), 'hiddenSelectionsTextures').map(String);
  return t.length === n && t.join().toLowerCase() === h.join().toLowerCase() && +get(src, 'decals')[0] === n && String(get(at(veh, c), 'textureList')[0]) === s;
}), `${n} текстур на ${n} выделений, гараж и классы совпадают, экран BFT последним`);

// ---------- источники ----------
const M = at(models, 'CfgModels', 'ACH_HMMWV_Hawkeye'), used = new Set();
cfg.each(M, (c) => { const s = get(c, 'source'); if (s) used.add(String(s).toLowerCase()); });
const src = ['ach_deploy', 'ach_crew_gunner', 'ach_crew_loader', 'recoil_source', 'muzzle_hide_arty'];
check('AnimationSources есть в модели', src.every(s => at(base, 'AnimationSources', s) && used.has(s)), src.join(', '));
check('Источники турелей есть в модели', ['animationSourceBody', 'animationSourceGun', 'animationSourceCamElev', 'animationSourceHatch'].every(k => used.has(String(get(gun, k)).toLowerCase())) && used.has('hatchloader'), 'наводка, прицел, люки-заглушки');
check('Ход раскладывания', +get(at(base, 'AnimationSources', 'ach_deploy'), 'animPeriod') === AXES.period, `${AXES.period} с, как в axes.json`);

// ---------- позы и имена в скриптах ----------
const acts = at(root, 'CfgMovesBasic', 'ManActions'), st = at(root, 'CfgMovesMaleSdr', 'States');
const poses = ['Seat', 'Gunner', 'Loader'].map(p => 'ACH_HMMWV_Hawkeye_' + p);
check('Позы', poses.every(p => String(get(acts, p)) === p && at(st, p) && watch.includes(`"${p}"`)), 'ManActions, States и скрипт называют одни и те же');
check('Скрипты', watch.includes('"ach_deploy"') && fired.includes('"ACH_HMMWV_Hawkeye_Howitzer"') && ['ACH_HMMWV_fnc_hkWatch', 'ACH_HMMWV_fnc_hkFired'].every(f => JSON.stringify([...at(base, 'EventHandlers', 'ACH_HMMWV_Hawkeye').props]).includes(f)) && at(root, 'CfgFunctions', 'ACH_HMMWV', 'hawkeye', 'hkWatch') && at(root, 'CfgFunctions', 'ACH_HMMWV', 'hawkeye', 'hkFired'), 'функции объявлены и подключены');

// ---------- Avenger не изменился ----------
if (BEFORE) {
  const old = conv(BEFORE, 'before'), flat = (r) => { const o = new Map(); for (const s of r.classes) for (const c of s.classes) o.set(s.name + '/' + c.name, JSON.stringify(c, (k, v) => v instanceof Map ? [...v] : v)); return o; };
  const a = flat(old), b = flat(root), diff = [...a.keys()].filter(k => a.get(k) !== b.get(k));
  check('Классы Avenger прежние', diff.every(k => /^Cfg(Patches|Functions)\//.test(k)), `сверено ${a.size}, отличаются ${diff.join(', ') || 'нет'}`);
}
console.log(bad ? `не прошло: ${bad}` : 'все проверки прошли');
process.exitCode = bad ? 1 : 0;
