// Этап 6: vehicle.json песочницы = vehicle.json семейства + две модели LAV-AD с тем же эталоном порядка граней (оригинальный LAV-25).
// node stage6_project.js <vehicle.json семейства> <выход vehicle.json> <папка src/source/mlod>
// Пути эталонов делаются абсолютными (песочница лежит в другом месте); install убирается — установки на этапе 6 нет.
'use strict';
const fs = require('fs'), path = require('path');
const [IN, OUT, MLOD] = process.argv.slice(2);
if (!MLOD) throw new Error('node stage6_project.js <vehicle.json> <out> <папка mlod>');
const j = JSON.parse(fs.readFileSync(IN, 'utf8'));
const ref = j.faceOrder.reference;
for (const k of Object.keys(ref)) ref[k] = path.resolve(path.dirname(IN), ref[k]);
for (const n of ['ACH_LAV_AD_Stinger.p3d', 'ACH_LAV_AD_Hydra.p3d']) ref[n] = path.join(path.resolve(MLOD), 'ACH_LAV_25.p3d');
j.faceOrder.interior = 'lav_int';                      // свои материалы (ach_lav_ad) — сразу за салоном донора, до стёкол
j.faceOrder.own = 'ach_lav_ad';
delete j.install;
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(j, null, 2));
console.log('vehicle.json песочницы:', OUT, Object.keys(ref).length, 'моделей');
