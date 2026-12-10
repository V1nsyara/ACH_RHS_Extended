// ACH_Chaborz rvmats (the PAA textures come from blender/chaborz_textures.py + ImageToPAA).
//   Neutral DT (0.5): the Broken Arrow albedo is used as is (white DT doubles the diffuse - ACH_Typhoon wiki-src).
// usage: node chaborz_data.js <addons/ACH_Chaborz/data>
'use strict';
const fs = require('fs'), path = require('path');
const [, , DATA] = process.argv;
const P = 'ACH_Chaborz\\data\\';
const uv = (s) => `\tclass uvTransform\n\t{\n\t\taside[]={${s},0,0};\n\t\tup[]={0,${s},0};\n\t\tdir[]={0,0,0};\n\t\tpos[]={0,0,0};\n\t};`;
const stage = (i, tex, scale = 1, src = 'tex') => `class Stage${i}\n{\n\ttexture="${tex}";\n\tuvSource="${src}";\n${src === 'tex' ? uv(scale) + '\n' : ''}};`;
function rvmat({ ti = 'a3\\data_f\\default_ti_ca.paa', diffuse = '1,1,1,1', ambient = '1,1,1,1', emissive = '0,0,0,0', specular, power, nohq, dt, dtScale = 1,
  mc = '#(argb,8,8,3)color(0,0,0,0,MC)', as = '#(argb,8,8,3)color(1,1,1,1,AS)', smdi, fresnel, env = 'a3\\data_f\\env_land_co.paa' }) {
  return [`class StageTI\n{\n\ttexture="${ti}";\n};`,
    `ambient[]={${ambient}};`, `diffuse[]={${diffuse}};`, `forcedDiffuse[]={0,0,0,0};`, `emmisive[]={${emissive}};`,
    `specular[]={${specular}};`, `specularPower=${power};`, `PixelShaderID="Super";`, `VertexShaderID="Super";`,
    stage(1, nohq), stage(2, dt, dtScale), stage(3, mc), stage(4, as), stage(5, smdi), stage(6, fresnel, 1, 'none'), stage(7, env, 1, 'none'),
  ].join('\n') + '\n';
}
const FLAT_NOHQ = '#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)', DT0 = '#(argb,8,8,3)color(0.5,0.5,0.5,0.5,DT)';
// ti: thermal map from blender/chaborz_ti.py (engine under the bed, exhausts, tyres), Qilin channel layout
const body = { ti: P + 'ach_chaborz_m6_ti_ca.paa', specular: '1,1,1,1', power: 80, nohq: P + 'ach_chaborz_m6_nohq.paa', dt: DT0, smdi: P + 'ach_chaborz_m6_smdi.paa',
  fresnel: '#(ai,32,128,1)fresnel(0.6,0.16)' };
const files = {
  'ach_chaborz_m6.rvmat': rvmat(body),
  'ach_chaborz_m6_damage.rvmat': rvmat({ ...body, dt: 'a3\\data_f\\destruct\\damage_metal_basicarmor_dt.paa', dtScale: 4 }),
  'ach_chaborz_m6_glass.rvmat': rvmat({ specular: '0.715,0.78,1,1', power: 256, nohq: FLAT_NOHQ, dt: DT0,
    smdi: '#(argb,8,8,3)color(1,1,1,1,SMDI)', fresnel: '#(ai,64,64,1)fresnelGlass(2.1)' }),
  // own PKP pintle (tubes): dark painted steel
  'ach_chaborz_m6_metal.rvmat': rvmat({ specular: '1,1,1,1', power: 80, nohq: FLAT_NOHQ, dt: DT0,
    smdi: '#(argb,8,8,3)color(1,0.15,0.5,1,SMDI)', fresnel: '#(ai,32,128,1)fresnel(0.6,0.16)' }),
};
for (const [f, t] of Object.entries(files)) { fs.writeFileSync(path.join(DATA, f), t.replace(/\n/g, '\r\n')); console.log('rvmat', f); }
