// Дальние LOD'ы Урала-63095 (проверка 2026-12-09, AUDIT_2026-12-09.md): у оригинала самый лёгкий LOD — 71 тыс. граней.
// Разовый генератор: упрощает res 2 / 4 / 6 в Blender и добавляет res 8, пишет src/models/ural63095/audit_lods.p3d.
// Шаг сборки audit_ural.js подставляет их вместо исходных. Перезапускать только если менялась модель в addons.
//   node tools/audit_ural_lods.js            (из папки src)
'use strict';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const kit = '../../../_kit/lib/';
const M = require(kit + 'mlod.js');
const G = require(kit + 'mlod_mesh.js');

const SRC = path.resolve(__dirname, '..');
const MODEL = path.join(SRC, '..', 'addons', 'ACH_Typhoon', 'ACH_Typhoon_U63095.p3d');
const OUT = path.join(SRC, 'models', 'ural63095', 'audit_lods.p3d');
const BLENDER = process.env.BLENDER || 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe';
// куда, из чего, сколько треугольников, какие мелкие куски выбросить (диагональ, м)
const PLAN = [
  { res: 2, from: 2, target: 55000, drop: 0.03 },
  { res: 4, from: 4, target: 24000, drop: 0.10 },
  { res: 6, from: 6, target: 12000, drop: 0.30 },
];

const model = M.read(MODEL);
const isProxy = (n) => n.startsWith('proxy:');

// грани без прокси, без мелких несвязных кусков
function jobOf(L, target, drop, name) {
  const mesh = G.fromLod(L);
  const faces = mesh.faces.filter(f => ![...f.sel].some(isProxy));
  const key = (i) => mesh.points[i].p.map(c => c.toFixed(4)).join();
  const par = new Map(); const find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
  for (const f of faces) for (const c of f.v) { const k = key(c.i); if (!par.has(k)) par.set(k, k); par.set(find(k), find(key(f.v[0].i))); }
  const box = new Map();
  for (const f of faces) for (const c of f.v) {
    const r = find(key(c.i)), p = mesh.points[c.i].p;
    const b = box.get(r) || box.set(r, [p.slice(), p.slice()]).get(r);
    for (let a = 0; a < 3; a++) { b[0][a] = Math.min(b[0][a], p[a]); b[1][a] = Math.max(b[1][a], p[a]); }
  }
  // колёса, стёкла и фонари остаются целиком: на них ссылаются анимации и свет
  const keep = (f) => [...f.sel].some(n => /^(glass|light|zadni|brzdove)/i.test(n)) || f.v.some(c => Object.keys(mesh.points[c.i].w).some(n => /^wheel_/i.test(n)));
  const used = faces.filter(f => { const b = box.get(find(key(f.v[0].i))); return keep(f) || Math.hypot(b[1][0] - b[0][0], b[1][1] - b[0][1], b[1][2] - b[0][2]) >= drop; });
  const index = new Map(), points = [];
  const local = (i) => { if (!index.has(i)) { index.set(i, points.length); points.push(i); } return index.get(i); };
  const slots = [], slotOf = new Map();
  const job = { name, target, faces: [], mats: [], uvs: [], groups: {} };
  for (const f of used) {
    const sig = JSON.stringify([f.tex, f.mat, f.flags, [...f.sel].sort()]);
    if (!slotOf.has(sig)) { slotOf.set(sig, slots.length); slots.push({ tex: f.tex, mat: f.mat, flags: f.flags, sel: [...f.sel] }); }
    const v = f.v.map(c => local(c.i));
    if (new Set(v).size < v.length) continue;   // вырожденные грани Blender не принимает
    job.faces.push(v); job.mats.push(slotOf.get(sig));
    job.uvs.push(f.v.map(c => (c.uv.length ? c.uv[0] : c.uvFace)));
  }
  job.points = points.map(i => mesh.points[i].p);
  points.forEach((i, k) => { for (const n of Object.keys(mesh.points[i].w)) if (!isProxy(n)) (job.groups[n] = job.groups[n] || []).push(k); });
  return { job, slots, mesh };
}

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
const unit = (n) => { const l = Math.hypot(...n) || 1; return n.map(x => x / l); };

