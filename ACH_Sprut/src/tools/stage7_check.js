// Этап 7: сверка config.cpp с конфигом донора (rhs_c_sprut) и моделью.
// node stage7_check.js <rhs_c_sprut.cpp (деравпнутый)> [<rhs_c_heavyweapons.cpp>]
// 1) собирает дерево «донор + наш config» (позднее объявление дополняет раннее, как при загрузке патчей);
// 2) разворачивает наследование наших классов: каждая база `class X: Y` должна найтись, вложенный класс без базы не наследует ничего;
// 3) печатает итоговые значения важных параметров и сверяет источники AnimationSources с model.cfg, точки и выделения — с MLOD.
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..', '..');
const cfg = require(path.join(ROOT, '_kit/lib/cfg.js'));
const mlod = require(path.join(ROOT, '_kit/lib/mlod.js'));

const ADDON = path.join(ROOT, 'ACH_Sprut/addons/ACH_Sprut');
const lc = (s) => String(s).toLowerCase();
const problems = [];
let STUBS = '';
const warn = (m) => {
  const k = /^база не найдена: .* : (\S+)$/.exec(m);
  // ванильный базовый класс, который RHS объявляет только заглушкой, — не ошибка
  if (k && new RegExp('class\\s+' + k[1] + '\\s*[;:{]', 'i').test(STUBS)) return;
  problems.push(m);
};

// ---------- слияние деревьев ----------
function merge(a, b) {
  const out = { name: a.name, base: b.base || a.base, props: new Map([...a.props, ...b.props]), classes: [] };
  if (a.base && b.base && lc(a.base) !== lc(b.base)) warn(`класс ${a.name}: база ${a.base} → ${b.base}`);
  const idx = new Map();
  for (const c of [...a.classes, ...b.classes]) {
    const k = lc(c.name);
    idx.set(k, idx.has(k) ? merge(idx.get(k), c) : c);
  }
  out.classes = [...idx.values()];
  return out;
}
const member = (cls, name) => cls.classes.find(c => lc(c.name) === lc(name));

// ---------- наследование ----------
// ctx: цепочка внешних областей [{cls (исходный), eff (развёрнутый)}], внутренняя последней
function findBase(name, self, scopes, root) {
  for (let s = scopes.length - 1; s >= 0; s--) {
    const sc = scopes[s];
    // 1) унаследованные члены области (уже развёрнуты), 2) её собственные члены, кроме самого класса
    if (sc.eff && sc.eff.base && sc.eff.base.map.has(lc(name))) return { eff: sc.eff.base.map.get(lc(name)) };
    const own = sc.cls.classes.find(c => lc(c.name) === lc(name) && c !== self);
    if (own) return { node: own, scopes: scopes.slice(0, s + 1) };
  }
  const g = member(root, name);
  if (g && g !== self) return { node: g, scopes: [] };
  return null;
}
// возвращает {props: Map, classes: [eff], map: Map(lc имя → eff), base}
function resolve(node, scopes, root, trail) {
  let props = new Map(), classes = new Map(), base = null;
  if (node.base) {
    const f = scopes.length === 0 ? (member(root, node.base) ? { node: member(root, node.base), scopes: [] } : null) : findBase(node.base, node, scopes, root);
    if (!f) warn('база не найдена: ' + [...trail, node.name].join(' > ') + ' : ' + node.base);
    else {
      base = f.eff || resolve(f.node, f.scopes, root, [...trail, node.base + '(base)']);
      props = new Map(base.props); classes = new Map(base.map);
    }
  }
  for (const [k, v] of node.props) props.set(k, v);
  const me = { cls: node, eff: { base, name: node.name } };
  const inner = [...scopes, me];
  for (const c of node.classes) {
    // вложенный класс без базы замещает унаследованный полностью; с базой — наследует найденную
    const e = resolve(c, inner, root, [...trail, node.name]);
    classes.set(lc(c.name), e);
  }
  const eff = { props, classes: [...classes.values()], map: classes, base, name: node.name };
  me.eff = eff;
  return eff;
}
const get = (eff, ...p) => p.reduce((c, n) => c && (c.map ? c.map.get(lc(n)) : null), eff);
const val = (eff, k) => (eff && eff.props.has(lc(k)) ? eff.props.get(lc(k)) : undefined);
const show = (v) => JSON.stringify(v);

