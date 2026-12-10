// Build ACH_Chaborz.pbo (prefix ACH_Chaborz), after ACH_Typhoon src/tools/build.js.
//  1. sandbox <work>/src: ACH_Chaborz (addons/ACH_Chaborz: MLOD + model.cfg + config + data, no anim) + a3 + rhsafrf
//     (files of the game / RHS referenced by the model; Binarize sandbox only, never packed; no game .p3d in it)
//     ACH_Typhoon tools on the sandbox copy: sort_alpha.js (alpha faces last).
//  2. Binarize <work>/src -> <work>/out
//  3. pack dir: ODOL p3d, config.cpp + ffv_moves.hpp (text), data/*.paa + binarized *.rvmat, anim/*.rtm (BMTR as is)
//  4. Addon Builder -packonly -prefix=ACH_Chaborz -> <work>/pbo/ACH_Chaborz.pbo   [--install <mod dir>: copied to <mod dir>\addons]
// Installed into ACH 141 Pack (user's decision 2026-11-16, the pack goes to the Workshop).
// usage: node build.js <work dir> [--install "T:\Arma3\Готовая сборка для AB\ACH 141 Pack"]
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const work = process.argv[2];
const inst = (() => { const i = process.argv.indexOf('--install'); return i >= 0 ? process.argv[i + 1] : null; })();
const ROOT = path.resolve(__dirname, '..', '..');
const TYT = path.resolve(ROOT, '..', 'ACH_Typhoon', 'src', 'tools');
const ADDON = path.join(ROOT, 'addons', 'ACH_Chaborz');
const TOOLS = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools', A3 = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3';
const RHS = 'D:\\SteamLibrary\\steamapps\\workshop\\content\\107410\\843425103\\addons';
const rm = (p) => fs.rmSync(p, { recursive: true, force: true });
const cpdir = (a, b, filter = () => true) => { fs.mkdirSync(b, { recursive: true }); for (const e of fs.readdirSync(a, { withFileTypes: true })) { const s = path.join(a, e.name), d = path.join(b, e.name); if (e.isDirectory()) cpdir(s, d, filter); else if (filter(e.name)) fs.copyFileSync(s, d); } };
const step = (t) => console.log(`\n== ${t}`);

rm(work); const src = path.join(work, 'src'), out = path.join(work, 'out'), pack = path.join(work, 'pack', 'ACH_Chaborz'), pbo = path.join(work, 'pbo');
step('sandbox');
const A = path.join(src, 'ACH_Chaborz');
cpdir(ADDON, A); rm(path.join(A, 'anim'));
const models = fs.readdirSync(ADDON).filter(f => /\.p3d$/i.test(f));
// game files referenced by the models (ACH_Typhoon list_refs.js + extract_a3_refs.js)
const a3refs = path.join(work, 'a3refs');
models.forEach((m, i) => {   // every model (DShKM + unarmed)
  const refs = path.join(work, `refs_${i}.json`);
  cp.execFileSync('node', [path.join(TYT, 'list_refs.js'), path.join(ADDON, m), refs], { stdio: 'inherit' });
  cp.execFileSync('node', [path.join(TYT, 'extract_a3_refs.js'), refs, A3, a3refs, path.join(TOOLS, 'CfgConvert', 'CfgConvert.exe')], { stdio: 'inherit' });
});
if (fs.existsSync(path.join(a3refs, 'a3'))) cpdir(path.join(a3refs, 'a3'), path.join(src, 'a3'), (n) => !/\.p3d$/i.test(n));
// surface files of the vanilla penetration materials (Fire Geometry): without them Binarize warns "Cannot load surface info"
{ const dpbo = path.join(A3, 'Addons', 'data_f.pbo'), dst = path.join(src, 'a3', 'data_f', 'penetration'); fs.mkdirSync(dst, { recursive: true });
  const BS = String.fromCharCode(92);
  const l = cp.execFileSync('hemtt', ['utils', 'pbo', 'inspect', dpbo], { encoding: 'utf8', maxBuffer: 1 << 26 }).split(/\r?\n/)
    .map(x => (x.split('│')[1] || '').trim()).filter(n => n.toLowerCase().startsWith('penetration' + BS) && /\.(bisurf|rvmat)$/i.test(n) && n.split(BS).length === 2);
  for (const n of l) cp.execFileSync('hemtt', ['utils', 'pbo', 'extract', dpbo, n, path.join(dst, n.split(BS)[1])], { stdio: 'ignore' });
  console.log(`a3 penetration: ${l.length} files`); }
