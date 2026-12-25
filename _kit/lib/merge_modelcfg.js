// Общий model.cfg семейства из фрагментов машин (по образцу ACH_Stryker/src/tools/merge_modelcfg.js).
// Фрагмент — полный model.cfg на одну модель: CfgSkeletons и CfgModels с одним class Default. Пишет его генератор машины;
// список фрагментов — modelCfg в vehicle.json. Сводный файл руками не править: vkit modelcfg <машина>.
'use strict';
const fs = require('fs'), path = require('path');

// тело "class <name> { ... };" без внешних скобок; строки и комментарии при счёте скобок пропускаются
function block(text, name, from) {
  const m = new RegExp(`class\\s+${name}\\b[^{;]*\\{`).exec(text);
  if (!m) throw new Error(`${from}: нет class ${name}`);
  const start = m.index + m[0].length;
  const re = /"[^"]*"|\/\/[^\n]*|\{|\}/g;
  re.lastIndex = start;
  let depth = 1, t;
  while ((t = re.exec(text))) {
    if (t[0] === '{') depth++;
    else if (t[0] === '}' && !--depth) {
      const end = /^\}\s*;?/.exec(text.slice(t.index))[0].length;
      return { inner: text.slice(start, t.index), at: m.index, end: t.index + end };
    }
  }
  throw new Error(`${from}: не закрыт class ${name}`);
}
// имена классов верхнего уровня в теле
function topClasses(body, from) {
  const names = [];
  for (let rest = body; ;) {
    const m = /class\s+(\w+)/.exec(rest.replace(/\/\/[^\n]*/g, s => ' '.repeat(s.length)));
    if (!m) return names;
    names.push(m[1]);
    rest = rest.slice(block(rest, m[1], from).end);
  }
}
const trim = (s) => s.replace(/^\s*\n/, '').replace(/\s+$/, '');

// parts: [{ name — подпись в сводном файле, text }] -> текст сводного model.cfg
function merge(parts, title) {
  const skeletons = [], models = [], seen = new Map();
  const unique = (kind, names, from) => { for (const n of names) { const k = kind + n.toLowerCase(); if (seen.has(k)) throw new Error(`${from}: class ${n} уже есть в ${seen.get(k)}`); seen.set(k, from); } };
  let dflt = null;
  for (const p of parts) {
    const text = p.text.replace(/\r\n/g, '\n');
    const sk = block(text, 'CfgSkeletons', p.name).inner;
    unique('скелет ', topClasses(sk, p.name), p.name);
    skeletons.push(`\t// ${p.name}\n${trim(sk)}`);
    const body = block(text, 'CfgModels', p.name).inner, d = block(body, 'Default', p.name);
    const same = d.inner.replace(/\s+/g, '');
    if (dflt && dflt.same !== same) throw new Error(`${p.name}: class Default отличается от ${parts[0].name}`);
    dflt = dflt || { same, text: body.slice(d.at, d.end) };
    const own = body.slice(0, d.at) + body.slice(d.end);
    unique('модель ', topClasses(own, p.name), p.name);
    models.push(`\t// ${p.name}\n${trim(own)}`);
  }
  return `// ${title}\nclass CfgSkeletons\n{\n${skeletons.join('\n')}\n};\nclass CfgModels\n{\n\t${dflt.text}\n${models.join('\n')}\n};\n`;
}

// prj — из project.js; пишет <аддон>/model.cfg или out
function write(prj, out = path.join(prj.addon, 'model.cfg')) {
  if (!prj.modelCfg.length) throw new Error(`${prj.file}: нет списка modelCfg`);
  const parts = prj.modelCfg.map((p) => {
    const file = path.resolve(prj.root, p);
    if (!fs.existsSync(file)) throw new Error('нет фрагмента ' + file);
    return { name: p, text: fs.readFileSync(file, 'utf8') };
  });
  fs.writeFileSync(out, merge(parts, `Сводный model.cfg ${prj.name}: собран vkit modelcfg из фрагментов машин, руками не править.`));
  return { out, parts: parts.map(p => p.name) };
}

module.exports = { merge, write };
