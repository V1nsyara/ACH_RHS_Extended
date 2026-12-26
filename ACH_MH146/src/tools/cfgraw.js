// Разбор и обратная запись config.cpp / model.cfg с сохранением типов значений (строки остаются в кавычках).
// _kit/lib/cfg.js для этого не годится: он отдаёт значения уже без кавычек.
'use strict';

const unq = (t) => (t.startsWith('"') ? t.slice(1, -1).replace(/""/g, '"') : t);
const q = (s) => '"' + s.replace(/"/g, '""') + '"';

// узел класса: { k:'class', name, base, body: [] | null }; свойство: { k:'prop', name, arr, value: токен | [] }
function parse(text) {
  const tok = (text.match(/\/\/[^\n]*|"(?:[^"]|"")*"|[A-Za-z0-9_.$#\-\\]+|\+=|\S/g) || []).filter(t => !t.startsWith('//'));
  let i = 0;
  const value = () => {
    if (tok[i] === '{') {
      i++;
      const a = [];
      while (tok[i] !== '}') { if (tok[i] === ',') i++; else a.push(value()); }
      i++;
      return a;
    }
    let s = tok[i++];
    while (i < tok.length && !/^[;,}]$/.test(tok[i])) s += tok[i++];
    return s;
  };
  const body = () => {
    const out = [];
    while (i < tok.length && tok[i] !== '}') {
      const t = tok[i++];
      if (t === ';') continue;
      if (t === 'class') {
        const c = { k: 'class', name: tok[i++], base: null, body: null };
        if (tok[i] === ':') { i++; c.base = tok[i++]; }
        if (tok[i] === '{') { i++; c.body = body(); i++; }
        out.push(c);
        continue;
      }
      let arr = false;
      while (tok[i] === '[' || tok[i] === ']') { arr = true; i++; }
      const op = tok[i++];
      out.push({ k: 'prop', name: t, arr, op, value: value() });
    }
    return out;
  };
  return body();
}

const val = (v) => (Array.isArray(v) ? '{' + v.map(val).join(', ') + '}' : v);
function emit(nodes, pad = '') {
  let out = '';
  for (const n of nodes) {
    if (n.k === 'prop') out += `${pad}${n.name}${n.arr ? '[]' : ''} ${n.op} ${val(n.value)};\n`;
    else {
      const head = `${pad}class ${n.name}${n.base ? ': ' + n.base : ''}`;
      if (!n.body) out += head + ';\n';
      else if (!n.body.length) out += head + ' {};\n';
      else out += `${head}\n${pad}{\n${emit(n.body, pad + '    ')}${pad}};\n`;
    }
  }
  return out;
}

const cls = (nodes, name) => nodes && nodes.find(n => n.k === 'class' && n.name.toLowerCase() === name.toLowerCase());
const prop = (nodes, name) => nodes && nodes.find(n => n.k === 'prop' && n.name.toLowerCase() === name.toLowerCase());
// задать свойство: значение — число, строка или массив
const raw = (v) => (Array.isArray(v) ? v.map(raw) : typeof v === 'string' ? q(v) : String(v));
function set(nodes, name, v) {
  const p = prop(nodes, name), value = raw(v);
  if (p) { p.value = value; p.op = '='; return; }
  const at = nodes.findIndex(n => n.k === 'class');
  nodes.splice(at < 0 ? nodes.length : at, 0, { k: 'prop', name, arr: Array.isArray(v), op: '=', value });
}

// все строковые значения и имена в дереве через одну функцию
function mapStrings(nodes, fn) {
  const walk = (v) => (Array.isArray(v) ? v.map(walk) : v.startsWith('"') ? q(fn(unq(v))) : v);
  for (const n of nodes) {
    if (n.k === 'prop') { n.value = walk(n.value); n.name = fn(n.name); }
    else { n.name = fn(n.name); if (n.base) n.base = fn(n.base); if (n.body) mapStrings(n.body, fn); }
  }
}
function strings(nodes, out = []) {
  const walk = (v) => { if (Array.isArray(v)) v.forEach(walk); else if (v.startsWith('"')) out.push(unq(v)); };
  for (const n of nodes) { if (n.k === 'prop') walk(n.value); else if (n.body) strings(n.body, out); }
  return out;
}

module.exports = { parse, emit, cls, prop, set, mapStrings, strings, unq, q };
