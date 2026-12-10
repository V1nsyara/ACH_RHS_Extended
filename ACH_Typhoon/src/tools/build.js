// Build ACH_Typhoon.pbo (one PBO, prefix ACH_Typhoon).
//  1. sandbox  <work>/src : ACH_Typhoon (addons/ACH_Typhoon: MLOD models + model.cfg + config + data) + a3 (files of
//              the game referenced by the models, src/tools/extract_a3_refs.js) -> Binarize resolves every texture/material
//  2. Binarize <work>/src -> <work>/out   (ODOL models, binarized rvmats)
//  3. pack dir <work>/pack/ACH_Typhoon : ODOL *.p3d, config.cpp (text), data/*.paa + binarized *.rvmat, ui/*, functions/*
//              (no model.cfg, no MLOD)
//  4. Addon Builder -packonly -prefix=ACH_Typhoon -> <work>/pbo/ACH_Typhoon.pbo   [--install <addons dir>]
// usage: node build.js <work dir> <a3refs dir> [--install <addons dir>]
'use strict';
console.warn('ВНИМАНИЕ: старая сборка, без исправлений fix_geometry (2026-12-04). Для пака собирать: node _kit/vkit.js build ACH_Typhoon');
const fs = require('fs'), path = require('path'), cp = require('child_process');
const [, , work, a3refs] = process.argv;
const inst = (() => { const i = process.argv.indexOf('--install'); return i >= 0 ? process.argv[i + 1] : null; })();
const ROOT = path.resolve(__dirname, '..', '..');
const ADDON = path.join(ROOT, 'addons', 'ACH_Typhoon');
const TOOLS = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools';
const rm = (p) => fs.rmSync(p, { recursive: true, force: true });
const cpdir = (a, b, filter = () => true) => { fs.mkdirSync(b, { recursive: true }); for (const e of fs.readdirSync(a, { withFileTypes: true })) { const s = path.join(a, e.name), d = path.join(b, e.name); if (e.isDirectory()) cpdir(s, d, filter); else if (filter(e.name)) fs.copyFileSync(s, d); } };
const step = (t) => console.log(`\n== ${t}`);

rm(work); const src = path.join(work, 'src'), out = path.join(work, 'out'), pack = path.join(work, 'pack', 'ACH_Typhoon'), pbo = path.join(work, 'pbo');
step('sandbox');
const A = path.join(src, 'ACH_Typhoon');
cpdir(ADDON, A);
// anim/*.rtm are already binarized (BMTR, src/tools/anim/mkpose.js): kept out of Binarize, packed as they are
rm(path.join(A, 'anim'));
// no game .p3d in the sandbox: Binarize crashes (0xC0000005) on already binarized proxy models; they are not needed
cpdir(path.join(a3refs, 'a3'), path.join(src, 'a3'), (n) => !/\.p3d$/i.test(n));
// RHS AFRF files referenced by ACH_Typhoon_K4386_Kord (its Kord keeps RHS texture paths): Binarize sandbox only, never
// packed. Put rhsafrf\addons\rhs_heavyweapons\mg\bis_kord\data\kord_body* into <a3refs>\rhsafrf\... (from rhs_heavyweapons.pbo).
if (fs.existsSync(path.join(a3refs, 'rhsafrf'))) cpdir(path.join(a3refs, 'rhsafrf'), path.join(src, 'rhsafrf'), (n) => !/\.p3d$/i.test(n));
const models = fs.readdirSync(ADDON).filter(f => /\.p3d$/i.test(f));
console.log(`${models.length} models: ${models.join(', ')}`);
// Fire Geometry armour: vanilla armour/glass_armored -> ACH_Typhoon_pen_* (fixed 22 mm RHA, src/tools/fire_armor.js)
for (const m of models) {
  const px = require('./fire_proxies').addProxies(path.join(A, m));   // crew proxies into the Fire Geometry (crewVulnerable=0)
  if (px.length) console.log(`  fire proxies ${m}: ${px.join(' ')}`);
  const c = require('./fire_armor').remap(path.join(A, m));
  if (Object.keys(c).length) console.log(`  fire armour ${m}: ${Object.entries(c).map(([k, n]) => `${n} ${path.basename(k, '.rvmat')}`).join(', ')}`);
}
// missing reflector points in Memory ("P svetlo", "cargo_light_1"): such lights shone from the model origin under the
// truck (src/tools/memory_lights.js, 2026-11-16)
for (const m of models) {
  const ml = require('./memory_lights').fix(path.join(A, m));
  if (ml.length) console.log(`  memory lights ${m}: ${ml.join(' ')}`);
  // DShKM turret faces into "zbytek" (HitBody visual): without it the turret kept clean materials when damaged
  // (src/tools/damage_sel.js, 2026-11-16)
  const ds = require('./damage_sel').fix(path.join(A, m));
  if (ds.length) console.log(`  damage zbytek ${m}: ${ds.join(', ')}`);
}
// alpha faces (glass last) to the end of the visual LODs: parts appended after the glass rendered white through it
// (src/tools/sort_alpha.js, 2026-11-15)
for (const m of models) {
  const s = require('./sort_alpha').sort(path.join(A, m));
  if (Object.keys(s).length) console.log(`  alpha sort ${m}: ${Object.entries(s).map(([k, n]) => `${k} ${n}`).join(', ')}`);
}

