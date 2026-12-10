// Этап 6: MLOD «Спрута-СДМ» = модель этапа 1 (донор без мортирок кормы, ящика и блока у маски, ходовая БМД-4М)
// + своя геометрия этапов 2–4 (src/models/uv/own.obj и её упрощения из stage6_lods.js) + трубы, ПКТ и лента RHS
// + тени, коллизии, Memory и HitPoints. Правый штырь RHS (antena2, вместе с корнем) вырезается, на его месте — толстая антенна.
// node stage6_build.js --base <MLOD этапа 1> --work <папка prepare.sh> --lods <папка stage6_lods.js> --own <own.obj> --out <выход.p3d>
//                      [--fire none|bars|slab] [--report <json>]
// Координаты своей геометрии — донора (z вперёд): в MLOD z меняет знак, порядок вершин грани сохраняется.
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../_kit/lib/mlod.js');
const E = require('../../../_kit/lib/mlod_edit.js');
const { reorderLike, misplaced } = require('../../../_kit/lib/face_order.js');
const L = require('./own_lib.js');
const P = require('./stage6_parts.js');

const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const BASE = arg('base'), WORK = arg('work'), LODS = arg('lods'), OWN = arg('own'), OUT = arg('out'), FIRE = arg('fire', 'none'), REPORT = arg('report');
if (!(BASE && WORK && LODS && OWN && OUT)) throw new Error('node stage6_build.js --base <p3d> --work <prepare> --lods <dir> --own <own.obj> --out <p3d> [--fire none|bars|slab] [--report <json>]');
const ROOT = path.join(__dirname, '..', '..');
const MATS = JSON.parse(fs.readFileSync(path.join(ROOT, 'src/models/uv/materials.json'), 'utf8'));
const VEH = JSON.parse(fs.readFileSync(path.join(ROOT, 'vehicle.json'), 'utf8'));
const BS = String.fromCharCode(92);
const TEX = MATS.texture;                                       // ACH_Sprut\data\ach_sprut_co.paa
const PAINT = Object.values(MATS.body).find((m) => !/glass/.test(m));
const mlod = (p) => [p[0], p[1], -p[2]];
const report = { lods: {} };

// ---------- загрузка ----------
const model = M.read(BASE);
const byName = (n) => model.lods.find((l) => l.name === n);
const ref = M.read(path.join(WORK, 'mlod', 'rhs_sprut.p3d'));
const donorMlod = M.read(path.join(WORK, 'mlod', 'rhs_sprut.p3d'));

// ---------- OBJ -> g для E.appendGeometry ----------
function objToG(bodies, { sels, matOf }) {
  const g = { points: [], faces: [], pointSels: {} };
  let dropped = 0;
  for (const b of bodies) {
    const mat = matOf(b), map = new Map();
    const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(mlod(b.pts[i])); map.set(i, j); } return j; };
    for (const f of b.faces) {
      if (f.v.length > 4) throw new Error('грань с ' + f.v.length + ' вершинами: ' + b.full);
      // совпадающие по месту вершины подряд (четырёхугольник со схлопнутой стороной) выбрасываются: Binarize считает нормаль
      // по первым трём точкам грани и пишет «very small normal» для вырожденного начала
      const keep = f.v.map((_, k) => k).filter((k, i, all) => {
        const p = b.pts[f.v[k]], q = b.pts[f.v[all[(i + 1) % all.length]]];
        return L.len(L.sub(p, q)) > 1e-6;
      });
      if (keep.length < 3) { dropped++; continue; }
      const idx = keep.map((k) => point(f.v[k]));
      const a = L.bodyArea({ pts: g.points.map((p) => [p[0], p[1], -p[2]]), faces: [{ v: idx }] });
      if (new Set(idx).size < 3 || a < 1e-8) { dropped++; continue; }
      g.faces.push({
        v: idx,
        uv: keep.map((k) => (f.uv[k] ? [f.uv[k][0], 1 - f.uv[k][1]] : [0, 0])),
        n: keep.map((k) => (f.n[k] ? [-f.n[k][0], -f.n[k][1], f.n[k][2]] : [0, 1, 0])),      // нормали MLOD смотрят внутрь
        tex: mat ? TEX : '', mat: mat || '', sels: sels(b),
      });
    }
  }
  g.dropped = dropped;
  return g;
}
const ownMat = (b) => MATS.body[b.full] || PAINT;                   // коробки секций и упрощённые тела — краска
const ownSels = (b) => [b.bone, 'zbytek', MATS.hiddenSelection];

