// All textures/materials/proxies referenced by an MLOD (every LOD), plus textures referenced inside the rvmats that
// can be found locally (text or binarized rvmat; binarized ones are derapped with CfgConvert).
// usage: node list_refs.js <p3d> <out.json> [--root <dir to resolve paths>]... [--cfgconvert <exe>]
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const m = require('./mlod.js');
const args = process.argv.slice(2);
const [file, out] = args;
const roots = args.reduce((a, x, i) => (x === '--root' ? a.concat(args[i + 1]) : a), []);
const cc = (() => { const i = args.indexOf('--cfgconvert'); return i >= 0 ? args[i + 1] : null; })();
const M = m.read(file);
const tex = new Set(), mat = new Set(), prox = new Set();
const norm = (p) => p.replace(/\//g, '\\').replace(/^\\/, '').toLowerCase();
for (const L of M.lods) {
  for (const f of L.faces) { if (f.tex && !f.tex.startsWith('#')) tex.add(norm(f.tex)); if (f.mat) mat.add(norm(f.mat)); }
  for (const t of L.tags) if (t.name.startsWith('proxy:')) prox.add(norm(t.name.slice(6).replace(/\.\d+$/, '')) + '.p3d');
}
const find = (rel) => { for (const r of roots) { const p = path.join(r, rel); if (fs.existsSync(p)) return p; } return null; };
const matTex = new Map();
for (const r of mat) {
  const p = find(r); if (!p) continue;
  let txt = fs.readFileSync(p);
  if (txt.slice(0, 4).toString('latin1') === '\0raP' && cc) { const tmp = path.join(os.tmpdir(), 'rv_' + process.pid + '.txt'); cp.execFileSync(cc, ['-txt', '-dst', tmp, p], { stdio: 'ignore' }); txt = fs.readFileSync(tmp); }
  const s = txt.toString('latin1'); const found = [...s.matchAll(/texture\s*=\s*"([^"]+)"/gi)].map(x => norm(x[1])).filter(x => !x.startsWith('#'));
  matTex.set(r, found); found.forEach(t => tex.add(t));
}
const res = { textures: [...tex].sort(), materials: [...mat].sort(), proxies: [...prox].sort(), unresolvedMaterials: [...mat].filter(x => !find(x)).sort() };
fs.writeFileSync(out, JSON.stringify(res, null, 1));
const by = (arr) => { const h = {}; arr.forEach(x => { const k = x.split('\\').slice(0, 2).join('\\'); h[k] = (h[k] || 0) + 1; }); return JSON.stringify(h); };
console.log(`textures ${tex.size} ${by([...tex])}\nmaterials ${mat.size} ${by([...mat])}\nproxies ${prox.size} ${by([...prox])}\nunresolved materials: ${res.unresolvedMaterials.length}`);
