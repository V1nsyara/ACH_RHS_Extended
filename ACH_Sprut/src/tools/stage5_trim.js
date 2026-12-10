// Этап 5: числа проверок одним небольшим файлом check.json (в полных check.json перечислены все состояния).
// node stage5_trim.js <рабочая папка stage5_run.sh> <src/renders/stage5>
'use strict';
const fs = require('fs'), path = require('path');
const [work, out] = process.argv.slice(2);
const rd = (f) => JSON.parse(fs.readFileSync(path.join(work, f), 'utf8'));
const c = rd('check.json');
const hits = {};
for (const [test, d] of Object.entries(c.hits)) {
  hits[test] = {};
  for (const [k, v] of Object.entries(d)) {
    if (!k.includes('СВОЁ')) continue;                       // донорские пересечения (манекен с донором) в отчёт не идут: у донора они есть и без наших деталей
    const where = [...new Set(v.where.map(x => JSON.stringify(x[0])))];
    hits[test][k] = { пар_треугольников: v.n, где: where.slice(0, 12).map(JSON.parse), всего_положений: where.length };
  }
  if (!Object.keys(hits[test]).length) delete hits[test];
}
const crew = rd('crew5.json');
const res = {
  заметка: 'координаты: X влево, Y вверх, Z вперёд; углы — от носа влево; модуль: (угол, возвышение); водитель: (азимут башни, возвышение орудия). Только пересечения со СВОИМИ деталями; донорские — в полном check.json рабочей папки.',
  позы: Object.fromEntries(Object.entries(crew.poses).map(([k, v]) => [k, { rtm: v.rtm, кадров: v.frames, x: v.x, y: v.y, z: v.z, глаза_от_прокси: v.eyes }])),
  пересечения_со_своими_деталями: hits,
  глубина_мм: c.depth,
  камеры: c.cameras,
  оптика: c.optics,
  варианты: rd('options.json'),
  сдвиг_оси_модуля: rd('modshift.json'),
};
fs.writeFileSync(path.join(out, 'check.json'), JSON.stringify(res, null, 1));
console.log('check.json', Math.round(fs.statSync(path.join(out, 'check.json')).size / 1024), 'КБ');
