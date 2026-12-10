// Этап 6: выгрузка LOD'ов собранного MLOD (или декомпилированного ODOL) для рендеров и проверок.
// node stage6_dump.js <модель.p3d> <выход.json> [--base <MLOD этапа 1>]
// JSON: lods[имя] = { v: [[x,y,z]] (координаты замеров: z вперёд), groups: { группа: [[i,i,i,...]] }, faces, points: { выделение: [[x,y,z]] } }.
// Группы видимых LOD'ов: proxy, glass, gun (ПКТ и лента RHS), armour (ach_armor*), own (прочая своя геометрия), donor.
// Теневые LOD'ы: own — грани, дописанные после граней модели этапа 1 (--base), armour — по костям ach_armor*, остальное donor.
// Геометрии: componentNN; new_componentNN — компоненты, которых не было в модели этапа 1.
'use strict';
const fs = require('fs');
const M = require('../../../_kit/lib/mlod.js');
const [FILE, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_dump.js <p3d> <out.json> [--base <p3d>]');
const baseFile = process.argv.includes('--base') ? process.argv[process.argv.indexOf('--base') + 1] : null;
const model = M.read(FILE), base = baseFile ? M.read(baseFile) : null;
const out = { lods: {} };
for (const L of model.lods) {
  const sels = M.selections(L);
  const set = (n) => { const s = sels.find((x) => x.name === n); return s ? new Set(s.pts) : new Set(); };
  const armour = [set('ach_armor'), set('ach_armor_turret')];
  const proxy = new Set(sels.filter((s) => s.name.startsWith('proxy:')).flatMap((s) => s.faces));
  const B = base && base.lods.find((l) => l.name === L.name);
  const groups = {};
  const geometry = /Geometry/.test(L.name) && !/^res/.test(L.name);
  const comps = geometry ? sels.filter((s) => /^component\d+$/i.test(s.name)) : [];
  const baseComps = B ? new Set(M.selections(B).filter((s) => /^component\d+$/i.test(s.name)).map((s) => s.name)) : new Set();
  const faceComp = new Map();
  for (const c of comps) for (const f of c.faces) faceComp.set(f, (baseComps.size && !baseComps.has(c.name) ? 'new_' : '') + c.name.toLowerCase());
  L.faces.forEach((f, i) => {
    const idx = f.v.slice(0, f.n).map((v) => v[0]);
    let g;
    if (proxy.has(i)) g = 'proxy';
    else if (geometry) g = faceComp.get(i) || 'rest';
    else if (/antiwater/i.test(f.tex + f.mat)) return;
    else if (/^(res |Shadow)/.test(L.name)) {
      const own = /ach_sprut/i.test(f.tex + f.mat);
      const isArm = armour.some((a) => idx.every((p) => a.has(p)));
      if (L.res >= 9999 && L.res < 12000) g = i >= (B ? B.faces.length : 1e9) ? (isArm ? 'armour' : 'own') : 'donor';
      else if (/glass/i.test(f.mat)) g = 'glass';
      else if (/rhs_pkt|pkm|7\.62x54r/i.test(f.tex + f.mat)) g = 'gun';
      else g = own ? (isArm ? 'armour' : 'own') : 'donor';
    } else g = 'rest';
    (groups[g] = groups[g] || []).push(idx);
  });
  const v = [];
  for (let i = 0; i < L.points.length / 3; i++) v.push([L.points[i * 3], L.points[i * 3 + 1], -L.points[i * 3 + 2]]);
  const points = {};
  if (/^(Memory|HitPoints)$/.test(L.name)) for (const s of sels) points[s.name] = s.pts.map((i) => v[i]);
  out.lods[L.name] = { v, groups, points, faces: L.faces.length };
}
fs.writeFileSync(OUT, JSON.stringify(out));
console.log('выгружено LOD:', Object.keys(out.lods).length, OUT);
