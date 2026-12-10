// Общая сцена для текстурного рендера пулемёта: донор и свои детали серым, ПКТ и лента — с развёрткой RHS.
// Пишет scene.obj и задание gunjob.json для blender/gear_render.py.
// node gun_scene.js <рабочая папка> <donor.obj> <new.obj> <tubes.obj> <gun.obj>
'use strict';
const fs = require('fs'), path = require('path');
const [dir, ...files] = process.argv.slice(2);
if (files.length !== 4) throw new Error('node gun_scene.js <папка> <donor.obj> <new.obj> <tubes.obj> <gun.obj>');
const body = [];
let nv = 0, nt = 0, nn = 0, textures = {};
files.forEach((file, index) => {
  const textured = index === 3;
  if (textured) textures = JSON.parse(fs.readFileSync(file.replace(/\.obj$/i, '.textures.json'), 'utf8'));
  let v = 0, t = 0, n = 0;
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const a = line.trim().split(/\s+/);
    if (a[0] === 'v') { v++; body.push(line); }
    else if (a[0] === 'vt') { t++; body.push(line); }
    else if (a[0] === 'vn') { n++; body.push(line); }
    else if (a[0] === 'o') { body.push(`o s${index}_${a[1].replace(/\|/g, '_')}`); if (!textured) body.push('usemtl plain'); }
    else if (a[0] === 'usemtl') { if (textured) body.push(line); }
    else if (a[0] === 'f') {
      body.push('f ' + a.slice(1).map((c) => {
        const p = c.split('/');
        if (p.length === 1) return String(+p[0] + nv);
        return `${+p[0] + nv}/${p[1] ? +p[1] + nt : ''}/${p[2] ? +p[2] + nn : ''}`;
      }).join(' '));
    }
  }
  nv += v; nt += t; nn += n;
});
const names = [...Object.keys(textures), 'plain'];
fs.writeFileSync(path.join(dir, 'scene.obj'), 'mtllib scene.mtl\n' + body.join('\n') + '\n');
fs.writeFileSync(path.join(dir, 'scene.mtl'), names.map((k) => `newmtl ${k}\n`).join(''));
fs.writeFileSync(path.join(dir, 'scene.textures.json'), JSON.stringify({ ...textures, plain: '' }, null, 1));
const slash = (p) => p.replace(/\\/g, '/');
const shot = (name, w, h, lens, pos, target) => ({ name, w, h, lens, pos, target });
fs.writeFileSync(path.join(dir, 'gunjob.json'), JSON.stringify({
  png: slash(path.join(dir, 'png')), out: slash(path.join(dir, 'gunr')), exposure: 1.5,
  models: { ours: slash(path.join(dir, 'scene.obj')) },
  shots: [
    shot('g_left', 1100, 560, 85, [2.35, 3.35, -0.15], [0.47, 2.80, -1.05]),
    shot('g_right', 1100, 560, 105, [-1.25, 3.62, -0.35], [0.37, 2.88, -1.12]),
    shot('g_top', 1100, 620, 90, [-0.35, 4.85, -1.75], [0.45, 2.82, -1.10]),
  ],
}, null, 1));
console.log('сцена: вершин', nv);
