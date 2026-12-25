// Этап 11 (2026-12-18, решение пользователя: решётки заменить на ДЗ как у Bradley RHS и kgn25; вид решёток остаётся).
// У ДЗ RHS эффект взрыва (вспышка, звук, дым, осколки) рисуется в точке Memory fx_<имя секции> (DestructionEffects >> position).
// Делает: в Memory LOD добавляет по точке fx_<id> на каждую из 25 секций (id — как в stage9_slat_sections.js);
//   точка — центр точек HitPoints секции ach_sl_<id> (там, где секция стоит); выделение fx_<id> = одна точка;
//   точки башенных секций (tla…trc) — ещё и в выделении ach_armor_turret (кость башни), чтобы эффект ехал с башней;
//   в кости секции (ach_sl_<id>) точки НЕ кладутся: она прячется при уроне, и точка схлопнулась бы в начало координат.
// Повторный запуск на готовой модели ничего не меняет.
// node src/tools/stage11_era_fx.js <ACH_Sprut_SDM.p3d>
'use strict';
const path = require('path');
const M = require(path.resolve(__dirname, '..', '..', '..', '_kit', 'lib', 'mlod_edit.js'));
const { IDS } = require('./stage9_slat_sections.js');

const sel = (L, name) => M.selections(L).find(s => s.name === name);

function fix(file) {
  const m = M.read(file);
  const hp = m.lods.find(l => l.name === 'HitPoints');
  const mem = m.lods.find(l => l.name === 'Memory');
  if (!hp || !mem) throw new Error('нет LOD HitPoints или Memory');
  if (IDS.every(id => sel(mem, 'fx_' + id))) return [];

  const pts = [], pointSels = {}, turret = [];
  for (const id of IDS) {
    const s = sel(hp, 'ach_sl_' + id);
    if (!s || !s.pts.length) throw new Error('в HitPoints нет выделения ach_sl_' + id + ' (сначала stage9_slat_sections.js)');
    const c = [0, 0, 0];
    for (const i of s.pts) { const p = M.pt(hp, i); c[0] += p[0]; c[1] += p[1]; c[2] += p[2]; }
    const k = pts.push(c.map(x => x / s.pts.length)) - 1;
    pointSels['fx_' + id] = [k];
    if (id[0] === 't') turret.push(k);
  }
  if (turret.length) pointSels.ach_armor_turret = turret;
  M.appendGeometry(mem, { points: pts, faces: [], pointSels });
  M.write(m, file);
  return IDS.map((id, k) => `fx_${id}: ${pts[k].map(x => x.toFixed(3)).join(', ')}`);
}

if (require.main === module) {
  const file = process.argv[2];
  const r = fix(file);
  if (r.length) { console.log(r.join('\n')); }
  else console.log('точки fx_* уже есть, без изменений');
}
module.exports = { fix };
