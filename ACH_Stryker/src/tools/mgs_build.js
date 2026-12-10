// MLOD M1128 MGS: корпус и башня Broken Arrow + служебные LOD'ы и салон RHS M1126.
// node mgs_build.js <MLOD RHS rhsusf_m1126_m2.p3d (Dep3d)> <m2|mk19> <выход.p3d>
//
// Кости (model.cfg: gen_modelcfg.js)
//   wheel_X_Y (+_damper)   X: 1 левые, 2 правые; Y: 1..4 спереди
//   otocvez / otochlaven   башня и орудие 105 мм; recoil откат; zasleh_coax вспышка спаренного
//   cmdr_turret / cmdr_gun люк командира и крышный пулемёт; cmdr_gunner прокси командира; zasleh_cmdr
//   hatch_driver           крышка люка водителя
//   armor_slat / armor_trophy  комплектации навесной брони (скрываются анимацией)
'use strict';
const path = require('path'), fs = require('fs');
const C = require('./mgs_common.js');
const I = require('./mgs_interior.js');
const { E, fromBA, squashModel } = C;

const [rhsFile, VARIANT, OUT] = process.argv.slice(2);
if (!['m2', 'mk19'].includes(VARIANT)) throw new Error('вариант: m2 | mk19');
const rhs = E.read(rhsFile);
for (const L of rhs.lods) L.tags = L.tags.filter(t => t.name !== '#SharpEdges#');
const rhsLod = (n) => rhs.lods.find(l => l.name === n);

// ---------- материалы и текстуры ----------
const D = 'ACH_Stryker\\data\\';
const MAT = {
  mgs: { tex: D + 'ach_st_mgs_green_co.paa', mat: D + 'ach_st_mgs.rvmat', sels: ['camo1'] },
  armor: { tex: D + 'ach_st_armor_green_co.paa', mat: D + 'ach_st_armor.rvmat', sels: ['camo2'] },
  m2: { tex: D + 'ach_st_m2_co.paa', mat: D + 'ach_st_m2.rvmat', sels: [] },
  m240: { tex: D + 'ach_st_m240_co.paa', mat: D + 'ach_st_m240.rvmat', sels: [] },
  mk19: { tex: D + 'ach_st_mk19_co.paa', mat: D + 'ach_st_mk19.rvmat', sels: [] },
  glass: { tex: D + 'ach_st_glass_ca.paa', mat: D + 'ach_st_glass.rvmat', sels: ['glass'] },
  under: { tex: '#(argb,8,8,3)color(0.07,0.08,0.06,1,CO)', mat: D + 'ach_st_rack.rvmat', sels: [] },
};
const matOf = (mtl) => /Glass/i.test(mtl) ? MAT.glass : /Armor/i.test(mtl) ? MAT.armor : /M2_upd/i.test(mtl) ? MAT.m2
  : /M240/i.test(mtl) ? MAT.m240 : /MK19/i.test(mtl) ? MAT.mk19 : /STRYKER/i.test(mtl) ? MAT.mgs
    : (() => { throw new Error('неизвестный материал ' + mtl); })();
const PEN = 'a3\\data_f\\penetration\\';

// ---------- опорные точки (координаты модели; замеры 2026-11-30) ----------
const TURRET = [0, 2.0, 0.87];                    // ось башни (turret_0)
const GUN_PIVOT = [0, 2.44, 0.82];                // цапфы орудия (weapon_0_1)
const MUZZLE = [0, 2.445, -3.915];
const COAX = [0.337, 2.697, 0.41];
const CUPOLA = [-0.67, 2.0, 0.86];                // ось люка командира (turret_0_0)
const CG = VARIANT === 'm2'
  ? { pivot: [-0.735, 2.42, 0.15], muzzle: [-0.744, 2.44, -1.015], grips: [-0.744, 2.442, 0.85] }
  : { pivot: [-0.735, 2.42, 0.15], muzzle: [-0.727, 2.435, -0.30], grips: [-0.733, 2.455, 0.64] };
