// Перенос мода "JK TOH Medium Helicopters" (MH-146 Griffin) в аддон ACH_MH146: только военные варианты,
// вооружение RHS, поддержка ACE. Аддон генерируется целиком: правки вносить здесь, а не в addons/.
//   node ACH_MH146/src/tools/port.js [папка исходного мода]
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const C = require('./cfgraw.js');
const M = require('../../../_kit/lib/mlod.js');
const { need } = require('../../../_kit/lib/env.js');

const ROOT = path.resolve(__dirname, '../..');                        // ACH_MH146
const ADDON = path.join(ROOT, 'addons', 'ACH_MH146');
const MANIFEST = path.join(ROOT, 'src', 'manifest.json');
const SRC = path.resolve(process.argv[2] || path.join(ROOT, '../../jk/toh/jk_toh_medium_helicopters'));
const WORK = path.join(os.tmpdir(), 'ach_mh146_port');

if (!fs.existsSync(path.join(SRC, 'config.bin'))) throw new Error('нет исходного мода: ' + SRC);

// ---------------------------------------------------------------- имена и пути
const KINDS = { Military: 'Gunship', Utility: 'Utility', FFV: 'FFV', Medevac: 'Medevac' };
const SIDES = ['B', 'B_Wolves_PMC', 'I', 'I_E', 'O', 'O_T', 'O_TKA'];
const VEHICLES = new Map([
  ['jk_heli_medium_01_base', 'ACH_MH146_Base'],
  ['jk_heli_medium_01_dynamicloadout_base', 'ACH_MH146_Gunship_Base'],
  ['jk_heli_medium_01_utility_base', 'ACH_MH146_Utility_Base'],
  ['jk_heli_medium_01_ffv_base', 'ACH_MH146_FFV_Base'],
  ['jk_heli_medium_01_medevac_base', 'ACH_MH146_Medevac_Base'],
]);
const PUBLIC = [];
for (const s of SIDES) for (const [k, ours] of Object.entries(KINDS)) {
  const name = `ACH_MH146_${s.replace('_PMC', '')}_${ours}`;
  VEHICLES.set(`jk_${s}_heli_medium_01_${k}_f`.toLowerCase(), name);
  PUBLIC.push(name);
}
const WORDS = new Map([
  ...VEHICLES,
  ['jk_o_tka_f', 'ACH_MH146_TKA'],
  ['jk_b_wolves_pmc_f', 'ACH_MH146_Wolves'],
  ['jk_m134_l_minigun', 'ACH_MH146_M134_L'],
  ['jk_m134_r_minigun', 'ACH_MH146_M134_R'],
  ['jk_tow_pylon', 'ACH_MH146_TOW_PYLON'],
  ['pylonrack_2rnd_jk_tow_missiles', 'ACH_MH146_PylonRack_2Rnd_TOW2A'],
]);
const OWN = 'jk\\toh\\jk_toh_medium_helicopters\\';
const NEW = 'ACH_MH146\\';

