// config.cpp / model.cfg -> дерево классов. CfgConvert разворачивает include и макросы и заодно проверяет синтаксис,
// дальше разбирается уже его ровный текстовый вывод.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const { need } = require('./env.js');

function convert(file, work) {
  const { cfgconvert } = need('cfgconvert');
  fs.mkdirSync(work, { recursive: true });
  const bin = path.join(work, path.basename(file) + '.bin'), txt = bin + '.txt';
  fs.rmSync(bin, { force: true }); fs.rmSync(txt, { force: true });
  const a = cp.spawnSync(cfgconvert, ['-bin', '-dst', bin, file], { cwd: path.dirname(file), encoding: 'latin1' });
  if (a.status !== 0 || !fs.existsSync(bin)) throw new Error(`CfgConvert не принял ${file}:\n${((a.stdout || '') + (a.stderr || '')).trim()}`);
  cp.spawnSync(cfgconvert, ['-txt', '-dst', txt, bin], { encoding: 'latin1' });
  return parse(fs.readFileSync(txt, 'latin1'));
}

// { name, base, props: Map(имя в нижнем регистре -> строка|число|массив), classes: [] }
function parse(text) {
  const tok = (text.match(/\/\/[^\n]*|"(?:[^"]|"")*"|[A-Za-z0-9_.$#\-\\]+|\+=|\S/g) || []).filter(t => !t.startsWith('//'));
  let i = 0;
  const unq = (t) => (t.startsWith('"') ? t.slice(1, -1).replace(/""/g, '"') : t);
  const value = () => {
    if (tok[i] === '{') {
      i++;
      const a = [];
      while (tok[i] !== '}') { if (tok[i] === ',') i++; else a.push(value()); }
      i++;
      return a;
    }
    let s = unq(tok[i++]);
    while (i < tok.length && !/^[;,}]$/.test(tok[i])) s += unq(tok[i++]);
    return s;
  };
  const body = (cls) => {
    while (i < tok.length && tok[i] !== '}') {
      const t = tok[i++];
      if (t === ';') continue;
      if (t === 'delete') { i++; continue; }
      if (t === 'class') {
        const c = { name: tok[i++], base: null, props: new Map(), classes: [] };
        if (tok[i] === ':') { i++; c.base = tok[i++]; }
        if (tok[i] === '{') { i++; body(c); i++; cls.classes.push(c); }
        continue;
      }
      const name = t.toLowerCase();
      while (tok[i] === '[' || tok[i] === ']') i++;
      if (tok[i] === '=' || tok[i] === '+=') { i++; cls.props.set(name, value()); }
    }
    return cls;
  };
  return body({ name: '', base: null, props: new Map(), classes: [] });
}

// обход всех классов; visit(класс, путь имён предков)
function each(cls, visit, trail = []) {
  for (const c of cls.classes) { visit(c, trail); each(c, visit, [...trail, c.name]); }
}
const child = (cls, name) => cls && cls.classes.find(c => c.name.toLowerCase() === name.toLowerCase());
const strings = (v) => (Array.isArray(v) ? v.flatMap(strings) : typeof v === 'string' ? [v] : []);

module.exports = { convert, parse, each, child, strings };
