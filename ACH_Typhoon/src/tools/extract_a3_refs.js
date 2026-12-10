// Extract the a3\... files referenced by the model (reference/refs.json from list_refs.js) from the game PBOs into
// <outRoot>\a3\..., then the textures referenced inside the extracted rvmats (2 passes). Needed only as a Binarize
// sandbox (ST coordinates / texture formats), nothing of it goes into the mod.
// usage: node extract_a3_refs.js <refs.json> <arma3 dir> <outRoot> <cfgconvert exe>
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const [, , refsFile, a3dir, outRoot, cc] = process.argv;
const refs = JSON.parse(fs.readFileSync(refsFile, 'utf8'));
// PBO prefix map (lower case): read with hemtt
const pbos = {};
for (const dir of [path.join(a3dir, 'Addons')]) for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.pbo'))) {
  const name = f.replace(/\.pbo$/, '').toLowerCase(); pbos['a3\\' + name] = path.join(dir, f);
}
const pboFor = (p) => { const parts = p.split('\\'); for (let n = parts.length - 1; n >= 2; n--) { const k = parts.slice(0, n).join('\\'); if (pbos[k]) return { pbo: pbos[k], rel: parts.slice(n).join('\\') }; } return null; };
const done = new Set(), missing = [];
function extract(p) {
  if (done.has(p) || !p.startsWith('a3\\')) return; done.add(p);
  const dst = path.join(outRoot, p); if (fs.existsSync(dst)) return;
  const hit = pboFor(p); if (!hit) { missing.push(p + ' (no pbo)'); return; }
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  try { cp.execFileSync('hemtt', ['utils', 'pbo', 'extract', hit.pbo, hit.rel, dst], { stdio: 'ignore' }); } catch (e) { /* reported below */ }
  if (!fs.existsSync(dst)) missing.push(p + ` (not in ${path.basename(hit.pbo)})`);
}
const texOf = (rv) => { let b = fs.readFileSync(rv); if (b.slice(0, 4).toString('latin1') === '\0raP') { const tmp = path.join(os.tmpdir(), 'rv_x.txt'); cp.execFileSync(cc, ['-txt', '-dst', tmp, rv], { stdio: 'ignore' }); b = fs.readFileSync(tmp); }
  return [...b.toString('latin1').matchAll(/texture\s*=\s*"([^"]+)"/gi)].map(x => x[1].replace(/\//g, '\\').replace(/^\\/, '').toLowerCase()).filter(x => !x.startsWith('#')); };
for (const p of [...refs.materials, ...refs.textures, ...refs.proxies]) extract(p);
for (let pass = 0; pass < 2; pass++) for (const p of [...done].filter(x => x.endsWith('.rvmat'))) { const f = path.join(outRoot, p); if (fs.existsSync(f)) texOf(f).forEach(extract); }
const got = [...done].filter(p => fs.existsSync(path.join(outRoot, p)));
console.log(`extracted ${got.length} files into ${outRoot}; missing ${missing.length}${missing.length ? ':\n  ' + missing.join('\n  ') : ''}`);