// позы экипажа: прокси водителя — RHS; наводчик — как командир M1126 (в люке); командир — поза пулемётчика M1127,
// у которой кисти стоят в (-1.2965, 1.368, -0.0495) от прокси: прокси = рукояти - это смещение
const HANDS = [-1.2965, 1.368, -0.0495];
const PROXY = {
  driver: [0.438, 1.041, -1.741],
  gunner: [0.67, 1.85, 0.90],
  commander: CG.grips.map((v, k) => v - HANDS[k]),
};
const P_DRIVER = '\\a3\\data_f\\proxies\\driver_offroad\\driver.001';
const P_GUNNER = '\\a3\\data_f\\proxies\\gunner_standup01\\gunner.001';
const P_CMDR = '\\a3\\data_f\\proxies\\gunner_standup01\\gunner.002';
const P_FLASH = '\\a3\\data_f\\proxies\\muzzle_flash\\mf_machinegun_m2_50.00';
function crewProxies(L) {
  C.addProxy(L, P_DRIVER, PROXY.driver);
  C.addProxy(L, P_GUNNER, PROXY.gunner, ['otocvez']);
  C.addProxy(L, P_CMDR, PROXY.commander, ['cmdr_gunner']);
}

// ---------- корпус и башня из игры ----------
const objDir = path.join(C.SRC, 'source/obj');
const hull = C.loadObj(path.join(objDir, 'hull.obj'));
const turret = C.loadObj(path.join(objDir, `turret_${VARIANT}.obj`));
// колёса BA совмещаются с осями колёс RHS (по y и z, диаметр 1,15 -> 1,097)
const RHS_AXIS_Z = [-1.80, -0.62, 0.78, 1.96], RHS_AXIS_Y = 0.53, WHEEL_SCALE = 0.548 / 0.576;
const wheelOf = (bone) => {
  const m = /^([LR])(R?)00([1-4])$/.exec(bone);
  return m ? { side: m[1] === 'L' ? 1 : 2, i: +m[3], rim: m[2] === 'R' } : null;
};
const wheelCentre = {};
for (const o of hull) {
  const w = wheelOf(o.bone);
  if (!w || !w.rim || o.lod !== '01') continue;
  const pts = o.faces.flatMap(f => f.p.map(fromBA));
  wheelCentre[`${w.side}_${w.i}`] = [1, 2].map(k => (Math.min(...pts.map(p => p[k])) + Math.max(...pts.map(p => p[k]))) / 2);
}
function placeWheel(f, w) {
  const c = wheelCentre[`${w.side}_${w.i}`], to = [RHS_AXIS_Y, RHS_AXIS_Z[w.i - 1]], s = w.rim ? WHEEL_SCALE : 1;
  return { ...f, p: f.p.map(p => [p[0], to[0] + (p[1] - c[0]) * s, to[1] + (p[2] - c[1]) * s]) };
}
// крышка люка водителя: трапеция внутри пояса перископов (замер blender/closeup.py), координаты BA (x, z)
const LID = [[0.135, 1.735], [0.905, 1.735], [0.835, 1.83], [0.625, 2.012], [0.385, 2.012], [0.135, 1.80]];
const inPoly = (x, z) => LID.reduce((inside, [x1, z1], i) => {
  const [x2, z2] = LID[(i + 1) % LID.length];
  return (z1 > z) !== (z2 > z) && x < x1 + (z - z1) / (z2 - z1) * (x2 - x1) ? !inside : inside;
}, false);
const isLid = (f) => f.p.every(p => p[1] > 1.86 && p[1] < 2.06) && inPoly(
  f.p.reduce((s, p) => s + p[0], 0) / f.p.length, f.p.reduce((s, p) => s + p[2], 0) / f.p.length)
  && f.n.reduce((s, n) => s + n[1], 0) / f.n.length > 0.25;

