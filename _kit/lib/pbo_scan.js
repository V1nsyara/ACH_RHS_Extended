// Что лежит в готовом PBO: читается только заголовок и первые 4 байта каждой модели (без hemtt и без распаковки).
// Нужна, чтобы поймать необинаризованные модели (MLOD) в PBO: игра такие читает, но на каждой загрузке заново
// «бинаризует» их в памяти (в RPT тогда те же предупреждения, что печатает Binarize: «very small normal»,
// «No entry model.cfg/.../axis»), загрузка техники в Зевсе подвисает на десятки секунд, а PBO весит в разы больше.
'use strict';
const fs = require('fs'), path = require('path');

const METHOD_STORED = 0, METHOD_VERS = 0x56657273;     // 'Vers' — запись со свойствами PBO (префикс и т. д.)

// -> [{ name, method, size, data, magic }]; magic — первые 4 байта данных ('' если запись сжата)
function entries(file) {
  const fd = fs.openSync(file, 'r');
  try {
    let buf = Buffer.alloc(1 << 18), got = fs.readSync(fd, buf, 0, buf.length, 0), pos = 0, first = true;
    const more = () => { const b = Buffer.alloc(buf.length * 2); got = fs.readSync(fd, b, 0, b.length, 0); buf = b; };
    const need = (n) => { while (pos + n > got && got === buf.length) more(); if (pos + n > got) throw new Error(`${file}: обрезанный заголовок PBO`); };
    const list = [];
    for (;;) {
      let end = pos;
      for (;;) { need(end - pos + 1); if (buf[end] === 0) break; end++; }
      const name = buf.toString('latin1', pos, end);
      pos = end + 1;
      need(20);
      // поля записи: способ упаковки, исходный размер, резерв, время, размер данных в PBO
      const method = buf.readUInt32LE(pos), size = buf.readUInt32LE(pos + 4), dataSize = buf.readUInt32LE(pos + 16);
      pos += 20;
      if (first && name === '' && method === METHOD_VERS) {     // свойства: пары «имя\0значение\0», конец — пустое имя
        first = false;
        for (;;) {
          need(1);
          if (buf[pos] === 0) { pos++; break; }
          for (let k = 0; k < 2; k++) { while (true) { need(1); if (buf[pos++] === 0) break; } }
        }
        continue;
      }
      first = false;
      if (name === '') break;                                      // пустая запись — конец заголовка
      list.push({ name, method, size, dataSize });
    }
    let off = pos;
    for (const e of list) {
      e.data = off; off += e.dataSize;
      e.magic = '';
      if (e.method === METHOD_STORED && e.dataSize >= 4) { const m = Buffer.alloc(4); fs.readSync(fd, m, 0, 4, e.data); e.magic = m.toString('latin1'); }
    }
    return list;
  } finally { fs.closeSync(fd); }
}

// Модели PBO: { odol: [...], mlod: [...], other: [...] } (other — сжатые или с неизвестным заголовком)
function models(file) {
  const r = { odol: [], mlod: [], other: [], cfg: [] };
  for (const e of entries(file)) {
    if (/(^|\\)model\.cfg$/i.test(e.name)) r.cfg.push(e.name);
    if (!/\.p3d$/i.test(e.name)) continue;
    (e.magic === 'ODOL' ? r.odol : e.magic === 'MLOD' ? r.mlod : r.other).push(e);
  }
  return r;
}

const mb = (n) => (n / 1048576).toFixed(1) + ' МБ';

// Печатает итог по PBO, возвращает список проблем (пустой — всё хорошо).
function check(file, log = console.log) {
  const m = models(file), bad = [];
  if (m.mlod.length) bad.push(`необинаризованные модели (MLOD) ${m.mlod.length}: ${m.mlod.map(e => `${path.basename(e.name)} ${mb(e.dataSize)}`).join(', ')}`);
  if (m.other.length) bad.push(`модели неизвестного вида ${m.other.length}: ${m.other.map(e => `${path.basename(e.name)} (${e.magic ? 'заголовок ' + JSON.stringify(e.magic) : 'сжата'})`).join(', ')}`);
  log(`${path.basename(file)}: ${mb(fs.statSync(file).size)}, моделей ODOL ${m.odol.length}${bad.length ? ' — ПРОБЛЕМА' : ''}`);
  for (const b of bad) log('  ' + b);
  return bad;
}

module.exports = { entries, models, check };
