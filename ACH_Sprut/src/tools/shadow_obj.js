// Этап 4: основной вид донора без правок -> OBJ с развёрткой для поиска нарисованных теней убранных узлов.
// Объект = «keep|<n>|<кость>» (остаётся на этапе 1) или «gone|<узел>» (убрано, remove.js); материал = текстура.
// node shadow_obj.js <папка prepare.sh> <выход.obj>      (координаты замеров: z -> -z)
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');
const { islands, describe, RULES } = require('./remove.js');

const [work, out] = process.argv.slice(2);
if (!out) throw new Error('node shadow_obj.js <папка prepare.sh> <выход.obj>');
const L = m.read(path.join(work, 'mlod', 'rhs_sprut.p3d')).lods.find((l) => l.name === 'res 1');
const proxy = new Set(m.selections(L).filter((s) => s.name.startsWith('proxy:')).flatMap((s) => s.faces));
const rule = new Array(L.faces.length).fill(null), isle = new Array(L.faces.length).fill(0), bone = new Array(L.faces.length).fill('hull');
const BONES = ['otocvez', 'autoloader', 'recoilhlaven', 'otochlaven'];
islands(L).forEach((faces, n) => {
  const k = describe(L, faces);
  const r = k.sels.some((s) => s.startsWith('proxy:')) ? null : RULES.find((x) => x.test(k));
  for (const i of faces) { isle[i] = n; if (r) rule[i] = r.id; }
});
const tags = BONES.map((b) => L.tags.find((t) => t.name.toLowerCase() === b));
L.faces.forEach((f, i) => {
  for (let k = BONES.length - 1; k >= 0; k--) {
    if (tags[k] && f.v.slice(0, f.n).every((v) => tags[k].data[v[0]])) { bone[i] = BONES[k]; break; }
  }
});
const lines = [], textures = {};
for (let i = 0; i < L.points.length / 3; i++) { const p = m.pt(L, i); lines.push(`v ${p[0].toFixed(6)} ${p[1].toFixed(6)} ${(-p[2]).toFixed(6)}`); }
for (let i = 0; i < L.normals.length / 3; i++) lines.push(`vn ${(-L.normals[i * 3]).toFixed(5)} ${(-L.normals[i * 3 + 1]).toFixed(5)} ${L.normals[i * 3 + 2].toFixed(5)}`);
const groups = new Map();
L.faces.forEach((f, i) => {
  if (proxy.has(i) || /antiwater/i.test(f.tex + f.mat)) return;
  const g = rule[i] ? 'gone|' + rule[i] : `keep|${isle[i]}|${bone[i]}`;
  if (!groups.has(g)) groups.set(g, []);
  groups.get(g).push(f);
});
let vt = 0;
for (const [g, faces] of groups) {
  lines.push('o ' + g);
  let cur;
  for (const f of faces) {
    const key = f.tex ? path.win32.basename(f.tex).replace(/\.[^.]+$/, '').toLowerCase() : 'none';
    textures[key] = f.tex;
    if (key !== cur) { cur = key; lines.push('usemtl ' + key); }
    const c = [];
    for (let k = 0; k < f.n; k++) { const [p, n, u, v] = f.v[k]; lines.push(`vt ${u.toFixed(6)} ${(1 - v).toFixed(6)}`); c.push(`${p + 1}/${++vt}/${n + 1}`); }
    lines.push('f ' + c.join(' '));
  }
}
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, lines.join('\n') + '\n');
console.log('граней: остаётся', rule.filter((r) => !r).length, ', убрано', rule.filter(Boolean).length, '| текстуры', Object.keys(textures).join(', '));
