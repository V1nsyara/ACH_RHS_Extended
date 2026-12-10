// ACH_Typhoon_K4386_Kord: data files of the turret - rvmats (from the 2S41 turret ones) and the 4 colour maps (ImageToPAA
// from src/models/k4386_kord/turret/tex). Paint gloss = the K4386 body (SMDI 0.057): a glossier SMDI gave white sky
// reflections on the K53949 (in-game test 2026-11-13). Normal map flat (the baked colour map carries AO / edges).
// usage: node kord_data.js <src/models/k4386_kord/turret/tex> <addons/ACH_Typhoon/data> ["<Arma 3 Tools>"]
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const [, , TEX, DATA, TOOLS = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools'] = process.argv;
const rd = (f) => fs.readFileSync(path.join(DATA, f), 'utf8');
const head = (s, text) => s.replace(/^\/\/.*\n(\/\/.*\n)*/, text);
const base = rd('ach_2s41_turret.rvmat')
  .replace('ACH_Typhoon\\data\\ach_2s41_turret_nohq.paa', '#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)')
  .replace('#(argb,8,8,3)color(1,0.25,0.35,1,SMDI)', '#(argb,8,8,3)color(1,0.057,1,1,SMDI)');
if (!base.includes('NOHQ)') || !base.includes('0.057')) throw new Error('2S41 rvmat template changed');
const files = {
  'ach_typhoon_kord.rvmat': head(base, '// ACH_Typhoon K4386 Kord turret (MCTAGS-style shields + Kord). Based on ach_2s41_turret.rvmat.\n// Own UV layout -> colour map has the baked AO; normal map flat; K4386 paint gloss.\n'),
  'ach_typhoon_kord_damage.rvmat': head(base.replace('ACH_Typhoon\\data\\ACH_Typhoon_K4386_turret_dt.paa', 'a3\\data_f\\destruct\\damage_metal_basicarmor_dt.paa'),
    '// ACH_Typhoon K4386 Kord turret, damaged state (Config Damage mat[]).\n'),
  // armoured glass of the windows: the K4386 glass rvmat with flat normal / uniform gloss maps (its own maps carry the
  // K4386 window pattern, which showed as a grid on the turret glass); the texture is procedural (merge script)
  'ach_typhoon_kord_glass.rvmat': head(rd('ACH_Typhoon_kamaz_glass.rvmat')
    .replace('ACH_Typhoon\\data\\ACH_Typhoon_kamaz_glass_nohq.paa', '#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)')
    .replace('ACH_Typhoon\\data\\ACH_Typhoon_kamaz_glass_smdi.paa', '#(argb,8,8,3)color(1,0.7,1,1,SMDI)'), '// ACH_Typhoon K4386 Kord turret, armoured glass (uniform). Based on ACH_Typhoon_kamaz_glass.rvmat.\n'),
  'ach_typhoon_kord_destroy.rvmat': head(rd('ach_2s41_turret_destroy.rvmat'), '// ACH_Typhoon K4386 Kord turret, destroyed state (Config Damage mat[]).\n'),
};
for (const [f, s] of Object.entries(files)) { fs.writeFileSync(path.join(DATA, f), s.replace(/\r?\n/g, '\r\n')); console.log('wrote', f); }
const exe = path.join(TOOLS, 'ImageToPAA', 'ImageToPAA.exe');
for (const n of ['ach_typhoon_kord_co', 'ach_typhoon_kord_dirt_co', 'ach_typhoon_kord_tan_co', 'ach_typhoon_kord_tan_dirt_co']) {
  cp.execFileSync(exe, [path.join(TEX, n + '.png'), path.join(DATA, n + '.paa')], { stdio: 'ignore' });
  const st = fs.statSync(path.join(DATA, n + '.paa')); console.log('paa', n, st.size);
}