// ---------- удаление правого штыря RHS ----------
function dropDonorAntenna(Lod) {
  const sel = M.selections(Lod).find((s) => s.name === 'antena2');
  if (!sel) return { faces: 0 };
  const set = new Set(sel.pts), nF = Lod.faces.length;
  const delF = new Uint8Array(nF), delP = new Uint8Array(Lod.points.length / 3);
  Lod.faces.forEach((f, i) => { if (f.v.slice(0, f.n).some((v) => set.has(v[0]))) { delF[i] = 1; for (let k = 0; k < f.n; k++) delP[f.v[k][0]] = 1; } });
  return { faces: E.deleteInLod(Lod, delF, delP).removedFaces };
}

// ---------- видимые LOD'ы ----------
const proxyFaces = (Lod) => new Set(M.selections(Lod).filter((s) => s.name.startsWith('proxy:')).flatMap((s) => s.faces));
function visible(name, objFile, { tubes, pkt }) {
  const Lod = byName(name);
  if (!Lod) throw new Error('нет LOD ' + name);
  const before = Lod.faces.length, rep = { donorFaces: before };
  rep.antenna = dropDonorAntenna(Lod).faces;
  const own = objToG(L.readObj(objFile), { sels: ownSels, matOf: ownMat });
  rep.ownFaces = own.faces.length; rep.ownDropped = own.dropped;
  E.appendGeometry(Lod, own);
  if (tubes) { const t = P.tubes(donorMlod.lods.find((l) => l.name === name)); E.appendGeometry(Lod, t.g); rep.tubeFaces = t.g.faces.length; rep.tubes = t.info; }
  if (pkt) { const g = P.pkt(WORK, pkt === 'belt'); E.appendGeometry(Lod, g); rep.pktFaces = g.faces.length; }
  // порядок граней — как у rhs_sprut (wiki 02): стёкла и декали на своих местах, свои материалы — после донорских
  const opts = { own: VEH.faceOrder.own || 'ach_sprut', alias: VEH.faceOrder.alias };
  const refLod = ref.lods.find((l) => l.name === name);
  const sorted = reorderLike(Lod, refLod, opts);
  model.lods[model.lods.indexOf(Lod)] = sorted;
  rep.faces = sorted.faces.length;
  rep.misplaced = misplaced(sorted, refLod, { ...opts, keepRuns: !!VEH.faceOrder.keepRuns });
  report.lods[name] = rep;
  return sorted;
}
visible('res 1', path.join(OWN), { tubes: true, pkt: 'belt' });
visible('res 2', path.join(LODS, 'res2.obj'), { tubes: true, pkt: 'plain' });
visible('res 4', path.join(LODS, 'res4.obj'), { tubes: true, pkt: false });
visible('res 8', path.join(LODS, 'res8.obj'), { tubes: false, pkt: false });

// ---------- тени ----------
const tubeShadow = (info, sides = 8) => {
  const g = { points: [], faces: [], pointSels: {} };
  for (const k of Object.keys(info)) {
    const t = info[k], ax = t.axis, r = t.radius * 0.9 * Math.cos(Math.PI / sides), top = t.mouth, bot = top.map((x, i) => x - ax[i] * t.length);
    // базис в плоскости, перпендикулярной оси (MLOD)
    const u = L.unit(L.cross(ax, [1, 0, 0])), w = L.cross(ax, u);
    const ring = (c) => Array.from({ length: sides }, (_, j) => { const a = 2 * Math.PI * j / sides; return L.add(c, L.add(L.mul(u, Math.cos(a) * r), L.mul(w, Math.sin(a) * r))); });
    const b0 = g.points.length;
    g.points.push(...ring(bot), ...ring(top));
    const faces = [];
    for (let j = 0; j < sides; j++) { const j1 = (j + 1) % sides; faces.push([b0 + j, b0 + j1, b0 + sides + j1], [b0 + j, b0 + sides + j1, b0 + sides + j]); }
    for (let j = 1; j + 1 < sides; j++) { faces.push([b0, b0 + j + 1, b0 + j], [b0 + sides, b0 + sides + j, b0 + sides + j + 1]); }   // торцы — в разные стороны
    // ориентация: нормаль грани наружу (для MLOD — внутрь); проверка по знаку объёма
    let vol = 0;
    for (const f of faces) vol += L.dot(g.points[f[0]], L.cross(g.points[f[1]], g.points[f[2]])) / 6;
    for (const f of faces) g.faces.push({ v: vol < 0 ? [f[0], f[1], f[2]] : [f[0], f[2], f[1]], uv: null, n: null, tex: '', mat: '', sels: ['otocvez'] });
  }
  return g;
};
const tubeInfo = report.lods['res 1'].tubes;
function shadowLod(name, objFile, withTubes) {
  const Lod = byName(name);
  const rep = { donorFaces: Lod.faces.length };
  rep.antenna = dropDonorAntenna(Lod).faces;
  const bodies = L.readObj(objFile);
  const g = objToG(bodies, { sels: (b) => [b.bone], matOf: () => '' });
  rep.ownFaces = g.faces.length;
  E.appendGeometry(Lod, g);
  if (withTubes) { const t = tubeShadow(tubeInfo); E.appendGeometry(Lod, t); rep.tubeFaces = t.faces.length; }
  rep.faces = Lod.faces.length;
  report.lods[name] = rep;
}
shadowLod('Shadow 10000', path.join(LODS, 'shadow10000.obj'), true);
shadowLod('Shadow 10010', path.join(LODS, 'shadow10010.obj'), false);

