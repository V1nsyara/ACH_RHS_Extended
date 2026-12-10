// Песочница Binarize для ACH_Stryker и сам Binarize (из прежнего build.js, по образцу ACH_Chaborz).
// Только проверка этапа 6 M1128; PBO семейства собирает _kit: node _kit/vkit.js build ACH_Stryker
// <work>/src: ACH_Stryker (MLOD, model.cfg, data) + a3 и rhsusf — файлы игры и RHS, на которые ссылаются модели
// (только для Binarize, в мод не попадают). Игровых p3d в песочнице быть не должно.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const ROOT = path.resolve(__dirname, '..', '..');
const TYT = path.resolve(ROOT, '..', 'ACH_Typhoon', 'src', 'tools');
const TOOLS = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools', A3 = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3';
const RHS = path.join(A3, '!Workshop', '@RHSUSAF', 'addons');
const CFGCONVERT = path.join(TOOLS, 'CfgConvert', 'CfgConvert.exe');
const BS = String.fromCharCode(92);
const cpdir = (a, b, filter = () => true) => {
  fs.mkdirSync(b, { recursive: true });
  for (const e of fs.readdirSync(a, { withFileTypes: true })) {
    const s = path.join(a, e.name), d = path.join(b, e.name);
    if (e.isDirectory()) cpdir(s, d, filter); else if (filter(e.name)) fs.copyFileSync(s, d);
  }
};

