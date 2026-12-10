// Этапы 4–5: материалы своей башни и салона. Настройки света — как в rhsusf_m1126_hull.rvmat и _damage.rvmat.
// Разрушенное состояние берётся общее из RHS (rhsusf_m1126_destruction.rvmat), своего нет.
// node turret_materials.js <addons/ACH_Stryker/data>
'use strict';
const fs = require('fs'), path = require('path');
const [, , DATA] = process.argv;
const P = 'ACH_Stryker\\data\\';
const uv = (scale, dir = 0) => `\tclass uvTransform\n\t{\n\t\taside[]={${scale},0,0};\n\t\tup[]={0,${scale},0};\n\t\tdir[]={0,0,${dir}};\n\t\tpos[]={0,0,0};\n\t};`;
const stage = (i, tex, scale = 1, dir = 0) => `class Stage${i}\n{\n\ttexture="${tex}";\n\tuvSource="tex";\n${uv(scale, dir)}\n};`;
function rvmat({ nohq, dt = '#(argb,8,8,3)color(0.5,0.5,0.5,1,dt)', dtScale = 8, as, smdi, specular = '0.2,0.2,0.2,1', power = 40,
  fresnel = '#(ai,64,64,1)fresnel(4.7,1.2)', ti }) {
  return [
    ...(ti ? [`class StageTI\n{\n\ttexture="${ti}";\n};`] : []),
    'ambient[]={1,1,1,1};', 'diffuse[]={1,1,1,1};', 'forcedDiffuse[]={0,0,0,0};', 'emmisive[]={0,0,0,1};',
    `specular[]={${specular}};`, `specularPower=${power};`, 'PixelShaderID="Super";', 'VertexShaderID="Super";',
    stage(1, nohq), stage(2, dt, dtScale), stage(3, '#(argb,8,8,3)color(0,0,0,0,mc)'), stage(4, as), stage(5, smdi), stage(6, fresnel, 1, 1),
    'class Stage7\n{\n\ttexture="a3\\data_f\\env_land_ca.paa";\n\tuseWorldEnvMap="true";\n\tuvSource="none";\n};',
  ].join('\n') + '\n';
}
const own = { nohq: P + 'ach_st_turret_nohq.paa', as: P + 'ach_st_turret_as.paa', smdi: P + 'ach_st_turret_smdi.paa', ti: P + 'ach_st_turret_ti_ca.paa' };
const inner = { nohq: P + 'ach_st_interior_nohq.paa', as: P + 'ach_st_interior_as.paa', smdi: P + 'ach_st_interior_smdi.paa' };
const files = {
  // салон (этап 5): без тепловизора и повреждений
  'ach_st_interior.rvmat': rvmat(inner),
  'ach_st_turret.rvmat': rvmat(own),
  'ach_st_turret_damage.rvmat': rvmat({ ...own, dt: 'a3\\data_f\\destruct\\damage_metal_basicarmor_dt.paa' }),
  // стёкла прицелов и перископов: тёмные, с сильным бликом
  'ach_st_glass.rvmat': rvmat({ nohq: '#(argb,8,8,3)color(0.5,0.5,1,1,nohq)', as: '#(argb,8,8,3)color(1,1,1,1,as)',
    smdi: '#(argb,8,8,3)color(1,1,1,1,smdi)', specular: '0.72,0.78,1,1', power: 256, fresnel: '#(ai,64,64,1)fresnelGlass(2.1)' }),
};
fs.mkdirSync(DATA, { recursive: true });
for (const [f, t] of Object.entries(files)) fs.writeFileSync(path.join(DATA, f), t.replace(/\n/g, '\r\n'));
console.log(Object.keys(files).join(', '));
