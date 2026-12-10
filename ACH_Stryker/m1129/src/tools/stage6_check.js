// Этап 6: сверка декомпиляции ODOL после Binarize с нашим MLOD и прогон анимаций model.cfg по точкам ODOL.
// node src/tools/stage6_check.js <tmp> <наш MLOD> <MLOD из ODOL (Dep3d; рядом model.cfg)>
// Пишет src/renders/stage6/check.json и OBJ положений для рендеров в <tmp>/s6/poses.
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../../_kit/lib/mlod.js');
const P = require('../models/mortar/pivots.json');
const TURRET = require('./turret_home.js');
const CREW = require('../models/crew/crew.json').roles;

const [W, OURS, ODOL] = process.argv.slice(2);
if (!ODOL) throw new Error('node stage6_check.js <tmp> <наш.p3d> <dep.p3d>');
const SRC = path.join(__dirname, '..');
const ours = M.read(OURS), odol = M.read(ODOL);
const report = {};
const low = (s) => s.toLowerCase();
const lod = (m, n) => m.lods.find(l => l.name === n);
const sub = (a, b) => a.map((v, k) => v - b[k]), add = (a, b) => a.map((v, k) => v + b[k]), dot = (a, b) => a.reduce((s, v, k) => s + v * b[k], 0);
const len = (a) => Math.hypot(...a), dist = (a, b) => len(sub(a, b)), norm = (a) => a.map(v => v / (len(a) || 1));
const sels = (L) => new Map(M.selections(L).map(s => [low(s.name), s]));
const round = (v, n = 3) => +v.toFixed(n);

// ---------- LOD'ы ----------
report.lods = ours.lods.map(L => {
  const D = lod(odol, L.name);
  const tris = (l) => l.faces.reduce((s, f) => s + f.n - 2, 0);
  return { lod: L.name, 'граней MLOD': L.faces.length, 'граней ODOL': D ? D.faces.length : 'нет LOD', 'треугольников': D ? tris(D) : 0 };
});

// ---------- точки Memory и HitPoints: те же имена, те же места, тот же порядок ----------
function cloud(name) {
  const A = lod(ours, name), B = lod(odol, name), a = sels(A), b = sels(B);
  const lost = [], moved = [];
  let n = 0, worst = 0;
  for (const [k, s] of a) {
    const t = b.get(k);
    if (!t || t.pts.length !== s.pts.length) { if (s.pts.length) lost.push(`${k}: ${s.pts.length} -> ${t ? t.pts.length : 0}`); continue; }
    s.pts.forEach((i, j) => {
      const d = dist(M.pt(A, i), M.pt(B, t.pts[j]));
      n++; worst = Math.max(worst, d);
      if (d > 0.002) moved.push(`${k}[${j}] ${round(d)} м`);
    });
  }
  return { 'точек сверено': n, 'наибольшее расхождение, мм': round(worst * 1000, 2), пропали: lost, сдвинуты: moved.slice(0, 20) };
}
report.memory = cloud('Memory');
report.hitpoints = cloud('HitPoints');

