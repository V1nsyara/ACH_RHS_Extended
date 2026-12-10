// Этап 6: проверка. Сравнивает собранный MLOD с декомпиляцией ODOL после Binarize и ищет ошибки в самом MLOD.
// node stage6_check.js <собранный.p3d> <декомпиляция.p3d> <model.cfg>
'use strict';
const fs = require('fs');
const M = require('../../../ACH_Typhoon/src/tools/mlod.js');
const [A, B, CFG] = process.argv.slice(2);
if (!CFG) throw new Error('node stage6_check.js <mlod.p3d> <decompiled.p3d> <model.cfg>');
const src = M.read(A), dec = M.read(B);
const problems = [];
const bad = (s) => problems.push(s);
const lodOf = (m, n) => m.lods.find(l => l.name === n);
const sel = (L) => new Map(M.selections(L).map(s => [s.name.toLowerCase(), s]));
const centre = (L, s) => [0, 1, 2].map(k => s.pts.reduce((t, i) => t + M.pt(L, i)[k], 0) / s.pts.length);
const dist = (a, b) => Math.hypot(...a.map((v, k) => v - b[k]));

// 1. MLOD: тени — только треугольники; вырожденные грани
for (const L of src.lods) {
  const shadow = L.res >= 1e4 && L.res < 2e4 || /^res 1\d{10,}/.test(L.name);
  let quads = 0, flat = 0;
  for (const f of L.faces) {
    if (shadow && f.n !== 3) quads++;
    if (f.tex || f.mat) {
      const p = f.v.slice(0, f.n).map(v => M.pt(L, v[0]));
      let area = 0;
      for (let k = 1; k + 1 < p.length; k++) {
        const u = p[k].map((v, i) => v - p[0][i]), w = p[k + 1].map((v, i) => v - p[0][i]);
        area += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2;
      }
      if (area < 1e-9) flat++;
    }
  }
  if (quads) bad(`${L.name}: четырёхугольников в тени ${quads}`);
  if (flat) console.log(`${L.name}: граней нулевой площади ${flat}`);
}

// 2. смещение декомпиляции (autocenter) по оси колеса
const mem = lodOf(src, 'Memory'), memD = lodOf(dec, 'Memory');
const sm = sel(mem), sd = sel(memD);
const shift = centre(memD, sd.get('wheel_1_1_center')).map((v, k) => v - centre(mem, sm.get('wheel_1_1_center'))[k]);
console.log('смещение декомпиляции', shift.map(v => v.toFixed(3)).join(' '));
let worst = [0, ''], lost = [];
for (const [name, s] of sm) {
  const d = sd.get(name);
  if (!d || !d.pts.length) { lost.push(name); continue; }
  const e = dist(centre(memD, d).map((v, k) => v - shift[k]), centre(mem, s));
  if (e > worst[0]) worst = [e, name];
}
console.log(`Memory: ${sm.size} имён, пропало ${lost.length}${lost.length ? ' (' + lost.join(', ') + ')' : ''}, наибольшее расхождение ${(worst[0] * 1000).toFixed(1)} мм (${worst[1]})`);
if (lost.length) bad('в Memory пропали точки');
if (worst[0] > 0.005) bad('точки Memory сместились');

// 3. выделения костей в LOD'ах: сколько точек стало и стало ли пусто
const cfg = fs.readFileSync(CFG, 'utf8');
const bones = [...cfg.slice(cfg.indexOf('skeletonBones'), cfg.indexOf('};', cfg.indexOf('skeletonBones'))).matchAll(/"([^"]+)",\s*"[^"]*"/g)].map(m => m[1].toLowerCase());
const mine = ['otocvez', 'otochlaven', 'recoil', 'cmdr_turret', 'cmdr_gun', 'hatch_gunner', 'hatch_commander', 'zasleh_coax', 'zasleh_cmdr'];
for (const name of ['res 1', 'res 2', 'res 3', 'View Gunner', 'View Pilot', 'View Cargo', 'Geometry', 'Geometry PhysX', 'Fire Geometry', 'HitPoints']) {
  const L = lodOf(src, name), D = lodOf(dec, name);
  if (!D) { bad('нет LOD после Binarize: ' + name); continue; }
  const a = sel(L), d = sel(D);
  console.log(`${name.padEnd(15)} грани ${L.faces.length} -> ${D.faces.length} | ` + mine.filter(b => a.has(b)).map(b => `${b} ${a.get(b).faces.length || a.get(b).pts.length}/${d.has(b) ? d.get(b).faces.length || d.get(b).pts.length : 0}`).join(', '));
  for (const b of mine) if (a.has(b) && (!d.has(b) || !(d.get(b).pts.length))) bad(`${name}: кость ${b} пропала`);
}
console.log('кости model.cfg:', bones.length, '| свои без выделений ни в одном LOD:',
  mine.filter(b => !src.lods.some(L => sel(L).has(b))).join(', ') || 'нет');

// 4. масса и тела
const mass = (m) => { const t = lodOf(m, 'Geometry').tags.find(x => x.name === '#Mass#'); let s = 0; for (let i = 0; i < t.data.length; i += 4) s += t.data.readFloatLE(i); return s; };
console.log('масса Geometry: %d -> %d кг', Math.round(mass(src)), Math.round(mass(dec)));
for (const h of ['hit_turret', 'hit_gun', 'hit_cmdr_turret', 'hit_cmdr_gun', 'hit_hull', 'hit_engine', 'hit_fuel_l']) {
  const f = sel(lodOf(dec, 'Fire Geometry')).get(h), p = sel(lodOf(dec, 'HitPoints')).get(h);
  console.log(`${h.padEnd(16)} Fire Geometry: ${f ? f.faces.length : 0} граней, HitPoints: ${p ? p.pts.length : 0} точек`);
  if (/^hit_(turret|gun|cmdr)/.test(h) && !(f && f.faces.length && p && p.pts.length)) bad(h + ': нет тел или точек');
}

// 5. прокси экипажа
for (const name of ['res 1', 'View Gunner', 'View Pilot', 'View Cargo', 'Fire Geometry']) {
  const got = M.selections(lodOf(dec, name)).filter(s => /^proxy:.*(gunner|driver)/i.test(s.name)).map(s => s.name.replace(/^proxy:/, ''));
  console.log(`${name.padEnd(15)} прокси экипажа: ${got.join(', ')}`);
  if (got.length < 3) bad(`${name}: прокси экипажа ${got.length}`);
}
console.log(problems.length ? 'ПРОБЛЕМЫ:\n  ' + problems.join('\n  ') : 'проблем не найдено');
process.exitCode = problems.length ? 1 : 0;
