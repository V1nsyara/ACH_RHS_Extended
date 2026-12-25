// Этап 3: проверка раскладывания настоящей бинаризацией. Binarize в отдельной папке -> ODOL -> Dep3d -> MLOD + model.cfg.
// node stage3_odol.js <ACH_HMMWV_Hawkeye.p3d> <model.cfg> <рабочая папка>
// Пишет <папка>/deb (разбор ODOL), <папка>/deb/memory.json и <папка>/odol.json; позы сверяет blender/stage3_cmp.py.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const KIT = path.join(__dirname, '../../../../_kit/lib');
const M = require(path.join(KIT, 'mlod.js'));
const { binarize } = require(path.join(KIT, 'build.js'));
const { need } = require(path.join(KIT, 'env.js'));

const [P3D, CFG, WORK] = process.argv.slice(2).map(a => path.resolve(a));
if (!WORK) throw new Error('node stage3_odol.js <p3d> <model.cfg> <папка>');
const NAME = path.basename(P3D), PREFIX = 'ACH_HMMWV_s3', MARK = path.join(WORK, '.stage3_odol');
if (fs.existsSync(WORK) && fs.readdirSync(WORK).length && !fs.existsSync(MARK)) throw new Error('папка не пуста и создана не этим скриптом: ' + WORK);
fs.rmSync(WORK, { recursive: true, force: true });
const src = path.join(WORK, 'src', PREFIX);
fs.mkdirSync(src, { recursive: true });
fs.writeFileSync(MARK, '');
fs.copyFileSync(P3D, path.join(src, NAME));
fs.copyFileSync(CFG, path.join(src, 'model.cfg'));
const made = binarize({ prefix: PREFIX, models: [NAME] }, WORK, path.join(WORK, 'src'));
const deb = path.join(WORK, 'deb');
cp.execFileSync(need('dep3d').dep3d, ['-o', deb, '--no-pause', path.join(made, NAME)], { stdio: 'ignore' });

const back = M.read(path.join(deb, NAME)), mlod = M.read(P3D);
const memory = {};
for (const s of M.selections(back.lods.find(l => l.name === 'Memory'))) memory[s.name] = s.pts.map(i => M.pt(back.lods.find(l => l.name === 'Memory'), i).map(x => +x.toFixed(6)));
fs.writeFileSync(path.join(deb, 'memory.json'), JSON.stringify(memory));

const MOVING = /^(gun_rest|platform|platform_legs|(jack|jack_leg|spade|spade_yaw|brace|brace_rod|step|step_plate)_[lr])$/;
const count = (m) => Object.fromEntries(M.selections(m.lods.find(l => l.name === 'res 1')).filter(s => MOVING.test(s.name.toLowerCase())).map(s => [s.name.toLowerCase(), s.pts.length]));
const a = count(mlod), b = count(back);
const lost = Object.keys(a).filter(k => a[k] !== b[k]);
fs.writeFileSync(path.join(WORK, 'odol.json'), JSON.stringify({ selections: Object.keys(a).length, lost }, null, 1));
console.log('выделения res 1: проверено', Object.keys(a).length, ', разошлись по числу точек:', lost.join(', ') || 'нет');
