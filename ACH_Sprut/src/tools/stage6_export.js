// Этап 6: собранный MLOD (res 1) -> входы проверок пересечений этапа 2 (stage2_check.py) и «висящих тел» (stage3_float.py):
// donor.obj / donor.json (донор по костям + точки осей из Memory), new.obj / new.json (своя геометрия по костям + оси из Memory МОДЕЛИ),
// tubes.obj (дымовые трубы RHS) и gun.obj (ПКТ с лентой). Всё берётся из самой модели, а не из исходников этапов 2–3.
// node stage6_export.js <MLOD.p3d> <model.cfg> <own.obj> <папка выхода>
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../_kit/lib/mlod.js');
const L = require('./own_lib.js');

const [SRC, CFG, OWN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node stage6_export.js <mlod> <model.cfg> <own.obj> <out dir>');
fs.mkdirSync(OUT, { recursive: true });
const cfg = fs.readFileSync(CFG, 'latin1');
const list = /skeletonBones\[\]\s*=\s*\{([\s\S]*?)\};/g;
let bones = null, x;
while ((x = list.exec(cfg))) { const s = [...x[1].matchAll(/"([^"]*)"/g)].map((q) => q[1].toLowerCase()); if (s.length > 4) { bones = new Map(); for (let i = 0; i < s.length; i += 2) bones.set(s[i], s[i + 1]); } }
const depth = (b) => { let d = 0; while (bones.get(b)) { b = bones.get(b); d++; } return d; };
const chain = (b) => { const c = []; while (b) { c.push(b); b = bones.get(b); } return c; };

const model = M.read(SRC), Lod = model.lods.find((l) => l.name === 'res 1');
const sels = Lod.tags.filter((t) => !t.name.startsWith('#'));
const moving = sels.filter((t) => bones.has(t.name.toLowerCase()) && t.name.toLowerCase() !== 'damagehide');
const pointBone = (i) => moving.filter((t) => t.data[i]).map((t) => t.name.toLowerCase()).sort((a, b) => depth(b) - depth(a))[0] || '';
const proxy = new Set(M.selections(Lod).filter((s) => s.name.startsWith('proxy:')).flatMap((s) => s.faces));
const OWN_MAT = /ach_sprut/i, GUN_MAT = /rhs_pkt|pkm|7\.62x54r/i;
const capSel = {};
for (let k = 1; k <= 6; k++) { const s = M.selections(Lod).find((q) => q.name === 'smokecap' + k); capSel[k] = s ? new Set(s.pts) : new Set(); }

// труба k: цилиндр по оси из Memory (smokeK — дульный срез, smokeK_dir — направление)
const mem = M.selections(model.lods.find((l) => l.name === 'Memory'));
const mp = (n) => { const s = mem.find((q) => q.name === n); if (!s) throw new Error('Memory: нет ' + n); return s.pts.map((i) => M.pt(model.lods.find((l) => l.name === 'Memory'), i)); };
const tube = {};
for (let k = 1; k <= 6; k++) { const m = mp('smoke' + k)[0], d = mp('smoke' + k + '_dir')[0]; tube[k] = { m, ax: L.unit(L.sub(d, m)) }; }
const inTube = (pts) => { // все точки грани в цилиндре радиуса 6,5 см и длиной 27 см вдоль оси (MLOD)
  for (let k = 1; k <= 6; k++) {
    const t = tube[k];
    if (pts.every((p) => { const r = L.sub(p, t.m), a = L.dot(r, t.ax), q = L.sub(r, L.mul(t.ax, a)); return a > -0.27 && a < 0.03 && L.len(q) < 0.065; })) return k;
  }
  return 0;
};

// имена своих тел: габарит и число треугольников из own.obj
const ownBodies = L.readObj(OWN);
const keyOf = (pts) => { const bb = L.bbox(pts); return bb.mn.concat(bb.mx).map((v) => v.toFixed(3)).join(','); };
const byKey = new Map(ownBodies.map((b) => [keyOf(b.pts), b]));

const v = [];
for (let i = 0; i < Lod.points.length / 3; i++) { const p = M.pt(Lod, i); v.push([p[0], p[1], -p[2]]); }
const groups = { donor: new Map(), own: [], tubes: new Map(), gun: new Map() };
const push = (map, name, f) => (map.get(name) || map.set(name, []).get(name)).push(f);
const ownFaces = [];
Lod.faces.forEach((f, i) => {
  if (proxy.has(i) || /antiwater/i.test(f.tex + f.mat)) return;
  const idx = f.v.slice(0, f.n).map((q) => q[0]);
  if (OWN_MAT.test(f.tex + f.mat)) { ownFaces.push(idx); return; }
  if (GUN_MAT.test(f.tex + f.mat)) { push(groups.gun, 'ach_mod_gun|' + (/pkt/i.test(f.tex) ? 'rhs_pkt' : 'rhs_belt'), idx); return; }
  const capK = [1, 2, 3, 4, 5, 6].find((k) => idx.every((p) => capSel[k].has(p)));
  if (capK) { push(groups.tubes, 'smokecap' + capK + '|rhs_tube' + capK, idx); return; }
  const tk = inTube(idx.map((p) => M.pt(Lod, p)));
  if (tk) { push(groups.tubes, 'otocvez|rhs_tube' + tk, idx); return; }
  const own = idx.map(pointBone);
  const common = chain(own[0]).find((b) => own.every((o) => chain(o).includes(b)));
  push(groups.donor, 'dn|' + (common || 'hull'), idx);
});
// острова своих граней (по общим точкам) -> тела; имя — из own.obj по габариту
const par = new Map();
const find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
const pk = (i) => i;                                  // у каждого тела свои точки: остров = тело
for (const f of ownFaces) { const ks = f.map(pk); for (const k of ks) if (!par.has(k)) par.set(k, k); for (const k of ks) par.set(find(k), find(ks[0])); }
const islands = new Map();
for (const f of ownFaces) { const r = find(pk(f[0])); (islands.get(r) || islands.set(r, []).get(r)).push(f); }
let unnamed = 0;
const ownGroups = new Map();
for (const faces of islands.values()) {
  const pts = [...new Set(faces.flat())].map((i) => v[i]);
  const b = byKey.get(keyOf(pts));
  let name;
  if (b) name = b.full;
  else { unnamed++; name = pointBone(faces[0][0]) + '|island' + unnamed; }
  for (const f of faces) push(ownGroups, name, f);
  if (b) b.matched = true;
}
const lines = ['# stage6_export'];
const out = (map, file, prefix = '') => {
  const l = [];
  for (const p of v) l.push(`v ${p[0].toFixed(5)} ${p[1].toFixed(5)} ${p[2].toFixed(5)}`);
  for (const [name, faces] of map) { l.push('o ' + name); for (const f of faces) l.push('f ' + f.map((i) => i + 1).join(' ')); }
  fs.writeFileSync(path.join(OUT, file), l.join('\n') + '\n');
};
out(groups.donor, 'donor.obj');
out(ownGroups, 'new.obj');
out(groups.tubes, 'tubes.obj');
out(groups.gun, 'gun.obj');
// точки: оси и камеры из Memory модели (координаты замеров, z вперёд)
const memL = model.lods.find((l) => l.name === 'Memory');
const points = {};
for (const s of mem) if (/osa|axis|konec|usti|commander_gun/i.test(s.name)) points[s.name] = s.pts.map((i) => { const p = M.pt(memL, i); return [p[0], p[1], -p[2]]; });
fs.writeFileSync(path.join(OUT, 'donor.json'), JSON.stringify({ points, bones: Object.fromEntries(bones) }, null, 1));
const one = (n) => points[n][0];
const pivots = { pano_axis: one('ach_pano_axis'), module_axis: one('ach_mod_axis'), module_trunnion: one('ach_mod_gun_axis'), pano_camera: (() => { const p = mem.find((s) => s.name === 'ach_pano_view'); const q = M.pt(memL, p.pts[0]); return [q[0], q[1], -q[2]]; })(), module_muzzle: (() => { const p = mem.find((s) => s.name === 'usti hlavne3'); const q = M.pt(memL, p.pts[0]); return [q[0], q[1], -q[2]]; })() };
fs.writeFileSync(path.join(OUT, 'new.json'), JSON.stringify({ pivots }, null, 1));
const nOwn = [...ownGroups.values()].reduce((s, f) => s + f.length, 0);
console.log(`donor: ${[...groups.donor].map(([k, f]) => k + ' ' + f.length).join(', ')}`);
console.log(`своих граней ${nOwn} в ${ownGroups.size} телах (по имени из own.obj: ${ownGroups.size - unnamed}, без: ${unnamed}); труб ${[...groups.tubes.values()].reduce((s, f) => s + f.length, 0)}, ПКТ+лента ${[...groups.gun.values()].reduce((s, f) => s + f.length, 0)}`);
console.log('тел own.obj, не найденных в модели:', ownBodies.filter((b) => !b.matched).length, '(нулевая площадь и схлопнутые грани отброшены при вклейке)');
console.log('оси из Memory модели:', JSON.stringify(pivots));
