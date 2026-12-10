// Сверка собранных ODOL с исходными: оба декомпилируются Dep3d, сравниваются LOD'ы, выделения, прокси, свойства, масса и model.cfg.
// Запуск: node src/tools/compare_odol.js <папка с собранными P3D (work/pack/ACH_LAV)>
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const kit = '../../../_kit/lib/';
const M = require(kit + 'mlod.js');
const { env } = require(kit + 'env.js');

const ROOT = path.resolve(__dirname, '..', '..');
const ORIG = path.resolve(ROOT, '..', '..', 'UK3CB_Factions_Vehicles_LAV');
const built = process.argv[2];
if (!built) throw new Error('укажите папку с собранными P3D');
const TMP = path.join(os.tmpdir(), 'ach_lav_compare');
fs.rmSync(TMP, { recursive: true, force: true });
const PAIRS = [['uk3cb_lav25.p3d', 'ACH_LAV_25.p3d'], ['uk3cb_lav25_hq.p3d', 'ACH_LAV_25HQ.p3d']];
const dirs = { a: path.join(TMP, 'a_in'), b: path.join(TMP, 'b_in') };
for (const d of Object.values(dirs)) fs.mkdirSync(d, { recursive: true });
for (const [o, n] of PAIRS) { fs.copyFileSync(path.join(ORIG, o), path.join(dirs.a, o)); fs.copyFileSync(path.join(built, n), path.join(dirs.b, n)); }
for (const k of ['a', 'b']) cp.execFileSync(env().dep3d, [dirs[k], '-o', path.join(TMP, k)], { stdio: 'ignore' });

const names = (L) => L.tags.filter(t => !t.name.startsWith('#')).map(t => t.name.toLowerCase()).sort();
const mass = (L) => { const t = L.tags.find(t => t.name === '#Mass#'); let s = 0; if (t) for (let i = 0; i < t.data.length; i += 4) s += t.data.readFloatLE(i); return Math.round(s); };
const diff = (x, y) => x.filter(v => !y.includes(v));
let problems = 0;
const say = (s) => { problems++; console.log('  ' + s); };
for (const [o, n] of PAIRS) {
  console.log(`== ${n}`);
  const a = M.read(path.join(TMP, 'a', o)), b = M.read(path.join(TMP, 'b', n));
  const bl = new Map(b.lods.map(L => [L.name, L]));
  if (a.lods.length !== b.lods.length) say(`LOD'ов ${a.lods.length} -> ${b.lods.length}`);
  for (const A of a.lods) {
    const B = bl.get(A.name);
    if (!B) { say(`нет LOD ${A.name}`); continue; }
    const out = [];
    if (A.faces.length !== B.faces.length) out.push(`граней ${A.faces.length} -> ${B.faces.length}`);
    if (A.points.length !== B.points.length) out.push(`точек ${A.points.length / 3} -> ${B.points.length / 3}`);
    const x = names(A), y = names(B), lost = diff(x, y), more = diff(y, x);
    if (lost.length) out.push(`пропали выделения (${lost.length}): ${lost.slice(0, 8).join(', ')}`);
    if (more.length) out.push(`новые выделения (${more.length}): ${more.slice(0, 8).join(', ')}`);
    if (Math.abs(mass(A) - mass(B)) > 2) out.push(`масса ${mass(A)} -> ${mass(B)}`);
    const p = (L) => M.props(L).map(([k, v]) => `${k}=${v}`).sort().join(' ');
    if (p(A) !== p(B)) out.push(`свойства: ${p(A)} -> ${p(B)}`);
    // порядок материалов (окна)
    const key = (f) => ((f.tex || '').split('\\').pop() + '|' + (f.mat || '').split('\\').pop()).toLowerCase();
    const runs = (L) => L.faces.map(key).filter((k, i, all) => !i || all[i - 1] !== k).join(';');
    if (runs(A) !== runs(B)) out.push('порядок материалов отличается');
    if (out.length) say(`${A.name}: ${out.join('; ')}`);
  }
}
const cfgText = (k) => fs.readFileSync(path.join(TMP, k, 'model.cfg'), 'utf8').replace(/^\/\/.*$/gm, '')
  .replace(/UK3CB_LAV25_HQ_Skeleton|ACH_LAV_25HQ_Skeleton/gi, 'SKEL_HQ').replace(/UK3CB_LAV25_Skeleton|ACH_LAV_25_Skeleton/gi, 'SKEL')
  .replace(/uk3cb_lav25_hq|ACH_LAV_25HQ/gi, 'MODEL_HQ').replace(/uk3cb_lav25|ACH_LAV_25/gi, 'MODEL').toLowerCase().split(/\r?\n/).map(l => l.trim()).filter(Boolean);
const ca = cfgText('a'), cb = cfgText('b');
const count = (l) => l.reduce((m, x) => m.set(x, (m.get(x) || 0) + 1), new Map());
const ma = count(ca), mb = count(cb), changed = [];
for (const k of new Set([...ma.keys(), ...mb.keys()])) if ((ma.get(k) || 0) !== (mb.get(k) || 0)) changed.push(`${ma.get(k) || 0}->${mb.get(k) || 0}  ${k}`);
console.log(`== model.cfg: строк ${ca.length} / ${cb.length}, различающихся строк: ${changed.length}`);
changed.slice(0, 40).forEach(x => console.log('  ' + x));
console.log(`замечаний по моделям: ${problems}; декомпиляции: ${TMP}`);
