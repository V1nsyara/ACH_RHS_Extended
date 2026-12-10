// Этап 4: материалы своих узлов M1129. Свет — как в rhsusf_m1126_hull.rvmat и _damage.rvmat (specular 0,2, power 40,
// fresnel(4.7,1.2), нейтральная DT); свечения нет ни в одном. Разрушенное состояние — общее из RHS.
// Пишет rvmat'ы в ../addons/ACH_Stryker/data и src/models/uv/materials.json: какое тело каким материалом клеить (этап 6).
// node src/tools/m1129_materials.js
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', '..');
const DATA = path.join(ROOT, '..', 'addons', 'ACH_Stryker', 'data');
const UV = path.join(ROOT, 'src', 'models', 'uv');
const P = 'ACH_Stryker\\data\\';
const uv = (scale, dir = 0) => `\tclass uvTransform\n\t{\n\t\taside[]={${scale},0,0};\n\t\tup[]={0,${scale},0};\n\t\tdir[]={0,0,${dir}};\n\t\tpos[]={0,0,0};\n\t};`;
const stage = (i, tex, scale = 1, dir = 0) => `class Stage${i}\n{\n\ttexture="${tex}";\n\tuvSource="tex";\n${uv(scale, dir)}\n};`;
const flat = (v, t) => `#(argb,8,8,3)color(${v},${t})`;
function rvmat({ nohq, dt = flat('0.5,0.5,0.5,1', 'dt'), as, smdi, specular = '0.2,0.2,0.2,1', power = 40,
  fresnel = '#(ai,64,64,1)fresnel(4.7,1.2)', ti }) {
  return [
    ...(ti ? [`class StageTI\n{\n\ttexture="${ti}";\n};`] : []),
    'ambient[]={1,1,1,1};', 'diffuse[]={1,1,1,1};', 'forcedDiffuse[]={0,0,0,0};', 'emmisive[]={0,0,0,1};',
    `specular[]={${specular}};`, `specularPower=${power};`, 'PixelShaderID="Super";', 'VertexShaderID="Super";',
    stage(1, nohq), stage(2, dt, 8), stage(3, flat('0,0,0,0', 'mc')), stage(4, as), stage(5, smdi), stage(6, fresnel, 1, 1),
    'class Stage7\n{\n\ttexture="a3\\data_f\\env_land_ca.paa";\n\tuseWorldEnvMap="true";\n\tuvSource="none";\n};',
  ].join('\n') + '\n';
}
const own = { nohq: P + 'ach_m1129_nohq.paa', as: P + 'ach_m1129_as.paa', smdi: P + 'ach_m1129_smdi.paa', ti: P + 'ach_m1129_ti_ca.paa' };
const smooth = { nohq: flat('0.5,0.5,1,1', 'nohq'), as: own.as, ti: own.ti };
const files = {
  'ach_m1129.rvmat': rvmat(own),
  'ach_m1129_damage.rvmat': rvmat({ ...own, dt: 'a3\\data_f\\destruct\\damage_metal_basicarmor_dt.paa' }),
  // мины: полуглянцевая краска боеприпаса
  'ach_m1129_rounds.rvmat': rvmat({ ...own, specular: '0.34,0.34,0.32,1', power: 60 }),
  // стёкла прицела, уровень, лампа: тёмные, с сильным бликом
  'ach_m1129_glass.rvmat': rvmat({ ...smooth, smdi: flat('1,1,1,1', 'smdi'), specular: '0.72,0.78,1,1', power: 256, fresnel: '#(ai,64,64,1)fresnelGlass(2.1)' }),
  // экран прицела: защитное стекло слабее линз, не светится
  'ach_m1129_screen.rvmat': rvmat({ ...smooth, smdi: own.smdi, specular: '0.4,0.45,0.45,1', power: 120, fresnel: '#(ai,64,64,1)fresnelGlass(1.5)' }),
};
fs.mkdirSync(DATA, { recursive: true });
for (const [f, t] of Object.entries(files)) fs.writeFileSync(path.join(DATA, f), t.replace(/\n/g, '\r\n'));

const A = JSON.parse(fs.readFileSync(path.join(UV, 'atlas.json'), 'utf8'));
const MAT = (cls) => (cls.startsWith('mine_') ? 'ach_m1129_rounds.rvmat'
  : cls === 'screen' ? 'ach_m1129_screen.rvmat' : ['glass', 'vial', 'lamp'].includes(cls) ? 'ach_m1129_glass.rvmat' : 'ach_m1129.rvmat');
const parts = {};
for (const [, name] of A.parts) parts[name] = P + MAT(A.class[name]);
fs.writeFileSync(path.join(UV, 'materials.json'), JSON.stringify({
  texture: { wd: P + 'ach_m1129_wd_co.paa', d: P + 'ach_m1129_d_co.paa', od: P + 'ach_m1129_od_co.paa' },
  hiddenSelection: 'camo_m1129',                 // все свои грани: общие для окрасок участки в трёх текстурах одинаковы
  damage: { [P + 'ach_m1129.rvmat']: [P + 'ach_m1129.rvmat', P + 'ach_m1129_damage.rvmat', 'rhsusf\\addons\\rhsusf_stryker\\data\\rhsusf_m1126_destruction.rvmat'] },
  parts,
}, null, 1));
console.log(Object.keys(files).join(', '));
console.log(Object.entries(Object.values(parts).reduce((a, m) => (a[m.slice(P.length)] = (a[m.slice(P.length)] || 0) + 1, a), {})).join(' | '));
