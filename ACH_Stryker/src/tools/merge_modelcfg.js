// Общий model.cfg семейства Stryker из фрагментов машин. Каждый генератор пишет только свой фрагмент (полный
// model.cfg на одну модель); addons/ACH_Stryker/model.cfg руками не править.
// node src/tools/merge_modelcfg.js        (из ACH_Stryker)
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const PARTS = ['src/models/model.cfg', 'm1129/src/models/model.cfg'];      // новая машина семейства — строкой сюда
const OUT = path.join(ROOT, 'addons', 'ACH_Stryker', 'model.cfg');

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

const trim = (s) => s.replace(/^\s*\n/, '').replace(/\s+$/, '');
const skeletons = [], models = [];
let dflt = null;
for (const p of PARTS) {
  const text = fs.readFileSync(path.join(ROOT, p), 'utf8').replace(/\r\n/g, '\n');
  skeletons.push(`	// ${p}\n${trim(block(text, 'CfgSkeletons', p).inner)}`);
  const body = block(text, 'CfgModels', p).inner;
  const d = block(body, 'Default', p);
  const same = d.inner.replace(/\s+/g, '');
  if (dflt && dflt.same !== same) throw new Error(`${p}: class Default отличается от ${PARTS[0]}`);
  dflt = dflt || { same, text: body.slice(d.at, d.end) };
  models.push(`	// ${p}\n${trim(body.slice(0, d.at) + body.slice(d.end))}`);
}
fs.writeFileSync(OUT, `// Сводный model.cfg семейства Stryker: сгенерирован src/tools/merge_modelcfg.js, руками не править.
class CfgSkeletons
{
${skeletons.join('\n')}
};
class CfgModels
{
	${dflt.text}
${models.join('\n')}
};
`);
console.log(`${OUT}: фрагментов ${PARTS.length}`);