step('binarize');
fs.mkdirSync(out, { recursive: true });
const r = cp.spawnSync(path.join(TOOLS, 'Binarize', 'binarize_x64.exe'), ['-targetBonesInterval=56', '-maxProcesses=4', '-always', '-silent',
  `-textures=${path.join(work, 'tex')}`, `-binPath=${path.join(TOOLS, 'Binarize')}`, src, out], { cwd: src, encoding: 'latin1', maxBuffer: 1 << 28 });
fs.writeFileSync(path.join(work, 'binarize_err.txt'), r.stderr || '');
const errs = (r.stderr || '').split(/\r?\n/).filter(l => /Warning:|Error/.test(l) && !/PreloadConfig|page file|procedural|Suspicious values in the UV set 1|shared with parent bone|very small normal/.test(l) && /ach_typhoon/i.test(l));
const uniq = new Map(); for (const l of errs) { const k = l.replace(/^\s*[\d:]+\s*/, '').replace(/^.*?ach_typhoon\\/i, ''); uniq.set(k, (uniq.get(k) || 0) + 1); }
console.log(`exit ${r.status}; ACH_Typhoon warnings/errors: ${errs.length} (${uniq.size} distinct)`);
[...uniq].slice(0, 40).forEach(([k, n]) => console.log(`  ${n > 1 ? n + 'x ' : ''}${k}`));
const bad = models.filter(m => { const f = path.join(out, 'ACH_Typhoon', m); return !fs.existsSync(f) || fs.readFileSync(f).slice(0, 4).toString() !== 'ODOL'; });
if (bad.length) throw new Error('no ODOL produced for ' + bad.join(', '));

step('pack dir');
for (const m of models) { fs.mkdirSync(pack, { recursive: true }); fs.copyFileSync(path.join(out, 'ACH_Typhoon', m), path.join(pack, m)); }
fs.copyFileSync(path.join(ADDON, 'config.cpp'), path.join(pack, 'config.cpp'));
fs.mkdirSync(path.join(pack, 'data'), { recursive: true });
for (const f of fs.readdirSync(path.join(ADDON, 'data'))) {
  if (/\.(paa|bisurf)$/i.test(f)) fs.copyFileSync(path.join(ADDON, 'data', f), path.join(pack, 'data', f));
  else if (/\.rvmat$/i.test(f)) { const b = path.join(out, 'ACH_Typhoon', 'data', f); fs.copyFileSync(fs.existsSync(b) ? b : path.join(ADDON, 'data', f), path.join(pack, 'data', f)); }
}
cpdir(path.join(ADDON, 'ui'), path.join(pack, 'ui'));
cpdir(path.join(ADDON, 'functions'), path.join(pack, 'functions'));
if (fs.existsSync(path.join(ADDON, 'anim'))) cpdir(path.join(ADDON, 'anim'), path.join(pack, 'anim'));
const list = (d, p = '') => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? list(path.join(d, e.name), p + e.name + '/') : [`${p}${e.name}`]);
const files = list(pack); console.log(`${files.length} files; models: ${files.filter(f => /\.p3d$/i.test(f)).join(', ')}`);

step('Addon Builder -packonly');
fs.mkdirSync(pbo, { recursive: true });
const ab = cp.spawnSync(path.join(TOOLS, 'AddonBuilder', 'AddonBuilder.exe'), [pack, pbo, '-packonly', '-prefix=ACH_Typhoon', '-clear'], { encoding: 'latin1' });
console.log(`exit ${ab.status}`);
const pf = path.join(pbo, 'ACH_Typhoon.pbo'); if (!fs.existsSync(pf)) throw new Error('PBO not produced: ' + (ab.stdout || '').split(/\r?\n/).slice(-5).join(' | '));
console.log(`${pf} (${(fs.statSync(pf).size / 1048576).toFixed(1)} MB)`);
if (inst) { fs.copyFileSync(pf, path.join(inst, 'ACH_Typhoon.pbo')); console.log(`installed -> ${path.join(inst, 'ACH_Typhoon.pbo')}`); }