// ---------- прокси: место и повороты ----------
function proxies(L) {
  const res = new Map();
  for (const s of M.selections(L)) {
    if (!/^proxy:/i.test(s.name)) continue;
    const p = M.pt.bind(null, L), v = L.faces[s.faces[0]].v.slice(0, 3).map(c => p(c[0]));
    let o = 0, best = 1e9;
    for (let i = 0; i < 3; i++) { const q = v.filter((_, j) => j !== i).reduce((t, x) => t + dist(x, v[i]) ** 2, 0); if (q < best) { best = q; o = i; } }
    const [a, b] = v.filter((_, j) => j !== o).sort((x, y) => dist(x, v[o]) - dist(y, v[o]));
    res.set(low(s.name), { at: v[o], edge: norm(sub(a, v[o])), up: norm(sub(b, v[o])), pts: s.pts });
  }
  return res;
}
const visibleAndFire = ['res 1', 'res 2', 'res 3', 'View Gunner', 'View Pilot', 'View Cargo', 'Fire Geometry'];
report.proxies = {};
const bad = [];
for (const n of visibleAndFire) {
  const a = proxies(lod(ours, n)), b = proxies(lod(odol, n));
  report.proxies[n] = `${b.size} из ${a.size}`;
  for (const [k, x] of a) {
    const y = b.get(k);
    if (!y) { bad.push(`${n}: нет ${k}`); continue; }
    const d = dist(x.at, y.at), turn = Math.acos(Math.min(1, dot(x.edge, y.edge))) * 180 / Math.PI, tilt = Math.acos(Math.min(1, dot(x.up, y.up))) * 180 / Math.PI;
    if (d > 0.003 || turn > 0.5 || tilt > 0.5) bad.push(`${n}: ${k} сдвиг ${round(d)} м, поворот ${round(turn, 2)}°, наклон ${round(tilt, 2)}°`);
  }
}
report.proxies.расхождения = bad;
// против crew.json: курс лица = противоположно короткому катету
const PROXY = { gunner: 'proxy:gunner.001', commander: 'proxy:gunner.002', cargo5: 'proxy:cargo01.001', loader: 'proxy:cargo01.002', driver: 'proxy:driver.001' };
report.crew = {};
const vis = proxies(lod(odol, 'res 1')), vs1 = sels(lod(odol, 'res 1'));
for (const [role, name] of Object.entries(PROXY)) {
  let x = vis.get(name);
  const c = CREW[role], want = [c.proxy[0], c.proxy[1], -c.proxy[2]];
  const bones = [...vs1].filter(([k, s]) => /^(otocvez|mg_turret|cargoseat_1)$/.test(k) && x.pts.every(i => s.pts.includes(i))).map(([k]) => k);
  // crew.json - в походном положении круга; в модели круг в покое развёрнут (turret_home.js)
  if (bones.includes('otocvez')) x = { ...x, at: TURRET.point(x.at), edge: [-x.edge[0], x.edge[1], -x.edge[2]] };
  const yaw = Math.atan2(-x.edge[0], x.edge[2]) * 180 / Math.PI;
  report.crew[role] = { прокси: name.slice(6), 'расхождение с crew.json, мм': round(dist(x.at, want) * 1000, 1), 'курс, °': round(yaw, 1), 'по crew.json, °': c.yaw, кость: bones.join(' ') || '—' };
}

