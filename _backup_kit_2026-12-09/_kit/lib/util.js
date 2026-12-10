// Мелочи, нужные всем командам.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');

const BS = String.fromCharCode(92);
const norm = (p) => p.replace(/\//g, BS).replace(/^\\+/, '').toLowerCase();
const walk = (d) => (fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap(e => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)])) : []);
const sha = (f) => crypto.createHash('sha1').update(fs.readFileSync(f)).digest('hex');
const rel = (root, f) => path.relative(root, f).split(path.sep).join('/');
function cpdir(a, b, filter = () => true) {
  fs.mkdirSync(b, { recursive: true });
  for (const e of fs.readdirSync(a, { withFileTypes: true })) {
    const s = path.join(a, e.name), d = path.join(b, e.name);
    if (!filter(s, e)) continue;
    if (e.isDirectory()) cpdir(s, d, filter); else fs.copyFileSync(s, d);
  }
}
// повторяющиеся строки -> «3x строка»
function dedup(lines) {
  const m = new Map();
  for (const l of lines) m.set(l, (m.get(l) || 0) + 1);
  return [...m].map(([l, n]) => (n > 1 ? `${n}x ${l}` : l));
}
const printList = (items, max = 30, indent = '  ') => {
  items.slice(0, max).forEach(x => console.log(indent + x));
  if (items.length > max) console.log(`${indent}… ещё ${items.length - max}`);
};

module.exports = { BS, norm, walk, sha, rel, cpdir, dedup, printList };
