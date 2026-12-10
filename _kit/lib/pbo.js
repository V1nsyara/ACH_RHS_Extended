// Чтение PBO игры и модов через hemtt и поиск файла по виртуальному пути (a3\..., rhsafrf\addons\..., свои deps).
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const { env, need } = require('./env.js');
const { BS, norm } = require('./util.js');

const lists = new Map();
// Map: путь внутри PBO (нижний регистр) -> путь как записан
function list(pbo) {
  let l = lists.get(pbo);
  if (!l) {
    const out = cp.execFileSync(need('hemtt').hemtt, ['utils', 'pbo', 'inspect', pbo], { encoding: 'utf8', maxBuffer: 1 << 27 });
    l = new Map(out.split(/\r?\n/).map(x => (x.split('│')[1] || '').trim()).filter(n => /\.\w+$/.test(n)).map(n => [n.toLowerCase(), n]));
    lists.set(pbo, l);
  }
  return l;
}

function extract(pbo, inner, dst) {
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  cp.execFileSync(env().hemtt, ['utils', 'pbo', 'extract', pbo, inner, dst], { stdio: 'ignore' });
  if (!fs.existsSync(dst)) throw new Error(`hemtt не извлёк ${inner} из ${pbo}`);
}

let a3;
function a3Pbos() {   // 'a3\<имя>' -> файл: основные Addons и Addons каждого DLC
  if (a3) return a3;
  const root = need('arma3').arma3;
  const dirs = [path.join(root, 'Addons'), ...fs.readdirSync(root, { withFileTypes: true })
    .filter(e => e.isDirectory() && !e.name.startsWith('!') && !/^addons$/i.test(e.name)).map(e => path.join(root, e.name, 'Addons'))];
  a3 = new Map();
  for (const d of dirs) if (fs.existsSync(d)) for (const f of fs.readdirSync(d)) if (/\.pbo$/i.test(f)) {
    const k = 'a3' + BS + f.slice(0, -4).toLowerCase();
    if (!a3.has(k)) a3.set(k, path.join(d, f));
  }
  return a3;
}

// В каком PBO искать путь: { pbo, rel } | null (префикс никому не принадлежит)
function locate(p, deps = []) {
  const v = norm(p), parts = v.split(BS);
  for (const d of deps) {
    const pre = norm(d.prefix).replace(/\\+$/, '') + BS;
    if (v.startsWith(pre)) return { pbo: d.pbo, rel: v.slice(pre.length) };
  }
  if (parts[0] === 'a3') {
    for (let n = parts.length - 1; n >= 2; n--) {
      // вложенные PBO игры называются через подчёркивание: a3\ui_f\data — это ui_f_data.pbo
      const nested = n > 2 && a3Pbos().get('a3' + BS + parts.slice(1, n).join('_'));
      if (nested && list(nested).has(parts.slice(n).join(BS).replace(/\.(tga|png|tif)$/, '.paa'))) return { pbo: nested, rel: parts.slice(n).join(BS) };
      const pbo = a3Pbos().get(parts.slice(0, n).join(BS));
      if (pbo) return { pbo, rel: parts.slice(n).join(BS) };
    }
    return null;
  }
  const mod = env().mods[parts[0]];
  if (mod && parts[1] === 'addons' && parts.length > 3) {
    const pbo = path.join(mod, parts[2] + '.pbo');
    return { pbo, rel: parts.slice(3).join(BS) };
  }
  return null;
}

// Найти файл в зависимостях с учётом того, что rvmat'ы ссылаются на .tga/.png, а в PBO лежат .paa.
function find(p, deps = []) {
  const v = norm(p);
  for (const c of /\.(tga|png|tif)$/.test(v) ? [v.replace(/\.\w+$/, '.paa'), v] : [v]) {
    const hit = locate(c, deps);
    if (hit && fs.existsSync(hit.pbo) && list(hit.pbo).has(hit.rel)) return { pbo: hit.pbo, rel: list(hit.pbo).get(hit.rel), path: c };
  }
  return null;
}

module.exports = { list, extract, locate, find };
