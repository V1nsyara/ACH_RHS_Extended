// Проверка модели этапа 1 против донора (MLOD).
// node stage1_check.js <папка prepare.sh> [модель.p3d]
'use strict';
const path = require('path');
const m = require('../../../_kit/lib/mlod.js');
const W = require('./wheel.js');
const { islands, describe, RULES } = require('./remove.js');
const { plan, ROLLER_LODS, WHEEL_LODS } = require('./gear.js');

const [work, file = path.join(__dirname, '../../addons/ACH_Sprut/ACH_Sprut_SDM.p3d')] = process.argv.slice(2);
if (!work) throw new Error('node stage1_check.js <папка prepare.sh> [модель.p3d]');
const donor = m.read(path.join(work, 'mlod', 'rhs_sprut.p3d'));
const bmd = m.read(path.join(work, 'mlod_bmd4m', 'rhs_bmd_4m.p3d'));
const ours = m.read(file);
let bad = 0;
const fail = (t) => { bad++; console.log('  !! ' + t); };
const BS = String.fromCharCode(92);
const short = (s) => s.split(BS).pop();
const faceKey = (L, f) => f.v.slice(0, f.n).map((v) => m.pt(L, v[0]).map((c) => c.toFixed(4)).join(',')).sort().join(';') + '|' + short(f.tex) + '|' + short(f.mat);
const uvKey = (f) => f.v.slice(0, f.n).map((v) => v[2].toFixed(4) + ',' + v[3].toFixed(4)).sort().join(';');
const nonEmpty = (L) => new Set(L.tags.filter((t) => !t.name.startsWith('#') && t.data.some((b) => b)).map((t) => t.name));

console.log('== 1. всё вне убранных узлов и колёс осталось на месте');
for (const O of ours.lods) {
  const D = donor.lods.find((L) => L.name === O.name);
  if (!D) { fail('в доноре нет LOD ' + O.name); continue; }
  const have = new Map();
  for (const f of O.faces) { const k = faceKey(O, f) + uvKey(f); have.set(k, (have.get(k) || 0) + 1); }
  const lost = [];
  D.faces.forEach((f, i) => { const k = faceKey(D, f) + uvKey(f); const n = have.get(k); if (n) have.set(k, n - 1); else lost.push(i); });
  const added = [...have.values()].reduce((a, b) => a + b, 0);
  // потерянные грани должны быть колёсами «Спрута» или входить в кусок убранного узла
  const gone = new Set();
  if (/^(res |Shadow )/.test(O.name)) for (const faces of islands(D)) { const k = describe(D, faces); if (RULES.some((r) => r.test(k))) faces.forEach((i) => gone.add(i)); }
  if (O.name === 'Fire Geometry') m.selections(D).find((s) => /^component15$/i.test(s.name)).faces.forEach((i) => gone.add(i));
  const other = lost.filter((i) => !gone.has(i) && !(WHEEL_LODS.includes(O.name) && /bmd34roadwheel/i.test(D.faces[i].tex)));
  if (other.length) fail(`${O.name}: пропало ${other.length} посторонних граней`);
  const foreign = added && !WHEEL_LODS.includes(O.name);
  if (foreign) fail(`${O.name}: появилось ${added} новых граней`);
  console.log(`  ${O.name.padEnd(22)} граней ${String(D.faces.length).padStart(6)} -> ${String(O.faces.length).padStart(6)}  (узлы -${lost.filter((i) => gone.has(i)).length}, колёса -${lost.length - lost.filter((i) => gone.has(i)).length} +${added})`);
  const a = nonEmpty(D), b = nonEmpty(O);
  const missing = [...a].filter((s) => !b.has(s)), extra = [...b].filter((s) => !a.has(s));
  const odd = missing.filter((s) => !/^(smokecap\d|smoke\d(_dir)?|component15|zbytek)$/i.test(s));
  if (odd.length) fail(`${O.name}: пропали выделения ${odd.join(', ')}`);
  if (missing.length || extra.length) console.log(`      выделения: пропали [${missing.join(', ')}] новые [${extra.join(', ')}]`);
}

