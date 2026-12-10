// Проверки машины до сборки. Каждая возвращает { id, level: 'ok'|'info'|'warn'|'error', text, items: [] }.
// 'error' останавливает сборку; 'warn' — тоже, если id указан в strict файла vehicle.json.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const M = require('./mlod.js');
const cfg = require('./cfg.js');
const refs = require('./refs.js');
const pbo = require('./pbo.js');
const order = require('./face_order.js');
const sortAlpha = require('./sort_alpha.js');
const { stage } = require('./stage.js');
const { need } = require('./env.js');
const { BS, norm, walk, sha, rel, dedup } = require('./util.js');

const VISUAL = /^(res |View (Gunner|Pilot|Cargo)$)/;
const isVisual = (L) => VISUAL.test(L.name) && L.res < 1e4;
const selNames = (lods) => new Set(lods.flatMap(L => L.tags.filter(t => !t.name.startsWith('#')).map(t => t.name.toLowerCase())));
const result = (id, items, level, okText, badText) => (items.length ? { id, level, text: `${badText}: ${items.length}`, items } : { id, level: 'ok', text: okText, items: [] });

// ---------- model.cfg ----------
function prop(cls, name, siblings) {                       // свойство с учётом наследования среди соседних классов
  const seen = new Set();
  for (let c = cls; c && !seen.has(c); c = c.base && cfg.child(siblings, c.base)) { seen.add(c); if (c.props.has(name)) return c.props.get(name); }
  return undefined;
}
function skeleton(tree, name, seen = new Set()) {          // Map кость -> родитель
  const all = cfg.child(tree, 'CfgSkeletons'), c = name && cfg.child(all, name);
  const bones = new Map();
  if (!c || seen.has(c)) return bones;
  seen.add(c);
  const inherit = prop(c, 'skeletoninherit', all);
  if (inherit) for (const [k, v] of skeleton(tree, inherit, seen)) bones.set(k, v);
  const list = cfg.strings(prop(c, 'skeletonbones', all) || []);
  for (let i = 0; i + 1 < list.length; i += 2) bones.set(list[i].toLowerCase(), list[i + 1].toLowerCase());
  return bones;
}
const modelClass = (tree, model) => cfg.child(cfg.child(tree, 'CfgModels'), model.replace(/\.p3d$/i, ''));
const skeletonOf = (tree, model) => { const c = modelClass(tree, model); return c ? skeleton(tree, prop(c, 'skeletonname', cfg.child(tree, 'CfgModels'))) : new Map(); };

// ---------- сами проверки ----------
function checkRefs(ctx) {
  const r = refs.resolve(ctx.prj, path.join(ctx.work, 'deps'), ctx.staged.files);
  ctx.refs = r;
  return [
    result('refs', r.missing, 'error', `ссылки моделей и rvmat разрешаются (своих ${r.own.length}, из игры и зависимостей ${r.deps.length})`, 'ссылки на отсутствующие файлы'),
    result('dep-refs', r.external, 'warn', 'все ссылки в игру и зависимости найдены', 'ссылки в игру и зависимости, которых там нет'),
  ];
}

function checkConfig(ctx) {
  try { ctx.config = cfg.convert(path.join(ctx.prj.addon, 'config.cpp'), path.join(ctx.work, 'cfg')); }
  catch (e) { return { id: 'config', level: 'error', text: 'config.cpp не компилируется', items: e.message.split('\n') }; }
  return { id: 'config', level: 'ok', text: 'config.cpp компилируется', items: [] };
}

function checkConfigPaths(ctx) {
  const prefix = norm(ctx.prj.prefix) + BS, paths = new Set();
  cfg.each(ctx.config, (c) => {
    for (const v of c.props.values()) for (const s of cfg.strings(v)) {
      const p = norm(s);
      if ((p.startsWith(prefix) || /^(a3|rhsafrf|rhsusf|rhsgref|rhssaf)\\/.test(p)) && /\\[^\\]+\.[a-z0-9]{2,5}$/.test(p)) paths.add(p);
    }
  });
  const own = [], other = [];
  for (const p of [...paths].sort()) {
    if (p.startsWith(prefix)) {
      const f = p.slice(prefix.length);
      if (![f, f.replace(/\.(tga|png)$/, '.paa')].some(x => fs.existsSync(path.join(ctx.prj.addon, x)))) own.push(p);
    } else if (!pbo.find(p, ctx.prj.deps)) other.push(p);
  }
  return [
    result('config-own-paths', own, 'error', 'свои пути из config.cpp на месте', 'в config.cpp пути к отсутствующим своим файлам'),
    result('config-dep-paths', other, 'warn', 'пути config.cpp в игру и зависимости найдены', 'пути config.cpp не найдены в игре и зависимостях'),
  ];
}