// строка конфига, модели или rvmat: пути, имена моделей, классы
function rename(s) {
  let r = s
    .replace(/jk\\toh\\jk_toh_medium_helicopters\\/gi, NEW)
    .replace(/(ACH_MH146\\)data\\anim\\/gi, '$1anim\\')
    // прокси пассажиров из Take On Helicopters, которых нет в Arma 3 (на этих местах людей не было видно)
    .replace(/\\hsim\\temp\\proxies\\medium_heli\\cargo01/gi, '\\a3\\data_f\\proxies\\heli_light_01\\cargo01')
    .replace(/PylonPod_Rocket_JK_TOW_F/gi, 'PylonPod_ACH_MH146_TOW')
    .replace(/jk_mh146_/gi, 'ACH_MH146_')
    .replace(/jk_medium_main_rotor/gi, 'ACH_MH146_medium_main_rotor')
    .replace(/(ACH_MH146\\weapons\\)jk_/gi, '$1ACH_MH146_')
    .replace(/JK_MH_/gi, (m, at, str) => (/anim\\$/i.test(str.slice(0, at)) ? m : 'ACH_MH146_'));   // имена RTM не меняются
  return r.replace(/[A-Za-z0-9_]+/g, (w) => WORDS.get(w.toLowerCase()) || w);
}
// обратно: путь в новом аддоне -> файл в исходном моде
const origin = new Map();      // путь в аддоне (нижний регистр) -> { from, to }
function indexSource() {
  const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
  for (const f of walk(SRC)) {
    const r = path.relative(SRC, f).replace(/\//g, '\\');
    const to = rename(OWN + r).slice(NEW.length);
    origin.set(to.toLowerCase(), { from: f, to });
  }
}

// ---------------------------------------------------------------- подготовка: конфиг и MLOD из исходника
function prepare() {
  fs.rmSync(WORK, { recursive: true, force: true });
  const odol = path.join(WORK, 'odol');
  fs.cpSync(SRC, odol, { recursive: true });
  const { cfgconvert, dep3d } = need('cfgconvert', 'dep3d');
  cp.execFileSync(cfgconvert, ['-txt', '-dst', path.join(WORK, 'config.cpp'), path.join(odol, 'config.bin')]);
  for (const sub of ['', 'weapons', 'data']) {
    const out = path.join(WORK, 'mlod', sub);
    fs.mkdirSync(out, { recursive: true });
    cp.execFileSync(dep3d, [path.join(odol, sub), '-o', out, '--rvmat'], { stdio: 'ignore', maxBuffer: 1 << 28 });
  }
}

// ---------------------------------------------------------------- config.cpp
function moveClasses(root) {
  for (const set of root.filter(n => n.k === 'class' && /^cfgmoves/i.test(n.name))) {
    const states = C.cls(set.body, 'States');
    if (!states) continue;
    // якорь первым новым состоянием: без него позы экипажа могут сдвигаться на одно состояние (wiki 08, Чаборз)
    const at = states.body.findIndex(n => n.name === 'Crew' && !n.body) + 1;
    states.body.splice(at, 0, { k: 'class', name: 'ACH_MH146_Anchor', base: 'Crew', body: [] });
  }
}

const ropes = ['fastrope0', 'fastrope1'];        // точки Memory в модели
const ACE = {
  ACH_MH146_Gunship_Base: { cargo: 2, ropes: true },
  ACH_MH146_Utility_Base: { cargo: 4, ropes: true },
  ACH_MH146_Medevac_Base: { cargo: 2, ropes: false },
};

const BELT = 'rhs_mag_762x51_m80a1_4000';        // единственный магазин, который принимает RHS M134

// картинки редактора по вариантам (FFV наследует Utility)
const PREVIEWS = {
  ACH_MH146_Gunship_Base: 'gunship',
  ACH_MH146_Utility_Base: 'utility',
  ACH_MH146_Medevac_Base: 'medevac',
};

function gunship(base) {
  const turrets = C.cls(base, 'Turrets').body;
  for (const [t, w] of [['LeftTurret', 'ACH_MH146_M134_L'], ['RightTurret', 'ACH_MH146_M134_R']]) {
    const b = C.cls(turrets, t).body;
    C.set(b, 'weapons', [w]);
    C.set(b, 'magazines', [BELT]);
  }
  const tp = C.cls(C.cls(base, 'Components').body, 'TransportPylonsComponent').body;
  const hard = ['RHS_HP_FFAR_ARMY', 'RHS_HP_MELB', 'RHS_HP_FFAR_USMC', 'ACH_MH146_TOW_PYLON'];
  for (const p of C.cls(tp, 'Pylons').body.filter(n => n.k === 'class')) {
    C.set(p.body, 'attachment', 'rhs_mag_M151_7');
    C.set(p.body, 'hardpoints', hard);
  }
  const preset = (name, title, mag) => `class ${name} { displayName = "${title}"; attachment[] = {${mag ? `"${mag}", "${mag}"` : ''}}; };`;
  C.cls(tp, 'Presets').body = C.parse([
    preset('Empty', '$STR_empty'),
    preset('Default', '$STR_vehicle_default', 'rhs_mag_M151_7'),
    preset('M151_19', 'Hydra M151 (19)', 'rhs_mag_M151_19'),
    preset('M229_19', 'Hydra M229 (19)', 'rhs_mag_M229_19'),
    preset('M257', 'Hydra M257 (осветительные)', 'rhs_mag_M257_7'),
    preset('TOW', 'BGM-71E TOW-2A', 'ACH_MH146_PylonRack_2Rnd_TOW2A'),
  ].join('\n'));
}

// Живучесть на уровне вертолётов RHS (UH-1Y — ближайший родственник, стёкла — по UH-60M).
// Отрицательная armor у зоны — абсолютная прочность, положительная умножается на armor машины.
// Винты (150) и авионика (100) у мода уже крепче, чем у RHS, их не трогаем.
const ARMOR = 50;                                       // было 50, у медэвака 35
const HITPOINTS = {
  HitHull: { armor: -120, minimalHit: -0.1, passThrough: 1, explosionShielding: 1 },           // было 25
  HitFuel: { armor: -90, minimalHit: 0.05, passThrough: 0.5, explosionShielding: 1 },          // не было задано
  HitEngine: { armor: -80, minimalHit: -0.05, explosionShielding: 0.7 },                        // было 73, взрыв ×4
  HitGlass1: { armor: -52 },                                                                    // было 10; остальные стёкла наследуют
};

function armour(base) {
  C.set(base, 'armor', ARMOR);
  const points = C.cls(base, 'HitPoints').body;
  for (const [name, values] of Object.entries(HITPOINTS)) {
    const hp = C.cls(points, name);
    if (!hp || !hp.body) throw new Error('нет зоны урона ' + name);
    for (const [k, v] of Object.entries(values)) C.set(hp.body, k, v);
  }
}

function config() {
  const root = C.parse(fs.readFileSync(path.join(WORK, 'config.cpp'), 'utf8'));
  const drop = new Set(['cfgpatches', 'cfgmods']);
  const out = root.filter(n => !(n.k === 'class' && drop.has(n.name.toLowerCase())));

  const factions = C.cls(out, 'cfgFactionClasses');
  factions.body = factions.body.filter(n => !/^jk_c_/i.test(n.name));

  // остаются военные машины, их базы и объявления чужих классов
  const veh = C.cls(out, 'cfgVehicles');
  veh.body = veh.body.filter(n => !/^jk_/i.test(n.name) || VEHICLES.has(n.name.toLowerCase()));

  moveClasses(out);
  C.mapStrings(out, rename);
  // фракционные ганшипы переопределяют Turrets и заряжают ванильную ленту
  C.mapStrings(veh.body, (s) => (s === '4000Rnd_762x51_Belt' ? BELT : s));
  for (const [name, pic] of Object.entries(PREVIEWS)) C.set(C.cls(veh.body, name).body, 'editorPreview', `\\${NEW}preview\\${pic}.jpg`);
  for (const n of veh.body) if (n.body && n.name.startsWith('ACH_')) {
    if (C.prop(n.body, 'author')) C.set(n.body, 'author', 'joker006, ACH');
    const ace = ACE[n.name];
    if (!ace) continue;
    C.set(n.body, 'ace_cargo_space', ace.cargo);
    C.set(n.body, 'ace_cargo_hasCargo', 1);
    C.set(n.body, 'ace_fastroping_enabled', ace.ropes ? 1 : 0);
    if (ace.ropes) C.set(n.body, 'ace_fastroping_ropeOrigins', ropes);
  }
  armour(C.cls(veh.body, 'ACH_MH146_Base').body);
  const gs = C.cls(veh.body, 'ACH_MH146_Gunship_Base').body;
  gunship(gs);
  // опечатка мода: в модели точка называется "pos gunner r dir"
  C.set(C.cls(C.cls(gs, 'Turrets').body, 'RightTurret').body, 'memoryPointsGetInGunnerDir', 'pos gunner r dir');

  const units = PUBLIC.filter(u => C.cls(veh.body, u));
  if (units.length !== PUBLIC.length) throw new Error(`военных классов ${units.length} из ${PUBLIC.length}`);
  const patches = `class CfgPatches
{
    class ACH_MH146
    {
        name = "ACH MH-146 Griffin";
        author = "ACH";
        units[] = {${units.map(C.q).join(', ')}};
        weapons[] = {"ACH_MH146_M134_L", "ACH_MH146_M134_R", "ACH_MH146_weap_TOW"};
        requiredVersion = 2.0;
        requiredAddons[] = {"A3_Air_F_Beta", "rhsusf_c_heavyweapons", "rhsusf_c_airweapons"};
    };
};
`;
  const armament = fs.readFileSync(path.join(__dirname, 'armament.hpp'), 'utf8');
  const head = '// ACH_MH146: сгенерирован src/tools/port.js из "JK TOH Medium Helicopters" (joker006). Руками не править.\n\n';
  return { text: head + patches + '\n' + armament + '\n' + C.emit(out), nodes: out, armament: C.parse(armament) };
}

// ---------------------------------------------------------------- файлы
const written = [];
function put(rel, data) {
  const to = path.join(ADDON, rel);
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.writeFileSync(to, data);
  written.push(rel);
}

const done = new Set(), missing = new Set();
const EXT = ['', '.paa', '.wss', '.ogg', '.wav', '.p3d', '.rtm'];
// ссылка на свой файл -> скопировать его (и всё, на что он ссылается)
function need_(ref) {
  const low = ref.toLowerCase().replace(/^\\/, '');
  if (!low.startsWith(NEW.toLowerCase())) return;
  let inner = low.slice(NEW.length);
  if (done.has(inner)) return;
  if (!origin.has(inner)) {
    const alt = [...EXT.map(e => inner + e), inner.replace(/\.(tga|png)$/, '.paa')].find(x => origin.has(x));
    if (!alt) { missing.add(ref); return; }
    inner = alt;
  }
  if (done.has(inner)) return;
  done.add(inner);
  const { from, to } = origin.get(inner);
  if (inner.endsWith('.p3d')) return model(from, to);
  if (inner.endsWith('.rvmat')) return rvmat(from, to);
  put(to, fs.readFileSync(from));
}

function rvmat(from, to) {
  let b = fs.readFileSync(from);
  if (b.slice(0, 4).toString('latin1') === '\0raP') {
    const txt = path.join(WORK, 'rvmat.txt');
    cp.execFileSync(need('cfgconvert').cfgconvert, ['-txt', '-dst', txt, from]);
    b = fs.readFileSync(txt);
  }
  const text = rename(b.toString('latin1'));
  for (const m of text.matchAll(/"([^"]*ACH_MH146\\[^"]*)"/gi)) need_(m[1]);
  put(to, Buffer.from(text, 'latin1'));
}

function model(from, to) {
  const rel = path.relative(SRC, from);
  const m = M.read(path.join(WORK, 'mlod', rel));
  // готовый теневой буфер из декомпиляции: Binarize строит свой, в ODOL их стало бы два
  m.lods = m.lods.filter(L => !(L.res >= 11019 && L.res <= 11021));
  const refs = new Set();
  for (const L of m.lods) {
    for (const f of L.faces) {
      f.tex = rename(f.tex); f.mat = rename(f.mat);
      if (f.tex) refs.add(f.tex);
      if (f.mat) refs.add(f.mat);
    }
    for (const t of L.tags) if (t.name.startsWith('proxy:')) {
      t.name = rename(t.name);
      refs.add(t.name.slice(6).replace(/\.\d+$/, '') + '.p3d');
    }
  }
  fs.mkdirSync(path.dirname(path.join(ADDON, to)), { recursive: true });
  M.write(m, path.join(ADDON, to));
  written.push(to);
  for (const r of refs) need_(r);
}

// ---------------------------------------------------------------- model.cfg
function modelCfg() {
  const root = C.parse(fs.readFileSync(path.join(WORK, 'mlod', 'model.cfg'), 'utf8'));
  C.mapStrings(root, (s) => rename(s).replace(/JK_MH146_/gi, 'ACH_MH146_'));
  const skel = C.cls(root, 'CfgSkeletons'), models = C.cls(root, 'CfgModels');
  const kept = new Set(written.filter(f => /\.p3d$/i.test(f) && !f.includes('\\') && !f.includes('/')).map(f => f.slice(0, -4).toLowerCase()));
  const withBases = (list, wanted) => {
    const by = new Map(list.map(n => [n.name.toLowerCase(), n]));
    const keep = new Set();
    for (let n of wanted) for (let c = by.get(n); c && !keep.has(c); c = c.base && by.get(c.base.toLowerCase())) keep.add(c);
    return list.filter(n => keep.has(n));
  };
  models.body = withBases(models.body, [...kept]);
  const used = models.body.map(n => C.prop(n.body, 'skeletonName')).filter(Boolean).map(p => C.unq(p.value).toLowerCase()).filter(Boolean);
  skel.body = withBases(skel.body, used);
  const have = new Set(models.body.map(n => n.name.toLowerCase()));
  const lost = [...kept].filter(n => !have.has(n));
  // у лопастей и обломков нет ни скелета, ни анимаций, Dep3d их не записывает
  for (const n of lost) models.body.push(...C.parse(`class ${n}: Default { skeletonName = ""; sections[] = {}; };`));
  return C.emit([skel, models]);
}

// ----------------------------------------------------------------
function clean() {
  if (!fs.existsSync(ADDON)) return;
  if (!fs.existsSync(MANIFEST)) {
    if (fs.readdirSync(ADDON).length) throw new Error(`${ADDON} не пуста, а списка ${MANIFEST} нет — разобрать вручную`);
    return;
  }
  for (const f of JSON.parse(fs.readFileSync(MANIFEST, 'utf8'))) fs.rmSync(path.join(ADDON, f), { force: true });
}

prepare();
indexSource();
clean();
for (const pic of Object.values(PREVIEWS)) {
  done.add(`preview\\${pic}.jpg`);              // свой файл, не из исходного мода
  put(`preview\\${pic}.jpg`, fs.readFileSync(path.join(ROOT, 'src', 'preview', pic + '.jpg')));
}
const cfg = config();
// всё, на что ссылаются конфиг и вооружение
for (const s of [...C.strings(cfg.nodes), ...C.strings(cfg.armament)]) {
  for (const m of s.matchAll(/\\?ACH_MH146\\[^"'<>|*?]+/gi)) need_(m[0].trim());
}
put('config.cpp', Buffer.from(cfg.text, 'utf8'));
put('model.cfg', Buffer.from(modelCfg(), 'utf8'));
fs.writeFileSync(MANIFEST, JSON.stringify(written.sort(), null, 1));

const size = written.reduce((s, f) => s + fs.statSync(path.join(ADDON, f)).size, 0);
console.log(`файлов: ${written.length}, ${(size / 1048576).toFixed(0)} МБ`);
console.log('модели:', written.filter(f => /\.p3d$/i.test(f)).join(', '));
console.log('не найдено в исходнике:', missing.size ? [...missing].join(', ') : 'нет');
const left = [...C.strings(cfg.nodes)].filter(s => /\bjk_|jk\\toh/i.test(s) && !/anim\\jk_mh_/i.test(s));
console.log('остатки имён JK в конфиге:', left.length ? [...new Set(left)].slice(0, 20).join(', ') : 'нет');
