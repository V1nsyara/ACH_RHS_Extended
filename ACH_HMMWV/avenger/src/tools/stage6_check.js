// Этап 6: сверка MLOD Avenger с декомпилированным ODOL (Dep3d после Binarize): LOD'ы, грани, выделения, прокси, масса,
// точки Memory и HitPoints, кости и анимации, порядок материалов против RHS.
// node stage6_check.js <MLOD.p3d> <декомпилированный.p3d> <декомпилированный model.cfg> <rhs mlod.p3d> [--json <выход>]
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const { misplaced } = require('../../../../_kit/lib/face_order.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const [SRC, DEC, CFG, REF] = process.argv.slice(2);
if (!REF) throw new Error('node stage6_check.js <mlod> <dec.p3d> <dec model.cfg> <rhs.p3d>');
const CLASS = 'ACH_HMMWV_Avenger';
const a = M.read(SRC), b = M.read(DEC), ref = M.read(REF);
const bl = new Map(b.lods.map(L => [L.name, L]));
const names = (L) => new Set(M.selections(L).map(s => s.name.toLowerCase()));
const mass = (L) => { const t = L.tags.find(t => t.name === '#Mass#'); let s = 0; if (t) for (let i = 0; i < t.data.length; i += 4) s += t.data.readFloatLE(i); return s; };
const report = { lods: [], problems: [] };
const bad = (s) => { report.problems.push(s); console.log('  !! ' + s); };
for (const A of a.lods) {
  const B = bl.get(A.name);
  if (!B) { bad('нет LOD ' + A.name + ' после Binarize'); continue; }
  const row = { lod: A.name, faces: [A.faces.length, B.faces.length] };
  const x = names(A), y = names(B);
  const lost = [...x].filter(n => !y.has(n) && !/^proxy:/.test(n));
  const proxies = [x, y].map(s => [...s].filter(n => n.startsWith('proxy:')).length);
  row.lostSelections = lost.length; row.proxies = proxies;
  const shadow = /^Shadow/.test(A.name);
  if (!shadow && A.faces.length !== B.faces.length) bad(`${A.name}: граней ${A.faces.length} -> ${B.faces.length}`);
  if (lost.length) bad(`${A.name}: пропали выделения (${lost.length}): ${lost.slice(0, 10).join(', ')}`);
  if (proxies[0] !== proxies[1]) bad(`${A.name}: прокси ${proxies[0]} -> ${proxies[1]}`);
  if (A.name === 'Geometry' && Math.abs(mass(A) - mass(B)) > 2) bad(`масса ${mass(A)} -> ${mass(B)}`);
  if (A.name === 'Memory' || A.name === 'HitPoints') {
    const sa = M.selections(A), sb = M.selections(B);
    let moved = 0, missing = 0;
    for (const s of sa) {
      const t = sb.find(q => q.name.toLowerCase() === s.name.toLowerCase());
      if (!t) { missing++; continue; }
      if (t.pts.length !== s.pts.length) { bad(`${A.name}: ${s.name} точек ${s.pts.length} -> ${t.pts.length}`); continue; }
      // каждая точка MLOD должна найтись в ODOL не дальше 2 мм
      const far = s.pts.some(i => !t.pts.some(j => Math.hypot(...M.pt(A, i).map((v, k) => v - M.pt(B, j)[k])) < 0.002));
      if (far) { moved++; if (moved < 4) bad(`${A.name}: ${s.name} сдвинулась`); }
    }
    row.points = { selections: sa.length, missing, moved };
  }
  if (/^(res \d|View)/.test(A.name)) {
    const rf = ref.lods.find(l => l.name === (A.name === 'View Gunner' ? 'res 1' : A.name));
    // порядок материалов самой RHS в ODOL — как в модели донора (свои грани из сравнения убраны)
    const rhsOnly = G.toLod({ ...G.fromLod(B), faces: G.fromLod(B).faces.filter(f => !/ach_hmmwv/i.test(f.mat || '')) }, () => true);
    row.misplacedInOdol = misplaced(rhsOnly, rf, {});
    if (row.misplacedInOdol) bad(`${A.name}: материалы RHS в ODOL не на месте: ${row.misplacedInOdol}`);
    // свои стёкла — после своей краски: иначе краска за стеклом белеет
    const mats = B.faces.map(f => (f.mat || '').toLowerCase());
    const firstGlass = mats.findIndex(m => /ach_hmmwv_av_window/.test(m)), lastPaint = mats.map(m => /ach_hmmwv_av\.rvmat$/.test(m)).lastIndexOf(true);
    row.windowAfterPaint = firstGlass < 0 || firstGlass > lastPaint;
    if (!row.windowAfterPaint) bad(`${A.name}: стекло фонаря в ODOL раньше своей краски`);
  }
  report.lods.push(row);
  console.log(A.name.padEnd(16), 'граней', row.faces.join(' -> '), '| выделений пропало', lost.length, '| прокси', proxies.join(' -> '),
    row.misplacedInOdol === undefined ? '' : '| материалы RHS не на месте ' + row.misplacedInOdol + ', стекло после краски ' + (row.windowAfterPaint ? 'да' : 'НЕТ'));
}
// ---------- кости с гранями в res 1 ----------
const sels = M.selections(bl.get('res 1'));
const must = ['otocvez', 'otochlaven', 'zasleh', 'aerial_1', 'aerial_2', 'camo_av', ...Array.from({ length: 8 }, (_, i) => 'av_stg' + (i + 1))];
for (const n of must) if (!sels.find(s => s.name.toLowerCase() === n && s.pts.length)) bad('в res 1 нет выделения ' + n);
// ---------- model.cfg ----------
const cfg = fs.readFileSync(CFG, 'utf8');
const at = cfg.search(new RegExp('class ' + CLASS + '\\b(?!_)', 'i'));
const need = ['mainturret', 'maingun', 'av_flash_rot', ...Array.from({ length: 8 }, (_, i) => 'av_stg_hide_' + (i + 1)), 'ani_door_1', 'ani_door_2', 'steeringwheel'];
const lost = need.filter(n => !new RegExp('class ' + n + '\\b', 'i').test(cfg));
if (at < 0) bad('в model.cfg после Dep3d нет класса ' + CLASS);
if (lost.length) bad('в model.cfg нет анимаций: ' + lost.join(', '));
report.animations = [...cfg.matchAll(/type\s*=/g)].length;
console.log('анимаций в model.cfg после Binarize:', report.animations);
console.log(report.problems.length ? `замечаний: ${report.problems.length}` : 'замечаний нет');
if (process.argv.includes('--json')) fs.writeFileSync(process.argv[process.argv.indexOf('--json') + 1], JSON.stringify(report, null, 1));
