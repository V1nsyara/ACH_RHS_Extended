// Этап 4: свои и орудийные грани видимого LOD'а готовой модели. Сборщики этапов 1–3 не меняются: своей считается грань,
// которой нет у донора и которая не из M119. Тело — связный по точкам кусок своих граней (сборщики варят точки только
// внутри одного тела), поэтому нарезка одна и та же при каждом прогоне.
// Координаты тел: X влево, Y вверх от земли, Z вперёд; нормали наружу.
'use strict';
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { toG, isProxy } = require('./common.js');

const BONE = /^(ach_mount|ach_hull|gun_rest|otocvez|otochlaven|recoil|handleelevw?|cyl_body|cyl_rod|platform(_legs)?|(jack|jack_leg|spade|spade_yaw|brace|brace_rod|step|step_plate)_[lr])$/;
const key = (mesh, f) => f.v.map(c => mesh.points[c.i].p.map(v => v.toFixed(4)).join()).sort().join(';');
const isGun = (f) => /(^|\\)m119_co\.paa$/i.test(f.tex || '');
const boneOf = (mesh, f) => mesh.selNames.find(n => BONE.test(n) && n !== 'ach_hull' && f.v.every(c => mesh.points[c.i].w[n]))
  || (f.v.every(c => mesh.points[c.i].w.ach_hull) ? 'ach_hull' : null);

// donor — сетка того же LOD донора
function split(mesh, donor) {
  const have = new Set(donor.faces.map(f => key(donor, f)));
  const own = [], gun = [];
  for (const f of mesh.faces) {
    if (isProxy(f)) continue;
    if (isGun(f)) gun.push(f);
    else if (!have.has(key(mesh, f))) own.push(f);
  }
  const par = new Map();
  const find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
  for (const f of own) {
    for (const c of f.v) if (!par.has(c.i)) par.set(c.i, c.i);
    for (const c of f.v) par.set(find(c.i), find(f.v[0].i));
  }
  const groups = new Map();
  for (const f of own) { const r = find(f.v[0].i); (groups.get(r) || groups.set(r, []).get(r)).push(f); }
  const bodies = [...groups.values()].map((faces) => {
    const bone = boneOf(mesh, faces[0]);
    if (!bone) throw new Error('своя грань вне костей и ach_hull');
    const pts = faces.flatMap(f => f.v.map(c => toG(mesh.points[c.i].p)));
    const lo = [0, 1, 2].map(k => Math.min(...pts.map(p => p[k]))), hi = [0, 1, 2].map(k => Math.max(...pts.map(p => p[k])));
    return { bone, faces, lo, hi };
  });
  return { own, gun, bodies };
}

// грань для развёртки: вершины и нормали вершин (наружу; MLOD хранит внутрь, z отражён)
const faceData = (mesh, f) => ({ pts: f.v.map(c => toG(mesh.points[c.i].p)), n: f.v.map(c => [-c.n[0], -c.n[1], c.n[2]]) });

module.exports = { split, faceData, BONE };
