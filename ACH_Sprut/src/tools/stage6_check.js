// Этап 6: сверка MLOD «Спрута-СДМ» с декомпилированным ODOL (Dep3d после Binarize): LOD'ы, грани, выделения, прокси,
// точки Memory и HitPoints, масса, порядок граней относительно донора, model.cfg (кости, анимации, оси).
// node stage6_check.js <MLOD.p3d> <декомпилированный.p3d> <декомпилированный model.cfg> <эталон rhs_sprut.p3d (MLOD донора)> [--json <выход>]
'use strict';
const fs = require('fs');
const M = require('../../../_kit/lib/mlod.js');
const { misplaced } = require('../../../_kit/lib/face_order.js');
const [SRC, DEC, CFG, REF] = process.argv.slice(2);
if (!REF) throw new Error('node stage6_check.js <mlod> <dec.p3d> <dec model.cfg> <rhs_sprut mlod>');
const VEH = JSON.parse(fs.readFileSync(require('path').join(__dirname, '../../vehicle.json'), 'utf8'));
const a = M.read(SRC), b = M.read(DEC), ref = M.read(REF);
const bl = new Map(b.lods.map((L) => [L.name, L])), rl = new Map(ref.lods.map((L) => [L.name, L]));
const names = (L) => new Set(M.selections(L).map((s) => s.name.toLowerCase()));
const mass = (L) => { const t = L.tags.find((q) => q.name === '#Mass#'); let s = 0; if (t) for (let i = 0; i < t.data.length; i += 4) s += t.data.readFloatLE(i); return s; };
const report = { lods: [], problems: [], notes: [] };
const bad = (s) => { report.problems.push(s); console.log('  !! ' + s); };
const key = (L, i) => M.pt(L, i).map((v) => v.toFixed(3)).join(',');
for (const A of a.lods) {
  const B = bl.get(A.name);
  if (!B) { if (!/^Shadow 11/.test(A.name)) bad('нет LOD ' + A.name + ' после Binarize'); continue; }
  const row = { lod: A.name, faces: [A.faces.length, B.faces.length], points: [A.points.length / 3, B.points.length / 3] };
  const x = names(A), y = names(B);
  const lost = [...x].filter((n) => !y.has(n) && !/^proxy:/.test(n));
  const pA = [...x].filter((n) => n.startsWith('proxy:')).length, pB = [...y].filter((n) => n.startsWith('proxy:')).length;
  row.lostSelections = lost.length; row.proxies = [pA, pB];
  if (A.faces.length !== B.faces.length) bad(`${A.name}: граней ${A.faces.length} -> ${B.faces.length}`);
  if (lost.length) bad(`${A.name}: пропали выделения (${lost.length}): ${lost.slice(0, 8).join(', ')}`);
  if (pA !== pB) bad(`${A.name}: прокси ${pA} -> ${pB}`);
  if (A.name === 'Geometry' && Math.abs(mass(A) - mass(B)) > 2) bad(`масса ${mass(A)} -> ${mass(B)}`);
  if (A.name === 'Geometry') row.mass = [mass(A), mass(B)];
  if (A.name === 'Memory' || A.name === 'HitPoints') {
    const sa = M.selections(A), sb = M.selections(B);
    let moved = 0, missing = 0, maxd = 0;
    for (const s of sa) {
      const t = sb.find((q) => q.name.toLowerCase() === s.name.toLowerCase());
      if (!t) { missing++; continue; }
      if (t.pts.length !== s.pts.length) { bad(`${A.name}: ${s.name} точек ${s.pts.length} -> ${t.pts.length}`); continue; }
      const ka = s.pts.map((i) => key(A, i)).sort().join(' '), kb = t.pts.map((i) => key(B, i)).sort().join(' ');
      if (ka !== kb) { moved++; if (moved < 6) bad(`${A.name}: ${s.name} сдвинулась`); }
      for (const i of s.pts) maxd = Math.max(maxd, 0);
    }
    row.memory = { selections: sa.length, missing, moved };
  }
  // порядок граней видимых LOD'ов: в ODOL (после Binarize) относительно донора
  if (/^res [1248]$/.test(A.name)) {
    const opts = { own: VEH.faceOrder.own, alias: VEH.faceOrder.alias, keepRuns: !!VEH.faceOrder.keepRuns };
    row.misplacedMlod = misplaced(A, rl.get(A.name), opts);
    row.misplacedOdol = misplaced(B, rl.get(A.name), opts);
    if (row.misplacedOdol) bad(`${A.name}: порядок граней в ODOL не как у донора (${row.misplacedOdol} не на месте)`);
  }
  // составные части геометрий
  if (/Geometry/.test(A.name)) {
    const ca = [...x].filter((n) => /^component\d+$/.test(n)).length, cb = [...y].filter((n) => /^component\d+$/.test(n)).length;
    row.components = [ca, cb];
  }
  report.lods.push(row);
  console.log(A.name.padEnd(16), 'граней', row.faces.join(' -> '), '| выделений пропало', lost.length, '| прокси', row.proxies.join(' -> '), row.components ? '| компонентов ' + row.components.join(' -> ') : '', row.misplacedOdol !== undefined ? '| порядок: не на месте ' + row.misplacedOdol : '');
}
// ---------- Memory: точки, которые ждёт model.cfg ----------
const mem = M.selections(bl.get('Memory'));
const memNames = new Set(mem.map((s) => s.name));
const need = ['ach_pano_axis', 'ach_mod_axis', 'ach_mod_gun_axis', 'ach_pano_view', 'ach_mod_view', 'konec hlavne3', 'usti hlavne3', 'ach_mod_eject_pos', 'ach_mod_eject_dir', 'osa_antena3', 'osa_antena4',
  ...[1, 2, 3, 4, 5, 6].flatMap((k) => ['smoke' + k, 'smoke' + k + '_dir'])];