// ---------- коллизии ----------
// Выпуклая оболочка группы точек (опорные точки по 56 направлениям): треугольники, обход наружу в координатах донора.
// В MLOD z меняет знак, обход сохраняется — хранимая нормаль смотрит внутрь.
function hullFaces(ptsDonor, comp, sels, mat) {
  const sup = L.supportPoints(ptsDonor, 56), h = L.hull3(sup);
  const base = 0;
  return {
    points: h.pts.map(mlod),
    faces: h.tris.map((t) => ({ v: t.map((i) => base + i), uv: null, n: null, tex: '', mat: mat || '', sels: [comp, ...sels] })),
    pointSels: {},
  };
}
const nextComponent = (Lod) => Math.max(0, ...Lod.tags.map((t) => /^component(\d+)$/i.exec(t.name)).filter(Boolean).map((m2) => +m2[1])) + 1;
const pad = (n) => String(n).padStart(2, '0');
const ownBodies = L.readObj(OWN);
const gunPts = P.pkt(WORK, false).points.map((p) => [p[0], p[1], -p[2]]);          // ПКТ в координатах донора
const { GROUPS: BASE_GROUPS } = require('./own_groups.js');
const GROUPS = BASE_GROUPS.map((g) => (g.id === 'mod_gun' ? { ...g, extra: gunPts } : g));      // к оболочке модуля добавляются точки ПКТ
const L_clean = (n) => n.replace(/^bolt_/, '');
const groupPts = (gr) => [...ownBodies.filter(gr.test).flatMap((b) => b.pts), ...gr.extra];
const groupInfo = GROUPS.map((gr) => { const p = groupPts(gr), bb = L.bbox(p); return { id: gr.id, bone: gr.bone, points: p.length, mn: bb.mn.map((x) => +x.toFixed(3)), mx: bb.mx.map((x) => +x.toFixed(3)) }; });
report.groups = groupInfo;

function collision(name, groups, mat) {
  const Lod = byName(name);
  let n = nextComponent(Lod);
  const made = [];
  for (const gr of groups) {
    const pts = groupPts(gr);
    if (pts.length < 4) continue;
    const comp = 'component' + pad(n++);
    E.appendGeometry(Lod, hullFaces(pts, comp, [gr.bone], mat ? mat(gr) : ''));
    made.push(comp + '=' + gr.id);
  }
  report.lods[name] = { ...(report.lods[name] || {}), components: made, faces: Lod.faces.length };
}
collision('Geometry', GROUPS);
// PhysX: только экраны корпуса (они дают ширину); башня и её экраны вращаются и в PhysX-оболочку машины не входят
collision('Geometry PhysX', GROUPS.filter((g) => g.bone === 'ach_armor'));

