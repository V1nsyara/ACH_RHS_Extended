// Print Memory points (named selections with their coordinates) and proxy positions of an MLOD.
// usage: node probe_points.js <p3d> [lodName=Memory] [--proxies "res 1"]
const m = require(process.env.TYPHOON_TOOLS + '/mlod.js');
const [file, lodName = 'Memory'] = process.argv.slice(2);
const M = m.read(file);
const L = M.lods.find(l => l.name === lodName); const nP = L.points.length / 3;
for (const t of L.tags) {
  if (t.name.startsWith('#') || t.data.length < nP) continue;
  const ids = []; for (let i = 0; i < nP; i++) if (t.data[i]) ids.push(i);
  if (!ids.length) continue;
  if (t.name.startsWith('proxy:')) {          // proxy triangle: first point = position
    const fi = L.faces.findIndex(f => f.v.slice(0, f.n).every(v => t.data[v[0]]));
    const f = L.faces[fi]; const p = f.v.slice(0, 3).map(v => m.pt(L, v[0]));
    console.log(t.name.padEnd(60), p.map(q => q.map(x => x.toFixed(3)).join(',')).join(' | '));
  } else if (lodName === 'Memory') console.log(t.name.padEnd(36), ids.slice(0, 4).map(i => m.pt(L, i).map(x => x.toFixed(3)).join(',')).join(' | '));
}
