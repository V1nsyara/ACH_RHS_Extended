// Этап 9: выгрузка res 1 для рендера — целая машина или с выбитыми секциями (как после hide / unhide в игре).
// node src/tools/stage9_dump.js <p3d> <выход.json> [выбитые секции через запятую: l3,l4,lf,nl,tlc]
'use strict';
const fs = require('fs');
const path = require('path');
const M = require(path.resolve(__dirname, '..', '..', '..', '_kit', 'lib', 'mlod_edit.js'));
const G = require(path.resolve(__dirname, '..', '..', '..', '_kit', 'lib', 'mlod_mesh.js'));
const { IDS } = require('./stage9_slat_sections.js');

const [file, out, broken] = process.argv.slice(2);
const dead = new Set(String(broken || '').split(',').filter(Boolean));
const mesh = G.fromLod(M.read(file).lods.find(l => l.name === 'res 1'));
const hidden = new Set(IDS.map(id => 'ach_sl_' + id + (dead.has(id) ? '' : '_d')));
const faces = [];
for (const f of mesh.faces) {
  if ([...f.sel].some(n => n.startsWith('proxy:'))) continue;
  if (f.v.some(c => Object.keys(mesh.points[c.i].w).some(n => hidden.has(n)))) continue;
  faces.push({ v: f.v.map(c => c.i), uv: f.v.map(c => c.uv[0]), tex: f.tex.split(String.fromCharCode(92)).pop().replace(/\.paa$/i, '') });
}
fs.writeFileSync(out, JSON.stringify({ points: mesh.points.map(p => p.p), faces }));
console.log(out, 'граней', faces.length);