function main() {
  const files = process.argv.slice(2);
  if (!files.length) { console.error('нужны деравпнутые конфиги RHS'); process.exit(1); }
  let tree = { name: '', base: null, props: new Map(), classes: [] };
  const sec = (name) => tree.classes.find(c => c.name === name);
  STUBS = files.map(f => fs.readFileSync(f, 'latin1')).join('\n');
  const parts = files.map(f => cfg.parse(fs.readFileSync(f, 'latin1')));
  const mine = cfg.convert(path.join(ADDON, 'config.cpp'), path.join(process.env.TEMP || '/tmp', 'stage7_check'));
  // уровень CfgVehicles / CfgWeapons: слияние по именам верхнего уровня
  const all = [...parts, mine];
  const roots = {};
  for (const sect of ['CfgVehicles', 'CfgWeapons', 'CfgMagazines', 'CfgAmmo']) {
    roots[sect] = { name: sect, base: null, props: new Map(), classes: [] };
    for (const p of all) { const c = member(p, sect); if (c) roots[sect] = merge(roots[sect], c); }
  }

  const V = roots.CfgVehicles;
  const report = [];
  for (const cn of ['ACH_Sprut_SDM_VDV', 'ACH_Sprut_SDM_Armored_VDV']) {
    const node = member(V, cn);
    if (!node) { warn(`нет класса ${cn}`); continue; }
    const eff = resolve(node, [], V, []);
    const r = { class: cn };
    r.chain = []; { let c = node; while (c) { r.chain.push(c.name); c = c.base ? member(V, c.base) : null; } }
    r.isKindOfRhsSprutVdv = r.chain.map(lc).includes('rhs_sprut_vdv');
    r.model = val(eff, 'model');
    r.displayName = val(eff, 'displayName');
    r.scope = val(eff, 'scope');
    r.faction = val(eff, 'faction'); r.side = val(eff, 'side'); r.crew = val(eff, 'crew');
    r.picture = val(eff, 'picture'); r.editorPreview = val(eff, 'editorPreview'); r.icon = val(eff, 'icon');
    r.armor = val(eff, 'armor'); r.armorStructural = val(eff, 'armorStructural'); r.crewVulnerable = val(eff, 'crewVulnerable');
    r.hiddenSelections = val(eff, 'hiddenSelections'); r.hiddenSelectionsTextures = val(eff, 'hiddenSelectionsTextures');
    r.textureSources = get(eff, 'textureSources') ? get(eff, 'textureSources').classes.map(c => c.name) : null;
    r.ace_repair_hitpointGroups = val(eff, 'ace_repair_hitpointGroups');
    const as = get(eff, 'AnimationSources');
    r.animationSources = as ? as.classes.map(c => `${c.name}:${val(c, 'source')}${val(c, 'initPhase') !== undefined ? ':init' + val(c, 'initPhase') : ''}`) : null;
    r.eventHandlers = get(eff, 'EventHandlers') ? get(eff, 'EventHandlers').classes.map(c => c.name) : null;
    r.userActions = get(eff, 'UserActions') ? get(eff, 'UserActions').classes.map(c => c.name) : null;
    r.reflectors = get(eff, 'Reflectors') ? get(eff, 'Reflectors').classes.map(c => c.name) : null;
    r.exhausts = get(eff, 'Exhausts') ? get(eff, 'Exhausts').classes.map(c => c.name) : null;
    r.wheels = get(eff, 'Wheels') ? get(eff, 'Wheels').classes.length : null;
    r.hitPoints = get(eff, 'HitPoints') ? get(eff, 'HitPoints').classes.map(c => `${c.name}(${val(c, 'name')})`) : null;
    r.smoke = [val(eff, 'smokeLauncherGrenadeCount'), val(eff, 'smokeLauncherOnTurret')];
    const mt = get(eff, 'Turrets', 'MainTurret');
    if (mt) {
      r.main = { weapons: val(mt, 'weapons'), magazines: val(mt, 'magazines'), memoryPointGun: val(mt, 'memoryPointGun'), optics: val(mt, 'memoryPointGunnerOptics'), minElev: val(mt, 'minElev'), maxElev: val(mt, 'maxElev') };
      r.main.hitPoints = get(mt, 'HitPoints') ? get(mt, 'HitPoints').classes.map(c => `${c.name}(${val(c, 'name')})`) : null;
      const co = get(mt, 'Turrets', 'CommanderOptics');
      if (co) {
        r.commander = {
          weapons: val(co, 'weapons'), magazines: val(co, 'magazines'), body: val(co, 'body'), gun: val(co, 'gun'),
          animationSourceBody: val(co, 'animationSourceBody'), animationSourceGun: val(co, 'animationSourceGun'),
          memoryPointGun: val(co, 'memoryPointGun'), gunBeg: val(co, 'gunBeg'), gunEnd: val(co, 'gunEnd'),
          memoryPointGunnerOptics: val(co, 'memoryPointGunnerOptics'), memoryPointGunnerOutOptics: val(co, 'memoryPointGunnerOutOptics'),
          selectionFireAnim: val(co, 'selectionFireAnim'), minOutTurn: val(co, 'minOutTurn'), maxOutTurn: val(co, 'maxOutTurn'),
          minElev: val(co, 'minElev'), maxElev: val(co, 'maxElev'), isPersonTurret: val(co, 'isPersonTurret'),
          gunnerAction: val(co, 'gunnerAction'), gunnerInAction: val(co, 'gunnerInAction'), turretInfoType: val(co, 'turretInfoType'),
          opticsIn: get(co, 'OpticsIn') ? get(co, 'OpticsIn').classes.map(c => `${c.name}:${val(c, 'initFov')}:${show(val(c, 'visionMode'))}:${val(c, 'gunnerOpticsModel')}`) : null,
          hitPoints: get(co, 'HitPoints') ? get(co, 'HitPoints').classes.map(c => `${c.name}(${val(c, 'name')},${val(c, 'visual')},isGun=${val(c, 'isGun')})`) : null,
        };
      }
    }
    r.turretsTop = get(eff, 'Turrets') ? get(eff, 'Turrets').classes.map(c => c.name) : null;
    report.push({ r, eff });
  }

  // оружие и магазины
  const W = roots.CfgWeapons;
  const wn = member(W, 'ACH_Sprut_weap_PKTM');
  if (!wn) warn('нет оружия ACH_Sprut_weap_PKTM');
  else {
    const e = resolve(wn, [], W, []);
    const gp = get(e, 'GunParticles');
    console.log('ACH_Sprut_weap_PKTM:', { displayName: val(e, 'displayName'), magazines: val(e, 'magazines'), modes: val(e, 'modes'), reloadTime: val(get(e, 'manual'), 'reloadTime'), dispersion: val(get(e, 'manual'), 'dispersion'),
      gunParticles: gp && gp.classes.map(c => `${c.name}:${val(c, 'effectName')}:${val(c, 'positionName')}->${val(c, 'directionName')}`) });
    for (const m of val(e, 'magazines') || []) if (!member(roots.CfgMagazines, m)) warn(`магазин ${m} не найден в загруженных конфигах`);
  }
  const M = roots.CfgMagazines;
  const mg = member(M, 'rhs_mag_762x54mm_250');
  if (mg) console.log('rhs_mag_762x54mm_250:', resolve(mg, [], M, []).props.get('count'), resolve(mg, [], M, []).props.get('ammo'));
  const s6 = member(M, 'rhs_mag_3d17_6');
  if (s6) console.log('rhs_mag_3d17_6 count:', resolve(s6, [], M, []).props.get('count'));

  // ---------- model.cfg и MLOD ----------
  const mcfg = cfg.convert(path.join(ADDON, 'model.cfg'), path.join(process.env.TEMP || '/tmp', 'stage7_check'));
  const models = member(mcfg, 'CfgModels');
  const mc = member(models, 'ACH_Sprut_SDM');
  const anims = member(mc, 'Animations').classes;
  const modelSources = new Set(anims.filter(a => lc(val(a, 'source')) !== 'user').map(a => lc(val(a, 'source'))));
  const userAnims = anims.filter(a => lc(val(a, 'source')) === 'user').map(a => lc(a.name));
  const modelNames = new Map(anims.map(a => [lc(a.name), a]));
  // источники, которые даёт сам движок (не из AnimationSources)
  const ENGINE = new Set(['damage', 'wheell', 'wheelr', 'damper', 'gmeterx', 'gmetery', 'horizonbank', 'hatchdriver', 'hatchgunner', 'hatchcommander', 'hatchd', 'hatchg', 'hatchc', 'mainturret', 'maingun', 'obsturret', 'obsgun']);
  const rep0 = report[0];
  if (rep0) {
    const cfgSrc = new Set(get(rep0.eff, 'AnimationSources').classes.map(c => lc(c.name)));
    const lines = [];
    for (const s of [...modelSources].sort()) {
      const inCfg = cfgSrc.has(s), eng = ENGINE.has(s);
      lines.push(`${s}: ${inCfg ? 'AnimationSources' : eng ? 'движок' : 'НЕТ'}`);
      if (!inCfg && !eng) warn(`источник model.cfg «${s}» не объявлен в AnimationSources и не штатный`);
    }
    console.log('Источники model.cfg:', lines.join('; '));
    for (const u of userAnims) { const ok = cfgSrc.has(u); console.log('  user-анимация ' + u + ': ' + (ok ? 'есть класс в AnimationSources' : 'НЕТ класса в AnimationSources')); if (!ok) warn('user-анимация model.cfg «' + u + '» без одноимённого класса в AnimationSources'); }
    // анимации, на которые ссылаются body / gun
    const co = get(get(rep0.eff, 'Turrets', 'MainTurret'), 'Turrets', 'CommanderOptics');
    for (const k of ['body', 'gun']) { const v = val(co, k); if (!modelNames.has(lc(v))) warn(`CommanderOptics.${k}=${v}: нет такого класса анимации`); }
    const mt = get(rep0.eff, 'Turrets', 'MainTurret');
    for (const [k, d] of [['body', 'mainTurret'], ['gun', 'mainGun']]) { const v = val(mt, k) || d; if (!modelNames.has(lc(v))) warn(`MainTurret.${k}=${v}: нет такого класса анимации`); }
    for (const a of ['ach_armor_hide', 'ach_armor_turret_hide', 'reload_handler', 'reload_handler_magazine', 'autoloader']) {
      if (!modelNames.has(a)) console.log(`  (класса анимации ${a} в model.cfg нет)`);
    }
    // ссылки на AnimationSources у анимаций с weapon=
  }
  // точки Memory и выделения из конфига
  const m = mlod.read(path.join(ADDON, 'ACH_Sprut_SDM.p3d'));
  const lod = (n) => m.lods.find(l => l.name === n);
  const memNames = new Set(mlod.selections(lod('Memory')).map(s => lc(s.name)));
  const hpSel = new Set(mlod.selections(lod('HitPoints')).map(s => lc(s.name)));
  const res1Sel = new Set(mlod.selections(lod('res 1')).map(s => lc(s.name)));
  const need = (set, n, what) => { if (!set.has(lc(n))) warn(`${what}: «${n}» нет в модели`); };
  if (rep0) {
    const co = get(get(rep0.eff, 'Turrets', 'MainTurret'), 'Turrets', 'CommanderOptics');
    for (const k of ['memoryPointGun', 'gunBeg', 'gunEnd', 'memoryPointGunnerOptics', 'memoryPointGunnerOutOptics']) need(memNames, val(co, k), `Memory (${k})`);
    for (const hp of get(co, 'HitPoints').classes) { need(hpSel, val(hp, 'name'), `HitPoints LOD (${hp.name})`); const v = val(hp, 'visual'); if (v && v !== '-' && /^ach_/.test(val(hp, 'name'))) need(res1Sel, v, `res 1 (visual ${hp.name})`); }
    const mt = get(rep0.eff, 'Turrets', 'MainTurret');
    for (const hp of get(mt, 'HitPoints').classes) { need(hpSel, val(hp, 'name'), `HitPoints LOD (${hp.name})`); }
    for (let i = 1; i <= 6; i++) { need(memNames, 'smoke' + i, 'Memory'); need(memNames, `smoke${i}_dir`, 'Memory'); need(res1Sel, 'smokecap' + i, 'res 1'); }
    for (const s of ['ejector_pos', 'ejector_dir', 'usti hlavne2', 'konec hlavne2', 'ach_mod_eject_pos', 'ach_mod_eject_dir', 'engine_smoke1', 'light_l', 'light_fg125', 'light_l_end', 'light_fg125_end']) need(memNames, s, 'Memory');
    for (const h of val(rep0.eff, 'hiddenSelections')) need(res1Sel, h, 'res 1 (hiddenSelections)');
    // отражатели
    const rf = get(rep0.eff, 'Reflectors');
    for (const c of rf ? rf.classes : []) { need(memNames, val(c, 'position'), `Memory (Reflectors.${c.name})`); need(memNames, val(c, 'direction'), `Memory (Reflectors.${c.name})`); }
    const mrf = get(mt, 'Reflectors');
    for (const c of mrf ? mrf.classes : []) { need(memNames, val(c, 'position'), `Memory (turret Reflectors.${c.name})`); need(memNames, val(c, 'direction'), `Memory (turret Reflectors.${c.name})`); }
  }

  for (const { r } of report) console.log(JSON.stringify(r, null, 1));
  console.log(problems.length ? 'ПРОБЛЕМЫ:\n  ' + problems.join('\n  ') : 'проблем нет');
  process.exitCode = problems.length ? 1 : 0;
}
main();
