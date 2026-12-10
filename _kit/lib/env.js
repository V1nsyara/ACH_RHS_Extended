// Где лежат Arma 3, Arma 3 Tools, моды RHS, hemtt и Dep3d. Игра ищется через реестр Steam и libraryfolders.vdf.
// Любой путь можно задать вручную в _kit/local.json: { "arma3": "...", "tools": "...", "dep3d": "...", "hemtt": "..." }
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');

const KIT = path.resolve(__dirname, '..');
const RHS_MODS = { 'rhsafrf': '@RHSAFRF', 'rhsusf': '@RHSUSAF', 'rhsgref': '@RHSGREF', 'rhssaf': '@RHSSAF' };

function steamLibraries() {
  const roots = [];
  try {
    const out = cp.execFileSync('reg', ['query', 'HKCU\\Software\\Valve\\Steam', '/v', 'SteamPath'], { encoding: 'utf8' });
    const m = /SteamPath\s+REG_SZ\s+(.+)/.exec(out);
    if (m) roots.push(path.normalize(m[1].trim()));
  } catch (e) { /* реестра нет: остаётся local.json */ }
  for (const r of [...roots]) {
    const vdf = path.join(r, 'steamapps', 'libraryfolders.vdf');
    if (!fs.existsSync(vdf)) continue;
    for (const m of fs.readFileSync(vdf, 'utf8').matchAll(/"path"\s+"([^"]+)"/g)) roots.push(path.normalize(m[1].replace(/\\\\/g, '\\')));
  }
  return [...new Set(roots)];
}

let cache;
function env() {
  if (cache) return cache;
  const file = path.join(KIT, 'local.json');
  const local = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  const inSteam = (name) => steamLibraries().map(l => path.join(l, 'steamapps', 'common', name)).find(p => fs.existsSync(p));
  const arma3 = local.arma3 || inSteam('Arma 3');
  const tools = local.tools || inSteam('Arma 3 Tools');
  const dep3d = local.dep3d || ['T:\\Arma3\\Разбинаривание\\Dep3d.exe', 'T:\\Arma3\\ACH_Tools\\dist\\Dep3d.exe'].find(p => fs.existsSync(p));
  cache = {
    arma3, tools, dep3d, hemtt: local.hemtt || 'hemtt',
    cfgconvert: tools && path.join(tools, 'CfgConvert', 'CfgConvert.exe'),
    binarize: tools && path.join(tools, 'Binarize', 'binarize_x64.exe'),
    addonBuilder: tools && path.join(tools, 'AddonBuilder', 'AddonBuilder.exe'),
    mods: Object.fromEntries(Object.entries(RHS_MODS).map(([k, v]) => [k, arma3 && path.join(arma3, '!Workshop', v, 'addons')])),
  };
  return cache;
}

// Останавливает команду с понятным сообщением, если чего-то нет.
function need(...keys) {
  const e = env();
  const lost = keys.filter(k => !e[k] || !(k === 'hemtt' ? runs(e[k]) : fs.existsSync(e[k])));
  if (lost.length) throw new Error(`не найдено: ${lost.join(', ')}. Задайте пути в ${path.join(KIT, 'local.json')}`);
  return e;
}

// запускается ли программа из PATH (hemtt --version отвечает с кодом 1, поэтому смотрим только на запуск)
const started = new Map();
function runs(exe) {
  if (!started.has(exe)) started.set(exe, !cp.spawnSync(exe, ['--version']).error);
  return started.get(exe);
}

module.exports = { env, need, KIT };
