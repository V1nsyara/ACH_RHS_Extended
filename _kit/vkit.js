#!/usr/bin/env node
// vkit — общий инструмент техники ACH_RHS_Extended. Справка: node vkit.js help, подробности — README.md.
'use strict';
const fs = require('fs'), path = require('path');
const { env } = require('./lib/env.js');
const { walk, sha, rel, printList } = require('./lib/util.js');

const HELP = `vkit — общий инструмент техники

  node vkit.js env                              найденные пути игры, инструментов и модов
  node vkit.js check <машина> [--all]           проверки без сборки
  node vkit.js build <машина> [--work <папка>] [--install [<папка мода>]] [--all]
  node vkit.js modelcfg <машина> [--out <файл>] сводный model.cfg аддона из фрагментов машин (modelCfg в vehicle.json)
  node vkit.js verify <PBO | папка>             модели в готовых PBO: все ли ODOL (MLOD в PBO — подвисание в Зевсе, вес ×N)
  node vkit.js info <файл.p3d>                  LOD'ы, число точек и граней, масса, свойства
  node vkit.js sel <файл.p3d> <regex> [--points] в каких LOD есть выделение (прокси, точки Memory)
  node vkit.js compare <папка А> <папка Б>      побайтная сверка двух деревьев файлов

<машина> — папка с vehicle.json (например ACH_Chaborz).`;

function args(list) {
  const pos = [], opt = {};
  for (let i = 0; i < list.length; i++) {
    const a = list[i];
    if (!a.startsWith('--')) { pos.push(a); continue; }
    const k = a.slice(2);
    if (['work', 'install', 'out'].includes(k) && list[i + 1] && !list[i + 1].startsWith('--')) opt[k] = list[++i];
    else opt[k] = true;
  }
  return { pos, opt };
}

const commands = {
  env() {
    const e = env();
    const line = (k, v, isFile = true) => console.log(`${k.padEnd(14)} ${v || '—'}${isFile && (!v || !fs.existsSync(v)) ? '   НЕ НАЙДЕНО' : ''}`);
    for (const k of ['arma3', 'tools', 'cfgconvert', 'binarize', 'addonBuilder', 'dep3d']) line(k, e[k]);
    line('hemtt', e.hemtt, false);
    for (const [k, v] of Object.entries(e.mods)) line(k, v);
  },
  check({ pos, opt }) {
    const project = require('./lib/project.js'), checks = require('./lib/checks.js'), { workDir } = require('./lib/build.js');
    const prj = project.load(pos[0]);
    const r = checks.run(prj, workDir(prj, opt.work));
    checks.print(r.results, opt.all ? Infinity : 12);
    if (r.results.some(x => x.stops)) process.exitCode = 1;
  },
  build({ pos, opt }) {
    const { build } = require('./lib/build.js');
    build(require('./lib/project.js').load(pos[0]), opt);
  },
  modelcfg({ pos, opt }) {
    const r = require('./lib/merge_modelcfg.js').write(require('./lib/project.js').load(pos[0]), opt.out && path.resolve(opt.out));
    console.log(`${r.out}: фрагментов ${r.parts.length} (${r.parts.join(', ')})`);
  },
  verify({ pos }) {
    const scan = require('./lib/pbo_scan.js');
    if (!pos[0]) throw new Error('node vkit.js verify <файл.pbo | папка с PBO | папка мода>');
    const root = path.resolve(pos[0]);
    const dir = fs.statSync(root).isDirectory() ? (fs.existsSync(path.join(root, 'addons')) ? path.join(root, 'addons') : root) : null;
    const files = dir ? fs.readdirSync(dir).filter(f => /\.pbo$/i.test(f)).map(f => path.join(dir, f)) : [root];
    let bad = 0, withModels = 0;
    for (const f of files) {
      let m; try { m = scan.models(f); } catch (e) { console.log(`${path.basename(f)}: не прочитан (${e.message})`); continue; }
      if (!m.odol.length && !m.mlod.length && !m.other.length) continue;     // без моделей — не интересен
      withModels++;
      if (scan.check(f).length) bad++;
    }
    console.log(`\nPBO с моделями: ${withModels}, с проблемами: ${bad}`);
    if (bad) process.exitCode = 1;
  },
  info({ pos }) {
    const M = require('./lib/mlod.js');
    for (const L of M.read(pos[0]).lods) {
      const mass = L.tags.find(t => t.name === '#Mass#');
      let kg = 0; if (mass) for (let i = 0; i < mass.data.length; i += 4) kg += mass.data.readFloatLE(i);
      const names = L.tags.filter(t => !t.name.startsWith('#'));
      const props = M.props(L).map(([k, v]) => `${k}=${v}`).join(' ');
      console.log(`${L.name.padEnd(22)} точек ${String(L.points.length / 3).padStart(7)}  граней ${String(L.faces.length).padStart(7)}  выделений ${String(names.length).padStart(4)}  прокси ${String(names.filter(t => t.name.startsWith('proxy:')).length).padStart(2)}${kg ? `  масса ${Math.round(kg)} кг` : ''}${props ? '  ' + props : ''}`);
    }
  },
  sel({ pos, opt }) {
    const M = require('./lib/mlod.js');
    if (!pos[1]) throw new Error('node vkit.js sel <файл.p3d> <regex>');
    const re = new RegExp(pos[1], 'i');
    for (const L of M.read(pos[0]).lods) for (const s of M.selections(L).filter(x => re.test(x.name))) {
      const at = s.pts.slice(0, opt.points ? s.pts.length : 1).map(i => '(' + M.pt(L, i).map(c => c.toFixed(3)).join(', ') + ')').join(' ');
      console.log(`[${L.name}] ${s.name}: точек ${s.pts.length}, граней ${s.faces.length}  ${at}`);
    }
  },
  compare({ pos }) {
    const [a, b] = pos.map(p => path.resolve(p));
    for (const d of [a, b]) if (!d || !fs.existsSync(d)) throw new Error('node vkit.js compare <папка А> <папка Б>');
    const map = (d) => new Map(walk(d).map(f => [rel(d, f).toLowerCase(), f]));
    const A = map(a), B = map(b);
    const onlyA = [...A.keys()].filter(k => !B.has(k)).sort(), onlyB = [...B.keys()].filter(k => !A.has(k)).sort();
    const diff = [...A.keys()].filter(k => B.has(k) && sha(A.get(k)) !== sha(B.get(k))).sort();
    console.log(`общих файлов ${A.size - onlyA.length}, различаются ${diff.length}, только в А ${onlyA.length}, только в Б ${onlyB.length}`);
    for (const [t, l] of [['различаются', diff], ['только в А', onlyA], ['только в Б', onlyB]]) if (l.length) { console.log(t + ':'); printList(l, 30); }
    if (diff.length || onlyA.length || onlyB.length) process.exitCode = 1;
  },
  help() { console.log(HELP); },
};

const [name = 'help', ...rest] = process.argv.slice(2);
try {
  if (!commands[name]) throw new Error(`нет команды ${name}\n\n${HELP}`);
  commands[name](args(rest));
} catch (e) {
  console.error('\nОШИБКА: ' + e.message);
  if (process.env.VKIT_DEBUG) console.error(e.stack);
  process.exitCode = 1;
}
