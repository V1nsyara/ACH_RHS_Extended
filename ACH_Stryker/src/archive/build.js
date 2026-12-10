// Этап 7: сборка ACH_Stryker.pbo (префикс ACH_Stryker) из addons/ACH_Stryker.
//  1. проверка «нет данных из игры» (Broken Arrow — только образец, PLAN.md)
//  2. config.cpp через CfgConvert, все пути конфига есть в нашем моде или в PBO RHS
//  3. песочница и Binarize (sandbox.js)
//  4. папка PBO: ODOL, config.cpp, data (rvmat бинаризованные), ui; Addon Builder -packonly
//  5. [--install <папка мода>]: копия в <мод>\addons без подписи и сверка содержимого
// node build.js <рабочая папка (будет очищена)> [--install "T:\Arma3\Готовая сборка для AB\ACH 141 Pack"]
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), crypto = require('crypto');
const { sandbox, binarize, cpdir, ROOT, TOOLS, A3 } = require('./sandbox.js');
const work = process.argv[2] && path.resolve(process.argv[2]);
if (!work) throw new Error('нужна рабочая папка');
const inst = (() => { const i = process.argv.indexOf('--install'); return i >= 0 ? process.argv[i + 1] : null; })();
const ADDON = path.join(ROOT, 'addons', 'ACH_Stryker');
const SOURCE = path.join(ROOT, 'src', 'source');
const RHS = path.join(A3, '!Workshop', '@RHSUSAF', 'addons');
const CFGCONVERT = path.join(TOOLS, 'CfgConvert', 'CfgConvert.exe');
const BS = String.fromCharCode(92);
const step = (t) => console.log(`\n== ${t}`);
const walk = (d) => (fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap(e => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)])) : []);
const sha = (f) => crypto.createHash('sha1').update(fs.readFileSync(f)).digest('hex');
const fail = [];

step('нет данных из игры: файлы');
{
  const game = new Map(walk(SOURCE).map(f => [sha(f), f]));
  const same = walk(ADDON).filter(f => game.has(sha(f)));
  console.log(`файлов образца ${game.size}, файлов мода ${walk(ADDON).length}, совпадающих ${same.length}`);
  if (same.length) fail.push('в моде есть файлы образца: ' + same.join(', '));
}

step('нет данных из игры: вершины своих частей');
{
  // образец -> координаты замеров: сдвиг (0; -0,05; -0,10), MEASURE.md
  const read = (f) => fs.readFileSync(f, 'utf8').split('\n').filter(l => l.startsWith('v ')).map(l => l.slice(2).split(' ').map(Number));
  const grid = new Map(), CELL = 0.002;
  const key = (p) => p.map(v => Math.floor(v / CELL)).join(',');
  let sample = 0;
  for (const f of walk(path.join(SOURCE, 'obj')).filter(f => /\.obj$/i.test(f)))
    for (const [x, y, z] of read(f)) { const p = [x, y - 0.05, z - 0.10]; const k = key(p); (grid.get(k) || grid.set(k, []).get(k)).push(p); sample++; }
  const near = (p) => {
    const c = p.map(v => Math.floor(v / CELL));
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++)
      for (const q of grid.get([c[0] + i, c[1] + j, c[2] + k].join(',')) || []) if (Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) < 0.001) return true;
    return false;
  };
  if (!sample) console.log('образца в src/source/obj нет — проверка вершин пропущена');
  for (const f of ['src/models/turret/turret.obj', 'src/models/interior/interior.obj']) {
    const v = read(path.join(ROOT, f)), hit = v.filter(near).length;
    console.log(`${path.basename(f)}: вершин ${v.length}, в 1 мм от вершин образца ${hit} (${(100 * hit / v.length).toFixed(2)} %)`);
    if (sample && hit / v.length > 0.02) fail.push(`${f}: вершины массово совпадают с образцом`);
  }
}

