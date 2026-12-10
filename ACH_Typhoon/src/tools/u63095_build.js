// Ural-63095 "Typhoon-U" (ural63095.pbo by lemfy, author's permission per the user 2026-11-16) into ACH_Typhoon.
//  model : src/models/ural63095/mlod/ural63095.p3d (Dep3d 2.0 from the ODOL of the PBO) -> addons/ACH_Typhoon/ACH_Typhoon_U63095.p3d
//          every path renamed by paths.js (mapUral); the 10 mirror faces that pointed to a material of another mod
//          (vtn_vehicles_tx\m1151\mirror.rvmat, not shipped by anybody here) get the vanilla a3\data_f\mirror.rvmat
//  data  : <unpacked pbo>/data/*.paa, *.rvmat (paths renamed) -> addons/ACH_Typhoon/data/ACH_Typhoon_U63095_*
//          ui pictures -> addons/ACH_Typhoon/ui. Not taken: mg_* (no face uses mg.rvmat), data/anim/driver.rtm (it only
//          served the original's global override of the vanilla "Driver" move, dropped in config.cpp)
//  model.cfg block: src/models/ural63095/mlod/model.cfg -> src/models/ural63095/model_u63095.cfg
//          (skeleton ural63095 -> ACH_Typhoon_U63095_skeleton, model ural63095 -> ACH_Typhoon_U63095)
// usage: node u63095_build.js <unpacked ural63095.pbo dir>   (hemtt utils pbo unpack <pbo> <dir>)
'use strict';
const fs = require('fs'), path = require('path');
const E = require('./mlod_edit.js');
const { mapPath, mapText } = require('./paths.js');
const [, , unpacked] = process.argv;
if (!unpacked) throw new Error('usage: node u63095_build.js <unpacked ural63095.pbo dir>');
const ROOT = path.resolve(__dirname, '..', '..');
const SRC = path.join(ROOT, 'src', 'models', 'ural63095');
const ADDON = path.join(ROOT, 'addons', 'ACH_Typhoon');
const BS = String.fromCharCode(92);
const local = (p) => path.join(ADDON, ...p.split(BS).slice(1));   // ACH_Typhoon\data\x -> addons/ACH_Typhoon/data/x

// ---- model
const FOREIGN = { ['vtn_vehicles_tx' + BS + 'm1151' + BS + 'mirror.rvmat']: 'a3' + BS + 'data_f' + BS + 'mirror.rvmat' };
const M = E.read(path.join(SRC, 'mlod', 'ural63095.p3d'));
let faces = 0, foreign = 0, proxies = 0; const ours = new Set(), left = new Set();
for (const L of M.lods) {
  for (const f of L.faces) {
    let t = mapPath(f.tex), m = mapPath(f.mat);
    const fm = FOREIGN[m.replace(/^\\/, '').toLowerCase()]; if (fm) { m = fm; foreign++; }
    if (t !== f.tex || m !== f.mat) faces++;
    f.tex = t; f.mat = m;
    for (const s of [t, m]) { if (/^\\?ural63095\\|vtn_/i.test(s)) left.add(s); else if (/^\\?ach_typhoon\\/i.test(s)) ours.add(s); }
  }
  for (const tg of L.tags) {
    if (!tg.name.startsWith('proxy:')) continue;
    const n = 'proxy:' + mapPath(tg.name.slice(6)); if (n !== tg.name) { tg.name = n; proxies++; }
    if (/ural63095/i.test(tg.name)) left.add(tg.name);
  }
}
if (left.size) throw new Error('unmapped paths:\n' + [...left].join('\n'));
const outModel = path.join(ADDON, 'ACH_Typhoon_U63095.p3d');
E.write(M, outModel);
console.log(`model: ${faces} faces remapped (${foreign} foreign mirror faces -> vanilla), ${proxies} proxies -> ${outModel}`);

// ---- data
const need = new Set([...ours].map(s => s.replace(/^\\/, '').toLowerCase()));
let n = 0;
const DATA = path.join(unpacked, 'data');
for (const f of fs.readdirSync(DATA)) {
  if (!/\.(paa|rvmat)$/i.test(f) || /^mg[_.]/i.test(f)) continue;
  const to = mapPath('ural63095' + BS + 'data' + BS + f);
  if (/\.rvmat$/i.test(f)) {
    const s = fs.readFileSync(path.join(DATA, f), 'latin1');
    if (s.startsWith('\0raP')) throw new Error(f + ' is rapified: derapify it first');
    fs.writeFileSync(local(to), mapText(s), 'latin1');
    for (const m of mapText(s).match(/ACH_Typhoon\\data\\[A-Za-z0-9_.-]+/gi) || []) need.add(m.toLowerCase());
  } else fs.copyFileSync(path.join(DATA, f), local(to));
  n++;
}
for (const f of fs.readdirSync(path.join(DATA, 'ui'))) { fs.copyFileSync(path.join(DATA, 'ui', f), local(mapPath('ural63095' + BS + 'data' + BS + 'ui' + BS + f))); n++; }
const missing = [...need].filter(p => !fs.existsSync(local(p)));
if (missing.length) throw new Error('referenced but not in data:\n' + missing.join('\n'));
console.log(`data: ${n} files -> ${ADDON}`);

// ---- model.cfg block
const cfg = fs.readFileSync(path.join(SRC, 'mlod', 'model.cfg'), 'utf8').replace(/\r\n/g, '\n');
const block = (name) => { const i = cfg.indexOf('\tclass ' + name + ': Default'); if (i < 0) throw new Error('no ' + name); const j = cfg.indexOf('\n\t};\n', i); return cfg.slice(i, j + 5); };
const skel = block('ural63095').replace('class ural63095: Default', 'class ACH_Typhoon_U63095_skeleton: Default');
const mi = cfg.indexOf('class CfgModels');
const model = cfg.slice(mi).match(/\tclass ural63095: Default[\s\S]*?\n\t};\n/)[0]
  .replace('class ural63095: Default', 'class ACH_Typhoon_U63095: Default').replace('skeletonName = "ural63095"', 'skeletonName = "ACH_Typhoon_U63095_skeleton"');
fs.writeFileSync(path.join(SRC, 'model_u63095.cfg'),
  '// Ural-63095 "Typhoon-U": skeleton and model from the ODOL of ural63095.pbo (Dep3d 2.0), names changed by tools/u63095_build.js.\n' +
  '// Included by tools/build_modelcfg.js.\n' + skel + model);
console.log('model.cfg block -> ' + path.join(SRC, 'model_u63095.cfg'));
