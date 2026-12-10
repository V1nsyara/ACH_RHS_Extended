// Этап 4: основной вид модели этапа 1 -> OBJ с развёрткой и нормалями для текстурных рендеров. Правый штырь донора
// (antena2) не выгружается — его заменяет толстая антенна; прокси и antiwater выброшены.
// node tex_obj.js <выход.obj> [модель.p3d]      (координаты замеров: z -> -z)
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');

const [out, p3d = path.join(__dirname, '../../addons/ACH_Sprut/ACH_Sprut_SDM.p3d')] = process.argv.slice(2);
if (!out) throw new Error('node tex_obj.js <выход.obj> [модель.p3d]');
const L = m.read(p3d).lods.find((l) => l.name === 'res 1');
const proxy = new Set(m.selections(L).filter((s) => s.name.startsWith('proxy:')).flatMap((s) => s.faces));
const whip = L.tags.find((t) => t.name.toLowerCase() === 'antena2');
const lines = ['mtllib ' + path.basename(out).replace(/\.obj$/i, '.mtl')], textures = {};
for (let i = 0; i < L.points.length / 3; i++) { const p = m.pt(L, i); lines.push(`v ${p[0].toFixed(6)} ${p[1].toFixed(6)} ${(-p[2]).toFixed(6)}`); }
for (let i = 0; i < L.normals.length / 3; i++) lines.push(`vn ${(-L.normals[i * 3]).toFixed(5)} ${(-L.normals[i * 3 + 1]).toFixed(5)} ${L.normals[i * 3 + 2].toFixed(5)}`);
lines.push('o dn|donor');
let vt = 0, cur, count = 0;
L.faces.forEach((f, i) => {
  if (proxy.has(i) || /antiwater/i.test(f.tex + f.mat)) return;
  if (whip && f.v.slice(0, f.n).some((v) => whip.data[v[0]])) return;
  const key = f.tex ? path.win32.basename(f.tex).replace(/\.[^.]+$/, '').toLowerCase() : 'none';
  textures[key] = f.tex;
  if (key !== cur) { cur = key; lines.push('usemtl ' + key); }
  const c = [];
  for (let k = 0; k < f.n; k++) { const [p, n, u, v] = f.v[k]; lines.push(`vt ${u.toFixed(6)} ${(1 - v).toFixed(6)}`); c.push(`${p + 1}/${++vt}/${n + 1}`); }
  lines.push('f ' + c.join(' '));
  count++;
});
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, lines.join('\n') + '\n');
fs.writeFileSync(out.replace(/\.obj$/i, '.mtl'), Object.keys(textures).map((k) => `newmtl ${k}\n`).join(''));
fs.writeFileSync(out.replace(/\.obj$/i, '.textures.json'), JSON.stringify(textures, null, 1));
console.log(path.basename(out), 'граней', count, '| текстуры', Object.keys(textures).join(', '));
