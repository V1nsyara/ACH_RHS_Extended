// Позы командира «внутри» (2026-12-02): сидячая поза пулемётчика-оператора RHS M1127 (gunner_in), сдвинутая целиком на сиденье в
// корзину под люком командира, её KIA-вариант и переходы «изнутри наружу» и обратно (21 кадр) к стоящей позе RHS M2_Gunner.
// Всё пишется в BMTR v5 через инструменты ACH_Typhoon/src/tools/anim (позы RHS прочитаны, сдвинуты как твёрдое тело и записаны).
// node rtm_cmdr.js <папка anims rhsusf_c_stryker> <выход: addons/ACH_Stryker/anim>
// Сдвиг d — в системе RTM (X влево, Y вверх, Z назад; то же, что MLOD), от положения позы относительно прокси командира.
'use strict';
const fs = require('fs'), path = require('path');
const AN = path.join(__dirname, '../../../ACH_Typhoon/src/tools/anim');
const B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js'));

// таз сидящего должен стоять на (x −0,70; y 1,20; z −0,86) (замеры, Z вперёд), прокси командира (0,556; 1,077; −0,772),
// поза gunner_in: таз от прокси (−0,01; −0,71; +0,01)
const SEAT = (process.env.SEAT || '-0.660,1.220,-0.930').split(',').map(Number);
const PROXY = [0.556, 1.077, -0.772], PEL_IN = [-0.007, -0.708, 0.009];
const D = [SEAT[0] - PROXY[0] - PEL_IN[0], SEAT[1] - PROXY[1] - PEL_IN[1], -(SEAT[2] - PROXY[2]) - PEL_IN[2]];

const [dir, out] = process.argv.slice(2);
if (!out) throw new Error('node rtm_cmdr.js <anims> <out>');
fs.mkdirSync(out, { recursive: true });
const rtm = (n) => path.join(dir, `stryker_${n}.rtm`);
const T = (v) => ({ R: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: v });

const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };

// записать файл: заголовок и имена костей — из шаблона, времена и кадры — свои (без сжатия)
function write(template, file, phases, times) {
  const src = fs.readFileSync(template); let o = 4; const u32 = () => { const v = src.readUInt32LE(o); o += 4; return v; };
  u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (src[o]) o++; o++; } u32(); u32();
  const head = Buffer.from(src.subarray(0, o)); head.writeUInt32LE(phases.length, 21);
  const tb = Buffer.alloc(5 + 4 * times.length); tb.writeUInt32LE(times.length, 0); times.forEach((t, i) => tb.writeFloatLE(t, 5 + 4 * i));
  const frames = phases.map((loc) => {
    const arr = Buffer.alloc(5 + loc.length * 14); arr.writeUInt32LE(loc.length, 0);
    loc.forEach((L, i) => { const p = 5 + i * 14; L.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
    return arr;
  });
  fs.writeFileSync(file, Buffer.concat([head, tb, ...frames]));
}

// все кости кадра — как твёрдое тело на d
function moved(r, phase, d) {
  const G = F.globals(r.names, r.phases[phase]), NG = {};
  for (const b of Object.keys(G)) NG[b] = F.mul(T(d), G[b]);
  return F.locals(r.names, NG);
}
const slerp = (a, b, s) => { let c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; const bb = c < 0 ? b.map(v => -v) : b; c = Math.abs(c);
  if (c > 0.9995) { const q = a.map((v, k) => v + (bb[k] - v) * s); const n = Math.hypot(...q); return q.map(v => v / n); }
  const th = Math.acos(c), s1 = Math.sin((1 - s) * th) / Math.sin(th), s2 = Math.sin(s * th) / Math.sin(th); return a.map((v, k) => v * s1 + bb[k] * s2); };
const blend = (A, Bp, s) => A.map((a, i) => ({ q: slerp(a.q, Bp[i].q, s), t: a.t.map((v, k) => v + (Bp[i].t[k] - v) * s) }));

const rIn = B.read(rtm('m1127_gunner_in')), rKia = B.read(rtm('m1127_gunner_in_kia')), rOut = B.read(rtm('m1127_m2_gunner')), rTr = B.read(rtm('m1127_gunner_turnout'));

// списки костей у RTM разные (у M2_Gunner 64, у перехода 65, у gunner_in 103): сводим по именам, чего нет в целевой позе — берём из позы «внутри»
const byName = (names, loc) => Object.fromEntries(names.map((n, i) => [n, loc[i]]));
const inPose = byName(rIn.names, moved(rIn, 0, D));
const outPose = byName(rOut.names, rOut.phases[0].map(p => ({ q: p.q, t: p.t })));
write(rtm('m1127_gunner_in'), path.join(out, 'ACH_Stryker_Cmdr_In.rtm'), rIn.phases.map((_, i) => moved(rIn, i, D)), rIn.times);
write(rtm('m1127_gunner_in_kia'), path.join(out, 'ACH_Stryker_Cmdr_In_kia.rtm'), rKia.phases.map((_, i) => moved(rKia, i, D)), rKia.times);
const N = rTr.phases.length, ease = (s) => s * s * (3 - 2 * s);
const up = Array.from({ length: N }, (_, i) => rTr.names.map((n) => { const A = inPose[n], Bo = outPose[n] || A; return blend([A], [Bo], ease(i / (N - 1)))[0]; }));
write(rtm('m1127_gunner_turnout'), path.join(out, 'ACH_Stryker_Cmdr_TurnOut.rtm'), up, rTr.times);
write(rtm('m1127_gunner_turnout'), path.join(out, 'ACH_Stryker_Cmdr_TurnIn.rtm'), up.slice().reverse(), rTr.times);
console.log('сдвиг позы (RTM)', D.map(v => v.toFixed(3)).join(' '), '| кадров перехода', N);
