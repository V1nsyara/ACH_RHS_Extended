// Сборка машины: проверки -> песочница -> Binarize -> папка PBO -> Addon Builder -packonly -> сверка -> установка.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const checks = require('./checks.js');
const pbo = require('./pbo.js');
const sortAlpha = require('./sort_alpha.js');
const scan = require('./pbo_scan.js');
const { need } = require('./env.js');
const { BS, norm, walk, sha, rel, cpdir, dedup, printList } = require('./util.js');

const step = (t) => console.log(`\n== ${t}`);
const MARKER = '.vkit_work';
const PARTS = ['src', 'out', 'pack', 'pbo', 'deps', 'cfg', 'tex', 'rhsref', 'staged'];
const PACK_EXT = ['p3d', 'cpp', 'hpp', 'h', 'inc', 'paa', 'rvmat', 'jpg', 'rtm', 'sqf', 'sqs', 'fsm', 'ext', 'xml', 'csv', 'ogg', 'wss', 'wav', 'bisurf'];
const ext = (f) => path.extname(f).slice(1).toLowerCase();

// Рабочая папка: чистятся только свои подпапки, и только в пустой или уже своей папке.
function workDir(prj, dir) {
  const work = path.resolve(dir || path.join(os.tmpdir(), 'vkit', prj.name));
  if (fs.existsSync(work) && fs.readdirSync(work).length && !fs.existsSync(path.join(work, MARKER)))
    throw new Error(`папка ${work} не пуста и не создана vkit — укажите другую (--work)`);
  fs.mkdirSync(work, { recursive: true });
  fs.writeFileSync(path.join(work, MARKER), prj.name);
  for (const p of PARTS) fs.rmSync(path.join(work, p), { recursive: true, force: true });
  return work;
}

const prefixDir = (root, prefix) => path.join(root, ...prefix.split(/[\\/]/));

// <work>/src: свой аддон (модели — копии после шагов машины) + файлы игры и зависимостей, на которые ссылаются модели
// (только для Binarize, в мод не попадают). Игровых p3d в песочнице быть не должно.
function sandbox(prj, work, found, staged) {
  const src = path.join(work, 'src'), own = prefixDir(src, prj.prefix);
  const animDir = path.join(prj.addon, 'anim');       // RTM уже бинаризованы: пакуются как есть
  cpdir(prj.addon, own, (s) => s !== animDir);
  for (const [m, from] of staged.files) fs.copyFileSync(from, path.join(own, m));
  for (const p of found.deps) {
    const to = path.join(src, p);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(work, 'deps', p), to);
  }
  // поверхности ванильных материалов пробития (Fire Geometry): без них Binarize пишет "Cannot load surface info"
  const hit = pbo.locate('a3\\data_f\\penetration\\x.bisurf');
  let surfaces = 0;
  for (const [low, name] of pbo.list(hit.pbo)) {
    const parts = low.split(BS);
    if (parts.length !== 2 || parts[0] !== 'penetration' || !/\.(bisurf|rvmat)$/.test(low)) continue;
    pbo.extract(hit.pbo, name, path.join(src, 'a3', 'data_f', 'penetration', name.split(BS)[1]));
    surfaces++;
  }
  console.log(`файлов из игры и зависимостей: ${found.deps.length}, поверхностей пробития: ${surfaces}`);
  if (prj.base === 'own') {
    for (const m of prj.models) {
      const s = sortAlpha.sort(path.join(own, m));
      if (Object.keys(s).length) console.log(`  прозрачные грани в конец, ${m}: ${Object.entries(s).map(([k, n]) => `${k} ${n}`).join(', ')}`);
    }
  } else console.log('  модель RHS: порядок граней не меняется');
  const foreign = walk(src).filter(f => /\.p3d$/i.test(f) && !f.startsWith(own + path.sep));
  if (foreign.length) throw new Error('в песочнице чужие p3d: ' + foreign.join(', '));
  return { src, own };
}

function binarize(prj, work, src) {
  const { binarize: exe, tools } = need('binarize', 'tools');
  const out = path.join(work, 'out');
  fs.mkdirSync(out, { recursive: true });
  const r = cp.spawnSync(exe, ['-targetBonesInterval=56', '-maxProcesses=4', '-always', '-silent',
    `-textures=${path.join(work, 'tex')}`, `-binPath=${path.join(tools, 'Binarize')}`, src, out], { cwd: src, encoding: 'latin1', maxBuffer: 1 << 28 });
  const log = (r.stdout || '') + '\n' + (r.stderr || '');
  fs.writeFileSync(path.join(work, 'binarize_log.txt'), log, 'latin1');
  const lines = log.split(/\r?\n/);
  // ошибка в model.cfg молча даёт модели без скелета и секций
  const broken = lines.filter(l => /model[.]cfg, line \d+/i.test(l));
  if (broken.length) throw new Error('Binarize не прочитал model.cfg:\n  ' + [...new Set(broken)].slice(0, 5).join('\n  '));
  const noise = /PreloadConfig|page file|procedural|Suspicious values in the UV|shared with parent bone|very small normal|^Warnings in /i;
  const own = prefixDir(src, prj.prefix).toLowerCase() + path.sep;
  const mine = dedup(lines.map(l => l.replace(/^\s*[\d:]+\s*/, '').replace(/^Warning:\s*/, ''))
    .filter(l => l.toLowerCase().startsWith(own) && !noise.test(l)).map(l => l.slice(own.length)));
  console.log(`Binarize: код ${r.status}, предупреждений про свои модели (разных): ${mine.length}; весь лог: ${path.join(work, 'binarize_log.txt')}`);
  printList(mine.map(l => l.slice(0, 200)), 20);
  const made = prefixDir(out, prj.prefix);
  const bad = prj.models.filter(m => { const f = path.join(made, m); return !fs.existsSync(f) || fs.readFileSync(f).slice(0, 4).toString() !== 'ODOL'; });
  if (bad.length) throw new Error('нет ODOL: ' + bad.join(', '));
  return made;
}

