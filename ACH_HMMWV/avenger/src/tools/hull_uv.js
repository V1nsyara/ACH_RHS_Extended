// Этап 4: развёртка своих деталей корпуса на общем атласе башни. Одна «карта» на деталь и сторону (ось, куда
// смотрит грань): у выпуклого тела такая проекция без наложений, а грани всех LOD ложатся в одни и те же места,
// поэтому текстура запекается по res 1 и годится дальним видам. У гнутой крыши внутренняя сторона — отдельные карты.
// Координаты: X влево, Y вверх, Z вперёд. (a, b) — метры; a × b = наружу, то есть без зеркала.
'use strict';

const BS = String.fromCharCode(92);
const TEX = ['ach_hmmwv', 'data', 'ach_hmmwv_av_wdl_co.paa'].join(BS);   // окраска по умолчанию
const MAT = ['ach_hmmwv', 'data', 'ach_hmmwv_av.rvmat'].join(BS);
const SELECTION = 'camo_av';

const AXES = [
  (p, s) => [-s * p[2], p[1]],                            // ±x
  (p, s) => [p[0], -s * p[2]],                            // ±y
  (p, s) => [s * p[0], p[1]],                             // ±z
];

// part — ключ детали, out — нормаль грани наружу, inner — внутренняя сторона гнутой крыши
function chart(part, out, inner, pts) {
  const m = out.map(Math.abs);
  const ax = m[0] >= m[1] - 1e-6 && m[0] >= m[2] - 1e-6 ? 0 : (m[1] >= m[2] - 1e-6 ? 1 : 2);
  const s = out[ax] < 0 ? -1 : 1;
  return { key: part + '|' + (s < 0 ? '-' : '+') + 'xyz'[ax] + (inner ? '|in' : ''), ab: pts.map(p => AXES[ax](p, s)) };
}

// layout[key] = [m00, m01, m02, m10, m11, m12]: (a, b) -> (u, v) атласа, v снизу вверх; в MLOD v сверху вниз
function uvOf(layout, key, ab) {
  const m = layout[key];
  if (!m) throw new Error('в раскладке нет карты ' + key + ': пересоберите развёртку (stage4_run.sh)');
  return ab.map(([a, b]) => [m[0] * a + m[1] * b + m[2], 1 - (m[3] * a + m[4] * b + m[5])]);
}

module.exports = { chart, uvOf, TEX, MAT, SELECTION };
