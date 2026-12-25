// Этап 1: OBJ для листов — самолёт, кабина без остекления, манекены экипажа, подвески.
// node stage1_obj.js <рабочая папка> <rhs_pakfa_pilot.rtm> <fab500.p3d> <kh38.p3d>   (p3d — MLOD от Dep3d)
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '../..');
const E = require(path.join(ROOT, '../../_kit/lib/mlod_edit.js'));
const POSE = require(path.join(ROOT, '../../ACH_Stryker/src/tools/pose.js'));
const [work, rtm, fab, kh] = process.argv.slice(2);
const points = JSON.parse(fs.readFileSync(path.join(__dirname, '../stage1_points.json'), 'utf8'));
const model = E.read(path.join(ROOT, '../addons/ACH_Su34/ACH_Su34.p3d'));
const lod = (n) => model.lods.find(l => l.name === n);

function writeObj(file, meshes) {   // meshes: [{v:[[x,y,fz]], faces:[{v:[i], uv:[[u,v]], mtl}]}]
  const out = []; let base = 0, vt = 0, cur;
  for (const m of meshes) {
    for (const p of m.v) out.push(`v ${p[0]} ${p[1]} ${p[2]}`);
    for (const f of m.faces) {
      if (f.mtl !== cur) { cur = f.mtl; out.push('usemtl ' + cur); }
      const c = f.v.map((i, k) => { const uv = f.uv ? f.uv[k] : [0, 0]; out.push(`vt ${uv[0]} ${1 - uv[1]}`); return `${base + i + 1}/${++vt}`; });
      out.push('f ' + c.join(' '));
    }
    base += m.v.length;
  }
  fs.writeFileSync(path.join(work, file), out.join('\n'));
}

function fromLod(L, keep = () => true, offset = [0, 0, 0]) {
  const sels = E.selections(L);
  const skip = new Set(); for (const s of sels) if (s.name.startsWith('proxy:')) for (const f of s.faces) skip.add(f);
  const num = new Map(); for (const s of sels) if (/^number_/.test(s.name)) for (const f of s.faces) num.set(f, /1$/.test(s.name) ? 'NUM1' : 'NUM2');
  const v = [];
  for (let i = 0; i < L.points.length / 3; i++) v.push([L.points[3 * i] + offset[0], L.points[3 * i + 1] + offset[1], -L.points[3 * i + 2] + offset[2]]);
  const faces = [];
  L.faces.forEach((f, i) => {
    if (skip.has(i)) return;
    const idx = f.v.slice(0, f.n).map(x => x[0]);
    const c = idx.reduce((s, p) => s.map((a, k) => a + v[p][k] / idx.length), [0, 0, 0]);
    if (!keep(f, c)) return;
    faces.push({ v: idx, uv: f.v.slice(0, f.n).map(x => [x[2], x[3]]), mtl: num.get(i) || (f.tex.startsWith('#') || !f.tex ? 'none' : f.tex.split('\\').pop().replace(/\.paa$/i, '')) });
  });
  return { v, faces };
}

writeObj('ext.obj', [fromLod(lod('res 1'))]);

// кабина: без стёкол; для вида сбоку снята ещё и ближняя (левая) стенка, для вида сверху — всё выше бортов
const noGlass = (f) => !/su34_skla/i.test(f.mat);
writeObj('cab_side.obj', [fromLod(lod('View Pilot'), (f, c) => noGlass(f) && c[0] < 0.62)]);
writeObj('cab_top.obj', [fromLod(lod('View Pilot'), (f, c) => noGlass(f) && c[1] < 0.55)]);
writeObj('cab_full.obj', [fromLod(lod('View Pilot'), noGlass)]);

const man = (seat, mtl) => {
  const m = POSE.mannequin(rtm, 0, seat);
  return { v: m.points, faces: m.faces.map(f => ({ v: f, mtl })) };
};
writeObj('pilot.obj', [man(points.crew.pilot, 'PILOT')]);
writeObj('navigator.obj', [man(points.crew.gunner, 'NAV')]);

// подвески: настоящие модели RHS; на законцовках — цилиндр по размеру Р-73 (её модель состоит из прокси)
const stores = [];
const cylinder = (o, len, r) => {
  const v = [], faces = [], n = 10;
  for (const dz of [-len / 2, len / 2]) for (let i = 0; i < n; i++) v.push([o[0] + r * Math.cos(2 * Math.PI * i / n), o[1] - r - 0.03 + r * Math.sin(2 * Math.PI * i / n), o[2] + dz]);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; faces.push({ v: [i, j, n + j, n + i], mtl: 'AAM' }); }
  for (let i = 1; i + 1 < n; i++) { faces.push({ v: [0, i + 1, i], mtl: 'AAM' }); faces.push({ v: [n, n + i, n + i + 1], mtl: 'AAM' }); }
  return { v, faces };
};
const first = (file) => E.read(file).lods[0];
const KH = first(kh), FAB = first(fab);
points.pylons.forEach((p, i) => {
  const at = [p[0], p[1], -p[2]], n = i + 1;
  if (n <= 2) return stores.push(cylinder(at, 2.9, 0.085));
  const src = n <= 8 ? KH : FAB, mesh = fromLod(src, () => true, at);
  for (const f of mesh.faces) f.mtl = n <= 8 ? 'KH' : 'FAB';
  stores.push(mesh);
});
writeObj('stores.obj', stores);
