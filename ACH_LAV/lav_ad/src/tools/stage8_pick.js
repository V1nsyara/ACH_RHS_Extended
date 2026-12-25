// Этап 8: выбор граней интерьера башни MDE LAV-AD (автор thomasmeunier, разрешение получено) для переноса в нашу модель.
// node stage8_pick.js <lavad.p3d (MLOD из Dep3d)> <выход.json> [dx dy dz] [--ymin 1.75] [--groups int6,int7,...]
// Берутся грани res 1 из выделений cab_glow_intN внутри цилиндра башни, без орудия, оболочки и крепления (их у нас свои), выше ymin (координаты MDE).
// Сдвиг в нашу систему: оси башни ≈ (0, +0,145, −0,33) — наружные размеры башен совпадают (x −1,04…1,38 против −1,06…1,40), центр по z на 0,33 м ближе к носу у нашей.
// Координаты в JSON — MLOD, уже со сдвигом: faces = [{ t: текстура, m: материал, v: [[x,y,z]], uv: [[u,v]] }].
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const [FILE, OUT] = args;
const nums = args.slice(2).filter(a => /^-?\d+(\.\d+)?$/.test(a)).map(Number);
const [dx, dy, dz] = nums.length >= 3 ? nums : [0, 0.145, -0.33];
const ymin = +opt('--ymin', 1.75);
const only = opt('--groups', null) && new Set(opt('--groups').split(','));
const R = +opt('--r', 1.3), CX = 0.095, CZ = 1.103;
const model = M.read(FILE);
const L = model.lods.find(l => l.name === 'res 1');
const S = M.selections(L);
const group = new Array(L.faces.length).fill(null);
for (const s of S) if (/^cab_glow_int/.test(s.name)) for (const fi of s.faces) if (!group[fi]) group[fi] = s.name.replace('cab_glow_', '');
const skipRe = /^(otochlaven|zbran|gatling|camo_gun|vez|camo_turret|zbytek|camo_body|otocvez|camonet|damagehide|stinger_reloads|missile_m_)/;
const skip = new Uint8Array(L.faces.length);
for (const s of S) if (skipRe.test(s.name)) for (const fi of s.faces) skip[fi] = 1;
// UV первого набора: у MLOD это uv вершины в самой грани (v[2], v[3])
const faces = [], count = {};
L.faces.forEach((f, fi) => {
  const g = group[fi];
  if (!g || skip[fi] || (only && !only.has(g))) return;
  const p = f.v.slice(0, f.n).map(v => M.pt(L, v[0]));
  if (!p.every(q => q[1] >= ymin && Math.hypot(q[0] - CX, q[2] - CZ) <= R)) return;
  faces.push({
    g, t: f.tex || '', m: f.mat || '',
    v: p.map(q => [+(q[0] + dx).toFixed(5), +(q[1] + dy).toFixed(5), +(q[2] + dz).toFixed(5)]),
    uv: f.v.slice(0, f.n).map(v => [v[2], v[3]]),
  });
  count[g] = (count[g] || 0) + 1;
});
fs.writeFileSync(OUT, JSON.stringify({ faces }));
console.log('граней', faces.length, JSON.stringify(count));