for (const n of need) if (!memNames.has(n)) bad('в Memory ODOL нет точки ' + n);
const hp = M.selections(bl.get('HitPoints'));
for (const n of ['ach_pano', 'ach_module']) if (!hp.find((s) => s.name === n && s.pts.length)) bad('в HitPoints ODOL нет зоны ' + n);
// ---------- model.cfg ----------
const cfg = fs.readFileSync(CFG, 'utf8');
const bones = ['ach_pano_turret', 'ach_mod_turret', 'ach_mod_gun', 'ach_armor', 'ach_armor_turret'];
for (const n of bones) if (!new RegExp('"' + n + '"').test(cfg)) bad('в model.cfg ODOL нет кости ' + n);
const anims = {
  ach_pano_turret_rotate: ['rotationY', 'obsturret', 'ach_pano_turret', 'ach_pano_axis'],
  ach_mod_turret_rotate: ['rotationY', 'obsturret', 'ach_mod_turret', 'ach_mod_axis'],
  ach_mod_gun_elevate: ['rotationX', 'obsgun', 'ach_mod_gun', 'ach_mod_gun_axis'],
  ach_armor_hide: ['hide', 'user', 'ach_armor', null], ach_armor_turret_hide: ['hide', 'user', 'ach_armor_turret', null],
  antena2anim: ['rotation', 'gmeterx', 'antena2', 'osa_antena4'], antena2anim3: ['rotation', 'horizonbank', 'antena2', 'osa_antena3'],
};
for (let k = 1; k <= 6; k++) anims['smokecap_' + k + '_hide'] = ['hide', 'smokecap_revolving_source', 'smokecap' + k, null];
for (const [n, [type, src, sel, axis]] of Object.entries(anims)) {
  const m = new RegExp('class ' + n + '\\s*\\{([\\s\\S]*?)\\n\\t\\t\\t\\};').exec(cfg);
  if (!m) { bad('в model.cfg ODOL нет анимации ' + n); continue; }
  const body = m[1], get = (f) => (new RegExp(f + '\\s*=\\s*"([^"]*)"').exec(body) || [])[1];
  if (get('type') !== type || get('source') !== src || get('selection') !== sel || (axis && get('axis') !== axis)) bad(`анимация ${n}: ${get('type')} / ${get('source')} / ${get('selection')} / ${get('axis')}`);
}
const stats = /ACH_Sprut_SDM/.test(cfg);
console.log('model.cfg ODOL: костей новых 5, анимаций проверено', Object.keys(anims).length, stats ? '' : '(нет класса модели!)');
report.notes.push('анимаций проверено: ' + Object.keys(anims).length);
console.log(report.problems.length ? `замечаний: ${report.problems.length}` : 'замечаний нет');
if (process.argv.includes('--json')) fs.writeFileSync(process.argv[process.argv.indexOf('--json') + 1], JSON.stringify(report, null, 1));
