// Этап 6: песочница семейства для пробной сборки — Hawkeye вместе с готовым Avenger, общий model.cfg из двух фрагментов,
// пустой config.cpp. В ACH_HMMWV/addons ничего не пишется: туда модель и настоящий config.cpp идут на этапе 7.
// node stage6_project.js <папка проекта> <ACH_HMMWV_Hawkeye.p3d> <model.cfg Hawkeye>
'use strict';
const fs = require('fs'), path = require('path');
const { merge } = require('../../../../_kit/lib/merge_modelcfg.js');
const [OUT, MLOD, CFG] = process.argv.slice(2);
if (!CFG) throw new Error('node stage6_project.js <папка> <p3d> <model.cfg>');
const HK = path.join(__dirname, '../..'), FAMILY = path.join(HK, '..'), REAL = path.join(FAMILY, 'addons/ACH_HMMWV');
const MARK = path.join(OUT, '.stage6_project');
if (fs.existsSync(OUT) && fs.readdirSync(OUT).length && !fs.existsSync(MARK)) throw new Error('папка не пуста и создана не этим скриптом: ' + OUT);
fs.rmSync(OUT, { recursive: true, force: true });
const addon = path.join(OUT, 'addons/ACH_HMMWV');
fs.mkdirSync(path.join(addon, 'data'), { recursive: true });
fs.writeFileSync(MARK, '');
fs.copyFileSync(MLOD, path.join(addon, 'ACH_HMMWV_Hawkeye.p3d'));
fs.copyFileSync(path.join(REAL, 'ACH_HMMWV_Avenger.p3d'), path.join(addon, 'ACH_HMMWV_Avenger.p3d'));
for (const dir of [path.join(REAL, 'data'), path.join(HK, 'data')]) for (const f of fs.readdirSync(dir)) fs.copyFileSync(path.join(dir, f), path.join(addon, 'data', f));
const j = JSON.parse(fs.readFileSync(path.join(FAMILY, 'vehicle.json'), 'utf8'));
const part = (p) => ({ name: p, text: fs.readFileSync(/hawkeye/.test(p) ? CFG : path.join(FAMILY, p), 'utf8') });
fs.writeFileSync(path.join(addon, 'model.cfg'), merge(j.modelCfg.map(part), 'Песочница этапа 6'));
fs.writeFileSync(path.join(addon, 'config.cpp'),
  'class CfgPatches\n{\n\tclass ACH_HMMWV\n\t{\n\t\tunits[] = {};\n\t\tweapons[] = {};\n\t\trequiredVersion = 0.1;\n\t\trequiredAddons[] = {"rhsusf_c_hmmwv"};\n\t};\n};\n');
fs.writeFileSync(path.join(OUT, 'vehicle.json'), JSON.stringify({ name: j.name, base: j.base, faceOrder: j.faceOrder }, null, 2));
console.log('песочница:', OUT);
