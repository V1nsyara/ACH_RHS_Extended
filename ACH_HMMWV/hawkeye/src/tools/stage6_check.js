// Этап 6: проверка полной модели Hawkeye: MLOD этапа 6 против ODOL (Dep3d после пробной сборки), доноров и модели этапа 5.
// node stage6_check.js <MLOD этапа 6> <модель этапа 5> <m1152.p3d> <папка dec> <журнал vkit check> <axes.json> <выход model.json>
// <папка dec>: ACH_HMMWV_Hawkeye.p3d, model.cfg, dep3d.log. Рядом с моделью пишется <dec>/memory.json — точки Memory из ODOL.
'use strict';
const fs = require('fs'), path = require('path');
const KIT = path.join(__dirname, '../../../../_kit/lib');
const M = require(path.join(KIT, 'mlod.js')), G = require(path.join(KIT, 'mlod_mesh.js'));
const { misplaced } = require(path.join(KIT, 'face_order.js'));
const C = require('./common.js');
const { ORDER, OWN, GUN, DONOR_KEY } = require('./paint_build.js');
const AMMO = require('./ammo_build.js').SPEC;
const { isArchTop } = require('./lod_bodies.js');

const [FULL, S5, DONOR, DEC, VKIT, AXES, OUT] = process.argv.slice(2).map(a => path.resolve(a));
if (!OUT) throw new Error('мало аргументов');
const NAME = 'ACH_HMMWV_Hawkeye.p3d';
const checks = [], lods = [];
const check = (name, ok, detail) => { checks.push({ name, ok: !!ok, detail }); console.log((ok ? 'PASS ' : 'FAIL ') + name + ' — ' + detail); };
const a = M.read(FULL), b = M.read(path.join(DEC, NAME)), s5 = M.read(S5), ref = M.read(DONOR), A = JSON.parse(fs.readFileSync(AXES, 'utf8'));
const get = (m, n) => m.lods.find(l => l.name === n);
const tri = (L) => L.faces.reduce((s, f) => s + f.n - 2, 0);
const VIS = ['res 0', 'res 1', 'res 2', 'res 3', 'View Gunner', 'View Pilot', 'View Cargo'];
const own = (f) => [OWN.tex, GUN.tex, AMMO.tex].includes((f.tex || '').toLowerCase()) || [OWN.tex, GUN.tex, AMMO.tex].includes(f.tex);
const refOf = (n) => get(ref, n === 'View Gunner' ? 'res 1' : n);
const order = { ...ORDER, alias: { ...ORDER.alias, 'ach_hmmwv_hk_ammo_wdl_co.paa|ach_hmmwv_hk_ammo.rvmat': DONOR_KEY } };

// ---------- 1. Binarize ничего не потерял ----------
const cfg = fs.readFileSync(path.join(DEC, 'model.cfg'), 'utf8');
const bones = new Map([...cfg.matchAll(/skeletonBones\[\] =\s*\{([^}]*)\}/g)].map(m => [...m[1].matchAll(/"([^"]*)"/g)].map(q => q[1].toLowerCase())).filter(l => l.length)
  .flatMap(l => l.filter((_, i) => i % 2 === 0).map((n, i) => [n, l[i * 2 + 1]])));