const TURRET_BONE = { turret_0: 'otocvez', turret_0_0: 'cmdr_turret', weapon_0: 'cmdr_gun', M2: 'cmdr_gun', box: 'cmdr_gun',
  MK19: 'cmdr_gun', weapon_0_1: 'otochlaven', recoil_0_0: 'recoil', scope_00: 'otochlaven', special_0: 'otochlaven',
  special_1: 'otochlaven', m240_coax_nobelt: 'otochlaven' };
const lodOf = (objs, want) => (o) => o.lod === want || (o.lod === '01' && !objs.some(q => q.lod === want && q.bone === o.bone && q.mesh.slice(3) === o.mesh));

const count = {};
function addVehicle(L, balod, { shadow = false } = {}) {
  let lid = 0;
  for (const o of hull.filter(o => o.lod === balod)) {
    const w = wheelOf(o.bone);
    const mesh = o.mesh.replace(/^0\d_/, '');
    for (let f of o.faces) {
      const m = matOf(f.mtl);
      let sels;
      if (w) sels = [`wheel_${w.side}_${w.i}${w.rim ? '' : '_damper'}`];
      else if (mesh === 'Armor') sels = ['armor_slat'];
      else if (mesh === 'Armor_Trophy') sels = ['armor_trophy'];
      else if (mesh === 'Chassis' && isLid(f)) { sels = ['hatch_driver']; lid++; }
      else sels = [];
      const g0 = C.faceFromBA(f);
      const g = w ? placeWheel(g0, w) : g0;
      if (shadow) C.addFace(L, g, '', '', sels);
      else C.addFace(L, g, m.tex, m.mat, [...sels, ...m.sels, 'zbytek']);
      if (!shadow && sels[0] === 'hatch_driver') {          // изнанка крышки: видна, когда люк открыт
        const r = [...g.p.keys()].reverse();
        C.addFace(L, { p: r.map(k => [g.p[k][0], g.p[k][1] - 0.012, g.p[k][2]]), n: r.map(k => g.n[k].map(v => -v)), uv: r.map(k => g.uv[k]) },
          MAT.under.tex, MAT.under.mat, ['hatch_driver', 'zbytek']);
      }
    }
  }
  // у M2, коробки и M240 есть только LOD 01 — он идёт во все LOD'ы
  const own = turret.filter(o => o.lod === balod);
  const only01 = turret.filter(o => o.lod === '01' && ['M2', 'box', 'MK19', 'm240_coax_nobelt'].includes(o.bone) && balod !== '01');
  for (const o of [...own, ...only01]) {
    const bone = TURRET_BONE[o.bone];
    if (!bone) throw new Error('кость башни без правила: ' + o.bone);
    for (const f of o.faces) {
      const m = matOf(f.mtl);
      if (shadow && m === MAT.glass) continue;
      const g = C.faceFromBA(f);
      if (shadow) C.addFace(L, g, '', '', [bone]);
      else C.addFace(L, g, m.tex, m.mat, [bone, ...m.sels, ...(m === MAT.glass ? [] : ['zbytek'])]);
    }
  }
  count[balod] = lid;
}
function addInterior(L, rhsName, keep = () => true) {
  const { faces, stat } = I.interior(rhs, rhsName);
  for (const f of faces) {
    if (!keep(f)) continue;
    C.addFace(L, f, f.tex, f.mat, f.sels.length ? [...f.sels, 'interior'] : ['interior']);
  }
  return stat;
}
// 2026-11-30, тест в игре: изнутри корпус игры прозрачен (у модели нет внутренних стенок, задние грани отсекаются) —
// сквозь пол и борта видны колёса, небо и земля. Изнанка корпуса и башни: копия граней с обратным обходом, на 6 мм внутрь,
// матовая краска салона. Колёса, подвеска, навесная броня и крышка люка (у неё своя изнанка) не копируются.
const INTERIOR_PAINT = { tex: '#(argb,8,8,3)color(0.55,0.58,0.53,1,CO)', mat: D + 'ach_st_interior.rvmat' };
// изнанка только у граней внутри объёма корпуса: у тонких наружных панелей обратная копия видна снаружи
// (белый прямоугольник на крыше у люка водителя, рендер model_v3)
let insideHull;
function addShell(L, keep = () => true) {
  insideHull = insideHull || I.hullTester(0.001);
  let n = 0;
  const flip = (f, sels) => {
    const g = C.faceFromBA(f);
    const r = [...g.p.keys()].reverse();
    const nrm = (k) => { const v = g.n[k], l = Math.hypot(...v) || 1; return v.map(x => x / l); };
    // хранимая нормаль MLOD (g.n) смотрит внутрь машины: туда и сдвигаем
    const p = r.map(k => g.p[k].map((x, i) => x + 0.006 * nrm(k)[i]));
    if (!keep(p)) return;
    const c = [0, 1, 2].map(i => p.reduce((s, q) => s + C.toBA(q)[i], 0) / p.length);
    if (!insideHull(c)) return;
    C.addFace(L, { p, n: r.map(k => g.n[k].map(v => -v)), uv: r.map(k => g.uv[k]) }, INTERIOR_PAINT.tex, INTERIOR_PAINT.mat, sels);
    n++;
  };
  for (const o of hull.filter(o => o.lod === '01' && /^(Chassis|BaseArmor)$/.test(o.mesh) && !wheelOf(o.bone)))
    for (const f of o.faces) if (!(o.mesh === 'Chassis' && isLid(f))) flip(f, ['interior']);
  for (const o of turret.filter(o => o.lod === '01' && o.bone === 'turret_0'))
    for (const f of o.faces) if (!/Glass/i.test(f.mtl)) flip(f, ['otocvez', 'interior']);
  return n;
}
function flashes(L) {
  C.addProxy(L, P_FLASH + '1', COAX, ['zasleh_coax'], [-1, 0, 0]);
  C.addProxy(L, P_FLASH + '2', CG.muzzle, ['zasleh_cmdr'], [-1, 0, 0]);
}

