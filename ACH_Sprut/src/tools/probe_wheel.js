// Проба пересадки одного опорного катка (этап 1).
// node probe_wheel.js <папка prepare.sh> <папка выхода> [кость=kolol4]
// Пишет <выход>/probe.p3d (MLOD донора с одним катком БМД-4М в res 1, 2, 4) и сверяет габариты.
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');
const W = require('./wheel.js');

const [work, out, bone = 'kolol4'] = process.argv.slice(2);
if (!work || !out) throw new Error('node probe_wheel.js <папка prepare.sh> <выход> [кость]');
const donor = m.read(path.join(work, 'mlod', 'rhs_sprut.p3d'));
const bmd = m.read(path.join(work, 'mlod_bmd4m', 'rhs_bmd_4m.p3d'));
const side = /kolop|kolp/.test(bone) ? -1 : 1;
const from = side > 0 ? 'kolol1' : 'kolop1';
const TRACK_X = 1.357;
const lodOf = (M, n) => M.lods.find((L) => L.name === n);

const ref = W.bonePart(W.fromLod(lodOf(donor, 'res 1')), bone);
const refSrc = W.bonePart(W.fromLod(lodOf(bmd, 'res 1')), from);
const scale = ref.box.d[1] / refSrc.box.d[1];
const f3 = (a) => a.map((x) => x.toFixed(4)).join(' ');
console.log(`кость ${bone} <- ${from}, масштаб ${scale.toFixed(4)} (диаметр ${refSrc.box.d[1].toFixed(3)} -> ${ref.box.d[1].toFixed(3)})`);
for (const n of ['res 1', 'res 2', 'res 4']) {
  const i = donor.lods.findIndex((L) => L.name === n);
  const D = W.fromLod(donor.lods[i]), S = W.fromLod(lodOf(bmd, n));
  const was = W.bonePart(D, bone);
  const r = W.putWheel(D, S, { bone, from, scale, rimX: side * TRACK_X });
  const now = W.bonePart(D, bone);
  console.log(`${n}: граней ${r.removed} -> ${r.added}`);
  console.log(`   центр было  ${f3(was.box.c)}   размер ${f3(was.box.d)}`);
  console.log(`   центр стало ${f3(now.box.c)}   размер ${f3(now.box.d)}   сдвиг y,z ${(Math.hypot(now.box.c[1] - was.box.c[1], now.box.c[2] - was.box.c[2]) * 1000).toFixed(3)} мм`);
  donor.lods[i] = W.finish(D);
}
fs.mkdirSync(out, { recursive: true });
m.write(donor, path.join(out, 'probe.p3d'));
console.log('->', path.join(out, 'probe.p3d'));
