// Точки Memory и LandContact и список прокси MLOD, в координатах образца (z развёрнут).
// node mlod_points.js <модель.p3d> [regex имён]
'use strict';
const M = require('../../../_kit/lib/mlod.js');

const m = M.read(process.argv[2]);
const show = new RegExp(process.argv[3] || '.', 'i');
for (const name of ['Memory', 'LandContact']) {
  const L = m.lods.find(l => l.name === name);
  console.log('=== ' + name);
  for (const s of M.selections(L)) {
    if (!show.test(s.name)) continue;
    const v = s.pts.map(i => { const p = M.pt(L, i); return [p[0], p[1], -p[2]].map(x => x.toFixed(3)).join(','); });
    console.log(s.name, v.slice(0, 2).join(' | '), v.length > 2 ? '(+' + (v.length - 2) + ')' : '');
  }
}
for (const l of m.lods) {
  const pr = M.selections(l).filter(s => s.name.startsWith('proxy:')).map(s => s.name.replace(/^proxy:/, ''));
  if (pr.length) console.log(l.name, ':', pr.join('; '));
}
