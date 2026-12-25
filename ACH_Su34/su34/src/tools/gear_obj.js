// Этап 5: OBJ модели в положении стоянки (для листов шасси). Основные стойки в P3D нарисованы вытянутыми,
// в игре анимация damper поднимает всё ниже gear_2_x_damper на 0,40 м.
// node gear_obj.js <_kit/lib/mlod.js> <модель.p3d> <выход.obj> [up]
// up — шасси убрано: анимации с источником gear из model.cfg на конечном угле (проверка, что колёса в нишах).
'use strict';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const [lib, src, out, pose] = process.argv.slice(2);
const M = require(lib);
const model = M.read(src);
const lod = model.lods.find(l => (l.name || M.lodName(l.res)) === 'res 1');
const moved = new Set();
if (pose === 'up') retract();
else {
  for (const s of M.selections(lod)) if (/^(gear_2_[12]_(damper|rot|stabil)|wheel_[23]_[12])$/i.test(s.name)) for (const p of s.pts) moved.add(p);
  for (const p of moved) lod.points[3 * p + 1] += 0.40;
}

// Уборка: сначала поворот самой глубокой кости, потом родительских — все вокруг осей в исходном положении.
// Направление оси — от первой точки выделения ко второй; знак угла проверен тем, что колёса донора уходят в ниши.
function retract() {
  const cfg = fs.readFileSync(path.join(__dirname, '../../../addons/ACH_Su34/model.cfg'), 'utf8');
  const bones = cfg.match(/skeletonBones\[\]\s*=\s*\{([^}]*"gear_1_1"[^}]*)\}/)[1];
  const parent = Object.fromEntries([...bones.matchAll(/"([^"\n]*)",\s*"([^"\n]*)"/g)].map(m => [m[1].toLowerCase(), m[2].toLowerCase()]));
  const anims = [...cfg.matchAll(/class (\w+)\s*\{([^{}]*)\}/g)].map(m => Object.fromEntries([...m[2].matchAll(/(\w+)\s*=\s*"?([^";]*)"?;/g)].map(x => [x[1], x[2]])))
    .filter(a => a.source === 'gear' && (a.angle1 !== undefined || a.offset1 !== undefined));
  const mem = model.lods.find(l => (l.name || M.lodName(l.res)) === 'Memory');
  const axis = (n) => M.selections(mem).find(s => s.name.toLowerCase() === n.toLowerCase()).pts.map(i => M.pt(mem, i));
  const depth = (b) => (parent[b] ? 1 + depth(parent[b]) : 0);
  const bone = new Map();
  for (const s of M.selections(lod)) {
    const n = s.name.toLowerCase();
    if (n in parent) for (const p of s.pts) if (!bone.has(p) || depth(n) > depth(bone.get(p))) bone.set(p, n);
  }
  for (const [i, b0] of bone) {
    let p = M.pt(lod, i), used = false;
    for (let b = b0; b; b = parent[b]) for (const a of anims) if (a.selection.toLowerCase() === b) {
      const [q, r] = axis(a.axis), d = [0, 1, 2].map(k => r[k] - q[k]), l = Math.hypot(...d), u = d.map(x => x / l);
      if (a.offset1 !== undefined) { p = p.map((x, k) => x + d[k] * a.offset1); used = true; continue; }
      const t = +a.angle1, c = Math.cos(t), sn = Math.sin(t), v = [0, 1, 2].map(k => p[k] - q[k]);
      const x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const uv = u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
      p = [0, 1, 2].map(k => q[k] + v[k] * c + x[k] * sn + u[k] * uv * (1 - c)); used = true;
    }
    if (used) { lod.points.set(p, i * 3); moved.add(i); }
  }
  for (const s of M.selections(lod)) if (/^wheel_/i.test(s.name)) {
    const P = s.pts.map(i => M.pt(lod, i));
    console.log(s.name, 'убрано: x y z', [0, 1, 2].map(k => Math.min(...P.map(p => p[k])).toFixed(2) + '..' + Math.max(...P.map(p => p[k])).toFixed(2)).join('  '));
  }
}
// квадраты вспышек фар (аддитивная текстура, днём в игре не видны) стягиваются в точку
for (const f of lod.faces) if (/car_light_flare/i.test(f.tex)) for (let k = 1; k < f.n; k++) for (let a = 0; a < 3; a++) lod.points[3 * f.v[k][0] + a] = lod.points[3 * f.v[0][0] + a];
const tmp = path.join(os.tmpdir(), 'ach_su34_stance.p3d');
M.write(model, tmp);
if (pose === 'up') M.write(model, out + '.p3d');
cp.execFileSync(process.execPath, [path.join(__dirname, 'donor_obj.js'), lib, tmp, 'res 1', out]);
fs.unlinkSync(tmp);
console.log(pose === 'up' ? 'повёрнуто точек' : 'поднято точек', moved.size);