const out = [];
const NOAC = ['autocenter', '0'];
for (const [res, balod] of [[1, '01'], [2, '02'], [3, '03']]) {
  const L = C.lod(res, [NOAC, ['lodnoshadow', '1']]);
  addVehicle(L, balod);
  if (res === 1) {                                     // отсек водителя виден в открытый люк
    addInterior(L, 'View Cargo', f => f.p[0][2] < -0.95);
    addShell(L, p => p[0][2] < -0.95);
  }
  crewProxies(L);
  if (res < 3) flashes(L);
  out.push(C.finish(L));
}
for (const [name, res] of [['View Gunner', 1000], ['View Pilot', 1100], ['View Cargo', 1200]]) {
  const L = C.lod(res, [NOAC, ['lodnoshadow', '1']]);
  addVehicle(L, '01');
  // View Gunner RHS — салон стрелка CROWS; наводчику MGS нужен весь отсек, как в View Cargo
  const stat = addInterior(L, name === 'View Gunner' ? 'View Cargo' : name);
  const shell = addShell(L);
  I.racks(L, name === 'View Pilot' ? 8 : 12);
  console.log(name, 'салон', JSON.stringify(stat), 'изнанка', shell);
  crewProxies(L); flashes(L);
  out.push(C.finish(L));
}
{ const L = C.lod(11000, [NOAC]); addVehicle(L, '02', { shadow: true }); out.push(C.finish(L)); }

