// Этап 6: сверка MLOD LAV-AD с декомпилированным ODOL (Dep3d после Binarize): LOD'ы, грани, выделения, точки Memory, прокси, масса, model.cfg.
// node stage6_check.js <MLOD.p3d> <декомпилированный.p3d> <декомпилированный model.cfg> <КлассМодели> [--json <выход>]
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const [SRC, DEC, CFG, CLASS] = process.argv.slice(2);
if (!CLASS) throw new Error('node stage6_check.js <mlod> <dec.p3d> <dec model.cfg> <Class>');
const a = M.read(SRC), b = M.read(DEC);
const bl = new Map(b.lods.map(L => [L.name, L]));
const names = (L) => new Set(M.selections(L).map(s => s.name.toLowerCase()));
const mass = (L) => { const t = L.tags.find(t => t.name === '#Mass#'); let s = 0; if (t) for (let i = 0; i < t.data.length; i += 4) s += t.data.readFloatLE(i); return s; };
const report = { lods: [], problems: [] };
const bad = (s) => { report.problems.push(s); console.log('  !! ' + s); };
const MAIN = /^(res [1-6]|View Gunner|View Cargo|Geometry|Geometry PhysX|View Geometry|Fire Geometry|Memory|HitPoints|LandContact)$/;
for (const A of a.lods) {
  if (!MAIN.test(A.name)) continue;
  const B = bl.get(A.name);
  if (!B) { bad('нет LOD ' + A.name + ' после Binarize'); continue; }
  const row = { lod: A.name, faces: [A.faces.length, B.faces.length], points: [A.points.length / 3, B.points.length / 3] };
  const x = names(A), y = names(B);
  const lost = [...x].filter(n => !y.has(n) && !/^proxy:/.test(n));
  const proxiesA = [...x].filter(n => n.startsWith('proxy:')).length, proxiesB = [...y].filter(n => n.startsWith('proxy:')).length;
  row.lostSelections = lost.length; row.proxies = [proxiesA, proxiesB];
  if (A.faces.length !== B.faces.length && !/^res [2-6]$/.test(A.name)) bad(`${A.name}: граней ${A.faces.length} -> ${B.faces.length}`);
  if (lost.length) bad(`${A.name}: пропали выделения (${lost.length}): ${lost.slice(0, 10).join(', ')}`);
  if (proxiesA !== proxiesB) bad(`${A.name}: прокси ${proxiesA} -> ${proxiesB}`);
  if (A.name === 'Geometry' && Math.abs(mass(A) - mass(B)) > 2) bad(`масса ${mass(A)} -> ${mass(B)}`);
  if (A.name === 'Memory' || A.name === 'HitPoints') {
    const sa = M.selections(A), sb = M.selections(B);
    let moved = 0, missing = 0;
    for (const s of sa) {
      const t = sb.find(q => q.name.toLowerCase() === s.name.toLowerCase());
      if (!t) { missing++; continue; }
      if (t.pts.length !== s.pts.length) { bad(`${A.name}: ${s.name} точек ${s.pts.length} -> ${t.pts.length}`); continue; }
      const key = (L, i) => M.pt(L, i).map(v => v.toFixed(2)).join(',');
      const ka = s.pts.map(i => key(A, i)).sort().join(' '), kb = t.pts.map(i => key(B, i)).sort().join(' ');
      if (ka !== kb) { moved++; if (moved < 4) bad(`${A.name}: ${s.name} сдвинулась`); }
    }
    row.memory = { selections: sa.length, missing, moved };
  }
  report.lods.push(row);
  console.log(A.name.padEnd(16), 'граней', row.faces.join(' -> '), '| выделений пропало', lost.length, '| прокси', row.proxies.join(' -> '));
}
// ---------- bones в res 1 ----------
const R1 = bl.get('res 1'), sels = M.selections(R1);
const must = ['otocvez', 'otochlaven', 'ad_barrels', 'ad_link', 'ad_rod', 'hatch_gunner', 'hatch_commander', 'aerial_1', 'aerial_2', 'aerial_3', 'camo_ad', 'zbytek'];
for (const n of must) if (!sels.find(s => s.name.toLowerCase() === n)) bad('в res 1 нет выделения ' + n);
const tubes = sels.filter(s => /^ad_(stg|rkt)\d+$/i.test(s.name) && (s.faces.length || s.pts.length));
report.tubes = tubes.length;
console.log('труб с гранями в res 1:', tubes.length);
// ---------- model.cfg ----------
const cfg = fs.readFileSync(CFG, 'utf8');
const at = cfg.indexOf('class ' + CLASS);
if (at < 0) bad('в model.cfg после Dep3d нет класса ' + CLASS);
else {
  const open = cfg.indexOf('{', at); let d = 0, end = open;
  for (let i = open; i < cfg.length; i++) { if (cfg[i] === '{') d++; else if (cfg[i] === '}' && --d === 0) { end = i; break; } }
  const body = cfg.slice(at, end);
  const anim = [...body.matchAll(/class (\w+)\s*\{[^}]*?\}/g)].length;
  const need = ['mainturret', 'maingun', 'obsturret', 'obsgun', 'hatchgunner', 'hatchcommander', 'seat_gunner', 'seat_commander', 'ad_barrels', 'ad_link', 'ad_rod'];
  const lost = need.filter(n => !new RegExp('class ' + n + '\\b', 'i').test(body));
  if (lost.length) bad('в model.cfg нет анимаций: ' + lost.join(', '));
  const skel = /skeletonName = "([^"]+)"/.exec(body);
  console.log('model.cfg: класс', CLASS, 'скелет', skel && skel[1], 'анимаций', anim);
  report.cfg = { skeleton: skel && skel[1], animations: anim, missing: lost };
}
console.log(report.problems.length ? `замечаний: ${report.problems.length}` : 'замечаний нет');
if (process.argv.includes('--json')) fs.writeFileSync(process.argv[process.argv.indexOf('--json') + 1], JSON.stringify(report, null, 1));
