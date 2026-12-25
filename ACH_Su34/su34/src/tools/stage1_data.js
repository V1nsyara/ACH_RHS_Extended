// Этап 1: текстуры, материалы, значки и звук донора -> addons/ACH_Su34/data.
// node stage1_data.js [распакованный SU34]   (без аргумента сам распаковывает Air3.pbo во временную папку)
// Запускать после stage1_build.js: берёт список ссылок из собранных моделей.
// Материалы копируются из донора заново, поэтому после этого скрипта: stage2_textures.py и stage10_ti.py.
'use strict';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const ROOT = path.join(__dirname, '../..');
const ADDON = path.join(ROOT, '../addons/ACH_Su34');
const DATA = path.join(ADDON, 'data');
const E = require(path.join(ROOT, '../../_kit/lib/mlod_edit.js'));

const A2PBO = 'D:\\SteamLibrary\\steamapps\\common\\Arma 2\\AddOns\\Air3.pbo';
const CFGCONVERT = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools\\CfgConvert\\CfgConvert.exe';

let src = process.argv[2];
if (!src) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'su34_'));
  cp.execFileSync('hemtt', ['utils', 'pbo', 'unpack', A2PBO, tmp], { stdio: 'ignore' });
  src = path.join(tmp, 'SU34');
}
const SRC = path.join(src, 'DATA');

// пути Arma 2 -> наши и ванильные Arma 3
const A3D = 'a3\\data_f\\destruct\\';
const DESTRUCT = {
  'destruct_rubber_full_mc.paa': 'destruct_plech_full_mc.paa', 'destruct_rubber_half_mc.paa': 'destruct_plech_half_mc.paa',
  'destruct_rubber_half_smdi.paa': 'destruct_plech_half_smdi.paa', 'destruct_rubber_half_dt.paa': 'destr_rubber_half_dt.paa',
};
function remap(p) {
  const s = p.toLowerCase();
  let m;
  if ((m = /^\\?ca\\air3\\su34\\data\\(.+)$/.exec(s))) return 'ACH_Su34\\data\\' + m[1];
  if ((m = /^\\?ca\\data\\destruct\\(.+)$/.exec(s))) return A3D + (DESTRUCT[m[1]] || m[1]);
  if (s === 'ca\\data\\env_land_co.paa') return 'a3\\data_f\\env_land_co.paa';
  if (/^\\?ca\\/.test(s)) throw new Error('незаменённый путь Arma 2: ' + p);
  return p;
}

fs.mkdirSync(DATA, { recursive: true });
const want = new Set();
const use = (ref) => { const m = /^ACH_Su34\\data\\(.+)$/i.exec(ref); if (m) want.add(m[1].toLowerCase()); };
for (const f of ['ACH_Su34.p3d', 'ACH_Su34_wreck.p3d'])
  for (const L of E.read(path.join(ADDON, f)).lods) for (const face of L.faces) { use(face.tex); use(face.mat); }

// материалы: все из донора, кроме ракет (их модели не берём); с повреждёнными вариантами
const rvmats = fs.readdirSync(SRC).filter(n => /\.rvmat$/i.test(n) && !/^(ch29|r73)/i.test(n));
for (const name of rvmats) {
  const out = path.join(DATA, name.toLowerCase());
  fs.copyFileSync(path.join(SRC, name), out);
  if (fs.readFileSync(out).subarray(1, 4).toString('latin1') === 'raP') cp.execFileSync(CFGCONVERT, ['-txt', '-dst', out, path.join(SRC, name)]);
  const text = fs.readFileSync(out, 'latin1').replace(/"([^"#]+\.(paa|tga|rvmat))"/gi, (all, p) => { const to = remap(p); use(to); return `"${to}"`; });
  fs.writeFileSync(out, text, 'latin1');
}
// то, на что ссылается только конфиг: приборы, значки, звук
for (const n of ['su37_hud_ca.paa', 'alfa_ca.paa']) want.add(n);
const EXTRA = { 'ui\\icon_su34_ca.paa': 'UI\\icon_su34_ca.paa', 'ui\\picture_su34_ca.paa': 'UI\\picture_su34_ca.paa', 'sound\\su34_engine.wss': 'Sound\\SU34_AV8B_v6.wss' };

let copied = 0;
const missing = [];
const have = new Map(fs.readdirSync(SRC).map(n => [n.toLowerCase(), n]));
for (const n of want) {
  if (n.endsWith('.rvmat')) { if (!fs.existsSync(path.join(DATA, n))) missing.push(n); continue; }
  if (!have.has(n)) { missing.push(n); continue; }
  fs.copyFileSync(path.join(SRC, have.get(n)), path.join(DATA, n)); copied++;
}
for (const [to, from] of Object.entries(EXTRA)) {
  fs.mkdirSync(path.dirname(path.join(DATA, to)), { recursive: true });
  fs.copyFileSync(path.join(SRC, from), path.join(DATA, to)); copied++;
}
console.log('материалов', rvmats.length, '| файлов скопировано', copied, missing.length ? '| НЕТ: ' + missing.join(', ') : '');