// LOD из ответа Blender: нормали пересчитаны (сглаживание до 40°), хранятся «внутрь», как в исходном MLOD
function lodOf(L, res, out, slots, mesh, inward) {
  const normals = out.faces.map(f => { const P = f.map(i => out.points[i]); return unit(cross(sub(P[1], P[0]), sub(P[2], P[0]))); });
  const around = new Map(); const key = (i) => out.points[i].map(c => c.toFixed(4)).join();
  out.faces.forEach((f, fi) => f.forEach(i => { const k = key(i); (around.get(k) || around.set(k, []).get(k)).push(fi); }));
  const cos = Math.cos(40 * Math.PI / 180);
  const points = out.points.map(p => ({ p, flags: 0, w: {}, mass: 0 }));
  for (const [n, ids] of Object.entries(out.groups)) for (const i of ids) points[i].w[n] = 1;
  const faces = out.faces.map((f, fi) => {
    const s = slots[out.mats[fi]];
    const v = f.map((i, k) => {
      const sum = [0, 0, 0];
      for (const g of around.get(key(i))) if (normals[g].reduce((t, x, a) => t + x * normals[fi][a], 0) >= cos) for (let a = 0; a < 3; a++) sum[a] += normals[g][a];
      const uv = out.uvs[fi][k];
      return { i, n: unit(sum).map(x => x * (inward ? -1 : 1)), uv: mesh.uvIds.map(() => uv), uvFace: uv };
    });
    return { v, tex: s.tex, mat: s.mat, flags: s.flags, sel: new Set(s.sel) };
  });
  const selNames = [...new Set([...mesh.selNames.filter(n => !isProxy(n))])];
  const lod = G.toLod({ L, points, faces, selNames, uvIds: mesh.uvIds, sharp: new Set(), props: mesh.props, hasMass: false });
  lod.res = res; lod.name = M.lodName(res);
  return lod;
}

// куда смотрят хранимые нормали относительно обхода грани
function inwardOf(L) {
  let s = 0;
  for (const f of L.faces.slice(0, 4000)) {
    const P = [0, 1, 2].map(k => M.pt(L, f.v[k][0])), g = cross(sub(P[1], P[0]), sub(P[2], P[0])), j = f.v[0][1] * 3;
    s += Math.sign(g[0] * L.normals[j] + g[1] * L.normals[j + 1] + g[2] * L.normals[j + 2]);
  }
  return s < 0;
}

// самый дальний LOD: силуэт из выпуклых тел Geometry и гранёных колёс (сжать до сотен граней саму модель нельзя —
// разваливается). Краска — одна точка листа camo1, чтобы окраски переключались вместе с остальными LOD'ами.
function farLod(from) {
  const geo = model.lods.find(l => l.name === 'Geometry'), mem = model.lods.find(l => l.name === 'Memory');
  const sels = (L) => new Map(M.selections(L).map(s => [s.name.toLowerCase(), s]));
  const mesh = G.fromLod(from);
  const paintFace = mesh.faces.filter(f => f.sel.has('camo1')).reduce((a, b) => (G.area(mesh, b) > G.area(mesh, a) ? b : a));
  const paintUv = paintFace.v[0].uv.length ? [0, 1].map(k => paintFace.v.reduce((t, c) => t + c.uv[0][k], 0) / paintFace.v.length) : [0.5, 0.5];
  const points = [], faces = [], selNames = ['camo1'];
  const point = (xyz, w) => { points.push({ p: xyz, flags: 0, w: { ...w }, mass: 0 }); for (const n of Object.keys(w)) if (!selNames.includes(n)) selNames.push(n); return points.length - 1; };
  const quad = (ids, outward, tex, uv, sel, w) => {
    const P = ids.map(i => points[i].p);
    let n = unit(cross(sub(P[1], P[0]), sub(P[2], P[0])));
    // обход грани подобран так, чтобы хранимая нормаль (внутрь) соответствовала исходным LOD'ам
    const wantOut = n.reduce((t, x, k) => t + x * outward[k], 0) > 0;
    if (wantOut !== farWinding) { ids = ids.slice().reverse(); }
    n = unit(outward).map(x => -x);
    faces.push({ v: ids.map(i => ({ i, n, uv: mesh.uvIds.map(() => uv), uvFace: uv })), tex, mat: '', flags: 0, sel: new Set(sel) });
  };
  const gm = G.fromLod(geo);
  for (const [name, s] of sels(geo)) {
    if (!/^component\d+$/.test(name) || !s.faces.length) continue;
    const centre = [0, 1, 2].map(k => s.pts.reduce((t, i) => t + M.pt(geo, i)[k], 0) / s.pts.length);
    for (const fi of s.faces) {
      const f = geo.faces[fi];
      const P = [...Array(f.n).keys()].map(k => M.pt(geo, f.v[k][0]));
      const n = unit(cross(sub(P[1], P[0]), sub(P[2], P[0])));
      const out = n.reduce((t, x, k) => t + x * (P[0][k] - centre[k]), 0) > 0 ? n : n.map(x => -x);
      quad(P.map(x => point(x.slice(), { camo1: 1 })), out, paintTex(mesh), paintUv, ['camo1'], null);
    }
  }
  const dark = '#(argb,8,8,3)color(0.07,0.07,0.065,1,co)';
  const msel = sels(mem);
  for (const w of ['1_1', '1_2', '1_3', '2_1', '2_2', '2_3']) {
    const axis = msel.get('wheel_' + w + '_axis'), bound = msel.get('wheel_' + w + '_bound');
    if (!axis || !bound) continue;
    const c = M.pt(mem, axis.pts[0]), b = M.pt(mem, bound.pts[0]);
    const R = Math.hypot(b[1] - c[1], b[2] - c[2]), side = Math.sign(c[0]), h = 0.2;
    const bone = { ['wheel_' + w]: 1, ['wheel_' + w + '_hide']: 1 };
    const ring = (x) => Array.from({ length: 10 }, (_, k) => point([x, c[1] + R * Math.cos(k * Math.PI / 5), c[2] + R * Math.sin(k * Math.PI / 5)], bone));
    const outer = ring(c[0] + side * h), inner = ring(c[0] - side * h);
    for (let k = 0; k < 10; k++) {
      const j = (k + 1) % 10, a = (k + 0.5) * Math.PI / 5;
      quad([outer[k], outer[j], inner[j], inner[k]], [0, Math.cos(a), Math.sin(a)], dark, [0, 0], [], null);
    }
    for (let k = 1; k < 9; k += 2) {
      quad([outer[0], outer[k], outer[k + 1], outer[(k + 2) % 10]], [side, 0, 0], dark, [0, 0], [], null);
    }
  }
  const lod = G.toLod({ L: from, points, faces, selNames, uvIds: mesh.uvIds, sharp: new Set(), props: mesh.props, hasMass: false });
  lod.res = 8; lod.name = M.lodName(8);
  return lod;
}
const paintTex = (mesh) => mesh.faces.find(f => f.sel.has('camo1')).tex;

