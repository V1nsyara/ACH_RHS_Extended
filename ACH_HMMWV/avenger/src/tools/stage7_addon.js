// Этап 7: модель, материалы, текстуры Avenger в аддон семейства. model.cfg — свой фрагмент src/models/model.cfg, а общий файл
// аддона склеивается из фрагментов всех машин (vkit modelcfg, список modelCfg в ACH_HMMWV/vehicle.json). config.cpp и функции лежат в аддоне
// и правятся руками. Запуск после этапа 6 (stage6_run.sh):
// node stage7_addon.js <model.cfg rhsusf_m998_2dr от Dep3d>
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const [RHS_CFG] = process.argv.slice(2);
if (!RHS_CFG) throw new Error('node stage7_addon.js <model.cfg RHS>');
const AV = path.join(__dirname, '../..');
const ADDON = path.join(AV, '../addons/ACH_HMMWV');
const MLOD = path.join(AV, 'models/mlod/ACH_HMMWV_Avenger.p3d');

fs.mkdirSync(path.join(ADDON, 'data'), { recursive: true });
fs.copyFileSync(MLOD, path.join(ADDON, 'ACH_HMMWV_Avenger.p3d'));
const data = fs.readdirSync(path.join(AV, 'data'));
for (const f of data) fs.copyFileSync(path.join(AV, 'data', f), path.join(ADDON, 'data', f));
const FRAGMENT = path.join(AV, 'src/models/model.cfg');
fs.mkdirSync(path.dirname(FRAGMENT), { recursive: true });
cp.execFileSync(process.execPath, [path.join(__dirname, 'stage6_modelcfg.js'), RHS_CFG, MLOD, FRAGMENT], { stdio: 'inherit' });
const merged = require('../../../../_kit/lib/merge_modelcfg.js').write(require('../../../../_kit/lib/project.js').load(path.join(AV, '..')));
console.log(`в аддоне: модель, data (${data.length} файлов), model.cfg (фрагменты: ${merged.parts.join(', ')})`);