// ---------- анимации из model.cfg декомпиляции ----------
function parseCfg(file) {
  const t = fs.readFileSync(file, 'utf8');
  const blocks = [...t.slice(0, t.indexOf('class CfgModels')).matchAll(/skeletonBones\[\]\s*=\s*\{([\s\S]*?)\};/g)]
    .map(m => [...m[1].matchAll(/"([^"]*)",\s*"([^"]*)"/g)]).sort((x, y) => y.length - x.length);
  const pairs = blocks[0];
  const parent = new Map(pairs.map(m => [low(m[1]), low(m[2])]));
  const anims = [];
  const body = t.slice(t.indexOf('class Animations'));
  for (const m of body.matchAll(/class (\w+)[^{;]*\{([^{}]*)\}/g)) {
    const a = { name: m[1] };
    for (const p of m[2].matchAll(/(\w+)\s*=\s*"?([^";\r\n]*)"?;/g)) a[low(p[1])] = isNaN(+p[2]) ? p[2] : +p[2];
    if (a.type) anims.push(a);
  }
  return { parent, anims };
}
const cfg = parseCfg(path.join(path.dirname(ODOL), 'model.cfg'));
const mine = parseCfg(path.join(__dirname, '..', 'models', 'model.cfg'));
const diffs = [];
const byName = new Map(cfg.anims.map(a => [low(a.name), a]));
for (const a of mine.anims) {
  const b = byName.get(low(a.name));
  if (!b) { diffs.push(a.name + ': нет в ODOL'); continue; }
  for (const k of ['type', 'source', 'selection']) if (low(String(a[k] || '')) !== low(String(b[k] || ''))) diffs.push(`${a.name}.${k}: ${a[k]} -> ${b[k]}`);
  for (const k of ['angle0', 'angle1', 'offset0', 'offset1', 'hidevalue', 'unhidevalue']) if (a[k] !== undefined && Math.abs(a[k] - (b[k] === undefined ? 1e9 : b[k])) > 1e-4) diffs.push(`${a.name}.${k}: ${a[k]} -> ${b[k]}`);
}
report.animations = { 'в MLOD': mine.anims.length, 'в ODOL': cfg.anims.length, 'костей в ODOL': cfg.parent.size, расхождения: diffs.slice(0, 30), 'всего расхождений': diffs.length };

// ---------- прогон: матрицы костей ----------
const I = () => ({ r: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: [0, 0, 0] });
const mv = (r, v) => r.map(row => dot(row, v));
const apply = (m, p) => add(mv(m.r, p), m.t);
const compose = (a, b) => ({ r: a.r.map(row => [0, 1, 2].map(j => row[0] * b.r[0][j] + row[1] * b.r[1][j] + row[2] * b.r[2][j])), t: apply(a, b.t) });
function rot(axis, centre, ang) {
  const [x, y, z] = norm(axis), c = Math.cos(ang), s = Math.sin(ang), C = 1 - c;
  const r = [[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]];
  return { r, t: sub(centre, mv(r, centre)) };
}
const MEM = lod(odol, 'Memory'), memSel = sels(MEM);
const axisPts = (n) => { const s = memSel.get(low(n)); if (!s) throw new Error('нет оси ' + n); return s.pts.map(i => M.pt(MEM, i)); };
// положения задаются от походного: mainturret 0 здесь = источник mainTurret 180°
function pose(from) {
  const state = { ...from, mainturret: Math.PI + (from.mainturret || 0) };
  const own = new Map(), hidden = new Set();
  for (const a of cfg.anims) {
    const src = low(String(a.source));
    if (!(src in state) && low(a.type) !== 'hide') continue;
    const bone = low(a.selection), v = state[src] || 0;     // не заданный источник у скрытий считается нулём (повреждений нет)
    if (low(a.type) === 'hide') {
      if (v >= (a.hidevalue || 0) - 1e-9 && !(a.unhidevalue !== undefined && v >= a.unhidevalue - 1e-9)) hidden.add(bone);
      continue;
    }
    const t = Math.min(1, Math.max(0, (v - a.minvalue) / (a.maxvalue - a.minvalue)));
    const q = axisPts(a.axis), type = low(a.type);
    let m;
    if (type === 'translation') m = { r: I().r, t: sub(q[1], q[0]).map(x => x * (a.offset0 + t * (a.offset1 - a.offset0))) };
    else {
      const ang = a.angle0 + t * (a.angle1 - a.angle0);
      const ax = type === 'rotation' ? sub(q[1], q[0]) : type === 'rotationx' ? [1, 0, 0] : type === 'rotationy' ? [0, 1, 0] : [0, 0, 1];
      m = rot(ax, q[0], ang);
    }
    own.set(bone, compose(own.get(bone) || I(), m));
  }
  const world = new Map();
  const get = (b) => {
    if (!b) return I();
    if (!world.has(b)) world.set(b, compose(get(cfg.parent.get(b)), own.get(b) || I()));
    return world.get(b);
  };
  const isHidden = (b) => { for (let x = b; x; x = cfg.parent.get(x)) if (hidden.has(x)) return true; return false; };
  return { get, isHidden };
}
const depth = (b) => { let n = 0; for (let x = cfg.parent.get(b); x; x = cfg.parent.get(x)) n++; return n; };
function boneOfPoints(L) {
  const res = new Array(L.points.length / 3).fill('');
  const list = M.selections(L).filter(s => cfg.parent.has(low(s.name))).sort((a, b) => depth(low(a.name)) - depth(low(b.name)));
  for (const s of list) for (const i of s.pts) res[i] = low(s.name);
  return res;
}
const RAD = Math.PI / 180, REST = P.rest.elevation;
const centre = (n) => { const q = axisPts(n); return q[0].map((v, k) => (v + q[q.length - 1][k]) / 2); };

// качание ствола и опора: низ и верх опоры должны смотреть друг на друга, дульный срез — быть на заданном возвышении
const LOWpt = centre('mortar_strut_low_axis'), UPpt = centre('mortar_strut_up_axis');
const muzzle = axisPts('usti hlavne')[0], breech = axisPts('konec hlavne')[0];
report.mortar = [];
for (const el of [47, 55, 64, 72, 79, 85]) {
  const s = pose({ maingun: (el - REST) * RAD, ach_m1129_hatches: 1 });
  const mz = apply(s.get('otochlaven'), muzzle), br = apply(s.get('otochlaven'), breech), d = sub(mz, br);
  const up = apply(s.get('otochlaven'), UPpt), line = norm(sub(up, apply(s.get('otocvez'), LOWpt)));
  const lowDir = norm(mv(s.get('strut_low').r, norm(sub(UPpt, LOWpt)))), upDir = norm(mv(s.get('strut_up').r, norm(sub(UPpt, LOWpt))));
  const ang = (a, b) => Math.acos(Math.min(1, dot(a, b))) / RAD;
  report.mortar.push({
    'возвышение, °': el, 'ствол по точкам, °': round(Math.atan2(d[1], d[2]) / RAD, 2),
    'опора: низ против линии, °': round(ang(lowDir, line), 3), 'верх против линии, °': round(ang(upDir, line), 3),
    'ось штока от верхней оси, мм': round(dist(apply(s.get('strut_up'), UPpt), up) * 1000, 2),
  });
}
// то, что считает ACE: угол между носом машины и стволом в покое модели (круг 0) плюс пределы из конфига (-17 / +21)
{
  const d = norm(sub(muzzle, breech)), neutral = Math.acos(dot(d, [0, 0, -1])) / RAD;
  report.ace = { 'ствол в покое модели от носа, °': round(neutral, 2), 'таблица ACE, возвышение': [round(neutral - 17, 1), round(neutral + 21, 1)] };
}
// откат
{
  const s = pose({ recoil_source: 1, ach_m1129_hatches: 1 }), p = apply(s.get('recoil'), muzzle), p0 = apply(s.get('otochlaven'), muzzle), d = sub(p, p0);
  report.recoil = { 'ход, мм': round(len(d) * 1000, 1), 'вдоль ствола назад': round(dot(norm(d), norm(sub(apply(s.get('otochlaven'), breech), p0))), 4) };
}
// створки: кромка у середины крыши должна уйти вверх и наружу
report.hatches = {};
for (const side of ['l', 'r']) {
  const edge = [side === 'l' ? 0.01 : -0.01, 2.146, 2.0];
  const s = pose({ ach_m1129_hatches: 1 }), q = apply(s.get('mortar_hatch_' + side), edge);
  report.hatches[side === 'l' ? 'левая' : 'правая'] = { 'свободная кромка раскрыта x, y': [round(q[0], 2), round(q[1], 2)], 'было': [edge[0], round(edge[1], 2)] };
}
// видимость боевого миномёта и походной копии
report.visibility = {};
for (const [label, h] of [['закрыты (0)', 0], ['в ходу (0,5)', 0.5], ['раскрыты (1)', 1]]) {
  const s = pose({ ach_m1129_hatches: h });
  report.visibility[label] = Object.fromEntries(['mortar_turn', 'mortar_gun', 'recoil', 'strut_low', 'strut_up', 'mortar_stowed', 'otocvez', 'mg_turret'].map(b => [b, s.isHidden(b) ? 'скрыт' : 'виден']));
}
// кости: в каждом видимом LOD и в Fire Geometry — сколько точек
report.bones = {};
for (const n of [...visibleAndFire, 'Shadow 10000']) {
  const b = boneOfPoints(lod(odol, n)), c = {};
  for (const x of b) if (/^(otocvez|otochlaven|recoil|mortar_|strut_|mg_|zasleh_mg|cargoseat_1)/.test(x)) c[x] = (c[x] || 0) + 1;
  report.bones[n] = c;
}

// пятый номер: при раскрытии левого переднего люка анимация RHS cargoseat_1_rot поворачивает и переносит его прокси
{
  const L = lod(odol, 'res 1'), x = proxies(L).get('proxy:cargo01.001');
  report.fifth = {};
  for (const [label, h] of [['люк закрыт', 0], ['люк открыт', 1]]) {
    const m = pose({ hatch_front: h }).get('cargoseat_1'), at = apply(m, x.at), e = mv(m.r, x.edge);
    report.fifth[label] = { 'прокси (замеры x, y, z)': [round(at[0]), round(at[1]), round(-at[2])], 'курс лица от носа, °': round(Math.atan2(-e[0], e[2]) * 180 / Math.PI, 1) };
  }
}

// ---------- положения для рендеров ----------
const OUT = path.join(W, 's6', 'poses');
fs.mkdirSync(OUT, { recursive: true });
const kind = (f) => {
  const t = low(f.tex), mat = low(f.mat);
  if (/ach_m1129/.test(t + mat)) return /rounds/.test(mat) ? 'rounds' : 'own';
  if (/m240/.test(t)) return 'gun';
  if (/glass|_ca\.paa|color\(/.test(t)) return 'glass';
  if (/penetration/.test(mat)) return 'armour';
  if (/wheel/.test(t)) return 'wheel';
  return t ? 'rhs' : 'plain';
};
function exportObj(file, lodName, state, { pick } = {}) {
  const L = lod(odol, lodName), s = pose(state), bone = boneOfPoints(L);
  const proxy = new Set(M.selections(L).filter(x => /^proxy:/i.test(x.name)).flatMap(x => x.faces));
  const fire = pick ? new Set(M.selections(L).filter(x => pick.test(x.name)).flatMap(x => x.pts)) : null;
  const out = [];
  for (let i = 0; i < L.points.length / 3; i++) { const p = apply(s.get(bone[i]), M.pt(L, i)); out.push(`v ${p[0].toFixed(4)} ${p[1].toFixed(4)} ${(-p[2]).toFixed(4)}`); }
  const groups = new Map();
  L.faces.forEach((f, i) => {
    const v = f.v.slice(0, f.n).map(c => c[0]);
    if (proxy.has(i) || v.some(j => s.isHidden(bone[j]))) return;
    const g = fire && v.every(j => fire.has(j)) ? 'new' : kind(f);
    (groups.get(g) || groups.set(g, []).get(g)).push(v);
  });
  for (const [g, faces] of groups) { out.push('o ' + g); for (const v of faces) out.push('f ' + v.map(j => j + 1).join(' ')); }
  fs.writeFileSync(path.join(OUT, file + '.obj'), out.join('\n') + '\n');
}
const OPENED = { ach_m1129_hatches: 1, hatch_commander: 1, hatch_front: 0 };
const states = {
  open64: OPENED,
  open85: { ...OPENED, maingun: 21 * RAD, mainturret: 135 * RAD, mg_turret: 40 * RAD, mg_gun: 15 * RAD },
  open47: { ...OPENED, maingun: -17 * RAD, mainturret: -90 * RAD, mg_turret: -80 * RAD },
  closed: { ach_m1129_hatches: 0 },
  half: { ach_m1129_hatches: 0.5 },
};
for (const [n, st] of Object.entries(states)) exportObj(n, 'res 1', st);
for (const n of ['res 2', 'res 3']) { exportObj(n.replace(' ', ''), n, OPENED); }
exportObj('pilot', 'View Pilot', OPENED);
exportObj('shadow', 'Shadow 10000', OPENED);
exportObj('fire', 'Fire Geometry', OPENED, { pick: /^(hit_turret|hit_gun|hit_cmdr_gun|hit_cmdr_turret|mortar_hatch_[lr])$/i });

fs.mkdirSync(path.join(SRC, 'renders', 'stage6'), { recursive: true });
fs.writeFileSync(path.join(SRC, 'renders', 'stage6', 'check.json'), JSON.stringify(report, null, 1));
console.log(JSON.stringify(report, null, 1));
