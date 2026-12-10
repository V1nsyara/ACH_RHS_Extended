// Шаги над копиями моделей перед проверками и Binarize (vehicle.json, поле steps). MLOD в addons не меняются:
// копии лежат в <work>/staged, по ним идут проверки и из них собирается песочница.
// Шаг — функция fn(файл) из скрипта машины: правит MLOD на месте и возвращает, что сделала (массив строк, объект
// «что: сколько», число или пусто). Каждая копия проходит все шаги в порядке списка.
'use strict';
const fs = require('fs'), path = require('path');

function describe(r) {
  if (Array.isArray(r)) return r.join(' ');
  if (r && typeof r === 'object') return Object.entries(r).map(([k, v]) => `${k.split(/[\\/]/).pop()} ${v}`).join(', ');
  return r ? String(r) : '';
}

// -> { files: Map(имя модели -> копия), log: ["шаг, модель: что сделано"] }
function stage(prj, work) {
  const dir = path.join(work, 'staged');
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const files = new Map(), log = [];
  for (const m of prj.models) {
    const to = path.join(dir, m);
    fs.copyFileSync(path.join(prj.addon, m), to);
    files.set(m, to);
    for (const s of prj.steps) {
      let r;
      try { r = s.run(to); }
      catch (e) { throw new Error(`шаг «${s.title}», ${m}: ${e.message}`); }
      const text = describe(r);
      if (text) log.push(`${s.title}, ${m}: ${text}`);
    }
  }
  return { files, log };
}

module.exports = { stage };