function packDir(prj, work, made) {
  const pack = path.join(work, 'pack', prj.name), skipped = [];
  for (const f of walk(prj.addon)) {
    const r = rel(prj.addon, f);
    if (r.toLowerCase() === 'model.cfg') continue;
    if (!PACK_EXT.includes(ext(f)) && !/^\$PBOPREFIX\$$/i.test(r)) { skipped.push(r); continue; }
    const bin = path.join(made, r);
    const from = ext(f) === 'p3d' || (ext(f) === 'rvmat' && fs.existsSync(bin)) ? bin : f;
    const to = path.join(pack, r);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(from, to);
  }
  console.log(`файлов в PBO: ${walk(pack).length}`);
  if (skipped.length) { console.log(`не пакуются (${skipped.length}):`); printList(skipped, 10); }
  return pack;
}

function makePbo(prj, work, pack) {
  const { addonBuilder } = need('addonBuilder');
  const dir = path.join(work, 'pbo'), include = path.join(work, 'include.txt');
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(include, PACK_EXT.map(e => '*.' + e).join(';'));
  const ab = cp.spawnSync(addonBuilder, [pack, dir, '-packonly', `-prefix=${prj.prefix}`, '-clear', `-include=${include}`], { encoding: 'latin1' });
  const file = path.join(dir, prj.name + '.pbo');
  if (!fs.existsSync(file)) throw new Error(`Addon Builder (код ${ab.status}) не создал PBO: ` + (ab.stdout || '').split(/\r?\n/).slice(-6).join(' | '));
  verify(file, pack);
  return file;
}

// в PBO ровно всё, что лежит в папке
function verify(file, pack) {
  const got = new Set(cp.execFileSync(need('hemtt').hemtt, ['utils', 'pbo', 'inspect', file], { encoding: 'utf8', maxBuffer: 1 << 27 })
    .split(/\r?\n/).map(l => (l.split('│')[1] || '').trim().toLowerCase()).filter(n => /\.\w+$/.test(n)));
  const lost = walk(pack).map(f => norm(rel(pack, f))).filter(n => !got.has(n));
  console.log(`${file}: ${(fs.statSync(file).size / 1048576).toFixed(1)} МБ, не попало в PBO: ${lost.length}${lost.length ? ' — ' + lost.join(', ') : ''}`);
  if (lost.length) throw new Error('в PBO не все файлы');
  // в PBO должны лежать только бинаризованные модели: MLOD игра грузит с «бинаризацией на лету» (подвисание в Зевсе, вес ×N)
  if (scan.check(file).length) throw new Error('в PBO попали модели не в виде ODOL');
}

function install(prj, file, mod) {
  const dir = path.join(mod, 'addons'), dst = path.join(dir, prj.name + '.pbo');
  if (!fs.existsSync(dir)) throw new Error('нет папки ' + dir);
  if (fs.existsSync(dst)) console.log('заменяется ' + dst);
  try { fs.copyFileSync(file, dst); }
  catch (e) { if (['EBUSY', 'EPERM', 'EACCES'].includes(e.code)) throw new Error(`${dst} занят (запущена Arma?) — PBO не установлен, готовый лежит в ${file}`); throw e; }
  if (sha(dst) !== sha(file)) throw new Error('установленный файл не совпадает с собранным');
  if (scan.check(dst).length) throw new Error('в установленном PBO модели не в виде ODOL');
  const signs = fs.readdirSync(dir).filter(f => f.toLowerCase().startsWith(prj.name.toLowerCase() + '.pbo.'));
  console.log(`установлено без подписи -> ${dst}${signs.length ? '\nВНИМАНИЕ: рядом старые подписи, они больше не действуют: ' + signs.join(', ') : ''}`);
}

function build(prj, opts = {}) {
  const target = opts.install === true ? prj.install : opts.install;
  if (opts.install && !target) throw new Error('--install без пути, а в vehicle.json нет поля install');
  const work = workDir(prj, opts.work);
  console.log(`${prj.name} (${prj.base === 'rhs' ? 'модель RHS' : 'своя модель'}), моделей ${prj.models.length}; рабочая папка ${work}`);
  step('проверки');
  const c = checks.run(prj, work);
  checks.print(c.results, opts.all ? Infinity : 6);
  if (c.results.some(r => r.stops)) throw new Error('сборка остановлена проверками');
  step('песочница');
  const s = sandbox(prj, work, c.refs, c.staged);
  step('Binarize');
  const made = binarize(prj, work, s.src);
  step('папка PBO');
  const pack = packDir(prj, work, made);
  step('Addon Builder -packonly');
  const file = makePbo(prj, work, pack);
  if (opts.install) { step('установка'); install(prj, file, target); }
  return { work, file };
}

module.exports = { build, workDir, sandbox, binarize };