console.log('== 2. точечные LOD\'ы, коллизии, масса');
for (const name of ['Geometry', 'Geometry PhysX', 'LandContact', 'HitPoints', 'res 19999999655936', 'Shadow 10010', 'res 8', 'Memory']) {
  const D = donor.lods.find((L) => L.name === name), O = ours.lods.find((L) => L.name === name);
  const pts = (L) => { const a = []; for (let i = 0; i < L.points.length / 3; i++) a.push(m.pt(L, i).map((c) => c.toFixed(5)).join(',')); return a.sort(); };
  const a = pts(D), b = pts(O);
  console.log(`  ${name.padEnd(22)} точек ${a.length} -> ${b.length}${a.join() === b.join() ? '  без изменений' : ''}`);
}
for (const [t, M] of [['донор', donor], ['наша', ours]]) {
  const G = M.lods.find((L) => L.name === 'Geometry'), d = G.tags.find((x) => x.name === '#Mass#').data;
  let kg = 0; const c = [0, 0, 0];
  for (let i = 0; i < d.length / 4; i++) { const w = d.readFloatLE(i * 4); kg += w; m.pt(G, i).forEach((v, k) => { c[k] += v * w; }); }
  console.log(`  масса ${t}: ${kg.toFixed(1)} кг, центр масс ${c.map((v) => (v / kg).toFixed(4)).join(' ')}`);
}

console.log('== 3. колёса: центр габарита (y, z) в каждом LOD как у прежнего колеса, диаметры');
const list = plan(donor, bmd);
for (const name of WHEEL_LODS) {
  const D = W.fromLod(donor.lods.find((L) => L.name === name)), O = W.fromLod(ours.lods.find((L) => L.name === name));
  let worst = 0, n = 0; const dia = {};
  for (const o of list) {
    if (o.roller && !ROLLER_LODS.includes(name)) continue;
    const now = W.bonePart(O, o.bone);
    if (!now.faces.length) { fail(`${name}: на кости ${o.bone} нет граней`); continue; }
    n++;
    if (!o.roller) { const was = W.bonePart(D, o.bone); worst = Math.max(worst, Math.hypot(now.box.c[1] - was.box.c[1], now.box.c[2] - was.box.c[2])); }
    else { worst = Math.max(worst, Math.abs(now.box.c[2] - o.roller.z) - 0.002, 0); }
    const kind = o.roller ? 'ролик' : /1$/.test(o.bone) && !/olo/.test(o.bone) ? 'направляющее' : /^kol[lp]2$/.test(o.bone) ? 'ведущее' : 'каток';
    dia[kind] = `${(now.box.d[1] * 1000).toFixed(0)} мм, ширина ${(now.box.d[0] * 1000).toFixed(0)}, x ${now.box.mn[0].toFixed(3)}..${now.box.mx[0].toFixed(3)}`;
  }
  if (worst > 0.0005) fail(`${name}: колесо смещено на ${(worst * 1000).toFixed(2)} мм`);
  console.log(`  ${name}: колёс на костях ${n}, наибольшее смещение центра ${(worst * 1000).toFixed(3)} мм`);
  if (name === 'res 1') for (const [k, v] of Object.entries(dia)) console.log(`      ${k.padEnd(13)} ${v}`);
}

console.log('== 4. остатки в коробках убранных узлов (грани целиком внутри, для просмотра)');
const BOXES = { мортирки: [0.19, 0.60, 2.04, 2.50, 0.92, 1.22], мортиркиП: [-0.60, -0.19, 2.04, 2.50, 0.92, 1.22], ящик: [-1.30, -0.57, 2.00, 2.34, 0.55, 1.18] };
for (const O of ours.lods.filter((L) => /^(res |Shadow |Fire)/.test(L.name))) {
  const parts = [];
  for (const [t, [x0, x1, y0, y1, z0, z1]] of Object.entries(BOXES)) {
    const left = O.faces.filter((f) => f.v.slice(0, f.n).every((v) => { const p = m.pt(O, v[0]); return p[0] >= x0 && p[0] <= x1 && p[1] >= y0 && p[1] <= y1 && p[2] >= z0 && p[2] <= z1; }));
    if (left.length) parts.push(`${t} ${left.length}`);
  }
  if (parts.length) console.log(`  ${O.name.padEnd(16)} ${parts.join(', ')}`);
}
console.log(bad ? `итог: ошибок ${bad}` : 'итог: ошибок 0');
if (bad) process.exitCode = 1;
