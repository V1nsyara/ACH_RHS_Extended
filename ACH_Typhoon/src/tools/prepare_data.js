// Copy the data of MMM_RU_TyphoonVDV and the 2S41 into addons/ACH_Typhoon with the names of tools/paths.js.
//   *.paa              -> copied (renamed)
//   MMM *.rvmat (raP)  -> CfgConvert -txt -> paths remapped -> text rvmat (Binarize binarizes it again at build time)
//   2S41 *.rvmat (txt) -> paths remapped
//   ui icons, 2S41 editor preview, BM-30-D sight script (functions/fn_sight_BM30D.sqf)
// usage: node prepare_data.js <src dir> <addon dir> <CfgConvert.exe>
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const { mapFileName, mapText } = require('./paths.js');
const [, , SRC, ADDON, CFGCONVERT] = process.argv;
const MMM = path.join(SRC, 'reference', 'mmm'), DROK = path.join(SRC, 'reference', 'drok_addon');
const SKIP = /nohq old\.paa$/i;   // leftover in the MMM release, referenced nowhere
const log = [];
// comments of the 2S41 rvmats name the old mods
const comments = (t) => t.replace(/^\/\/.*$/gm, (l) => l.replace(/ACH_2S41_Drok/g, 'ACH_Typhoon 2S41').replace(/\s*\(MMM_RU_TyphoonVDV, required addon\)/g, '').replace(/MMM_K4386/g, 'ACH_Typhoon_K4386'));
const put = (dir, name, buf) => { fs.mkdirSync(path.join(ADDON, dir), { recursive: true }); fs.writeFileSync(path.join(ADDON, dir, name), buf); };
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ty_rvmat_'));
function rvmatText(file) {
  const b = fs.readFileSync(file);
  if (b.slice(0, 4).toString('latin1') !== '\0raP') return b.toString('latin1');
  const out = path.join(tmp, path.basename(file) + '.txt');
  cp.execFileSync(CFGCONVERT, ['-txt', '-dst', out, file], { stdio: 'ignore' });
  return fs.readFileSync(out, 'latin1');
}
let paa = 0, rv = 0;
for (const f of fs.readdirSync(path.join(MMM, 'data'))) {
  if (SKIP.test(f)) continue;
  const src = path.join(MMM, 'data', f);
  if (/\.rvmat$/i.test(f)) { put('data', mapFileName(f), mapText(rvmatText(src))); rv++; } else { put('data', mapFileName(f), fs.readFileSync(src)); paa++; }
}
for (const f of fs.readdirSync(path.join(MMM, 'ui'))) put('ui', mapFileName(f), fs.readFileSync(path.join(MMM, 'ui', f)));
for (const f of fs.readdirSync(path.join(DROK, 'data'))) {
  const src = path.join(DROK, 'data', f); if (fs.statSync(src).isDirectory()) continue;
  if (/\.rvmat$/i.test(f)) { put('data', f, comments(mapText(fs.readFileSync(src, 'utf8')))); rv++; } else { put('data', f, fs.readFileSync(src)); paa++; }
}
for (const f of fs.readdirSync(path.join(DROK, 'data', 'ui'))) put('ui', mapFileName(f), fs.readFileSync(path.join(DROK, 'data', 'ui', f)));
put('functions', mapFileName('MMM_sight_BM30D.sqf'), mapText(fs.readFileSync(path.join(MMM, 'optic', 'MMM_sight_BM30D.sqf'), 'utf8')));
fs.rmSync(tmp, { recursive: true, force: true });
// nothing of the old mods may survive in the text files
const left = [];
for (const dir of ['data', 'functions']) for (const f of fs.readdirSync(path.join(ADDON, dir))) if (/\.(rvmat|sqf)$/i.test(f) && /mmm_ru_typhoonvdv|ach_2s41_drok/i.test(fs.readFileSync(path.join(ADDON, dir, f), 'latin1').replace(/^\s*\/\/.*$/gm, ''))) left.push(f);
if (left.length) { console.error('old paths left in: ' + left.join(', ')); process.exit(1); }
console.log(`data: ${paa} paa, ${rv} rvmat (text, remapped); ui: ${fs.readdirSync(path.join(ADDON, 'ui')).length}; functions: ${fs.readdirSync(path.join(ADDON, 'functions')).join(', ')}`);
