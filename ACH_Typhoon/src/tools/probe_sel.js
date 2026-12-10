// List which LODs carry a named selection and its point/face counts (+ first points).
// usage: node probe_sel.js <model.p3d> <regex>
const M = require('./mlod');
const m = M.read(process.argv[2]); const re = new RegExp(process.argv[3], 'i');
for (const L of m.lods) for (const s of M.selections(L)) if (re.test(s.name))
  console.log(`${L.name.padEnd(14)} ${s.name.padEnd(20)} pts=${s.pts.length} faces=${s.faces.length}  ${s.pts.slice(0, 3).map(i => M.pt(L, i).map(v => v.toFixed(3)).join(',')).join(' | ')}`);
