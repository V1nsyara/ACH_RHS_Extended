// Print light-related memory points (and their bones) for each model.
// usage: node probe_lights.js <model.p3d>...
const M = require('./mlod');
for (const f of process.argv.slice(2)) {
  const m = M.read(f); console.log('==', f.split(/[\/]/).pop());
  const mem = m.lods.find(L => L.name === 'Memory');
  const sels = M.selections(mem);
  for (const s of sels) {
    if (!/svetl|reverse|light|zadni|brzd|stop|backlight/i.test(s.name)) continue;
    const c = s.pts.map(i => M.pt(mem, i).map(v => v.toFixed(3)).join(',')).join(' | ');
    console.log(`  ${s.name.padEnd(24)} n=${s.pts.length}  ${c.slice(0, 200)}`);
  }
}
