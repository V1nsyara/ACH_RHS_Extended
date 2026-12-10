// Per-LOD: textures of faces fully inside the clean turret bones, and turret-textured faces outside them.
// usage: node turret_tex_stats.js <mlod.p3d>
'use strict';
const m = require('./mlod.js');
const M = m.read(process.argv[2]);
const CLEAN = ['otocvez', 'otochlaven', 'damagehlaven', 'recoil', 'damagevez', 'damageturret', 'mainsight', 'smokecap1', 'smokecap2', 'smokecap3', 'smokecap4', 'smokecap5'];
const short = (s) => s.split('\\').pop() || '-';
for (const L of M.lods) {
  const S = m.selections(L); const nP = L.points.length / 3; const inT = new Uint8Array(nP);
  for (const s of S) if (CLEAN.includes(s.name)) s.pts.forEach(p => { inT[p] = 1; });
  const get = (n) => { const s = S.find(x => x.name === n); return s ? s.pts.length : '-'; };
  const all = new Map(), outside = new Map();
  for (const f of L.faces) {
    const pts = f.v.slice(0, f.n).map(v => v[0]); const t = short(f.tex) + '|' + short(f.mat);
    if (pts.every(p => inT[p])) all.set(t, (all.get(t) || 0) + 1);
    else if (/turret/.test(f.tex + f.mat)) outside.set(t, (outside.get(t) || 0) + 1);
  }
  if (!all.size && !outside.size) continue;
  console.log(`\n[${L.name}] smokecap6=${get('smokecap6')} zasleh=${get('zasleh')} zasleh_1=${get('zasleh_1')} otocvez=${get('otocvez')}`);
  console.log('  in turret bones: ' + [...all].map(([k, v]) => k + '×' + v).join('; '));
  if (outside.size) console.log('  turret-textured OUTSIDE: ' + [...outside].map(([k, v]) => k + '×' + v).join('; '));
}
