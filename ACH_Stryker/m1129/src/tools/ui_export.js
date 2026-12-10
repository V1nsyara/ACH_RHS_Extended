// Этап 7: входные данные для картинок интерфейса. Из MLOD берётся res 1 в положении "створки раскрыты" (как машина
// появляется в игре): походная копия миномёта убрана, створки повёрнуты по своим осям. Текстуры всех трёх окрасок
// (по спискам TextureSources из config.cpp) переводятся в PNG.
// node src/tools/ui_export.js <tmp>   ->  <tmp>/ui/res1.obj, res1.camo.json, png/
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const M = require('../../../../_kit/lib/mlod.js');
const pbo = require('../../../../_kit/lib/pbo.js');
const P = require('../models/mortar/pivots.json');
const TURRET = require('./turret_home.js');

const [W] = process.argv.slice(2);
if (!W) throw new Error('node ui_export.js <tmp>');
const ROOT = path.join(__dirname, '..', '..'), ADDON = path.join(ROOT, '..', 'addons', 'ACH_Stryker');
const OUT = path.join(W, 'ui'), PNG = path.join(OUT, 'png');
fs.mkdirSync(PNG, { recursive: true });
const PAA = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools\\ImageToPAA\\ImageToPAA.exe';

// ---------- положение "створки раскрыты" ----------
const model = M.read(path.join(ADDON, 'ACH_Stryker_M1129.p3d'));
const L = model.lods.find(l => l.name === 'res 1'), MEM = model.lods.find(l => l.name === 'Memory');
const sels = new Map(M.selections(L).map(s => [s.name.toLowerCase(), s]));
TURRET.rotate(L);                                       // круг в походное положение: так машина появляется в игре
const memory = new Map(M.selections(MEM).map(s => [s.name.toLowerCase(), s.pts.map(i => M.pt(MEM, i))]));
for (const side of ['l', 'r']) {                       // поворот по правилу правой руки вокруг "первая -> вторая точка оси"
  const [a, b] = memory.get(`mortar_hatch_${side}_axis`);
  let d = b.map((v, k) => v - a[k]);
  const len = Math.hypot(...d); d = d.map(v => v / len);
  const ang = P.hatch_open_deg * Math.PI / 180, c = Math.cos(ang), s = Math.sin(ang);
  const turn = (v) => {
    const dot = d[0] * v[0] + d[1] * v[1] + d[2] * v[2];
    const x = [d[1] * v[2] - d[2] * v[1], d[2] * v[0] - d[0] * v[2], d[0] * v[1] - d[1] * v[0]];
    return v.map((q, k) => q * c + x[k] * s + d[k] * dot * (1 - c));
  };
  const sel = sels.get(`mortar_hatch_${side}`), normals = new Set();
  for (const i of sel.pts) turn(M.pt(L, i).map((q, k) => q - a[k])).forEach((q, k) => { L.points[i * 3 + k] = q + a[k]; });
  for (const f of sel.faces) for (let k = 0; k < L.faces[f].n; k++) normals.add(L.faces[f].v[k][1]);
  for (const n of normals) turn([0, 1, 2].map(k => L.normals[n * 3 + k])).forEach((q, k) => { L.normals[n * 3 + k] = q; });
}
const stowed = new Set(sels.get('mortar_stowed').faces);
for (const t of L.tags) if (!t.name.startsWith('#')) {
  const nP = L.points.length / 3, flags = [...t.data.subarray(nP)].filter((_, i) => !stowed.has(i));
  t.data = Buffer.concat([t.data.subarray(0, nP), Buffer.from(flags)]);
}
L.faces = L.faces.filter((_, i) => !stowed.has(i));
L.tags = L.tags.filter(t => t.name !== '#UVSet#');
const posed = path.join(OUT, 'posed.p3d');
M.write({ version: model.version, lods: [L], tail: Buffer.alloc(0) }, posed);
const obj = path.join(OUT, 'res1.obj');
cp.execFileSync('node', [path.join(ROOT, '..', 'src', 'tools', 'mlod_obj.js'), posed, 'res 1', obj], { stdio: 'inherit' });

// ---------- текстуры окрасок ----------
const cfg = fs.readFileSync(path.join(ADDON, 'config.cpp'), 'utf8');
const own = cfg.slice(cfg.indexOf('class ACH_Stryker_M1129_base:'));          // config.cpp общий на семейство: берётся только M1129
const sources = own.slice(own.indexOf('class TextureSources'), own.indexOf('class AnimationSources: AnimationSources'));
const list = (cls) => {
  const from = sources.indexOf('class ' + cls), start = sources.indexOf('textures[]=', from);
  return [...sources.slice(start, sources.indexOf('};', start)).matchAll(/"([^"]+)"/g)].map(m => m[1].toLowerCase());
};
const camo = { wd: list('Olive'), od: list('OliveDirty'), d: list('Tan') };
const done = new Map();
function png(virtual) {
  const key = virtual.toLowerCase().replace(/^\\/, '');
  if (done.has(key)) return done.get(key);
  let res = null;
  let src;
  if (key.startsWith('ach_m1129\\')) src = path.join(ADDON, key.slice(10).replace(/\.tga$/, '.paa'));
  else {
    const hit = pbo.find(key.replace(/\.tga$/, '.paa'), []);
    if (hit) {
      src = path.join(OUT, 'paa', key.replace(/\\/g, '__').replace(/\.tga$/, '.paa'));
      if (!fs.existsSync(src)) pbo.extract(hit.pbo, hit.rel, src);
    }
  }
  if (src && fs.existsSync(src)) {
    res = path.join(PNG, key.replace(/\\/g, '__').replace(/\.\w+$/, '.png'));
    if (!fs.existsSync(res)) cp.spawnSync(PAA, [src, res]);
    if (!fs.existsSync(res)) res = null;
  }
  done.set(key, res);
  return res;
}
const textures = JSON.parse(fs.readFileSync(path.join(OUT, 'res1.textures.json'), 'utf8'));
const out = {};
const missing = new Set();
for (const c of Object.keys(camo)) {
  out[c] = {};
  for (const [mtl, tex] of Object.entries(textures)) {
    let t = tex.toLowerCase();
    if (!t || t.startsWith('#')) { out[c][mtl] = { png: null, tex: t }; continue; }
    const norm = (x) => x.replace(/^\\/, '').replace(/\.tga$/, '.paa');
    const i = camo.wd.findIndex(x => norm(x) === norm(t));            // та же ячейка hiddenSelections в нужной окраске
    if (i >= 0) t = camo[c][i];
    const file = png(t);
    if (!file) missing.add(t);
    out[c][mtl] = { png: file, tex: t };
  }
}
fs.writeFileSync(path.join(OUT, 'res1.camo.json'), JSON.stringify(out, null, 1));
console.log('текстур:', done.size, '| без PNG:', [...missing].join(', ') || 'нет');