const names = (L) => new Set(M.selections(L).map(s => s.name.toLowerCase()));
const depth = fs.readFileSync(path.join(DEC, 'dep3d.log'), 'utf8');
const problems = [];
const torn = [];
let big = 0, groups = 0;
// выделение цело: столько же разных мест точек (±2 на слияние) и тот же габарит
const shape = (L, s) => { const P = s.pts.map(i => M.pt(L, i)); return { n: new Set(P.map(p => p.map(v => v.toFixed(3)).join())).size, box: [0, 1, 2].flatMap(k => [Math.min(...P.map(p => p[k])), Math.max(...P.map(p => p[k]))]) }; };
for (const x of a.lods) {
  const y = get(b, x.name);
  if (!y) { problems.push('нет LOD ' + x.name); continue; }
  if (x.faces.length !== y.faces.length) problems.push(`${x.name}: граней ${x.faces.length} -> ${y.faces.length}`);
  const have = names(y), lost = [...names(x)].filter(n => !n.startsWith('proxy:') && !have.has(n));
  if (lost.length) problems.push(`${x.name}: нет выделений ${lost.slice(0, 5).join(', ')}`);
  const px = (L) => [...names(L)].filter(n => n.startsWith('proxy:')).length;
  if (px(x) !== px(y)) problems.push(`${x.name}: прокси ${px(x)} -> ${px(y)}`);
  // служебные ach_hull, ach_mount, ach_ammo в model.cfg не названы, Binarize их опустошает
  const after = new Map(M.selections(y).map(s => [s.name.toLowerCase(), s]));
  for (const s of M.selections(x)) {
    const n = s.name.toLowerCase(), t = after.get(n);
    if (!s.pts.length || !(bones.has(n) || /^camo|^zbytek$/.test(n))) continue;
    groups++;
    const p = shape(x, s), q = t && t.pts.length ? shape(y, t) : null;
    if (!q || Math.abs(p.n - q.n) > Math.max(2, p.n * 0.002) || p.box.some((v, i) => Math.abs(v - q.box[i]) > 0.003)) torn.push(`${x.name} ${n}: ${p.n} -> ${q ? q.n : 0}`);
  }
  const d = refOf(x.name);
  lods.push({ lod: x.name, faces: x.faces.length, tris: tri(x), rhs: d && x.name !== 'View Gunner' ? tri(d) : 0, points: x.points.length / 3, proxies: px(x) });
}
for (const m of depth.matchAll(/вершины\s+(\d+)/g)) big = Math.max(big, +m[1]);
check('MLOD → Binarize → ODOL', !problems.length, problems.slice(0, 4).join('; ') || `LOD ${a.lods.length}: грани, выделения и прокси на месте`);
// У самой RHS в res 0 M1152 108 616 вершин: число само по себе не предел, портиться могли бы номера точек в костях
check('кости и краска в больших LOD', big > 0 && groups > 0 && !torn.length, torn.slice(0, 4).join('; ') || `выделений ${groups}: число точек и габарит прежние; вершин в res 0 после Binarize ${big} (у RHS M1152 108616)`);

// ---------- 2. порядок материалов ----------
// Binarize пересобирает непрозрачные секции по материалу: свои секции в ODOL стоят раньше, чем в MLOD. Поэтому в ODOL сверяется порядок
// граней RHS между собой, а для своих — что все они до первого стекла: иначе сквозь стекло их не видно.
const glass = (f) => /glass/i.test(f.tex || '') && !own(f);
const bad = [], glassy = [];
for (const n of VIS) {
  const x = misplaced(get(a, n), refOf(n), order), L = get(b, n), y = misplaced({ ...L, faces: L.faces.filter(f => !own(f)) }, refOf(n), ORDER);
  if (x) bad.push(`${n} MLOD: ${x}`);
  if (y) bad.push(`${n} ODOL: ${y}`);
  const last = L.faces.reduce((s, f, i) => own(f) ? i : s, -1), first = L.faces.findIndex(glass);
  if (first < 0 || first < last) glassy.push(n);
}
check('порядок материалов RHS', !bad.length && !glassy.length, bad.concat(glassy.map(n => n + ' ODOL: после своих граней нет стекла')).join('; ') || `${VIS.length} видимых LOD, в MLOD и в ODOL; свои секции раньше стёкол`);

// ---------- 3. res 1 этапа 5 сохранён, кузов RHS в остальных LOD тоже ----------
const sig = (mesh, f) => f.v.map(c => mesh.points[c.i].p.map(v => v.toFixed(4)).join() + '/' + c.uvFace.map(v => v.toFixed(5)).join()).join(';') + '|' + f.tex;
const count = (list) => { const m = new Map(); for (const k of list) m.set(k, (m.get(k) || 0) + 1); return m; };
let gone = 0, extra = 0, base = 0;
const swapped = (mesh, f, n) => /^res [23]$/.test(n) && isArchTop(mesh, f, C.matKey(f) === DONOR_KEY);     // лист арки взят из res 1
for (const n of VIS.filter(n => n !== 'View Gunner')) {
  const p = G.fromLod(get(s5, n)), q = G.fromLod(get(a, n));
  const temp = (f) => n !== 'res 1' && f.v.every(c => p.points[c.i].w.ach_hull);          // временная краска этапа 1 заменяется
  const x = count(p.faces.filter(f => !C.isProxy(f) && !temp(f) && !swapped(p, f, n)).map(f => sig(p, f))), y = count(q.faces.filter(f => !C.isProxy(f) && (n === 'res 1' || !own(f)) && !swapped(q, f, n)).map(f => sig(q, f)));
  for (const [k, c] of x) { base += c; gone += Math.max(0, c - (y.get(k) || 0)); }
  for (const [k, c] of y) extra += Math.max(0, c - (x.get(k) || 0));
}
check('принятая геометрия этапа 5', !gone && !extra, `граней кузова и res 1: ${base}, пропало ${gone}, лишних ${extra}; лист верха арок в res 2 и res 3 заменён намеренно`);

