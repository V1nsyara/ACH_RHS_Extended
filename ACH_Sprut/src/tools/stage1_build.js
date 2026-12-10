// Этап 1: своя копия rhs_sprut -> убрать три узла -> ходовая БМД-4М -> addons/ACH_Sprut.
// node stage1_build.js <папка prepare.sh> [--horns <файл.p3d>]  (--horns: только вариант с центральным гребнем в этот файл)
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');
const { removeNodes } = require('./remove.js');
const { runningGear } = require('./gear.js');
const { centerHorns } = require('./horns.js');
const { modelCfg } = require('./modelcfg.js');

const args = process.argv.slice(2);
const hornsAt = args.indexOf('--horns');
const hornsOut = hornsAt >= 0 ? args.splice(hornsAt, 2)[1] : null;
const work = args[0];
if (!work) throw new Error('node stage1_build.js <папка prepare.sh> [--horns <файл.p3d>]');
const ADDON = path.join(__dirname, '../../addons/ACH_Sprut'), MODEL = 'ACH_Sprut_SDM';

const donor = m.read(path.join(work, 'mlod', 'rhs_sprut.p3d'));
const bmd = m.read(path.join(work, 'mlod_bmd4m', 'rhs_bmd_4m.p3d'));
// буфер тени из декомпиляции Binarize строит сам (иначе в ODOL их два)
donor.lods = donor.lods.filter((L) => !/^Shadow 11\d{3}$/.test(L.name));

console.log('== убрано (LOD: узел граней/кусков)');
for (const [lod, rep] of Object.entries(removeNodes(donor))) console.log(`  ${lod.padEnd(14)} ${Object.entries(rep).map(([k, [f, n]]) => `${k} ${f}/${n}`).join('  ')}`);

console.log('== ходовая');
for (const [lod, rows] of Object.entries(runningGear(donor, bmd))) {
  const sum = (k) => rows.reduce((s, r) => s + r[k], 0);
  console.log(`  ${lod}: колёс и роликов ${rows.length}, граней ${sum('removed')} -> ${sum('added')}`);
}
if (hornsOut) {
  for (const [lod, r] of Object.entries(centerHorns(donor))) console.log(`  гребни ${lod}: перенесено ${r.moved}, удалено ${r.removed}`);
  m.write(donor, hornsOut);
  console.log('вариант с центральным гребнем ->', hornsOut);
} else {
  fs.mkdirSync(ADDON, { recursive: true });
  m.write(donor, path.join(ADDON, MODEL + '.p3d'));
  const cfg = modelCfg(fs.readFileSync(path.join(work, 'mlod', 'model.cfg'), 'latin1'), MODEL);
  fs.writeFileSync(path.join(ADDON, 'model.cfg'), cfg, 'latin1');
  console.log('->', path.join(ADDON, MODEL + '.p3d'), 'и model.cfg');
}