const parts = PLAN.map(p => {
  const L = model.lods.find(l => l.res === p.from);
  if (!L) throw new Error('нет LOD res ' + p.from);
  return { p, L, inward: inwardOf(L), ...jobOf(L, p.target, p.drop, 'res' + p.res) };
});
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'ural_lod_'));
const jobs = path.join(dir, 'jobs.json'), done = path.join(dir, 'out.json');
fs.writeFileSync(jobs, JSON.stringify(parts.map(x => x.job)));
cp.execFileSync(BLENDER, ['-b', '--factory-startup', '-P', path.join(__dirname, 'audit_ural_decimate.py'), '--', jobs, done], { stdio: ['ignore', 'inherit', 'inherit'] });
const out = JSON.parse(fs.readFileSync(done, 'utf8'));
const lods = parts.map((x, i) => {
  const lod = lodOf(x.L, x.p.res, out[i], x.slots, x.mesh, x.inward);
  // прокси исходного LOD'а — как были (отдельные треугольники со своими выделениями)
  const src = x.mesh.faces.filter(f => [...f.sel].some(isProxy));
  const mesh = G.fromLod(lod);
  for (const f of src) {
    const v = f.v.map(c => { const q = x.mesh.points[c.i]; const i = G.addPoint(mesh, q.p.slice(), { ...q.w }, q.flags); return { ...c, i }; });
    mesh.faces.push({ ...f, v, sel: new Set(f.sel) });
    for (const n of [...f.sel, ...v.flatMap(c => Object.keys(mesh.points[c.i].w))]) if (!mesh.selNames.includes(n)) mesh.selNames.push(n);
  }
  const full = G.toLod(mesh);
  full.res = x.p.res; full.name = M.lodName(x.p.res);
  console.log(full.name, 'было', x.L.faces.length, 'стало', full.faces.length);
  return full;
});
const farWinding = !inwardOf(model.lods.find(l => l.res === 6)) ? false : true;
lods.push(farLod(model.lods.find(l => l.res === 6)));
console.log('res 8 собран:', lods[lods.length - 1].faces.length);
M.write({ version: model.version, lods }, OUT);
fs.rmSync(dir, { recursive: true, force: true });
console.log('->', OUT);
