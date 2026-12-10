// Имена из config.cpp против модели: точки Memory, зоны урона, выделения и источники анимаций model.cfg.
// node config_check.js <addons/ACH_Stryker>     (код выхода 1, если чего-то нет)
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../ACH_Typhoon/src/tools/mlod.js');

function check(addon) {
  const cfg = fs.readFileSync(path.join(addon, 'config.cpp'), 'utf8').replace(/\/\/.*$/gm, '');
  const model = fs.readFileSync(path.join(addon, 'model.cfg'), 'utf8');
  const p3d = M.read(path.join(addon, 'ACH_Stryker_M1128_M2.p3d'));
  const names = (L) => new Set(p3d.lods.find(l => l.name === L).tags.filter(t => !t.name.startsWith('#')).map(t => t.name.toLowerCase()));
  const memory = names('Memory'), fire = names('Fire Geometry'), points = names('HitPoints');
  const visual = new Set(p3d.lods.filter(l => /^(res [123]|View)/.test(l.name) && !/Geometry/.test(l.name))
    .flatMap(l => l.tags.filter(t => !t.name.startsWith('#')).map(t => t.name.toLowerCase())));
  const lost = [];
  const need = (set, name, what) => { if (name && !set.has(name.toLowerCase())) lost.push(`${what}: ${name}`); };
  const all = (re) => [...cfg.matchAll(re)].map(m => m[1]);

  const keys = 'gunBeg|gunEnd|memoryPointGun|memoryPointGunnerOptics|memoryPointGunnerOutOptics|memoryPointsGetInGunner|memoryPointsGetInGunnerDir|positionName|directionName|pointPosition|pointDirection';
  for (const n of all(new RegExp(`\\b(?:${keys})\\s*=\\s*"([^"]*)"`, 'g'))) need(memory, n, 'точка Memory');
  for (const block of all(/BBoxes\[\]\s*=\s*\{([^}]*)\}/g)) for (const m of block.matchAll(/"([^"]+)"/g)) need(memory, m[1], 'точка экрана');
  for (let i = 1; i <= 16; i++) { need(memory, `smoke${i}`, 'мортирка'); need(memory, `smoke${i}_dir`, 'мортирка'); }
  for (const n of all(/armorComponent\s*=\s*"([^"]*)"/g)) need(fire, n, 'зона урона в Fire Geometry');
  for (const n of all(/\bname\s*=\s*"(hit_[^"]*)"/g)) need(points, n, 'зона урона в HitPoints');
  for (const n of all(/selectionFireAnim\s*=\s*"([^"]*)"/g)) need(visual, n, 'выделение вспышки');
  for (const n of all(/gunner(?:Left|Right)(?:Hand|Leg)AnimName\s*=\s*"([^"]*)"/g)) need(new Set([...model.matchAll(/"([^"]+)",\s*"[^"]*"/g)].map(m => m[1].toLowerCase())), n, 'кость для рук и ног');
  const hidden = /hiddenSelections\[\]\s*=\s*\{([^}]*)\}/.exec(cfg)[1];
  // callsign3/4, dec_hull и прочие есть не во всех деталях; проверяются только выделения с текстурой в конфиге и BFT
  for (const m of hidden.matchAll(/"([^"]+)"/g)) if (/^(camo_[1-35]|camo_turret|bft_screen)$/i.test(m[1])) need(visual, m[1], 'hiddenSelections');
  // источники анимаций: те, что ведут башню и оружие
  const sources = new Set([...model.matchAll(/source\s*=\s*"([^"]+)"/g)].map(m => m[1].toLowerCase()));
  for (const n of all(/animationSource(?:Body|Gun|Hatch)\s*=\s*"([^"]+)"/g)) need(sources, n, 'источник анимации в model.cfg');
  for (const n of ['recoil_source', 'reload_coax', 'reload_cmdr']) {
    need(sources, n, 'источник анимации в model.cfg');
    if (!new RegExp('class ' + n + '\\b').test(cfg)) lost.push('нет в AnimationSources: ' + n);
  }
  return lost;
}

module.exports = { check };
if (require.main === module) {
  const lost = check(process.argv[2]);
  console.log(lost.length ? 'не найдено в модели:\n  ' + lost.join('\n  ') : 'все имена из конфига есть в модели');
  process.exitCode = lost.length ? 1 : 0;
}