// RHS data used by the DShKM and the PKP (texture paths kept from RHS)
for (const [pboName, dir] of [['rhs_heavyweapons', 'dshkm\\data'], ['rhs_weapons', 'pkp_bis\\data']]) {
  const dst = path.join(src, 'rhsafrf', 'addons', pboName, dir); fs.mkdirSync(dst, { recursive: true });
  const list = cp.execFileSync('hemtt', ['utils', 'pbo', 'inspect', path.join(RHS, pboName + '.pbo')], { encoding: 'utf8', maxBuffer: 1 << 26 })
    .split(/\r?\n/).map(l => (l.split('│')[1] || '').trim()).filter(n => n.toLowerCase().startsWith(dir.toLowerCase() + '\\'));
  for (const n of list) cp.execFileSync('hemtt', ['utils', 'pbo', 'extract', path.join(RHS, pboName + '.pbo'), n, path.join(dst, path.basename(n.replace(/\\/g, '/')))], { stdio: 'ignore' });
  console.log(`rhs ${pboName}\\${dir}: ${list.length} files`);
}
for (const m of models) {
  const s = require(path.join(TYT, 'sort_alpha')).sort(path.join(A, m));
  if (Object.keys(s).length) console.log(`  alpha sort ${m}: ${Object.entries(s).map(([k, n]) => `${k} ${n}`).join(', ')}`);
}

step('binarize');
fs.mkdirSync(out, { recursive: true });
const r = cp.spawnSync(path.join(TOOLS, 'Binarize', 'binarize_x64.exe'), ['-targetBonesInterval=56', '-maxProcesses=4', '-always', '-silent',
  `-textures=${path.join(work, 'tex')}`, `-binPath=${path.join(TOOLS, 'Binarize')}`, src, out], { cwd: src, encoding: 'latin1', maxBuffer: 1 << 28 });
fs.writeFileSync(path.join(work, 'binarize_err.txt'), (r.stdout || '') + '\n' + (r.stderr || ''));
const lines = ((r.stdout || '') + '\n' + (r.stderr || '')).split(/\r?\n/);
const errs = lines.filter(l => /Warning:|Error/.test(l) && !/PreloadConfig|page file|procedural|Suspicious values in the UV set 1|shared with parent bone|very small normal/.test(l) && /ach_chaborz/i.test(l));
const uniq = new Map(); for (const l of errs) { const k = l.replace(/^\s*[\d:]+\s*/, '').replace(/^.*?ach_chaborz\\/i, ''); uniq.set(k, (uniq.get(k) || 0) + 1); }
console.log(`exit ${r.status}; ACH_Chaborz warnings/errors: ${errs.length} (${uniq.size} distinct)`);
[...uniq].slice(0, 40).forEach(([k, n]) => console.log(`  ${n > 1 ? n + 'x ' : ''}${k}`));
const bad = models.filter(m => { const f = path.join(out, 'ACH_Chaborz', m); return !fs.existsSync(f) || fs.readFileSync(f).slice(0, 4).toString() !== 'ODOL'; });
if (bad.length) throw new Error('no ODOL produced for ' + bad.join(', '));

step('pack dir');
fs.mkdirSync(path.join(pack, 'data'), { recursive: true });
for (const m of models) fs.copyFileSync(path.join(out, 'ACH_Chaborz', m), path.join(pack, m));
for (const f of ['config.cpp', 'ffv_moves.hpp']) fs.copyFileSync(path.join(ADDON, f), path.join(pack, f));
for (const f of fs.readdirSync(path.join(ADDON, 'data'))) {
  if (/\.paa$/i.test(f)) fs.copyFileSync(path.join(ADDON, 'data', f), path.join(pack, 'data', f));
  else if (/\.rvmat$/i.test(f)) { const b = path.join(out, 'ACH_Chaborz', 'data', f); fs.copyFileSync(fs.existsSync(b) ? b : path.join(ADDON, 'data', f), path.join(pack, 'data', f)); }
}
cpdir(path.join(ADDON, 'anim'), path.join(pack, 'anim'));
if (fs.existsSync(path.join(ADDON, 'ui'))) cpdir(path.join(ADDON, 'ui'), path.join(pack, 'ui'));
const list = (d, p = '') => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? list(path.join(d, e.name), p + e.name + '/') : [`${p}${e.name}`]);
console.log(`${list(pack).length} files`);

step('Addon Builder -packonly');
fs.mkdirSync(pbo, { recursive: true });
const ab = cp.spawnSync(path.join(TOOLS, 'AddonBuilder', 'AddonBuilder.exe'), [pack, pbo, '-packonly', '-prefix=ACH_Chaborz', '-clear'], { encoding: 'latin1' });
console.log(`exit ${ab.status}`);
const pf = path.join(pbo, 'ACH_Chaborz.pbo'); if (!fs.existsSync(pf)) throw new Error('PBO not produced: ' + (ab.stdout || '').split(/\r?\n/).slice(-5).join(' | '));
console.log(`${pf} (${(fs.statSync(pf).size / 1048576).toFixed(1)} MB)`);
if (inst) {
  fs.mkdirSync(path.join(inst, 'addons'), { recursive: true });
  fs.copyFileSync(pf, path.join(inst, 'addons', 'ACH_Chaborz.pbo'));
  const mc = path.join(inst, 'mod.cpp');
  if (!fs.existsSync(mc)) fs.writeFileSync(mc, 'name = "ACH Chaborz";\r\nauthor = "ACH";\r\ntooltip = "Chaborz M-6";\r\n');
  console.log(`installed -> ${path.join(inst, 'addons', 'ACH_Chaborz.pbo')}`);
}
