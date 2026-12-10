// Ссылки моделей: текстуры, материалы, прокси всех LOD и текстуры внутри rvmat'ов (рекурсивно, свои и из зависимостей).
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const M = require('./mlod.js');
const pbo = require('./pbo.js');
const { need } = require('./env.js');
const { BS, norm } = require('./util.js');

function modelRefs(file) {
  const textures = new Set(), materials = new Set(), proxies = new Set();
  for (const L of M.read(file).lods) {
    for (const f of L.faces) { if (f.tex && !f.tex.startsWith('#')) textures.add(norm(f.tex)); if (f.mat && !f.mat.startsWith('#')) materials.add(norm(f.mat)); }
    for (const t of L.tags) if (t.name.startsWith('proxy:')) proxies.add(norm(t.name.slice(6).replace(/\.\d+$/, '')) + '.p3d');
  }
  return { textures, materials, proxies };
}

// текст rvmat/конфига; бинаризованный разворачивается CfgConvert
function readText(file) {
  let b = fs.readFileSync(file);
  if (b.slice(0, 4).toString('latin1') === '\0raP') {
    const tmp = path.join(os.tmpdir(), `vkit_derap_${process.pid}.txt`);
    cp.execFileSync(need('cfgconvert').cfgconvert, ['-txt', '-dst', tmp, file], { stdio: 'ignore' });
    b = fs.readFileSync(tmp);
    fs.rmSync(tmp, { force: true });
  }
  return b.toString('latin1');
}
const rvmatRefs = (file) => [...readText(file).matchAll(/texture\s*=\s*"([^"]+)"/gi)].map(m => m[1]).filter(x => x && !x.startsWith('#')).map(norm);

// Разрешить все ссылки машины. Файлы зависимостей извлекаются в outDir (нужны и для Binarize).
// Возвращает { own: [пути], deps: [пути], missing, external }, элементы вида "путь (почему) <- кто ссылается".
//   missing  — ошибка: нет своего файла или префикс пути не принадлежит ни моду, ни игре, ни зависимостям;
//   external — в игре или зависимости нет такого файла (бывает и у самих моделей RHS), либо ссылка без папки.
// files: Map(имя модели -> файл, из которого читать), по умолчанию модели из addon.
function resolve(prj, outDir, files = null) {
  const own = new Set(), got = new Set(), missing = [], external = [], done = new Set();
  const prefix = norm(prj.prefix) + BS;
  const absent = (p, from) => {
    if (!p.includes(BS)) external.push(`${p} (ссылка без папки) <- ${from}`);
    else if (pbo.locate(p, prj.deps)) external.push(`${p} (нет в PBO) <- ${from}`);
    else missing.push(`${p} (путь не принадлежит моду, игре или зависимостям) <- ${from}`);
  };
  const visit = (p, from) => {
    if (done.has(p)) return;
    done.add(p);
    if (p.endsWith('.p3d')) {            // прокси: модель из игры в песочницу не кладётся, проверяется только наличие
      if (p.startsWith(prefix)) { if (!fs.existsSync(path.join(prj.addon, p.slice(prefix.length)))) missing.push(`${p} (нет в моде) <- ${from}`); }
      else if (!pbo.find(p, prj.deps)) absent(p, from);
      return;
    }
    let file;
    if (p.startsWith(prefix)) {
      const inner = p.slice(prefix.length);
      file = [inner, inner.replace(/\.(tga|png|tif)$/, '.paa')].map(x => path.join(prj.addon, x)).find(x => fs.existsSync(x));
      if (!file) { missing.push(`${p} (нет в моде) <- ${from}`); return; }
      own.add(p);
    } else {
      const hit = pbo.find(p, prj.deps);
      if (!hit) { absent(p, from); return; }
      file = path.join(outDir, hit.path);
      if (!fs.existsSync(file)) pbo.extract(hit.pbo, hit.rel, file);
      got.add(hit.path);
    }
    if (p.endsWith('.rvmat')) for (const t of rvmatRefs(file)) visit(t, p);
  };
  for (const m of prj.models) {
    const r = modelRefs(files ? files.get(m) : path.join(prj.addon, m));
    for (const p of [...r.materials, ...r.textures, ...r.proxies]) visit(p, m);
  }
  return { own: [...own].sort(), deps: [...got].sort(), missing, external };
}

module.exports = { modelRefs, resolve, readText };