// ---------- служебные LOD'ы RHS: убрать CROWS и лишние люки, опустить заднюю крышу, добавить своё ----------
function rhsBase(name, drop) {
  const S = rhsLod(name);
  const del = new Uint8Array(S.faces.length), sels = E.selections(S);
  const comps = sels.filter(s => /^component\d+$/i.test(s.name));
  for (const s of sels) if (drop && drop.test(s.name)) for (const f of s.faces) del[f] = 1;
  for (const c of comps) if (c.faces.some(f => del[f])) for (const f of c.faces) del[f] = 1;   // тело убирается целиком
  // E.copyLod выбрасывает точки без граней, а в Memory / LandContact / HitPoints почти все точки такие
  const L = { ...S, points: Float32Array.from(S.points), pflags: Uint32Array.from(S.pflags), normals: Float32Array.from(S.normals),
    faces: S.faces.map(f => ({ ...f, v: f.v.map(v => v.slice()) })), tags: S.tags.map(t => ({ ...t, data: Buffer.from(t.data) })) };
  const used = new Uint8Array(L.points.length / 3), gone = new Uint8Array(L.points.length / 3);
  S.faces.forEach((f, i) => { for (let k = 0; k < f.n; k++) (del[i] ? gone : used)[f.v[k][0]] = 1; });
  E.deleteInLod(L, del, gone.map((g, i) => g && !used[i] ? 1 : 0));
  L.tags = L.tags.filter(t => t.name.startsWith('#') || t.data.some(b => b));
  for (let i = 0; i < L.points.length / 3; i++) L.points.set(squashModel(E.pt(L, i)), i * 3);
  return L;
}
// точки без граней (Memory, HitPoints): убрать выделения по имени вместе с их точками
function dropPoints(L, re) {
  const nP = L.points.length / 3, del = new Uint8Array(nP), keep = new Uint8Array(nP);
  for (const s of E.selections(L)) for (const p of s.pts) (re.test(s.name) ? del : keep)[p] = 1;
  for (let i = 0; i < nP; i++) if (keep[i]) del[i] = 0;
  E.deleteInLod(L, new Uint8Array(L.faces.length), del);
  L.tags = L.tags.filter(t => t.name.startsWith('#') || !re.test(t.name));
}
// добавить к копии RHS геометрию, собранную построителем
function extend(L, build) {
  const B = C.lod(L.res); build(B);
  const faces = B.F.map((f, i) => ({
    v: f.fv.map(v => v[0]), n: f.fv.map(v => B.N.slice(v[1] * 3, v[1] * 3 + 3)), uv: f.fv.map(v => [v[2], v[3]]),
    tex: f.tex, mat: f.mat, sels: [...B.sel].filter(([, s]) => s.faces.has(i)).map(([n]) => n),
  }));
  const points = Array.from({ length: B.P.length / 3 }, (_, i) => B.P.slice(i * 3, i * 3 + 3));
  const pointSels = Object.fromEntries([...B.sel].map(([n, s]) => [n, [...s.pts]]));
  E.appendGeometry(L, { points, faces, pointSels });
  return L;
}

// тела башни: [имя, мин, макс, кость, выделение урона, материал пробития]
const BODIES = [
  ['ring', [-0.85, 1.88, 0.07], [0.85, 2.07, 1.70], 'otocvez', 'hit_turret', 'metal_plate'],
  ['mount', [-0.62, 2.22, -0.30], [0.62, 3.02, 2.70], 'otochlaven', 'hit_gun', 'metal_plate'],
  ['barrel', [-0.085, 2.36, -3.90], [0.085, 2.53, -0.30], 'otochlaven', 'hit_gun', 'metal'],
  ['cmg', [CG.muzzle[0] - 0.07, 2.37, CG.muzzle[2]], [CG.muzzle[0] + 0.07, 2.57, CG.grips[2]], 'cmdr_gun', 'hit_cmdr_gun', 'metal'],
];
const turretBodies = (B, { fire = false, only } = {}) => BODIES.filter(b => !only || only.includes(b[0])).forEach(([, min, max, bone, hit, pen], i) =>
  C.addBox(B, min, max, '', fire ? PEN + pen + '.rvmat' : '', [`component${900 + i}`, bone, ...(fire ? [hit] : [])]));

