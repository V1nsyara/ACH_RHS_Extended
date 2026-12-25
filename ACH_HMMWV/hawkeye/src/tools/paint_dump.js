// Этап 4: выгрузить свои тела и орудийные грани res 1 для развёртки и раскраски.
// node paint_dump.js <модель этапа 3.p3d> <донор m1152.p3d> <выход own.json> [m119.obj]
'use strict';
const fs = require('fs');
const M = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const P = require('./paint_parts.js');

const [IN, DONOR, OUT, GUNOBJ] = process.argv.slice(2);
if (!OUT) throw new Error('node paint_dump.js <model.p3d> <donor.p3d> <own.json> [m119.obj]');
const res1 = (f) => G.fromLod(M.read(f).lods.find(l => l.name === 'res 1'));
const mesh = res1(IN);
const { own, gun, bodies } = P.split(mesh, res1(DONOR));
fs.writeFileSync(OUT, JSON.stringify({ bodies: bodies.map((b, id) => ({ id, bone: b.bone, lo: b.lo, hi: b.hi, faces: b.faces.map(f => P.faceData(mesh, f)) })) }));
console.log('своих тел', bodies.length, ', граней', own.length, '; из M119', gun.length);

// грани M119 с их UV (замеры; v снизу вверх): объект = кость
if (GUNOBJ) {
  const out = [], v = [], vt = [], vn = [], groups = new Map();
  for (const f of gun) {
    const bone = mesh.selNames.find(n => P.BONE.test(n) && f.v.every(c => mesh.points[c.i].w[n]));
    const d = P.faceData(mesh, f);
    const line = 'f ' + d.pts.map((p, i) => {
      v.push('v ' + p.map(x => x.toFixed(6)).join(' '));
      vt.push(`vt ${f.v[i].uvFace[0].toFixed(8)} ${(1 - f.v[i].uvFace[1]).toFixed(8)}`);
      vn.push('vn ' + d.n[i].map(x => x.toFixed(5)).join(' '));
      return `${v.length}/${vt.length}/${vn.length}`;
    }).join(' ');
    (groups.get(bone) || groups.set(bone, []).get(bone)).push(line);
  }
  for (const [bone, faces] of groups) out.push('o ' + bone, ...faces);
  fs.writeFileSync(GUNOBJ, v.concat(vt, vn, out).join('\n') + '\n');
}
