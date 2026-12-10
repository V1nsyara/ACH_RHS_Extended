'use strict';
// Берёт определения источников анимаций из распакованного конфига RHS (stryker.cpp) и печатает их для вставки в наш конфиг
const fs = require('fs');
const lines = fs.readFileSync(process.argv[2], 'utf8').split(/\r?\n/);
function block(start, name) {            // класс name внутри AnimationSources: от строки "\t\t\tclass name" до закрывающей "\t\t\t};"
  let i = start;
  while (!new RegExp('^\\t\\t\\tclass ' + name + '(:|$)').test(lines[i])) i++;
  const out = [];
  for (; ; i++) { out.push(lines[i]); if (lines[i] === '\t\t\t};' || lines[i] === '\t\t\t{}' ) break; if (/^\t\t\tclass .*\{\};$/.test(lines[i])) break; }
  return out.join('\n');
}
const BASE = 1217, M1126 = 15063;        // номера строк "class AnimationSources: AnimationSources" в stryker.cpp
const fromBase = ['Extend_Mirrors', 'Hatch_Driver', 'Unhide_vis_optic_d_driver1', 'Unhide_vis_optic_d_driver2', 'Unhide_vis_optic_d_driver3', 'Unhide_vis_optic_d_DVEA', 'Unhide_vis_optic_d_driver_rear'];
const from1126 = ['Hatch_Left', 'Hatch_Right', 'Ramp', 'Smoke_Revolving_Source', 'Hide_Antenna_1', 'Hide_Antenna_2', 'Hide_Antenna_3', 'Hide_CIP', 'Hide_DEK', 'Hide_FCans', 'Hide_WCans', 'Hide_GPS',
  'Hide_PioKit', 'Hide_StgBar', 'Hide_SuspCov', 'Hide_Towbar', 'cargolights_hide', 'BFT_Map_Scale', 'BFT_Map_Move_X', 'BFT_Map_Move_Y'];
const parts = [...fromBase.map(n => block(BASE - 1, n)), ...from1126.map(n => block(M1126 - 1, n))];
console.log(parts.join('\n'));