step('config.cpp и пути');
fs.rmSync(work, { recursive: true, force: true });
fs.mkdirSync(work, { recursive: true });
const config = path.join(ADDON, 'config.cpp');
cp.execFileSync(CFGCONVERT, ['-bin', '-dst', path.join(work, 'config.bin'), config], { stdio: 'inherit' });
console.log('config.cpp компилируется');
{
  const text = fs.readFileSync(config, 'utf8').replace(/\/\/.*$/gm, '');
  const paths = [...new Set([...text.matchAll(/"\\?((?:ach_stryker|rhsusf|a3)\\[^"]+)"/gi)].map(m => m[1]))];
  const lists = new Map();
  const inPbo = (pbo, inner) => {
    if (!lists.has(pbo)) {
      const out = fs.existsSync(pbo) ? cp.execFileSync('hemtt', ['utils', 'pbo', 'inspect', pbo], { encoding: 'utf8', maxBuffer: 1 << 26 }) : '';
      lists.set(pbo, new Set(out.split(/\r?\n/).map(l => (l.split('│')[1] || '').trim().toLowerCase())));
    }
    return lists.get(pbo).has(inner.toLowerCase());
  };
  const lost = [];
  for (const p of paths) {
    const file = /\.\w+$/.test(p) ? p : p + '.p3d', parts = file.split(BS);
    if (parts[0].toLowerCase() === 'ach_stryker') { if (!fs.existsSync(path.join(ADDON, ...parts.slice(1)))) lost.push(p); }
    else if (parts[0].toLowerCase() === 'rhsusf') { if (!inPbo(path.join(RHS, parts[2] + '.pbo'), parts.slice(3).join(BS))) lost.push(p); }
    // пути a3 (значок карты, прицел, материал M2) принадлежат игре и здесь не проверяются
  }
  console.log(`путей в конфиге ${paths.length}, не найдено ${lost.length}${lost.length ? '\n  ' + lost.join('\n  ') : ''}`);
  if (lost.length) fail.push('в конфиге пути к несуществующим файлам');
}

step('имена конфига в модели');
{
  const lost = require('./config_check.js').check(ADDON);
  console.log(lost.length ? 'не найдено:\n  ' + lost.join('\n  ') : 'все имена из конфига есть в модели');
  if (lost.length) fail.push('в модели нет имён из конфига');
}

step('песочница и Binarize');
const files = { 'ACH_Stryker_M1128_M2.p3d': path.join(ADDON, 'ACH_Stryker_M1128_M2.p3d'), 'model.cfg': path.join(ADDON, 'model.cfg'),
  'config.cpp': config, data: path.join(ADDON, 'data'), ui: path.join(ADDON, 'ui') };
const s = sandbox(path.join(work, 'bin'), files);
{
  const refs = JSON.parse(fs.readFileSync(path.join(work, 'bin', 'refs_0.json'), 'utf8'));
  const foreign = [...refs.textures, ...refs.materials].filter(p => p && !/^(#|ach_stryker\\|rhsusf\\|a3\\)/i.test(p));
  console.log(`ссылки модели вне RHS, игры и своих файлов: ${foreign.length}${foreign.length ? '\n  ' + foreign.join('\n  ') : ''}`);
  if (foreign.length) fail.push('в модели чужие ссылки');
  if (s.lost.length) fail.push('модель ссылается на отсутствующие свои файлы: ' + s.lost.join(', '));
}
if (fail.length) throw new Error('сборка остановлена:\n  ' + fail.join('\n  '));
const out = binarize(path.join(work, 'bin'), s.src, s.models);
// 2026-12-02: ошибка в model.cfg (напр. «Undefined base class») молча даёт модель без скелета и секций — сборку останавливаем
{
  const log = path.join(work, 'bin', 'binarize_log.txt');
  const bad = fs.existsSync(log) ? fs.readFileSync(log, 'utf8').split('\n').filter(l => /model[.]cfg, line \d+/i.test(l)) : [];
  if (bad.length) throw new Error('Binarize не прочитал model.cfg:\n  ' + [...new Set(bad)].slice(0, 5).join('\n  '));
}

step('папка PBO');
const pack = path.join(work, 'pack', 'ACH_Stryker');
fs.mkdirSync(path.join(pack, 'data'), { recursive: true });
for (const m of s.models) fs.copyFileSync(path.join(out, 'ACH_Stryker', m), path.join(pack, m));
fs.copyFileSync(config, path.join(pack, 'config.cpp'));
for (const f of fs.readdirSync(path.join(ADDON, 'data'))) {
  if (/\.paa$/i.test(f)) fs.copyFileSync(path.join(ADDON, 'data', f), path.join(pack, 'data', f));
  else if (/\.rvmat$/i.test(f)) { const b = path.join(out, 'ACH_Stryker', 'data', f); fs.copyFileSync(fs.existsSync(b) ? b : path.join(ADDON, 'data', f), path.join(pack, 'data', f)); }
}
cpdir(path.join(ADDON, 'ui'), path.join(pack, 'ui'));
// RTM (BMTR, src/tools/rtm_cmdr.js) уже бинаризованы: в Binarize не идут, пакуются как есть
if (fs.existsSync(path.join(ADDON, 'anim'))) cpdir(path.join(ADDON, 'anim'), path.join(pack, 'anim'));

step('Addon Builder -packonly');
const pbo = path.join(work, 'pbo');
fs.mkdirSync(pbo, { recursive: true });
const include = path.join(work, 'include.txt');
fs.writeFileSync(include, '*.p3d;*.cpp;*.paa;*.rvmat;*.jpg;*.rtm');
const ab = cp.spawnSync(path.join(TOOLS, 'AddonBuilder', 'AddonBuilder.exe'), [pack, pbo, '-packonly', '-prefix=ACH_Stryker', '-clear', `-include=${include}`], { encoding: 'latin1' });
console.log(`exit ${ab.status}`);
const pf = path.join(pbo, 'ACH_Stryker.pbo');
if (!fs.existsSync(pf)) throw new Error('PBO не создан: ' + (ab.stdout || '').split(/\r?\n/).slice(-5).join(' | '));

// сверка: в PBO ровно то, что в папке
const list = (f) => cp.execFileSync('hemtt', ['utils', 'pbo', 'inspect', f], { encoding: 'utf8', maxBuffer: 1 << 26 }).split(/\r?\n/)
  .map(l => (l.split('│')[1] || '').trim().toLowerCase()).filter(n => /\.\w+$/.test(n));
const want = walk(pack).map(f => path.relative(pack, f).split(path.sep).join(BS).toLowerCase()).sort();
const check = (f) => {
  const got = new Set(list(f));
  const miss = want.filter(n => !got.has(n));
  console.log(`${f}: ${(fs.statSync(f).size / 1048576).toFixed(1)} МБ, файлов ${want.length}, нет в PBO ${miss.length}${miss.length ? ': ' + miss.join(', ') : ''}`);
  if (miss.length) throw new Error('в PBO не все файлы');
};
check(pf);

if (inst) {
  step('установка');
  const dir = path.join(inst, 'addons'), dst = path.join(dir, 'ACH_Stryker.pbo');
  if (!fs.existsSync(dir)) throw new Error('нет папки ' + dir);
  if (fs.existsSync(dst)) console.log('заменяется существующий ' + dst);
  fs.copyFileSync(pf, dst);
  if (sha(dst) !== sha(pf)) throw new Error('установленный файл не совпадает с собранным');
  check(dst);
  const signs = fs.readdirSync(dir).filter(f => f.toLowerCase().startsWith('ach_stryker.pbo.'));
  console.log(`установлено без подписи -> ${dst}${signs.length ? '\nВНИМАНИЕ: рядом старые подписи: ' + signs.join(', ') : ''}`);
}