const CROWS = /^(otocvez|otochlaven|maingun|magazine|crows_rhs|hit_gun|hit_turret|hit_lrf|hit_optic_crows.*|hit_optic_comperiscope.*|hatch_commander)$/i;
const special = [];
{ const L = rhsBase('Geometry', CROWS); E.setProps(L, { autocenter: 0, buoyancy: 1, sbsource: 'explicit', prefershadowvolume: 0, forcenotalpha: 1 });
  extend(L, B => turretBodies(B));
  // вместе с телами CROWS уходит их масса (18,1 т -> 14,9 т); у M1128 около 18,7 т — распределение корпуса сохраняется
  const mass = L.tags.find(t => t.name === '#Mass#').data;
  let total = 0; for (let o = 0; o < mass.length; o += 4) total += mass.readFloatLE(o);
  for (let o = 0; o < mass.length; o += 4) mass.writeFloatLE(mass.readFloatLE(o) * 18700 / total, o);
  console.log('масса Geometry %d -> 18700 кг', Math.round(total));
  special.push(L); }
{ const L = rhsBase('Geometry PhysX', CROWS); extend(L, B => turretBodies(B, { only: ['ring', 'mount'] })); special.push(L); }
{ const L = rhsBase('Memory');
  dropPoints(L, /^(otocvez|otochlaven|osaveze|osahlavne|usti hlavne|konec hlavne|nabojnice.*|ammo_belt_axis|recoil_axis|feedtray_cover_axis|view_crows.*|view_comperiscope.*|smoke\d.*|dep3d.*|cargoseat.*|gnrstick.*|hatch_commander_axis|hatch_driver_axis)$/i);
  extend(L, B => {
    const P = (p, ...names) => C.addPoint(B, p, names);
    const add = (p, d) => p.map((v, k) => v + d[k]);
    P(TURRET, 'osaveze'); P(add(TURRET, [0, 0.6, 0]), 'osaveze');
    for (const d of [-0.1, 0.1]) { P(add(GUN_PIVOT, [d, 0, 0]), 'osahlavne', 'otochlaven'); P(add(CG.pivot, [d, 0, 0]), 'cmdr_gun_axis'); }
    P(MUZZLE, 'usti hlavne', 'otochlaven'); P(add(MUZZLE, [0, 0, 3.4]), 'konec hlavne', 'otochlaven');
    P([0.0, 2.30, 0.9], 'nabojnicestart', 'otochlaven'); P([-0.4, 2.25, 0.9], 'nabojniceend', 'otochlaven');
    P(COAX, 'usti hlavne2', 'otochlaven'); P(add(COAX, [0, 0, 0.9]), 'konec hlavne2', 'otochlaven');
    P(add(COAX, [0.03, -0.03, 0.75]), 'nabojnicestart2', 'otochlaven'); P(add(COAX, [0.25, -0.08, 0.75]), 'nabojniceend2', 'otochlaven');
    P([0.30, 2.87, 0.10], 'gunnerview', 'otochlaven');
    P([0.30, 2.87, -0.90], 'gunnerview_dir', 'otochlaven');           // камера экрана наводчика (RenderTargets)
    P(add(MUZZLE, [0, 0, 3.4]), 'osahlavne_recoil'); P(add(MUZZLE, [0, 0, 3.7]), 'osahlavne_recoil');      // откат 0,3 м назад
    // люк командира и крышный пулемёт
    P(CUPOLA, 'cmdr_turret_axis'); P(add(CUPOLA, [0, 0.6, 0]), 'cmdr_turret_axis');
    P(CG.muzzle, 'usti_cmdr', 'cmdr_gun'); P(add(CG.muzzle, [0, 0, 0.9]), 'konec_cmdr', 'cmdr_gun');
    P(add(CG.grips, [0, 0.17, 0.2]), 'cmdr_view', 'cmdr_gun');
    P(add(CG.pivot, [-0.07, -0.03, 0.2]), 'nabojnicestart_cmdr', 'cmdr_gun'); P(add(CG.pivot, [-0.3, -0.1, 0.2]), 'nabojniceend_cmdr', 'cmdr_gun');
    P([-0.67, 2.78, 0.45], 'cmdr_optic', 'cmdr_turret');
    for (const [p, n] of [[COAX, 'zasleh_coax'], [CG.muzzle, 'zasleh_cmdr']]) { P(p, n + '_axis', n); P(add(p, [0, 0, -0.1]), n + '_axis', n); }
    // дымовые гранатомёты: две группы по бокам маски орудия, 8 стволов в каждой
    for (let i = 0; i < 16; i++) {
      const s = i % 2 ? -1 : 1, col = Math.floor(i / 2) % 4, row = Math.floor(i / 8);
      const p = [s * (0.30 + 0.035 * col), 2.46 + 0.05 * row, -0.45];
      P(p, 'smoke' + (i + 1), 'otocvez'); P(add(p, [s * (0.03 + 0.022 * col), 0.035, -0.08]), 'smoke' + (i + 1) + '_dir', 'otocvez');
    }
    // крышка люка водителя: петля у заднего края, порядок точек как у RHS (сначала +X)
    P([0.89, 1.93, -1.635], 'hatch_driver_axis'); P([0.15, 1.93, -1.635], 'hatch_driver_axis');
    P([1.60, 0.02, 0.86], 'pos gunner l'); P([1.40, 0.02, 0.86], 'pos gunner l dir');
  });
  special.push(L); }
