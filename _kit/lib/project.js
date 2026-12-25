// Описание машины: <папка машины>/vehicle.json. Поля описаны в _kit/README.md.
'use strict';
const fs = require('fs'), path = require('path');
const { KIT } = require('./env.js');

const BASES = ['own', 'rhs'];

function load(arg) {
  if (!arg) throw new Error('не указана машина (папка с vehicle.json, например ACH_Chaborz)');
  const dir = [arg, path.join(KIT, '..', arg)].map(p => path.resolve(p)).find(p => fs.existsSync(p));
  if (!dir) throw new Error('нет папки ' + arg);
  const file = fs.statSync(dir).isDirectory() ? path.join(dir, 'vehicle.json') : dir;
  if (!fs.existsSync(file)) throw new Error('нет ' + file);
  const root = path.dirname(file);
  const j = JSON.parse(fs.readFileSync(file, 'utf8'));
  const bad = (m) => { throw new Error(`${file}: ${m}`); };
  if (!j.name) bad('нет поля name');
  if (!BASES.includes(j.base)) bad(`base должен быть одним из: ${BASES.join(', ')} (own — своя модель, rhs — переделанная модель RHS)`);
  const addon = path.resolve(root, j.addon || path.join('addons', j.name));
  if (!fs.existsSync(path.join(addon, 'config.cpp'))) bad('нет config.cpp в ' + addon);
  const steps = (j.steps || []).map((s, i) => {     // шаги над копиями моделей, см. stage.js
    const script = path.resolve(root, s.script || '');
    if (!s.script || !fs.existsSync(script)) bad(`steps[${i}]: нет скрипта ${s.script}`);
    const run = require(script)[s.fn];
    if (typeof run !== 'function') bad(`steps[${i}]: ${s.script} не экспортирует функцию ${s.fn}`);
    return { title: s.title || s.fn, run };
  });
  return {
    file, root, addon,
    name: j.name,
    prefix: j.prefix || j.name,
    base: j.base,
    faceOrder: j.faceOrder || null,          // только base=rhs: { reference: { "<наша>.p3d": "<MLOD или путь в PBO RHS>" }, interior, own }
    deps: j.deps || [],                      // дополнительные PBO: [{ prefix, pbo }]
    noGameData: (j.noGameData || []).map(d => path.resolve(root, d)),   // папки образца: их файлы не должны попасть в мод
    strict: j.strict || [],                  // какие проверки с предупреждениями останавливают сборку
    install: j.install || null,
    modelCfg: j.modelCfg || [],              // фрагменты model.cfg машин семейства, см. merge_modelcfg.js
    steps,
    models: fs.readdirSync(addon).filter(f => /\.p3d$/i.test(f)),
  };
}

module.exports = { load };
