// ONE-TIME generator of addons/ACH_Typhoon/config.cpp from the configs of the two merged mods:
//   src/reference/MMM_RU_TyphoonVDV_config.cpp (CfgConvert -txt of the MMM config.bin) + src/reference/drok_addon/config.cpp
// After the merge config.cpp is the source and is edited by hand; this script documents how it was made.
// Renames: classes MMM_KamAZ4386* -> ACH_Typhoon_K4386*, ACH_2S41_Drok* -> ACH_Typhoon_2S41*, IGUI/function tags,
// every path (tools/paths.js), author -> "ACH". The 2S41 classes go into the same CfgVehicles (no declarations needed).
// usage: node build_config.js <src dir> <out config.cpp> [--force]
'use strict';
const fs = require('fs'), path = require('path');
const { mapText } = require('./paths.js');
const [, , SRC, OUT] = process.argv;
if (fs.existsSync(OUT) && !process.argv.includes('--force')) { console.error(`${OUT} exists - it is edited by hand now; use --force to regenerate`); process.exit(1); }
const mmm = fs.readFileSync(path.join(SRC, 'reference', 'MMM_RU_TyphoonVDV_config.cpp'), 'utf8').replace(/\r\n/g, '\n');   // UTF-8 (sight texts in Cyrillic)
const NAMES = [['displayName="KamAZ-4386 (BM-30-D)"', 'displayName="КамАЗ-4386 (БМ-30-Д)"'], ['displayName="KamAZ-4386"', 'displayName="КамАЗ-4386"'], ['displayName="2S41 Drok"', 'displayName="2С41 Дрок"']];
const drok = fs.readFileSync(path.join(SRC, 'reference', 'drok_addon', 'config.cpp'), 'utf8').replace(/\r\n/g, '\n');
const CLASSES = [
  ['MMM_KamAZ4386_BM30D_base', 'ACH_Typhoon_K4386_BM30D_base'], ['MMM_KamAZ4386_BM30D', 'ACH_Typhoon_K4386_BM30D'],
  ['MMM_KamAZ4386_base', 'ACH_Typhoon_K4386_base'], ['MMM_KamAZ4386', 'ACH_Typhoon_K4386'],
  ['ACH_2S41_Drok_base', 'ACH_Typhoon_2S41_base'], ['ACH_2S41_Drok', 'ACH_Typhoon_2S41'],
  ['MMM_RscWeaponBM30D', 'ACH_Typhoon_RscWeaponBM30D'], ['MMM_fnc_sight_BM30D', 'ACH_Typhoon_fnc_sight_BM30D'],
];
const rename = (t) => { t = mapText(t); for (const [a, b] of CLASSES) t = t.replace(new RegExp(`\\b${a}\\b`, 'g'), b); return t; };

let body = rename(mmm);
// CfgPatches of the merged mod
const units = ['ACH_Typhoon_K4386_base', 'ACH_Typhoon_K4386', 'ACH_Typhoon_K4386_BM30D_base', 'ACH_Typhoon_K4386_BM30D', 'ACH_Typhoon_2S41_base', 'ACH_Typhoon_2S41'];
const req = (mmm.match(/requiredAddons\[\]=\s*\{([^}]*)\}/) || [, ''])[1].split(',').map(s => s.trim().replace(/"/g, '')).filter(Boolean);
for (const r of ['rhs_c_heavyweapons']) if (!req.includes(r)) req.push(r);
const patches = `class CfgPatches
{
	class ACH_Typhoon
	{
		name="ACH Typhoon";
		author="ACH";
		units[]=
		{
${units.map(u => `\t\t\t"${u}"`).join(',\n')}
		};
		weapons[]={};
		requiredVersion=2.18;
		requiredAddons[]=
		{
${req.map(r => `\t\t\t"${r}"`).join(',\n')}
		};
	};
};`;
body = body.replace(/^class CfgPatches\n\{[\s\S]*?\n\};/m, patches);
// function tag
body = body.replace(/class CfgFunctions\n\{\n\tclass MMM\n\t\{\n\t\ttag="MMM";/, 'class CfgFunctions\n{\n\tclass ACH_Typhoon\n\t{\n\t\ttag="ACH_Typhoon";');
if (!/tag="ACH_Typhoon"/.test(body)) throw new Error('CfgFunctions tag not replaced');
body = body.replace(/author="Makarov Ivan Andreyavich"/g, 'author="ACH"');
// 2S41 classes from the Drok config (skip its CfgPatches and the declaration chain)
const i0 = drok.indexOf('\t// --- 2S41 Drok ---'), i1 = drok.lastIndexOf('\n};');
if (i0 < 0 || i1 < 0) throw new Error('2S41 block not found');
let d = rename(drok.slice(i0, i1)).replace(/author="ACH \/ Makarov Ivan Andreyavich[^"]*"/g, 'author="ACH"');
const end = body.lastIndexOf('\n};');   // end of CfgVehicles (last top-level class)
if (!/class CfgVehicles[\s\S]*$/.test(body.slice(0, end))) throw new Error('CfgVehicles must be the last class');
body = body.slice(0, end) + '\n\n' + d + body.slice(end);
const head = `// ACH_Typhoon - KamAZ-4386 "Typhoon-VDV" family (one PBO, depends on RHS only).
//   ACH_Typhoon_K4386        unarmed          (from MMM_RU_TyphoonVDV, rebuilt with the author's permission)
//   ACH_Typhoon_K4386_BM30D  BM-30-D module   (from MMM_RU_TyphoonVDV)
//   ACH_Typhoon_2S41         2S41 "Drok" 82 mm SP mortar (ACH)
// Merged once by src/tools/build_config.js; edit this file by hand from now on.
`;
for (const [a, b] of NAMES) { if (!body.includes(a)) throw new Error('not found: ' + a); body = body.replace(a, b); }
const left = body.match(/MMM_[A-Za-z0-9_]+|ACH_2S41_Drok[A-Za-z0-9_]*/g);
if (left) throw new Error('old names left: ' + [...new Set(left)].join(', '));
fs.writeFileSync(OUT, (head + body).replace(/\n/g, '\r\n'));
console.log(`config.cpp: ${units.length} units, requiredAddons ${req.join(', ')}; ${(head + body).split('\n').length} lines -> ${OUT}`);
