// Rewrite every path of a MLOD to ACH_Typhoon (face textures, face materials, proxy selection names) - tools/paths.js.
// Fails when a path of the old mods survives.
// usage: node remap_model.js <in.p3d> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const { mapPath } = require('./paths.js');
const [, , inFile, outFile] = process.argv;
const M = E.read(inFile);
const OLD = /mmm_ru_typhoonvdv|ach_2s41_drok/i;
let faces = 0, proxies = 0; const left = new Set(), newTex = new Set();
for (const L of M.lods) {
  for (const f of L.faces) {
    const t = mapPath(f.tex), m = mapPath(f.mat);
    if (t !== f.tex || m !== f.mat) faces++;
    f.tex = t; f.mat = m;
    for (const s of [t, m]) { if (OLD.test(s)) left.add(s); else if (/^ach_typhoon/i.test(s)) newTex.add(s); }
  }
  for (const tg of L.tags) {
    if (!tg.name.startsWith('proxy:')) continue;
    const n = 'proxy:' + mapPath(tg.name.slice(6));
    if (n !== tg.name) { tg.name = n; proxies++; }
    if (OLD.test(tg.name)) left.add(tg.name);
  }
}
if (left.size) { console.error('unmapped paths:\n' + [...left].join('\n')); process.exit(1); }
E.write(M, outFile);
console.log(`${inFile.split(/[\\/]/).pop()}: ${faces} faces, ${proxies} proxy selections remapped; files of the mod: ${[...newTex].sort().join(', ')}`);
