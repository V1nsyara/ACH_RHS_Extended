// Этап 7: модель, материалы, текстуры и позы Hawkeye в аддон семейства; model.cfg аддона склеивается из фрагментов всех машин
// (vkit modelcfg, список modelCfg в ACH_HMMWV/vehicle.json). config.cpp и functions лежат в аддоне и правятся руками.
// Запуск после этапа 6 (stage6_render.sh): node stage7_addon.js <tmp>/s6/ACH_HMMWV_Hawkeye.p3d
'use strict';
const fs = require('fs'), path = require('path');
const [MLOD] = process.argv.slice(2);
if (!MLOD || path.basename(MLOD) !== 'ACH_HMMWV_Hawkeye.p3d') throw new Error('node stage7_addon.js <…/ACH_HMMWV_Hawkeye.p3d>');
const HK = path.join(__dirname, '../..'), FAMILY = path.join(HK, '..'), ADDON = path.join(FAMILY, 'addons/ACH_HMMWV');
const KIT = path.join(FAMILY, '../_kit/lib');

function copyDir(from, to) {
  fs.mkdirSync(to, { recursive: true });
  const files = fs.readdirSync(from);
  for (const f of files) fs.copyFileSync(path.join(from, f), path.join(to, f));
  return files.length;
}
if (fs.readFileSync(MLOD).subarray(0, 4).toString() !== 'MLOD') throw new Error('нужен MLOD: ' + MLOD);
fs.copyFileSync(MLOD, path.join(ADDON, 'ACH_HMMWV_Hawkeye.p3d'));
const data = copyDir(path.join(HK, 'data'), path.join(ADDON, 'data'));
const anim = copyDir(path.join(HK, 'src/models/crew/anim'), path.join(ADDON, 'anim'));
const merged = require(path.join(KIT, 'merge_modelcfg.js')).write(require(path.join(KIT, 'project.js')).load(FAMILY));
console.log(`в аддоне: модель, data (${data} файлов), anim (${anim}), model.cfg (фрагменты: ${merged.parts.join(', ')})`);
