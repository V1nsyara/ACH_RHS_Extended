// Проверка ODOL этапа 1 против ODOL донора (скелет, список анимаций, оси колёс и роликов).
// node stage1_odol.js <ODOL донора> <наш ODOL> <наш MLOD>
// Ось колеса сверяется с центром самого колеса: центр габарита кости в MLOD того же LOD'а.
'use strict';
const cp = require('child_process'), fs = require('fs'), os = require('os'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');
const W = require('./wheel.js');
const READER = path.join(__dirname, '../../../ACH_Typhoon/src/tools/odol_anims.js');

const [donorOdol, ourOdol, ourMlod] = process.argv.slice(2);
if (!ourMlod) throw new Error('node stage1_odol.js <ODOL донора> <наш ODOL> <наш MLOD>');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'sprut-odol-'));
const load = (file, n) => { const out = path.join(tmp, n); cp.execFileSync(process.execPath, [READER, file, out]); return JSON.parse(fs.readFileSync(out)); };
const D = load(donorOdol, 'd.json'), O = load(ourOdol, 'o.json');
fs.rmSync(tmp, { recursive: true, force: true });
const M = m.read(ourMlod);
let bad = 0;
const fail = (t) => { bad++; console.log('  !! ' + t); };

const bones = (x) => x.bones.map((b) => b.name + '<' + b.parent).join(';');
console.log(`скелет: ${O.bones.length} костей, ${bones(D) === bones(O) ? 'как у донора' : 'ОТЛИЧАЕТСЯ'}`);
if (bones(D) !== bones(O)) fail('скелет изменился');
const names = (x) => x.anims.map((a) => a.name);
const lost = names(D).filter((n) => !names(O).includes(n)), added = names(O).filter((n) => !names(D).includes(n));
console.log(`анимаций: ${D.anims.length} -> ${O.anims.length}\n  убраны: ${lost.join(', ')}\n  добавлены: ${added.join(', ')}`);
if (lost.some((n) => !/^smokecap_\d_hide$/.test(n)) || added.some((n) => !/^wheel_kol[lp][3-8]$/.test(n)) || lost.length !== 6 || added.length !== 12) fail('список анимаций не тот');
const same = (a, b) => JSON.stringify({ ...a, name: 0 }) === JSON.stringify({ ...b, name: 0 });
const changed = O.anims.filter((a) => { const d = D.anims.find((x) => x.name === a.name); return d && !same(a, d); }).map((a) => a.name);
if (changed.length) fail('изменились параметры анимаций: ' + changed.join(', '));

// сдвиг ODOL относительно MLOD — по явной оси прицела командира
const mem = M.lods.find((L) => L.name === 'Memory');
const p = m.pt(mem, m.selections(mem).find((s) => s.name === 'commander_gun_axis').pts[0]);
const g = O.anims2bones[0][O.anims.findIndex((a) => a.name === 'obsgun')].axisPos;
const off = [g[1] - p[1], g[2] - p[2]];
const groups = {};
O.anims.forEach((a, j) => {
  if (!/^wheel_kol/.test(a.name)) return;
  const bone = a.name.slice(6);
  const kind = /^kol[lp]1$/.test(bone) ? 'направляющие' : /^kol[lp]2$/.test(bone) ? 'ведущие' : /^kol[lp][3-8]$/.test(bone) ? 'ролики' : 'катки';
  O.resolutions.slice(0, 3).forEach((r, l) => {
    const L = M.lods.find((x) => Math.abs(x.res - r) < 1e-3);
    const part = W.bonePart(W.fromLod(L), bone);
    const e = O.anims2bones[l][j];
    if (!part.faces.length) { if (e.bone !== -1 && !(kind === 'ролики' && l === 2)) fail(`${a.name} ${L.name}: ось без колеса`); return; }
    if (e.bone === -1) { fail(`${a.name} ${L.name}: колесо без оси`); return; }
    const err = Math.hypot(e.axisPos[1] - off[0] - part.box.c[1], e.axisPos[2] - off[1] - part.box.c[2]) * 1000;
    const k = kind + ' ' + L.name;
    groups[k] = Math.max(groups[k] || 0, err);
    const i = D.anims.findIndex((x) => x.name === a.name);
    if (i >= 0 && D.anims2bones[l][i].bone !== -1) {
      const Dd = D.anims2bones[l][i].axisPos;
      const shift = Math.hypot(Dd[1] - e.axisPos[1], Dd[2] - e.axisPos[2]) * 1000;
      groups[k + ' сдвиг'] = Math.max(groups[k + ' сдвиг'] || 0, shift);
    }
  });
});
console.log('оси, мм (наибольшее): от центра своего колеса / сдвиг против донора');
for (const k of Object.keys(groups).filter((k) => !k.endsWith('сдвиг'))) {
  console.log(`  ${k.padEnd(22)} ${groups[k].toFixed(2).padStart(6)}  /  ${groups[k + ' сдвиг'] === undefined ? '—' : groups[k + ' сдвиг'].toFixed(2)}`);
  if (groups[k] > 6) fail(k + ': ось далеко от центра колеса');
}
console.log(bad ? `итог: ошибок ${bad}` : 'итог: ошибок 0');
if (bad) process.exitCode = 1;
