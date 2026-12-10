// Этап 8 (2026-12-09): камера оптики командира должна наклоняться вместе с ПКТМ.
// Было: точка ach_pano_view лежала только в кости ach_pano_turret (rotationY по obsturret), по возвышению не двигалась;
// у донора (commanderview в commander_gun) и в образце BI Test_Tank_01 (commanderview в Commander_Gun) точка прицела — в кости,
// которую наклоняет obsGun. Итог в игре (2026-12-07): ПКТМ поднимается, вид остаётся горизонтальным — трассеры выше перекрестия.
// Делает (MLOD, только Memory; повторный запуск ничего не меняет):
//   новая кость ach_pano_gun (родитель ach_pano_turret): в ней только ach_pano_view;
//   новая точка ach_pano_gun_axis там же, где ach_pano_view, в кости ach_pano_turret (оси лежат в родительской кости, как ach_mod_gun_axis);
//   ach_mod_view (в конфиге не используется) — из ach_mod_turret в ach_mod_gun, чтобы и запасная камера модуля наклонялась.
// model.cfg (кость в скелете и анимация ach_pano_gun_elevate) правится отдельно, руками; после перезапуска этапа 6 запустить снова.
// node src/tools/stage8_pano_elev.js <ACH_Sprut_SDM.p3d>
'use strict';
const path = require('path');
const M = require(path.resolve(__dirname, '..', '..', '..', '_kit', 'lib', 'mlod_edit.js'));

function sel(L, name) { return M.selections(L).find(s => s.name === name); }
function setPts(L, name, pts) { M.setSelectionPoints(L, name, pts); }

function fix(file) {
  const m = M.read(file);
  const L = m.lods.find(l => l.name === 'Memory');
  const out = [];
  const view = sel(L, 'ach_pano_view');
  if (!view || view.pts.length !== 1) throw new Error('в Memory нет одной точки ach_pano_view');
  const v = view.pts[0];

  if (!sel(L, 'ach_pano_gun')) {
    const turret = sel(L, 'ach_pano_turret');
    setPts(L, 'ach_pano_turret', turret.pts.filter(p => p !== v));
    setPts(L, 'ach_pano_gun', [v]);
    out.push('ach_pano_view: ach_pano_turret -> ach_pano_gun');
  }
  if (!sel(L, 'ach_pano_gun_axis')) {
    const { nP0 } = M.appendGeometry(L, { points: [M.pt(L, v)], faces: [], pointSels: { ach_pano_gun_axis: [0], ach_pano_turret: [0] } });
    out.push(`ach_pano_gun_axis: новая точка ${nP0} (${M.pt(L, nP0).map(x => x.toFixed(3)).join(', ')}) в ach_pano_turret`);
  }
  const mv = sel(L, 'ach_mod_view');
  if (mv && mv.pts.length === 1) {
    const p = mv.pts[0], mt = sel(L, 'ach_mod_turret'), mg = sel(L, 'ach_mod_gun');
    if (mt.pts.includes(p)) {
      setPts(L, 'ach_mod_turret', mt.pts.filter(x => x !== p));
      setPts(L, 'ach_mod_gun', [...mg.pts, p]);
      out.push('ach_mod_view: ach_mod_turret -> ach_mod_gun');
    }
  }
  if (out.length) M.write(m, file);
  return out;
}

if (require.main === module) {
  const r = fix(process.argv[2]);
  console.log(r.length ? r.join('\n') : 'уже сделано, без изменений');
}
module.exports = { fix };