function checkModelCfg(ctx) {
  const file = path.join(ctx.prj.addon, 'model.cfg');
  if (!fs.existsSync(file)) { ctx.modelCfg = cfg.parse(''); return { id: 'modelcfg', level: 'warn', text: 'нет model.cfg', items: [] }; }
  try { ctx.modelCfg = cfg.convert(file, path.join(ctx.work, 'cfg')); }
  catch (e) { ctx.modelCfg = cfg.parse(''); return { id: 'modelcfg', level: 'error', text: 'model.cfg не компилируется', items: e.message.split('\n') }; }
  return result('modelcfg', ctx.prj.models.filter(m => !modelClass(ctx.modelCfg, m)), 'warn', 'у каждой модели есть класс в CfgModels', 'модели без класса в CfgModels');
}

// имена из config.cpp против моделей (объединение всех моделей машины)
function checkNames(ctx) {
  const lods = ctx.prj.models.flatMap(m => ctx.models.get(m).lods);
  const pick = (re) => selNames(lods.filter(L => re.test(L.name)));
  const memory = pick(/^Memory$/), fire = pick(/^Fire Geometry$/), hit = pick(/^HitPoints$/), visual = selNames(lods.filter(isVisual));
  const damage = new Set([...fire, ...hit, ...pick(/^Geometry$/)]);
  const bones = new Set(ctx.prj.models.flatMap(m => [...skeletonOf(ctx.modelCfg, m).keys()]));
  const sources = new Set();
  cfg.each(ctx.modelCfg, (c) => { if (c.props.has('source')) sources.add(String(c.props.get('source')).toLowerCase()); });
  const lost = new Set();
  const want = (set, v, what) => { for (const s of cfg.strings(v)) if (s && s !== '-' && !set.has(s.toLowerCase())) lost.add(`${what}: ${s}`); };
  const memoryKey = /^(gunbeg|gunend|memorypointgun|memorypointgunneroptics|memorypointgunneroutoptics|memorypointdriveroptics|memorypointsgetin\w+|positionname|directionname|pointposition|pointdirection)$/;
  cfg.each(ctx.config, (c, trail) => {
    const parents = trail.map(x => x.toLowerCase()), under = (n) => parents.includes(n);
    for (const [k, v] of c.props) {
      if (memoryKey.test(k)) want(memory, v, 'точка Memory');
      else if ((k === 'position' || k === 'direction') && (under('reflectors') || under('exhausts'))) want(memory, v, 'точка Memory');
      else if (k === 'selection' && under('reflectors')) want(visual, v, 'выделение фары в видимых LOD');
      // у колёс armorComponent — видимое выделение, а попадания ловит точка name в HitPoints (ваниль, Qilin)
      else if (k === 'armorcomponent') want(damage.has(String(c.props.get('name')).toLowerCase()) ? new Set([...damage, ...visual]) : damage, v, 'зона урона (armorComponent)');
      else if (k === 'name' && parents[parents.length - 1] === 'hitpoints') want(damage, v, 'зона урона (name)');
      // visual="wheel_X_Y_damage" — обычная запись ванили (48 колёсных хитпоинтов в soft_f*), не пропажа
      else if (k === 'visual' && parents[parents.length - 1] === 'hitpoints') { if (!/^wheel_\d+_\d+_damage$/i.test(String(v))) want(visual, v, 'выделение повреждения (visual)'); }
      else if (k === 'selectionfireanim') want(visual, v, 'выделение вспышки');
      else if (k === 'hiddenselections') want(visual, v, 'hiddenSelections');
      else if (/^gunner(left|right)(hand|leg)animname$/.test(k)) want(bones, v, 'кость для рук и ног');
      else if (/^animationsource(body|gun|hatch)$/.test(k)) want(sources, v, 'источник анимации в model.cfg');
    }
  });
  return result('names', [...lost].sort(), 'warn', 'имена из config.cpp есть в моделях', 'имена из config.cpp, которых нет в моделях');
}

