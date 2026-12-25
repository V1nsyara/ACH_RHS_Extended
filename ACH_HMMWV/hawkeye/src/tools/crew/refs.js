// Этап 5: манекен (Male.p3d) и готовые позы RHS и ванили -> data.json для подбора, проверок и рендеров.
// node refs.js <папка rtm: стрелковые позы M1129 в stryker/ и van/> <файлы .rtm через пробел ...> -- <выход data.json>
// Манекен и опорные кисти выгружает export.js M1129; здесь к ним добавляются позы Hawkeye (имя файла строчными).
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const S = path.join(__dirname, '../../../../..'), AN = path.join(S, 'ACH_Typhoon/src/tools/anim');
const B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js'));
const args = process.argv.slice(2), cut = args.indexOf('--'), [dir, ...files] = args.slice(0, cut), out = args[cut + 1];
if (!out) throw new Error('node refs.js <папка rtm> <файлы .rtm> -- <data.json>');
cp.execFileSync('node', [path.join(S, 'ACH_Stryker/m1129/src/tools/crew/export.js'), path.join(dir, 'stryker'), path.join(dir, 'van'), out], { stdio: 'ignore' });
const D = JSON.parse(fs.readFileSync(out, 'utf8'));
for (const f of files) {
  const r = B.read(f);
  D.refs[path.basename(f).replace(/\.rtm$/i, '').toLowerCase()] = { names: r.names.map(n => n.toLowerCase()), times: r.times,
    frames: r.phases.map(ph => { const G = F.globals(r.names, ph); return r.names.map(n => G[n.toLowerCase()]); }) };
}
fs.writeFileSync(out, JSON.stringify(D));
console.log('поз', Object.keys(D.refs).length);
