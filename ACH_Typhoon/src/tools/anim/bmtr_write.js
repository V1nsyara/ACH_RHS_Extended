// Запись RTM в формате BMTR v5 без сжатия по образцу готового файла: заголовок и порядок костей — его.
// const { names, locals, write } = require('bmtr_write.js').writer(<образец.rtm>)
//   locals(G) — глобальные матрицы {кость: [R, t]} -> локальные в порядке костей образца (чего нет — как в образце)
//   write(файл, [кадры от locals()], [время 0..1])
// Вынесено из ACH_Stryker/m1129/src/tools/crew/write_rtm.js; используют он и ACH_HMMWV/hawkeye.
'use strict';
const fs = require('fs'), path = require('path');
const B = require(path.join(__dirname, 'bmtr.js')), F = require(path.join(__dirname, 'fk.js')), S = require(path.join(__dirname, 'skel.js'));
const face = (n) => /^(face_|eye)/.test(n);

function writer(TEMPLATE) {
  const T = B.read(TEMPLATE);
  const names = T.names.map(n => n.toLowerCase());
  // глобальные матрицы из poses.json -> локальные в порядке костей шаблона; чего нет — как в шаблоне
  function locals(G) {
    const g = {};
    for (const [b, [R, t]] of Object.entries(G)) g[b] = { R, t };
    return names.map((n, i) => {
      const par = S.parent[n];
      if (face(n) || !g[n] || (par && !g[par])) return { q: T.phases[0][i].q, t: T.phases[0][i].t };
      return F.BFromLocal(par ? F.mul(F.inv(g[par]), g[n]) : g[n]);
    });
  }
  const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
    if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };
  function write(file, frames, times) {
    const src = fs.readFileSync(TEMPLATE); let o = 4; const u32 = () => { const v = src.readUInt32LE(o); o += 4; return v; };
    u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (src[o]) o++; o++; } u32(); u32();
    const head = Buffer.from(src.subarray(0, o)); head.writeUInt32LE(frames.length, 21);
    const tb = Buffer.alloc(5 + 4 * times.length); tb.writeUInt32LE(times.length, 0); times.forEach((t, i) => tb.writeFloatLE(t, 5 + 4 * i));
    const body = frames.map((loc) => {
      const arr = Buffer.alloc(5 + loc.length * 14); arr.writeUInt32LE(loc.length, 0);
      loc.forEach((L, i) => { const p = 5 + i * 14; L.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
      return arr;
    });
    fs.writeFileSync(file, Buffer.concat([head, tb, ...body]));
  }
  return { names, template: T, locals, write };
}
module.exports = { writer };