// точки, общие для двух костей, не связанных родством
function checkBones(ctx) {
  const items = [];
  for (const m of ctx.prj.models) {
    const parent = skeletonOf(ctx.modelCfg, m);
    const above = (a) => { const s = new Set(); for (let x = parent.get(a); x && !s.has(x); x = parent.get(x)) s.add(x); return s; };
    for (const L of ctx.models.get(m).lods) {
      const owner = new Map(), bad = new Map();
      for (const s of M.selections(L)) {
        const n = s.name.toLowerCase();
        if (!parent.has(n)) continue;
        for (const p of s.pts) {
          const o = owner.get(p) || [];
          for (const q of o) if (!above(q).has(n) && !above(n).has(q)) { const k = [q, n].sort().join(' + '); bad.set(k, (bad.get(k) || 0) + 1); }
          o.push(n); owner.set(p, o);
        }
      }
      for (const [k, n] of bad) items.push(`${m} [${L.name}] ${k}: ${n} точек`);
    }
  }
  return result('bones', items, 'warn', 'вершины не делятся между чужими костями', 'вершины в двух неродственных костях');
}

function openEdges(L) {
  const proxy = new Set(M.selections(L).filter(s => s.name.startsWith('proxy:')).flatMap(s => s.faces));
  const key = (i) => M.pt(L, i).map(x => Math.round(x * 1e4)).join(',');
  const e = new Map();
  L.faces.forEach((f, fi) => {
    if (proxy.has(fi)) return;
    for (let k = 0; k < f.n; k++) {
      const a = key(f.v[k][0]), b = key(f.v[(k + 1) % f.n][0]);
      if (a === b) continue;
      const id = a < b ? a + '|' + b : b + '|' + a;
      e.set(id, (e.get(id) || 0) + (a < b ? 1 : -1));
    }
  });
  return [...e.values()].filter(v => v !== 0).length;
}
function checkShadows(ctx) {
  const items = [], buffers = [];
  for (const m of ctx.prj.models) for (const L of ctx.models.get(m).lods) {
    if (L.res >= 9999 && L.res < 10999) { const n = openEdges(L); if (n) items.push(`${m} [${L.name}]: открытых рёбер ${n}`); }
    if (ctx.prj.base === 'rhs' && L.res >= 11000 && L.res < 12000) buffers.push(`${m} [${L.name}]`);
  }
  const out = [result('shadows', items, 'warn', 'теневые объёмы замкнуты', 'незамкнутые теневые объёмы')];
  if (buffers.length) out.push(result('shadow-buffers', buffers, 'warn', '', 'теневые буферы из декомпиляции (на моделях RHS их выбрасывают)'));
  return out;
}

// выступ точек тела за плоскости его же граней, м
function convexity(L) {
  const res = [];
  for (const s of M.selections(L).filter(s => /^component\d+$/i.test(s.name))) {
    const set = new Set(s.pts);
    const faces = L.faces.filter(f => [...Array(f.n).keys()].every(k => set.has(f.v[k][0])));
    const P = s.pts.map(i => M.pt(L, i));
    const c = [0, 1, 2].map(k => P.reduce((t, p) => t + p[k], 0) / P.length);
    let worst = 0;
    for (const f of faces) {
      const [a, b, d] = [0, 1, 2].map(k => M.pt(L, f.v[k][0]));
      const u = b.map((x, k) => x - a[k]), v = d.map((x, k) => x - a[k]);
      let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const l = Math.hypot(...n);
      if (l < 1e-8) continue;
      n = n.map(x => x / l);
      if (n.reduce((t, x, k) => t + x * (c[k] - a[k]), 0) > 0) n = n.map(x => -x);
      for (const p of P) worst = Math.max(worst, n.reduce((t, x, k) => t + x * (p[k] - a[k]), 0));
    }
    res.push({ name: s.name, worst });
  }
  return res;
}
const mass = (L) => { const t = L.tags.find(x => x.name === '#Mass#'); let s = 0; if (t) for (let i = 0; i < t.data.length; i += 4) s += t.data.readFloatLE(i); return Math.round(s); };
function checkGeometry(ctx) {
  const items = [], nomass = [], masses = [];
  for (const m of ctx.prj.models) for (const L of ctx.models.get(m).lods) {
    if (!/Geometry/.test(L.name)) continue;
    const bad = convexity(L).filter(r => r.worst > 0.01).sort((a, b) => b.worst - a.worst);
    if (bad.length) items.push(`${m} [${L.name}]: невыпуклых тел ${bad.length}, худшие ${bad.slice(0, 4).map(r => `${r.name} ${r.worst.toFixed(3)} м`).join(', ')}`);
    if (L.name === 'Geometry') { const kg = mass(L); if (kg <= 0) nomass.push(m); else masses.push(`${m} ${kg} кг`); }
  }
  return [
    result('convex', items, 'warn', 'тела коллизии выпуклые', 'невыпуклые тела'),
    result('mass', nomass, 'error', `масса: ${masses.join(', ')}`, 'нет массы в Geometry'),
  ];
}