// ---------- 4. краска своих деталей ----------
let ownFaces = 0, out01 = 0, temp = 0;
for (const n of VIS) {
  const q = G.fromLod(get(a, n));
  for (const f of q.faces) {
    if (own(f)) { ownFaces++; if (f.v.some(c => c.uvFace.some(v => v < -0.004 || v > 1.004))) out01++; }
    else if (!C.isProxy(f) && f.v.every(c => q.points[c.i].w.ach_hull || q.points[c.i].w.ach_mount || q.points[c.i].w.ach_ammo || q.points[c.i].w.otocvez)) temp++;
  }
}
check('краска своих деталей во всех LOD', !out01 && !temp, `граней ${ownFaces}, UV за краем атласа ${out01}, осталось с временной краской ${temp}`);

// ---------- 5. кости: точка своих деталей — ровно в одной ----------
const moving = [...Object.keys(A.deploy), 'otocvez', 'otochlaven', 'recoil', 'cyl_body', 'cyl_rod', 'muzzleflash', 'gunnerview', 'crew_gunner', 'crew_loader'].map(n => n.toLowerCase());
const noBone = moving.filter(n => !bones.has(n));
const twice = [], empty = [];
const r1 = names(get(a, 'res 1'));
for (const L of a.lods) {
  const q = G.fromLod(L), set = q.selNames.filter(n => moving.includes(n.toLowerCase()));
  const k = q.points.filter(p => set.filter(n => p.w[n]).length > 1).length;
  if (k) twice.push(`${L.name}: ${k}`);
}
for (const n of moving.filter(n => !/^brace_(yaw|tilt)|^gunnerview$/.test(n))) if (!r1.has(n)) empty.push(n);
const stray = a.lods.flatMap(L => [...names(L)].filter(n => /^handleelevw?$/.test(n)).map(n => L.name + ' ' + n));
check('кости своих деталей', !noBone.length && !twice.length && !empty.length && !stray.length,
  noBone.concat(twice, empty, stray).join('; ') || `костей ${moving.length} из ${bones.size}, точек в двух костях 0, без граней 0`);

// ---------- 6. прокси ----------
const need = [A.crew.gunner.proxy, A.crew.loader.proxy, 'driver.001', 'cargo01.001'];
const where = [...VIS.filter(n => n !== 'View Cargo'), 'Fire Geometry'];
const noProxy = where.flatMap(n => need.filter(p => ![...names(get(b, n))].some(x => x.startsWith('proxy:') && x.endsWith(p.toLowerCase()))).map(p => `${n}: ${p}`));
const flash = VIS.filter(n => ![...names(get(b, n))].some(x => x.includes('mf_armor')));
check('прокси экипажа и вспышка', !noProxy.length && !flash.length, noProxy.concat(flash.map(n => n + ': вспышка')).join('; ') || `четверо — в ${where.length} LOD, в том числе Fire Geometry; вспышка — в ${VIS.length}`);

// ---------- 7. масса ----------
const com = (L) => { const q = G.fromLod(L); let m = 0; const s = [0, 0, 0]; for (const p of q.points) { m += p.mass; C.toG(p.p).forEach((v, k) => { s[k] += v * p.mass; }); } return { m, c: s.map(v => v / m) }; };
const mine = com(get(b, 'Geometry')), rhs = com(get(ref, 'Geometry'));
check('масса и центр масс', Math.abs(mine.m - rhs.m) < 5 && Math.abs(mine.c[2] - rhs.c[2]) < 0.02 && Math.abs(mine.c[1] - rhs.c[1]) < 0.1 && Math.abs(mine.c[0]) < 0.06,
  `${mine.m.toFixed(0)} кг (RHS ${rhs.m.toFixed(0)}); центр x ${mine.c[0].toFixed(2)}, y ${mine.c[1].toFixed(2)}, z ${mine.c[2].toFixed(2)} (RHS ${rhs.c.map(v => v.toFixed(2)).join(', ')})`);