// ---------- Memory и HitPoints ----------
function addPoints(Lod, defs) {
  const nP = Lod.points.length / 3, nF = Lod.faces.length, add = defs.length;
  const pts = new Float32Array((nP + add) * 3); pts.set(Lod.points);
  defs.forEach((d, i) => pts.set(d.p, (nP + i) * 3));
  const pfl = new Uint32Array(nP + add); pfl.set(Lod.pflags);
  for (const t of Lod.tags) {
    if (t.name.startsWith('#')) {
      if (t.name === '#Mass#') { const d = Buffer.alloc((nP + add) * 4); t.data.copy(d, 0, 0, nP * 4); t.data = d; }
      continue;
    }
    const d = Buffer.alloc(nP + add + nF); t.data.copy(d, 0, 0, nP); t.data.copy(d, nP + add, nP, nP + nF); t.data = d;
  }
  const setSel = (name, i) => {
    let t = Lod.tags.find((x) => x.name === name);
    if (!t) { t = { active: 1, name, data: Buffer.alloc(nP + add + nF) }; Lod.tags.splice(Lod.tags.findIndex((x) => x.name.startsWith('#')), 0, t); }
    t.data[nP + i] = 1;
  };
  defs.forEach((d, i) => { for (const s of [d.name, ...(d.sels || [])]) if (s) setSel(s, i); });
  Object.assign(Lod, { points: pts, pflags: pfl });
}
const mem = byName('Memory');
// оси антенны: выбранные точки двигаются на новое основание (A0), порядок точек и их направление — как у донора
const A0 = [-1.095, 2.395, -0.545];
const moveSel = (Lod, name, ps) => {
  const s = M.selections(Lod).find((x) => x.name === name);
  if (!s || s.pts.length !== ps.length) throw new Error('Memory: ' + name + ' точек ' + (s ? s.pts.length : 0));
  s.pts.forEach((i, k) => Lod.points.set(mlod(ps[k]), i * 3));
};
// донор: osa_antena3 (x≈-0,926; вдоль z, от z-0,699 к z-0,499), osa_antena4 (вдоль x, от x-0,827 к x-1,027), длина 0,2
moveSel(mem, 'osa_antena3', [[A0[0], A0[1], A0[2] - 0.1], [A0[0], A0[1], A0[2] + 0.1]].map((p) => [p[0], p[1], p[2]]));
moveSel(mem, 'osa_antena4', [[A0[0] + 0.1, A0[1], A0[2]], [A0[0] - 0.1, A0[1], A0[2]]]);
// (направление первой пары в MLOD: точка с z = +0,699 идёт первой; сохраняем — см. проверку ниже)
const smoke = P.smokePoints();
const PIV = { pano: [-0.964, 2.60, -1.070], mod: [0.402, 2.58, -1.030], trunnion: [0.314, 2.930, -1.150], panoCam: [-0.960, 3.060, -0.985], modCam: [0.228, 2.690, -0.785],
  muzzle: [0.406, 2.970, -0.470], rear: [0.406, 2.970, -1.470], eject: [0.470, 2.965, -1.200], ejectDir: [0.670, 3.000, -1.200] };
const defs = [
  { name: 'ach_pano_axis', p: mlod(PIV.pano), sels: ['otocvez'] },                    // вертикаль вращения головки панорамы
  { name: 'ach_mod_axis', p: mlod(PIV.mod), sels: ['otocvez'] },                      // вертикаль вращения вилки модуля
  { name: 'ach_mod_gun_axis', p: mlod(PIV.trunnion), sels: ['ach_mod_turret'] },      // цапфы пулемёта (вдоль X)
  { name: 'ach_pano_view', p: mlod(PIV.panoCam), sels: ['ach_pano_turret'] },         // камера панорамы
  { name: 'ach_mod_view', p: mlod(PIV.modCam), sels: ['ach_mod_turret'] },            // камера и оптика модуля
  { name: 'konec hlavne3', p: mlod(PIV.rear), sels: ['ach_mod_gun'] },                // казённая часть ПКТМ
  { name: 'usti hlavne3', p: mlod(PIV.muzzle), sels: ['ach_mod_gun'] },               // дуло ПКТМ
  { name: 'ach_mod_eject_pos', p: mlod(PIV.eject), sels: ['ach_mod_gun'] },           // гильзы и звенья — влево (+X)
  { name: 'ach_mod_eject_dir', p: mlod(PIV.ejectDir), sels: ['ach_mod_gun'] },
];
for (const [k, p] of Object.entries(smoke)) defs.push({ name: k, p, sels: ['otocvez', 'zbytek'] });          // как у донора: кость башни и zbytek
addPoints(mem, defs);
report.memory = defs.map((d) => d.name);

