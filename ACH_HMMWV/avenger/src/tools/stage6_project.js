// Этап 6: песочница проекта для vkit — пустой конфиг, vehicle.json и текстуры. Настоящие config.cpp и vehicle.json —
// этап 7; в ACH_HMMWV/addons на этом этапе ничего не пишется.
// node stage6_project.js <папка проекта> <MLOD Avenger> <папка data>
'use strict';
const fs = require('fs'), path = require('path');
const [OUT, MLOD, DATA] = process.argv.slice(2);
if (!DATA) throw new Error('node stage6_project.js <out> <p3d> <data>');
const addon = path.join(OUT, 'addons', 'ACH_HMMWV');
fs.mkdirSync(path.join(addon, 'data'), { recursive: true });
fs.copyFileSync(MLOD, path.join(addon, 'ACH_HMMWV_Avenger.p3d'));
for (const f of fs.readdirSync(DATA)) fs.copyFileSync(path.join(DATA, f), path.join(addon, 'data', f));
fs.writeFileSync(path.join(addon, 'config.cpp'),
  'class CfgPatches\n{\n\tclass ACH_HMMWV\n\t{\n\t\tunits[] = {};\n\t\tweapons[] = {};\n\t\trequiredVersion = 0.1;\n\t\trequiredAddons[] = {"rhsusf_c_hmmwv"};\n\t};\n};\n');
const BS = String.fromCharCode(92);
fs.writeFileSync(path.join(OUT, 'vehicle.json'), JSON.stringify({
  name: 'ACH_HMMWV', base: 'rhs',
  faceOrder: {
    reference: { 'ACH_HMMWV_Avenger.p3d': ['rhsusf', 'addons', 'rhsusf_hmmwv', 'rhsusf_m998_2dr.p3d'].join(BS) },
    interior: 'm998_interior', own: 'ach_hmmwv',
  },
}, null, 2));
console.log('песочница:', OUT);
