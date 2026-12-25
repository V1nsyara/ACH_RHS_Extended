// Этап 5: проверка модели с расчётом и боеукладкой: этап 4 не тронут, порядок, UV, ссылки, Binarize -> ODOL -> Dep3d.
// node stage5_check.js <модель этапа 4.p3d> <модель этапа 5.p3d> <донор.p3d> <model.cfg> <axes.json> <data> <папка проверок>
// Пишет <папка>/model.json; ходы прокси из ODOL сверяет stage5_check.py (часть move) по <папка>/odol/deb.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const KIT = path.join(__dirname, '../../../../_kit/lib');
const M = require(path.join(KIT, 'mlod.js')), G = require(path.join(KIT, 'mlod_mesh.js'));
const { misplaced } = require(path.join(KIT, 'face_order.js'));
const { binarize } = require(path.join(KIT, 'build.js'));
const { need } = require(path.join(KIT, 'env.js'));
const { ORDER, DONOR_KEY } = require('./paint_build.js');
const { SPEC } = require('./ammo_build.js');
const C = require('./common.js');

const [BEFORE, AFTER, DONOR, CFG, AXES, DATA, WORK] = process.argv.slice(2).map(a => path.resolve(a));
if (!WORK) throw new Error('мало аргументов');
const out = { checks: [] };
const check = (name, ok, note) => { out.checks.push({ name, ok, note }); console.log((ok ? 'PASS ' : 'FAIL ') + name + ' — ' + note); };
const before = M.read(BEFORE), after = M.read(AFTER), donor = M.read(DONOR), crew = JSON.parse(fs.readFileSync(AXES, 'utf8')).crew;
const res = (m) => m.lods.find(l => l.name === 'res 1');
const ammo = (f) => f.tex === SPEC.tex;
const fresh = (f) => ammo(f) || [...f.sel].some(n => n === 'proxy:' + crew.gunner.proxy || n === 'proxy:' + crew.loader.proxy);

// 1. грани этапа 4 — те же и в том же порядке, остальные LOD не менялись
const sig = (mesh, f) => f.v.map(c => mesh.points[c.i].p.map(v => v.toFixed(5)).join() + '/' + c.uvFace.map(v => v.toFixed(6)).join() + '/' + c.n.map(v => v.toFixed(4)).join()).join(';') + '|' + f.tex + '|' + f.mat + '|' + [...f.sel].sort().join();
const a = G.fromLod(res(before)), b = G.fromLod(res(after));
const old = b.faces.filter(f => !fresh(f));
const changed = old.length === a.faces.length ? a.faces.filter((f, i) => sig(a, f) !== sig(b, old[i])).length : -1;
const others = after.lods.filter(l => l.name !== 'res 1'), same = others.filter(l => { const k = before.lods.find(q => q.name === l.name); return k && k.faces.length === l.faces.length && k.points.length === l.points.length; }).length;
check('геометрия этапа 4', changed === 0 && same === others.length, `res 1: прежних граней ${a.faces.length}, изменилось ${changed}; добавлено ${b.faces.length - a.faces.length}; остальных LOD без изменений ${same} из ${others.length}`);

// 2. порядок материалов
const order = misplaced(res(after), res(donor), { ...ORDER, alias: { ...ORDER.alias, 'ach_hmmwv_hk_ammo_wdl_co.paa|ach_hmmwv_hk_ammo.rvmat': DONOR_KEY } });
check('порядок материалов res 1', order === 0, order ? `${order} граней не на месте` : 'без нарушений');

