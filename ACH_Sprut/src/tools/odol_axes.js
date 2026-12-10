// Сверка осей колёс двух ODOL (по умолчанию: контроль = донор через тот же конвейер).
// node odol_axes.js <контроль.p3d> <проверяемая.p3d> [regex имён анимаций]
'use strict';
const cp = require('child_process'), fs = require('fs'), os = require('os'), path = require('path');
const READER = path.join(__dirname, '../../../ACH_Typhoon/src/tools/odol_anims.js');
const [a, b, re = '^wheel_kol'] = process.argv.slice(2);
if (!a || !b) throw new Error('node odol_axes.js <контроль.p3d> <проверяемая.p3d> [regex]');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'odolaxes-'));
const load = (file, name) => { const out = path.join(tmp, name); cp.execFileSync(process.execPath, [READER, file, out]); return JSON.parse(fs.readFileSync(out)); };
const A = load(a, 'a.json'), B = load(b, 'b.json');
fs.rmSync(tmp, { recursive: true, force: true });
const rx = new RegExp(re);
const lod = (r) => (r < 1e4 ? 'res ' + +r.toFixed(2) : r < 2e4 ? 'shadow ' + Math.round(r) : r.toExponential(0));
console.log(`анимаций: контроль ${A.anims.length}, проверяемая ${B.anims.length}; LOD: ${A.resolutions.length} / ${B.resolutions.length}`);
let worst = 0, seen = 0;
B.anims.forEach((an, j) => {
  if (!rx.test(an.name)) return;
  const i = A.anims.findIndex((x) => x.name === an.name);
  const rows = [];
  B.resolutions.forEach((r, l) => {
    const e = B.anims2bones[l][j];
    const la = A.resolutions.indexOf(r);
    const c = i >= 0 && la >= 0 ? A.anims2bones[la][i] : null;
    if (e.bone === -1 && (!c || c.bone === -1)) return;
    if (!c || c.bone === -1) { rows.push(`  ${lod(r).padEnd(12)} новая: y ${e.axisPos[1].toFixed(4)} z ${e.axisPos[2].toFixed(4)}`); return; }
    if (e.bone === -1) { rows.push(`  ${lod(r).padEnd(12)} ОСЬ ПРОПАЛА`); worst = Infinity; return; }
    const d = Math.hypot(e.axisPos[1] - c.axisPos[1], e.axisPos[2] - c.axisPos[2]) * 1000;
    worst = Math.max(worst, d); seen++;
    rows.push(`  ${lod(r).padEnd(12)} y ${e.axisPos[1].toFixed(4)} z ${e.axisPos[2].toFixed(4)}  от контроля ${d.toFixed(2)} мм   x ${c.axisPos[0].toFixed(3)} -> ${e.axisPos[0].toFixed(3)}`);
  });
  console.log(`${an.name}${i < 0 ? ' (нет в контроле)' : ''}\n${rows.join('\n')}`);
});
console.log(`осей сверено ${seen}, наибольшее расхождение оси (y, z) ${worst.toFixed(2)} мм`);
