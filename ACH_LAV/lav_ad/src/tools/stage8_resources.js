// Этап 8: материалы и текстуры интерьера MDE (автор thomasmeunier, разрешение получено) под нашими именами.
// node stage8_resources.js <dec.json> <каталог data MDE> <каталог data аддона> <список текстур.json>
// Для каждого материала из dec.json: rvmat MDE → текст (CfgConvert) → пути lavad\data\lavad_ → ACH_LAV\data\ach_lav_ad_ → в data аддона.
// Список текстур (для stage8_textures.py) — всё, на что ссылаются эти rvmat и сами грани. Имена: lavad_intN_co.paa → ach_lav_ad_intN_co.paa.
// Префикс ach_lav_ad нужен проверке порядка граней (vehicle.json: own = "ach_lav_ad").
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const [DEC, SRC, DST, LIST] = process.argv.slice(2);
if (!LIST) throw new Error('node stage8_resources.js <dec.json> <data MDE> <data аддона> <список.json>');
const CFG = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools\\CfgConvert\\CfgConvert.exe';
const faces = JSON.parse(fs.readFileSync(DEC, 'utf8')).faces;
const mats = [...new Set(faces.map(f => f.m))];
const rename = (s) => s.replace(/lavad\\data\\lavad_/gi, 'ACH_LAV\\data\\ach_lav_ad_');
const tex = new Set();
const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'rv-'));
for (const m of mats) {
  const base = path.basename(m.replace(/\\/g, '/'));
  const txt = path.join(tmp, base);
  cp.execFileSync(CFG, ['-txt', '-dst', txt, path.join(SRC, base)], { stdio: 'pipe' });
  let t = fs.readFileSync(txt, 'utf8');
  for (const mm of t.matchAll(/texture="(lavad\\data\\[^"]+\.paa)"/gi)) tex.add(path.basename(mm[1].replace(/\\/g, '/')));
  t = rename(t);
  if (/lavad/i.test(t)) throw new Error('остались ссылки на lavad в ' + base + ': ' + (t.match(/.*lavad.*/i) || [])[0]);
  fs.writeFileSync(path.join(DST, base.replace(/^lavad_/, 'ach_lav_ad_')), t);
}
for (const f of faces) if (f.t) tex.add(path.basename(f.t.replace(/\\/g, '/')));
const list = [...tex].filter(n => /\.paa$/i.test(n)).sort().map(n => ({ from: n, to: n.replace(/^lavad_/, 'ach_lav_ad_') }));
fs.writeFileSync(LIST, JSON.stringify(list, null, 1));
console.log('rvmat', mats.length, '; текстур', list.length, ':', list.map(x => x.to).join(' '));