special.push(rhsBase('LandContact'));
{ const L = rhsBase('HitPoints'); dropPoints(L, CROWS);
  extend(L, B => {
    const cloud = (names, min, max, n) => { for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++)
      C.addPoint(B, [0, 1, 2].map((a, q) => min[a] + (max[a] - min[a]) * ([i, j, k][q] + 0.5) / n[q]), names); };
    cloud(['hit_turret', 'otocvez'], [-0.8, 1.9, 0.15], [0.8, 2.05, 1.6], [3, 1, 3]);
    cloud(['hit_gun', 'otochlaven'], [-0.15, 2.38, -2.5], [0.15, 2.60, 0.2], [2, 2, 5]);
    cloud(['hit_cmdr_turret', 'cmdr_turret'], [-0.92, 2.10, 0.62], [-0.45, 2.22, 1.10], [2, 1, 2]);
    cloud(['hit_cmdr_gun', 'cmdr_gun'], [CG.muzzle[0] - 0.05, 2.40, CG.muzzle[2] + 0.1], [CG.muzzle[0] + 0.05, 2.52, CG.grips[2] - 0.1], [1, 2, 4]);
  });
  special.push(L); }
{ const L = rhsBase('View Pilot Geometry'); special.push(L); }
special.push(rhsBase('View Cargo Geometry'), rhsBase('View Gunner Geometry'));
{ // View Geometry: у модели RHS его нет — тела корпуса и башни из Geometry
  const L = E.copyLod(special[0], () => true); L.res = 6e15; L.tags = L.tags.filter(t => t.name !== '#Mass#'); E.setProps(L, { autocenter: 0 }); special.push(L); }
{ const L = rhsBase('Fire Geometry', new RegExp(CROWS.source + '|^proxy:', 'i'));
  L.tags = L.tags.filter(t => t.name.startsWith('#') || !/^(proxy:|cargoseat)/i.test(t.name));
  extend(L, B => { turretBodies(B, { fire: true }); crewProxies(B); });
  special.push(L); }
for (const L of special) if (!E.props(L).some(p => p[0] === 'autocenter')) E.setProps(L, { ...Object.fromEntries(E.props(L)), autocenter: 0 });

const order = [...out, ...special].sort((a, b) => a.res - b.res);
E.write({ version: 257, lods: order, tail: null }, OUT);
for (const L of order) console.log('%s: points %d, faces %d, selections %d', E.lodName(L.res), L.points.length / 3, L.faces.length,
  L.tags.filter(t => !t.name.startsWith('#')).length);
console.log('крышка люка водителя, граней по LOD:', JSON.stringify(count));
console.log('прокси', JSON.stringify(PROXY));
console.log('written', OUT, (fs.statSync(OUT).size / 1048576).toFixed(1) + ' MB');
