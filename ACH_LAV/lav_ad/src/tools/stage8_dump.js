// Этап 8 (интерьер башни по MDE LAV-AD, 2026-12-17): выгрузка граней LOD'а для рендеров и расчётов.
// node stage8_dump.js <модель.p3d> <LOD> <выход.json> [--cyl cx,cz,R,y0,y1] [--sel regex] [--skipsel regex] [--mat regex]
// В JSON: v = [[x, y, z]] в координатах ЗАМЕРОВ (z вперёд, то есть −z MLOD), groups = { ключ: [[индексы точек, обход как в MLOD]] },
// ключ — первое подходящее выделение по --sel (иначе имя материала). Берутся грани, все точки которых внутри цилиндра (если задан).
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const args = process.argv.slice(2);
const [FILE, LODN, OUT] = args;
if (!OUT) throw new Error('node stage8_dump.js <p3d> <LOD> <out.json> [--cyl cx,cz,R,y0,y1] [--sel regex] [--mat regex]');
const opt = (k) => { const i = args.indexOf(k); return i < 0 ? null : args[i + 1]; };
const cyl = opt('--cyl') && opt('--cyl').split(',').map(Number);
const selRe = opt('--sel') && new RegExp(opt('--sel'));
const skipRe = opt('--skipsel') && new RegExp(opt('--skipsel'));
const matRe = opt('--mat') && new RegExp(opt('--mat'), 'i');
const model = M.read(FILE);
const L = model.lods.find(l => l.name === LODN);
if (!L) throw new Error('нет LOD ' + LODN + ': ' + model.lods.map(l => l.name).join(', '));
const inReg = (i) => {
  if (!cyl) return true;
  const p = M.pt(L, i), [cx, cz, R, y0, y1] = cyl;   // cx, cz — в координатах MLOD
  return p[1] >= y0 && p[1] <= y1 && Math.hypot(p[0] - cx, p[2] - cz) <= R;
};
const faceKey = new Array(L.faces.length).fill(null);
if (selRe) for (const s of M.selections(L)) if (selRe.test(s.name)) for (const fi of s.faces) if (!faceKey[fi]) faceKey[fi] = s.name;
const skip = new Uint8Array(L.faces.length);
if (skipRe) for (const s of M.selections(L)) if (skipRe.test(s.name)) for (const fi of s.faces) skip[fi] = 1;
const index = new Map(), v = [], groups = {};
L.faces.forEach((f, fi) => {
  if (skip[fi]) return;
  for (let k = 0; k < f.n; k++) if (!inReg(f.v[k][0])) return;
  if (matRe && !matRe.test(f.mat || '')) return;
  const key = faceKey[fi] || (selRe ? '_прочее' : (f.mat || '').split('\\').pop().replace('.rvmat', ''));
  const ids = [];
  for (let k = 0; k < f.n; k++) {
    const pi = f.v[k][0];
    if (!index.has(pi)) { const p = M.pt(L, pi); index.set(pi, v.length); v.push([p[0], p[1], -p[2]]); }
    ids.push(index.get(pi));
  }
  (groups[key] || (groups[key] = [])).push(ids);
});
fs.writeFileSync(OUT, JSON.stringify({ v, groups }));
console.log(LODN, 'граней', Object.values(groups).reduce((s, g) => s + g.length, 0), 'групп', Object.keys(groups).length, 'точек', v.length);