function checkCrewProxies(ctx) {
  const crew = (L) => new Set(L.tags.map(t => /^proxy:(?:.*\\)?(driver|gunner|commander|cargo\d*)(?:\.p3d)?\.(\d+)$/i.exec(t.name)).filter(Boolean).map(x => `${x[1].toLowerCase()}.${x[2]}`));
  const items = [];
  for (const m of ctx.prj.models) {
    const lods = ctx.models.get(m).lods, fire = lods.find(L => L.name === 'Fire Geometry');
    const seen = new Set(lods.filter(isVisual).flatMap(L => [...crew(L)]));
    const have = fire ? crew(fire) : new Set();
    const lost = [...seen].filter(x => !have.has(x));
    if (lost.length) items.push(`${m}: ${lost.sort().join(', ')}`);
  }
  return result('crew-fire', items, 'warn', 'прокси экипажа есть в Fire Geometry', 'прокси экипажа нет в Fire Geometry (по ним не попасть)');
}

// MLOD модели RHS для сверки порядка граней: файл на диске или путь в PBO RHS (тогда извлекается и декомпилируется Dep3d)
function reference(ctx, src) {
  const file = path.resolve(ctx.prj.root, src);
  if (fs.existsSync(file)) return M.read(file);
  const hit = pbo.find(src, ctx.prj.deps);
  if (!hit) throw new Error('нет эталонной модели ' + src);
  const dir = path.join(ctx.work, 'rhsref', path.basename(norm(src).split(BS).join('/'), '.p3d'));
  const odol = path.join(dir, 'odol', path.basename(hit.path.split(BS).join('/')));
  if (!fs.existsSync(odol)) pbo.extract(hit.pbo, hit.rel, odol);
  const out = path.join(dir, 'mlod');
  const found = () => walk(out).find(f => /\.p3d$/i.test(f));
  if (!found()) cp.execFileSync(need('dep3d').dep3d, [odol, '-o', out, '--rvmat'], { stdio: 'ignore' });
  if (!found()) throw new Error('Dep3d не создал MLOD из ' + src);
  return M.read(found());
}
function checkFaceOrder(ctx) {
  if (ctx.prj.base === 'own') {
    const moved = [];
    for (const m of ctx.prj.models) {
      const n = ctx.models.get(m).lods.filter(isVisual).reduce((s, L) => { const r = L.faces.map(sortAlpha.rank); return s + r.filter((x, i) => i && x < r[i - 1]).length; }, 0);
      if (n) moved.push(`${m}: прозрачные грани не в конце (${n} переходов), сборка отсортирует копию`);
    }
    return moved.length ? { id: 'face-order', level: 'info', text: 'своя модель: сортировка прозрачных граней', items: moved }
      : { id: 'face-order', level: 'ok', text: 'своя модель: прозрачные грани уже в конце', items: [] };
  }
  const fo = ctx.prj.faceOrder;
  if (!fo || !fo.reference) return { id: 'face-order', level: 'warn', text: 'модель RHS без faceOrder.reference в vehicle.json: порядок граней НЕ проверен', items: [] };
  const items = [];
  for (const m of ctx.prj.models) {
    const src = fo.reference[m];
    if (!src) { items.push(`${m}: не задана эталонная модель`); continue; }
    const ref = new Map(reference(ctx, src).lods.map(L => [L.name, L]));
    for (const L of ctx.models.get(m).lods) {
      if (!isVisual(L) || !ref.has(L.name)) continue;
      const n = order.misplaced(L, ref.get(L.name), fo);
      if (n) items.push(`${m} [${L.name}]: граней не на месте ${n}`);
    }
  }
  return result('face-order', items, 'error', 'порядок материалов как у RHS', 'порядок граней не как у RHS (окна будут чёрными)');
}

