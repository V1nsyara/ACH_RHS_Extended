// rvmat'ы MGS (PAA делает mgs_textures.py). Нейтральный DT: альбедо игры идёт как есть
// (белый DT удваивает диффуз — ACH_Typhoon wiki-src).
// 2026-11-30, тест в игре: блеск, френель и DT как у RHS m1126_hull.rvmat (specular 0.2, power 40, fresnel(4.7,1.2));
// с прежним specular 1 верх корпуса и башня отражали небо и выглядели белёсыми.
// node mgs_data.js <addons/ACH_Stryker/data>
'use strict';
const fs = require('fs'), path = require('path');
const [, , DATA] = process.argv;
const P = 'ACH_Stryker\\data\\';
const uv = (s) => `\tclass uvTransform\n\t{\n\t\taside[]={${s},0,0};\n\t\tup[]={0,${s},0};\n\t\tdir[]={0,0,0};\n\t\tpos[]={0,0,0};\n\t};`;
const stage = (i, tex, scale = 1, src = 'tex') => `class Stage${i}\n{\n\ttexture="${tex}";\n\tuvSource="${src}";\n${src === 'tex' ? uv(scale) + '\n' : ''}};`;
function rvmat({ ti = 'a3\\data_f\\default_ti_ca.paa', diffuse = '1,1,1,1', ambient = '1,1,1,1', specular = '0.2,0.2,0.2,1', power = 40, nohq, dt, dtScale = 1,
  mc = '#(argb,8,8,3)color(0,0,0,0,MC)', as = '#(argb,8,8,3)color(1,1,1,1,AS)', smdi, fresnel = '#(ai,64,64,1)fresnel(4.7,1.2)' }) {
  return [`class StageTI\n{\n\ttexture="${ti}";\n};`,
    `ambient[]={${ambient}};`, `diffuse[]={${diffuse}};`, `forcedDiffuse[]={0,0,0,0};`, `emmisive[]={0,0,0,0};`,
    `specular[]={${specular}};`, `specularPower=${power};`, `PixelShaderID="Super";`, `VertexShaderID="Super";`,
    stage(1, nohq), stage(2, dt, dtScale), stage(3, mc), stage(4, as), stage(5, smdi), stage(6, fresnel, 1, 'none'),
    stage(7, 'a3\\data_f\\env_land_co.paa', 1, 'none')].join('\n') + '\n';
}
const FLAT_NOHQ = '#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)', DT0 = '#(argb,8,8,3)color(0.5,0.5,0.5,1,DT)';
const DAMAGE_DT = 'a3\\data_f\\destruct\\damage_metal_basicarmor_dt.paa';
const files = {};
for (const part of ['mgs', 'armor', 'm2', 'm240', 'mk19']) {
  const base = { nohq: P + `ach_st_${part}_nohq.paa`, dt: DT0, as: P + `ach_st_${part}_as.paa`, smdi: P + `ach_st_${part}_smdi.paa` };
  files[`ach_st_${part}.rvmat`] = rvmat(base);
  files[`ach_st_${part}_damage.rvmat`] = rvmat({ ...base, dt: DAMAGE_DT, dtScale: 4 });
  files[`ach_st_${part}_destruct.rvmat`] = rvmat({ ...base, dt: DAMAGE_DT, dtScale: 3, diffuse: '0.12,0.12,0.12,1', ambient: '0.12,0.12,0.12,1',
    specular: '0.1,0.1,0.1,1', power: 20 });
}
files['ach_st_glass.rvmat'] = rvmat({ specular: '0.715,0.78,1,1', power: 256, nohq: FLAT_NOHQ, dt: DT0,
  smdi: '#(argb,8,8,3)color(1,1,1,1,SMDI)', fresnel: '#(ai,64,64,1)fresnelGlass(2.1)' });
// изнанка корпуса в салоне: матовая краска
files['ach_st_interior.rvmat'] = rvmat({ nohq: FLAT_NOHQ, dt: DT0, specular: '0.08,0.08,0.08,1', power: 20,
  smdi: '#(argb,8,8,3)color(1,0.3,0.3,1,SMDI)' });
files['ach_st_rack.rvmat'] = rvmat({ nohq: FLAT_NOHQ, dt: DT0, smdi: '#(argb,8,8,3)color(1,0.2,0.45,1,SMDI)' });
for (const [f, t] of Object.entries(files)) fs.writeFileSync(path.join(DATA, f), t.replace(/\n/g, '\r\n'));
console.log(Object.keys(files).length, 'rvmat');
