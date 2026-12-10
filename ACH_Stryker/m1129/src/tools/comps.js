// Разведка тел, брони и точек в зоне проёма (координаты замеров: X влево, Y вверх, Z вперёд).
// node comps.js <model.p3d>
'use strict';
const path = require('path');
const M_ = require('../../../../ACH_Typhoon/src/tools/mlod.js');
const m = M_.read(process.argv[2]);
const OPEN = { x: 0.84, z: [-3.01, -1.21] };
for (const L of m.lods) {
  const name = L.name;
  if (!/Geometry|HitPoints|Memory|LandContact/.test(name)) continue;
  console.log('=====', name, 'faces', L.faces.length);
  const sels = M_.selections(L);
  const P = (i) => { const p = M_.pt(L, i); return [p[0], p[1], -p[2]]; };
  const box = (ids) => [0, 1, 2].map(k => ids.reduce((r, i) => { const v = P(i)[k]; return [Math.min(r[0], v), Math.max(r[1], v)]; }, [1e9, -1e9]));
  const fmt = (b) => ['x', 'y', 'z'].map((n, k) => `${n} ${b[k][0].toFixed(2)}..${b[k][1].toFixed(2)}`).join(' ');
  if (/Geometry/.test(name)) {
    for (const c of sels.filter(s => /^component\d+$/i.test(s.name))) {
      const b = box(c.pts);
      if (!(b[0][0] < OPEN.x && b[0][1] > -OPEN.x && b[2][0] < OPEN.z[1] && b[2][1] > OPEN.z[0] && b[1][1] > 0.9)) continue;
      const set = new Set(c.pts);
      const others = sels.filter(s => s !== c && !/^component/i.test(s.name) && c.pts.every(p => s.pts.includes(p))).map(s => s.name);
      const fs_ = L.faces.filter(f => set.has(f.v[0][0]));
      const mats = [...new Set(fs_.map(f => path.win32.basename(f.mat || '-')))].join(',');
      console.log(c.name.padEnd(12), 'pts', c.pts.length, 'f', fs_.length, fmt(b), '|', others.join(' '), '|', mats);
    }
  } else {
    for (const s of sels) { if (!s.pts.length) continue; const b = box(s.pts); if (b[2][0] < -0.2 && b[2][1] > -3.4 && b[1][1] > 1.2) console.log(s.name.padEnd(30), s.pts.length, fmt(b)); }
  }
}