// ---------- 8. Memory и HitPoints ----------
const pts = (m, n) => new Map(M.selections(get(m, n)).map(s => [s.name.toLowerCase(), s.pts.map(i => M.pt(get(m, n), i))]));
let moved = 0, total = 0;
for (const n of ['Memory', 'HitPoints']) {
  const x = pts(a, n), y = pts(b, n);
  for (const [k, p] of x) for (const q of p) { total++; if (!(y.get(k) || []).some(r => Math.hypot(...r.map((v, i) => v - q[i])) < 0.002)) moved++; }
}
const mem = pts(b, 'Memory');
fs.writeFileSync(path.join(DEC, 'memory.json'), JSON.stringify(Object.fromEntries([...mem].map(([k, p]) => [k, p.map(q => q.map(v => +v.toFixed(6)))]))));
const POINTS = ['usti hlavne', 'konec hlavne', 'gunnerview', 'ejector_pos', 'ejector_dir', 'pos_gunner', 'pos_gunner_dir', 'pos_loader', 'pos_loader_dir', 'osaveze', 'osahlavne', 'recoil_axis', 'ach_cyl_body_axis', 'ach_cyl_rod_axis'];
const HIT = ['vez', 'zbran', 'munice'];
const missing = POINTS.filter(n => !mem.has(n)).concat(HIT.filter(n => !pts(b, 'HitPoints').has(n)), HIT.filter(n => !names(get(b, 'Fire Geometry')).has(n)));
const lost = [...pts(ref, 'Memory').keys()].filter(n => !mem.has(n));
check('Memory и HitPoints', !moved && !missing.length && !lost.length, `точек ${total}, сдвинулось ${moved}; нет: ${missing.concat(lost).join(', ') || 'все на месте, точки RHS целы'}`);

// ---------- 9. анимации ----------
const anims = new Set([...cfg.slice(cfg.search(/class ACH_HMMWV_Hawkeye\b(?!_)/i)).matchAll(/class (\w+)/g)].map(m => m[1].toLowerCase()));
const must = ['mainturret', 'maingun', 'maingunoptics', 'recoil_begin', 'recoil_end', 'artillery_muzzle_flash', 'ach_cyl_body_1', 'ach_cyl_rod_1', 'ach_gun_rest', 'ach_platform', 'hatch_stub_hatchgunner', 'hatch_stub_hatchloader', 'ani_door_1', 'steeringwheel'];
const noAnim = must.filter(n => !anims.has(n) && !(n === 'ani_door_1' && [...anims].some(x => /door/.test(x))) && !(n === 'steeringwheel' && [...anims].some(x => /steer|wheel/.test(x))));
check('анимации в ODOL', !noAnim.length, noAnim.join(', ') || `всего ${anims.size - 2}, свои и RHS на месте`);

// ---------- 10. vkit ----------
const log = fs.readFileSync(VKIT, 'utf8');
const line = (id) => (log.match(new RegExp(`\\[ *(\\S+) *\\] ${id}:`)) || [])[1];
const only = (id) => { const at = log.search(new RegExp(`\\] ${id}:`)); return at < 0 ? '' : log.slice(at).split(/\n\[/)[0]; };
const errors = +(log.match(/итог: ошибок (\d+)/) || [0, 99])[1];
const ownWarn = ['shadows', 'convex', 'faceless', 'crew-fire', 'face-order', 'mass'].filter(id => line(id) !== 'ok' && /Hawkeye/.test(only(id)));
check('vkit check', !errors && !ownWarn.length, ownWarn.join(', ') || `ошибок ${errors}; тени замкнуты, тела выпуклые, грани отмечены`);

fs.writeFileSync(OUT, JSON.stringify({ checks, lods }, null, 1));
process.exitCode = checks.every(c => c.ok) ? 0 : 1;
