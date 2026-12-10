// Per visual LOD: how many faces of each material are in the damage selection(s) (HitPoints visual=, default zbytek).
// usage: node probe_damage_sel.js <model.p3d> [matRegex] [sel1,sel2,...]
const M = require('./mlod');
const [, , file, mre = '.', sl = 'zbytek'] = process.argv;
const re = new RegExp(mre, 'i'), names = sl.toLowerCase().split(',');
const m = M.read(file);
for (const L of m.lods.filter(l => /^res|View/.test(l.name))) {
  const sels = M.selections(L).filter(s => names.includes(s.name.toLowerCase()));
  const inSel = new Set(sels.flatMap(s => s.faces));
  const c = new Map();
  L.faces.forEach((f, i) => { if (!re.test(f.mat)) return; const k = f.mat.toLowerCase(); const v = c.get(k) || [0, 0]; v[0]++; if (inSel.has(i)) v[1]++; c.set(k, v); });
  console.log(L.name, [...c].map(([k, v]) => `${k.split(/[\\/]/).pop()} ${v[1]}/${v[0]}`).join('  '));
}