// 3. UV и ссылки боеукладки
const af = b.faces.filter(ammo);
const bad = af.filter(f => f.v.some(c => c.uvFace.some(v => v < -1e-6 || v > 1 + 1e-6))).length;
const refs = new Set([SPEC.tex, SPEC.tex.replace('_wdl_', '_des_')]);
for (const s of ['', '_damage', '_destruct']) for (const m of fs.readFileSync(path.join(DATA, `ach_hmmwv_hk_ammo${s}.rvmat`), 'latin1').matchAll(/texture\s*=\s*"([^"#][^"]*)"/g)) refs.add(m[1]);
const lost = [...refs].filter(r => /^ach_hmmwv\\/i.test(r) && !fs.existsSync(path.join(DATA, path.win32.basename(r))));
check('UV и файлы боеукладки', !bad && !lost.length, `граней ${af.length}, UV вне квадрата ${bad}, нет файлов: ${lost.join(', ') || 'все на месте'}`);

// 4. ODOL
const NAME = path.basename(AFTER), PREFIX = 'ACH_HMMWV_s5', work = path.join(WORK, 'odol'), mark = path.join(work, '.stage5_odol');
if (fs.existsSync(work) && fs.readdirSync(work).length && !fs.existsSync(mark)) throw new Error('папка не пуста и создана не этим скриптом: ' + work);
fs.rmSync(work, { recursive: true, force: true });
const src = path.join(work, 'src', PREFIX), tex = path.join(work, 'src', 'ach_hmmwv', 'data');
fs.mkdirSync(src, { recursive: true }); fs.mkdirSync(tex, { recursive: true });
fs.writeFileSync(mark, '');
fs.copyFileSync(AFTER, path.join(src, NAME)); fs.copyFileSync(CFG, path.join(src, 'model.cfg'));
for (const f of fs.readdirSync(DATA)) fs.copyFileSync(path.join(DATA, f), path.join(tex, f));
const made = binarize({ prefix: PREFIX, models: [NAME] }, work, path.join(work, 'src'));
const deb = path.join(work, 'deb');
cp.execFileSync(need('dep3d').dep3d, ['-o', deb, '--no-pause', path.join(made, NAME)], { stdio: 'ignore' });
const back = M.read(path.join(deb, NAME)), L = res(back), mem = back.lods.find(l => l.name === 'Memory');
const memory = {};
for (const s of M.selections(mem)) memory[s.name] = s.pts.map(i => M.pt(mem, i).map(x => +x.toFixed(6)));
fs.writeFileSync(path.join(deb, 'memory.json'), JSON.stringify(memory));
const sels = new Map(M.selections(L).map(s => [s.name.toLowerCase(), s]));
const cfg = fs.readFileSync(path.join(deb, 'model.cfg'), 'utf8');
const pairs = [...cfg.matchAll(/"([^"]*)"\s*,\s*"([^"]*)"/g)].map(m => [m[1].toLowerCase(), m[2].toLowerCase()]);
const notes = [];
let ok = true;
for (const who of ['gunner', 'loader']) {
  const c = crew[who], bone = 'crew_' + who, p = sels.get('proxy:' + c.proxy);
  const at = p && p.faces.length === 1 ? L.faces[p.faces[0]].v.slice(0, 3).map(v => C.toG(M.pt(L, v[0]))) : [];
  const near = at.some(q => Math.hypot(...q.map((x, k) => x - c.bench[k])) < 0.002);
  const on = p && sels.has(bone) && p.pts.every(i => sels.get(bone).pts.includes(i));
  const chain = pairs.some(([x, y]) => x === bone && y === bone + '_path') && pairs.some(([x, y]) => x === bone + '_path' && y === 'otocvez');
  notes.push(`${c.proxy}: ${p ? 'есть' : 'нет'}, на скамье ${near ? 'да' : 'нет'}, кость ${bone} ${on ? 'да' : 'нет'}, цепочка до otocvez ${chain ? 'да' : 'нет'}`);
  ok = ok && !!p && near && on && chain;
}
check('ODOL: прокси и кости расчёта', ok, notes.join('; '));
const rhsProxies = ['proxy:driver.001', 'proxy:cargo01.001'].filter(n => !sels.has(n));
check('ODOL: прокси RHS', !rhsProxies.length, rhsProxies.join(', ') || 'водитель и командир на месте');
const want = [...fs.readFileSync(CFG, 'utf8').matchAll(/class (ach_crew_\w+|hatch_stub_\w+|MainTurret)\s/g)].map(m => m[1].toLowerCase());
const have = new Set([...cfg.matchAll(/class (\w+)\s*\{/g)].map(m => m[1].toLowerCase()));
const gone = want.filter(n => !have.has(n));
check('ODOL: анимации расчёта', want.length === 11 && !gone.length, gone.length ? 'нет: ' + gone.join(', ') : `${want.length}: MainTurret, ходы, повороты и две заглушки люков`);
const s = sels.get(SPEC.sel);
check('ODOL: секция боеукладки', !!s && s.faces.length === af.length && s.faces.every(i => /ach_hmmwv_hk_ammo_wdl_co\.paa$/i.test(L.faces[i].tex)) && cfg.includes(`"${SPEC.sel}"`), `${SPEC.sel}: ${s ? s.faces.length : 0} из ${af.length} граней, в sections[]`);

fs.writeFileSync(path.join(WORK, 'model.json'), JSON.stringify(out, null, 1));
if (out.checks.some(c => !c.ok)) process.exitCode = 1;