// HitPoints: зоны панорамы и модуля — сетка точек по габаритам тел; кости, как у зон донора (vez — точки на кости башни)
const hp = byName('HitPoints');
function zone(name, bone, test, nx, ny, nz) {
  const bb = L.bbox(ownBodies.filter(test).flatMap((b) => b.pts));
  const defsZ = [];
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) for (let k = 0; k < nz; k++) {
    const f = (a, n) => (n === 1 ? 0.5 : 0.15 + 0.7 * a / (n - 1));
    defsZ.push({ name, p: mlod([bb.mn[0] + (bb.mx[0] - bb.mn[0]) * f(i, nx), bb.mn[1] + (bb.mx[1] - bb.mn[1]) * f(j, ny), bb.mn[2] + (bb.mx[2] - bb.mn[2]) * f(k, nz)]), sels: [bone] });
  }
  return defsZ;
}
const hpDefs = [
  ...zone('ach_pano', 'ach_pano_turret', (b) => b.bone === 'ach_pano_turret', 3, 3, 2),
  ...zone('ach_module', 'ach_mod_turret', (b) => b.bone === 'ach_mod_turret', 2, 2, 3),
  ...zone('ach_module', 'ach_mod_gun', (b) => b.bone === 'ach_mod_gun', 3, 1, 3),
];
addPoints(hp, hpDefs);
report.hitpoints = { ach_pano: hpDefs.filter((d) => d.name === 'ach_pano').length, ach_module: hpDefs.filter((d) => d.name === 'ach_module').length };

// ---------- Fire Geometry ----------
// Решение пользователя (2026-12-06): листы — как есть (геометрическая толщина, armour.rvmat); каждая секция решётки — одна плита
// со штатным материалом фиксированной толщины (--fire sections7 | sections12); сплошные листы без решёток — --fire sheets.
// Панорама, модуль и трубы мортирок — плиты armour_plate_12mm / 7mm (в них должны попадать выстрелы по зонам ach_pano / ach_module).
// Прокси экипажа в Fire Geometry донора остаются на своих местах (не трогаются). Прутья по одному не ставятся: лимит компонентов (≈255).
const fire = byName('Fire Geometry');
const fireMat = (base) => {
  const f = fire.faces.find((q) => q.mat.toLowerCase().endsWith(BS + base));
  if (!f) throw new Error('Fire Geometry донора: нет материала ' + base);
  return f.mat;
};
const SOLID = /^(skirt_[lr]$|skirt_nose_|glacis_plate_|nose_plate$|cheek_plate_|side_plate_)/;      // сами листы, без болтов bolt_*
if (FIRE !== 'none') {
  const mats = { sheet: fireMat('armour.rvmat'), mm7: fireMat('armour_plate_7mm.rvmat'), mm12: fireMat('armour_plate_12mm.rvmat') };
  const latticeMat = FIRE === 'sections12' ? mats.mm12 : mats.mm7;
  let n = nextComponent(fire);
  const made = [];
  const add = (id, bone, pts, mat) => {
    const comp = 'component' + pad(n++);
    E.appendGeometry(fire, hullFaces(pts, comp, [bone], mat));
    made.push(comp + '=' + id);
  };
  // 1. сплошные листы: каждый — своя выпуклая оболочка
  for (const b of ownBodies) if (SOLID.test(b.name)) add(b.bone + ':' + b.name, b.bone, b.pts, mats.sheet);
  // 2. секции решёток: одна плита на секцию
  if (FIRE !== 'sheets') {
    const plates = JSON.parse(fs.readFileSync(path.join(LODS, 'plates.json'), 'utf8'));
    for (const p of plates) {
      const grow = p.B.ext.map((e) => (e < 0.012 ? (0.012 - e) / 2 : 0));
      add(p.bone + ':' + p.key.split('|')[1], p.bone, L.boxFromObb(p.B, 0, grow).pts, latticeMat);
    }
  }
  // 3. панорама и модуль
  for (const gr of GROUPS.filter((g) => /^(pano|mod)_/.test(g.id))) add(gr.id, gr.bone, groupPts(gr), mats.mm12);
  // 4. трубы дымовых мортирок: по три на скулу
  const tg = P.tubes(donorMlod.lods.find((l) => l.name === 'res 1')).g;
  const tubePts = (xs) => tg.points.filter((p) => (xs > 0 ? p[0] > 0 : p[0] < 0)).map((p) => [p[0], p[1], -p[2]]);
  add('smoke_r', 'otocvez', tubePts(-1), mats.mm7);
  add('smoke_l', 'otocvez', tubePts(1), mats.mm7);
  report.fireComponents = made;
}
report.lods['Fire Geometry'] = { ...(report.lods['Fire Geometry'] || {}), faces: fire.faces.length, mode: FIRE };

M.write(model, OUT);
if (REPORT) fs.writeFileSync(REPORT, JSON.stringify(report, null, 1));
for (const [k, v] of Object.entries(report.lods)) console.log(k.padEnd(16), JSON.stringify({ faces: v.faces, own: v.ownFaces, tubes: v.tubeFaces, pkt: v.pktFaces, misplaced: v.misplaced, antenna: v.antenna, components: v.components && v.components.length }));
console.log('записан', OUT);