// files: { 'имя в папке аддона': 'путь-источник' (файл или папка) }
function sandbox(work, files) {
  fs.rmSync(work, { recursive: true, force: true });
  const src = path.join(work, 'src'), A = path.join(src, 'ACH_Stryker');
  fs.mkdirSync(A, { recursive: true });
  for (const [name, from] of Object.entries(files)) {
    if (fs.statSync(from).isDirectory()) cpdir(from, path.join(A, name)); else fs.copyFileSync(from, path.join(A, name));
  }
  const models = fs.readdirSync(A).filter(f => /\.p3d$/i.test(f));
  const a3refs = path.join(work, 'a3refs');
  const wanted = new Set(), referenced = new Set();
  models.forEach((m, i) => {
    const refs = path.join(work, `refs_${i}.json`);
    cp.execFileSync('node', [path.join(TYT, 'list_refs.js'), path.join(A, m), refs, '--root', src], { stdio: 'inherit' });
    cp.execFileSync('node', [path.join(TYT, 'extract_a3_refs.js'), refs, A3, a3refs, CFGCONVERT], { stdio: 'inherit' });
    const r = JSON.parse(fs.readFileSync(refs, 'utf8'));
    [...r.textures, ...r.materials].forEach(p => referenced.add(p));
    [...r.textures, ...r.materials].filter(p => p.toLowerCase().startsWith('rhsusf' + BS)).forEach(p => wanted.add(p));
  });
  if (fs.existsSync(path.join(a3refs, 'a3'))) cpdir(path.join(a3refs, 'a3'), path.join(src, 'a3'), (n) => !/\.p3d$/i.test(n));
  { // поверхности ванильных материалов пробития (Fire Geometry)
    const dpbo = path.join(A3, 'Addons', 'data_f.pbo'), dst = path.join(src, 'a3', 'data_f', 'penetration');
    fs.mkdirSync(dst, { recursive: true });
    const l = cp.execFileSync('hemtt', ['utils', 'pbo', 'inspect', dpbo], { encoding: 'utf8', maxBuffer: 1 << 26 }).split(/\r?\n/)
      .map(x => (x.split('│')[1] || '').trim()).filter(n => n.toLowerCase().startsWith('penetration' + BS) && /\.(bisurf|rvmat)$/i.test(n) && n.split(BS).length === 2);
    for (const n of l) cp.execFileSync('hemtt', ['utils', 'pbo', 'extract', dpbo, n, path.join(dst, n.split(BS)[1])], { stdio: 'ignore' });
    console.log(`a3 penetration: ${l.length}`);
  }
  // файлы RHS: префикс PBO = rhsusf\addons\<имя>; rvmat'ы тянут свои текстуры
  const done = new Set(), missing = [];
  const get = (raw) => {
    const p = raw.replace(/\.tga$/i, '.paa').toLowerCase();       // rvmat'ы RHS ссылаются на исходники .tga, в PBO лежат .paa
    if (done.has(p)) return;
    done.add(p);
    const parts = p.split(BS);
    if (parts[0] !== 'rhsusf') return;
    const file = path.join(RHS, parts[2] + '.pbo'), dst = path.join(src, ...parts);
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    if (fs.existsSync(file)) { try { cp.execFileSync('hemtt', ['utils', 'pbo', 'extract', file, parts.slice(3).join(BS), dst], { stdio: 'ignore' }); } catch (e) { /* ниже */ } }
    if (!fs.existsSync(dst)) { missing.push(p); return; }
    if (p.endsWith('.rvmat')) {
      let b = fs.readFileSync(dst);
      if (b.slice(0, 4).toString('latin1') === '\0raP') { const tmp = path.join(work, 'rv.txt'); cp.execFileSync(CFGCONVERT, ['-txt', '-dst', tmp, dst], { stdio: 'ignore' }); b = fs.readFileSync(tmp); }
      for (const m of b.toString('latin1').matchAll(/texture\s*=\s*"([^"#]+)"/gi)) get(m[1].replace(/\//g, BS).replace(/^\\/, ''));
    }
  };
  wanted.forEach(get);
  console.log(`rhsusf: ${done.size - missing.length} файлов, не найдено ${missing.length}${missing.length ? '\n  ' + missing.slice(0, 20).join('\n  ') : ''}`);
  // свои файлы, на которые ссылаются модели
  const own = [...referenced].filter(p => p.toLowerCase().startsWith('ach_stryker' + BS));
  const lost = own.filter(p => !fs.existsSync(path.join(src, ...p.split(BS))));
  console.log(`свои ссылки: ${own.length}, не найдено ${lost.length}${lost.length ? '\n  ' + lost.join('\n  ') : ''}`);
  // 2026-12-02: сортировка прозрачных граней (ACH_Typhoon sort_alpha.js) здесь НЕ применяется: она ломает порядок материалов RHS,
  // от которого зависят окна водителя. Нужный порядок ставит stage6_order.js (face_order.js); свои стёкла (ach_st_glass.rvmat) непрозрачные
  return { src, models, missing, lost };
}

function binarize(work, src, models) {
  const out = path.join(work, 'out');
  fs.mkdirSync(out, { recursive: true });
  const r = cp.spawnSync(path.join(TOOLS, 'Binarize', 'binarize_x64.exe'), ['-targetBonesInterval=56', '-maxProcesses=4', '-always', '-silent',
    `-textures=${path.join(work, 'tex')}`, `-binPath=${path.join(TOOLS, 'Binarize')}`, src, out], { cwd: src, encoding: 'latin1', maxBuffer: 1 << 28 });
  const log = (r.stdout || '') + '\n' + (r.stderr || '');
  fs.writeFileSync(path.join(work, 'binarize_log.txt'), log, 'latin1');
  const errs = log.split(/\r?\n/).filter(l => /Warning|Error|Cannot|not found|missing/i.test(l) && !/PreloadConfig|page file|procedural|Suspicious values in the UV|shared with parent bone|very small normal/i.test(l));
  const uniq = new Map();
  for (const l of errs) { const k = l.replace(/^\s*[\d:]+\s*/, ''); uniq.set(k, (uniq.get(k) || 0) + 1); }
  console.log(`Binarize exit ${r.status}; предупреждений ${errs.length} (разных ${uniq.size})`);
  [...uniq].slice(0, 60).forEach(([k, n]) => console.log(`  ${n > 1 ? n + 'x ' : ''}${k.slice(0, 220)}`));
  const bad = models.filter(m => { const f = path.join(out, 'ACH_Stryker', m); return !fs.existsSync(f) || fs.readFileSync(f).slice(0, 4).toString() !== 'ODOL'; });
  if (bad.length) throw new Error('нет ODOL: ' + bad.join(', '));
  return out;
}

module.exports = { sandbox, binarize, cpdir, ROOT, TOOLS, A3 };

// node sandbox.js <work> <модель.p3d> <model.cfg> — собрать песочницу и прогнать Binarize (проверка этапа 6)
if (require.main === module) {
  const [work, p3d, cfg] = process.argv.slice(2);
  if (!cfg) throw new Error('node sandbox.js <work> <model.p3d> <model.cfg>');
  const s = sandbox(path.resolve(work), { [path.basename(p3d)]: p3d, 'model.cfg': cfg, data: path.join(ROOT, 'addons', 'ACH_Stryker', 'data') });
  const out = binarize(path.resolve(work), s.src, s.models);
  for (const m of s.models) console.log('ODOL', path.join(out, 'ACH_Stryker', m), (fs.statSync(path.join(out, 'ACH_Stryker', m)).size / 1048576).toFixed(1), 'МБ');
}