function checkNoGameData(ctx) {
  if (!ctx.prj.noGameData.length) return null;
  const sample = new Set(ctx.prj.noGameData.flatMap(walk).map(sha));
  const same = walk(ctx.prj.addon).filter(f => sample.has(sha(f))).map(f => rel(ctx.prj.addon, f));
  return result('no-game-data', same, 'error', `в моде нет файлов образца (сверено с ${sample.size})`, 'в моде лежат файлы образца');
}

// тело задано только точками: грани на них есть, но в выделении не отмечены (дубли имени поверх тела с гранями — не в счёт)
function checkFaceless(ctx) {
  const items = [];
  for (const m of ctx.prj.models) for (const L of ctx.models.get(m).lods) {
    if (!/Geometry/.test(L.name) || /Buoyancy/i.test(L.name)) continue;
    const comps = M.selections(L).filter(s => /^component\d+$/i.test(s.name));
    const faced = comps.filter(s => s.faces.length).map(s => new Set(s.pts));
    const bad = comps.filter(s => !s.faces.length && s.pts.length && !faced.some(set => s.pts.every(i => set.has(i))));
    if (bad.length) items.push(`${m} [${L.name}]: ${bad.map(s => s.name).join(', ')}`);
  }
  return result('faceless', items, 'warn', 'у тел коллизии отмечены грани', 'тела коллизии без граней (снаряды их, вероятно, не берут)');
}

const ALL = [
  ['refs', checkRefs], ['config', checkConfig], ['config-paths', checkConfigPaths], ['modelcfg', checkModelCfg], ['face-order', checkFaceOrder],
  ['names', checkNames], ['bones', checkBones], ['shadows', checkShadows], ['geometry', checkGeometry], ['faceless', checkFaceless], ['crew-fire', checkCrewProxies], ['no-game-data', checkNoGameData],
];

// Проверки идут по копиям моделей после шагов машины — по тому, что уйдёт в Binarize.
function run(prj, work) {
  const staged = stage(prj, work);
  const ctx = { prj, work, staged, models: new Map(prj.models.map(m => [m, M.read(staged.files.get(m))])) };
  ctx.config = cfg.parse('');
  const out = [];
  if (prj.steps.length) out.push({ id: 'steps', level: 'info', text: `шаги над копиями моделей: ${prj.steps.length}, изменений ${staged.log.length}`, items: staged.log });
  for (const [id, check] of ALL) {
    let r;
    try { r = check(ctx); }
    catch (e) { r = { id, level: 'error', text: `проверка не выполнилась: ${e.message}`, items: [] }; }
    out.push(...[].concat(r || []));
  }
  for (const r of out) r.stops = r.level === 'error' || (r.level === 'warn' && prj.strict.includes(r.id));
  return { results: out, refs: ctx.refs, staged };
}

const MARK = { ok: ' ok ', info: 'инфо', warn: ' !! ', error: 'СТОП' };
function print(results, max = 12) {
  for (const r of results) {
    console.log(`[${r.stops ? MARK.error : MARK[r.level]}] ${r.id}: ${r.text}`);
    const items = dedup(r.items);
    items.slice(0, max).forEach(x => console.log('         ' + x));
    if (items.length > max) console.log(`         … ещё ${items.length - max} (--all покажет всё)`);
  }
  const n = (l) => results.filter(r => r.level === l).length;
  console.log(`итог: ошибок ${results.filter(r => r.stops).length}, предупреждений ${n('warn')}`);
}

module.exports = { run, print, openEdges, convexity };
