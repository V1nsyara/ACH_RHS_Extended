// Этап 3: раскладывание для движка — точки осей в Memory и свой model.cfg Hawkeye.
// node deploy_cfg.js <орудие.p3d от gun_build.js> <model.cfg rhsusf_m1152 (Dep3d)> <выход ACH_HMMWV_Hawkeye.p3d>
//                    [axes.json] [выход model.cfg]
// Кости, фазы, оси и таблицы — из models/axes.json. Из RHS берутся кости, секции и анимации корпуса;
// анимации снятых на этапе 1 деталей убираются. С этапа 6 здесь и орудие: возвышение, откат, вспышка, прицел, цилиндры.
// Расчёт (A.crew, этап 5): у прокси две кости — crew_<кто>_path едет по ломаной, crew_<кто> на ней поворачивается;
// Ход прокси ведёт свой источник ach_crew_<кто> (0 — скамья, 1 — площадка): окно хода раскладывания из axes.json
// растянуто на 0…1. Значение ставит fn_hkWatch, поэтому боец может сесть на скамью и при разложенном орудии.
// И пустые анимации люков hatchGunner / hatchLoader: без них движок не ведёт позы «внутри / снаружи».
// Рядом с p3d пишется <имя>.memory.json — точки всех своих осей, прочитанные обратно из файла.
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const C = require('./common.js');

const [IN, RHS, OUT, AXES = path.join(__dirname, '../models/axes.json'), CFG = path.join(__dirname, '../models/model.cfg')] = process.argv.slice(2);
if (!OUT) throw new Error('node deploy_cfg.js <орудие.p3d> <rhs model.cfg> <выход.p3d> [axes.json] [model.cfg]');
const CLASS = 'ACH_HMMWV_Hawkeye', SKELETON = CLASS + '_Skeleton', SOURCE = 'ach_deploy';
const A = JSON.parse(fs.readFileSync(AXES, 'utf8'));
const text = fs.readFileSync(RHS, 'utf8').replace(/\r\n/g, '\n');

// ---------- разбор model.cfg донора ----------
function matchBrace(s, open) {
  let d = 0;
  for (let i = open; i < s.length; i++) { if (s[i] === '{') d++; else if (s[i] === '}' && --d === 0) return i; }
  throw new Error('нет закрывающей скобки');
}
function list(name) {                                          // строки первого непустого массива name[] = {...}
  const all = [...text.matchAll(new RegExp(name + '\\[\\] =\\s*\\{([^}]*)\\}', 'g'))].map(m => [...m[1].matchAll(/"([^"]*)"/g)].map(q => q[1]));
  const found = all.find(a => a.length);
  if (!found) throw new Error('нет ' + name);
  return found;
}
const boneList = list('skeletonBones');
const skeleton = [];
for (let i = 0; i + 1 < boneList.length; i += 2) skeleton.push([boneList[i], boneList[i + 1]]);
// и свои выделения краски этапа 4: без sections смена текстуры (hiddenSelections) не работает
const sections = [...list('sections'), 'camo_hk', 'camo_hk_gun', 'camo_hk_ammo'];
const at = text.indexOf('class Animations');
const body = text.slice(text.indexOf('{', at) + 1, matchBrace(text, text.indexOf('{', at)));
const anims = [];
for (let re = /class (\w+)\s*\{/g, m; (m = re.exec(body));) {
  const close = matchBrace(body, m.index + m[0].length - 1);
  const props = [...body.slice(m.index + m[0].length, close).matchAll(/(\w+)\s*=\s*([^;]+);/g)].map(q => [q[1], q[2].trim()]);
  anims.push({ name: m[1], props: Object.fromEntries(props) });
  re.lastIndex = close + 1;
}
const str = (v) => (v || '').replace(/^"|"$/g, '');
const isd = (text.match(new RegExp('class \\w+_skeleton: Default\\s*\\{\\s*isDiscrete = (\\d)')) || [])[1] || '0';

// ---------- свои кости ----------
const own = Object.entries(A.deploy).map(([name, b]) => ({ ...b, name, parent: b.parent || '' }));
const rhsBones = new Set(skeleton.map(([b]) => b.toLowerCase()));
for (const b of own) if (rhsBones.has(b.name.toLowerCase())) throw new Error('кость уже есть у RHS: ' + b.name);
const ordered = [];                                            // родитель раньше потомка
(function add(parent) { for (const b of own.filter(b => b.parent === parent)) { ordered.push(b); add(b.name); } })('');
if (ordered.length !== own.length) throw new Error('кости без родителя');

// ---------- точки осей в Memory ----------
// Движок поворачивает по правилу правой руки (в координатах MLOD) вокруг направления от первой точки ко второй.
// MLOD зеркален системе замеров по Z, поэтому угол «в замерах» (вокруг u) сохраняется при точках pivot -> pivot - u.
const model = M_.read(IN);
const mi = model.lods.findIndex(l => l.name === 'Memory');
const mem = G.fromLod(model.lods[mi]);
const res = model.lods.find(l => l.name === 'res 1');
const sels = M_.selections(res);
const centre = (name) => {                                     // середина детали в res 1 (для выдвижных осей)
  const s = sels.find(q => q.name === (name === 'gun_rest' ? 'gun_rest' : name));
  if (!s || !s.pts.length) return null;
  const p = s.pts.map(i => C.toG(M_.pt(res, i)));
  return [0, 1, 2].map(k => p.reduce((a, q) => a + q[k], 0) / p.length);
};
const unit = (v) => { const l = Math.hypot(...v); return v.map(x => x / l); };
const axisName = (b) => 'ach_' + b.name + '_axis';
for (const b of ordered) {
  let p0, p1;
  if (b.kind === 'rot') {
    const u = unit(b.axis);
    p0 = b.pivot; p1 = b.pivot.map((x, k) => x - u[k]);
  } else {                                                     // ось длиной 1 м: ход в model.cfg — в метрах
    const u = unit(b.shift);
    p0 = centre(b.name) || [0, 1, 0]; p1 = p0.map((x, k) => x + u[k]);
  }
  const name = axisName(b);
  if (mem.selNames.includes(name)) throw new Error('выделение уже есть: ' + name);
  mem.selNames.push(name);
  for (const p of [p0, p1]) G.addPoint(mem, C.toM(p), { [name]: 1 });
}
// расчёт: ось орудия и ходы прокси
const crew = Object.entries(A.crew).filter(([, c]) => c.bench).map(([who, c]) => ({ who, ...c }));
const crewBones = [], crewAxes = [];                       // [кость, родитель], [ось, точка, точка]
const vec = (a, b) => a.map((x, k) => x - b[k]);
{
  const g = A.gun[A.crew.parent];
  if (rhsBones.has(A.crew.parent)) throw new Error('кость уже есть у RHS: ' + A.crew.parent);
  crewBones.push([A.crew.parent, '']);
  crewAxes.push(['osaveze', g.pivot.map((x, k) => x + g.axis[k]), g.pivot]);      // направление — как у RHS M119
  for (const c of crew) {
    crewBones.push([`crew_${c.who}_path`, A.crew.parent], [`crew_${c.who}`, `crew_${c.who}_path`]);
    c.path.slice(1).forEach(([, p], i) => {
      const d = vec(p, c.path[i][1]), l = Math.hypot(...d);
      crewAxes.push([`ach_crew_${c.who}_path_${i + 1}_axis`, c.bench, c.bench.map((x, k) => x + d[k] / l)]);
    });
    crewAxes.push([`ach_crew_${c.who}_axis`, c.bench, vec(c.bench, [0, 1, 0])]);
  }
}
// орудие: возвышение, откат, вспышка, прицел и цилиндры подъёма (сами точки ствола и прицела — mlod_build.js, этап 6)
const TILT = A.gun.otochlaven.pivot, UP = [0, 1, 2].map(k => A.gun.recoil.shift[k] / Math.hypot(...A.gun.recoil.shift) * -1);
const gunBones = [['otochlaven', 'otocvez'], ['recoil', 'otochlaven'], ['muzzleflash', 'recoil'], ['gunnerview', 'otocvez'], ['cyl_body', 'otocvez'], ['cyl_rod', 'otochlaven']];
for (const [b] of gunBones) if (rhsBones.has(b)) throw new Error('кость уже есть у RHS: ' + b);
const gunAxes = [['osahlavne', [TILT[0] + 0.06, TILT[1], TILT[2]], [TILT[0] - 0.06, TILT[1], TILT[2]]],      // x убывает, как у RHS M119
  ['recoil_axis', TILT, TILT.map((x, k) => x + UP[k])],                                                        // вперёд по стволу, 1 м
  ...['cyl_body', 'cyl_rod'].map(b => [`ach_${b}_axis`, A.gun[b].pivot, vec(A.gun[b].pivot, A.gun[b].axis)])];
for (const [name, ...pts] of [...crewAxes, ...gunAxes]) {
  if (mem.selNames.includes(name)) throw new Error('выделение уже есть: ' + name);
  mem.selNames.push(name);
  for (const p of pts) G.addPoint(mem, C.toM(p), { [name]: 1 });
}
const before = model.lods[mi].points.length / 3;
model.lods[mi] = G.toLod(mem, () => true);
if (model.lods[mi].points.length / 3 !== before + 2 * (ordered.length + crewAxes.length + gunAxes.length)) throw new Error('точки Memory потерялись');
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write(model, OUT);

// ---------- анимации ----------
const q = (s) => '"' + s + '"';
const num = (x) => +x.toFixed(6);
const mine = [];
for (const b of ordered) {
  const full = b.kind === 'rot' ? b.angle : Math.hypot(...b.shift);
  const nodes = b.track || [[b.phase[0], 0], [b.phase[1], full]];
  let n = 0;
  for (let i = 0; i + 1 < nodes.length; i++) {                 // таблица — цепочкой анимаций одной кости, они складываются
    const [p0, v0] = nodes[i], [p1, v1] = nodes[i + 1], d = v1 - v0;
    if (Math.abs(d) < (b.kind === 'rot' ? 0.01 : 0.0002)) continue;
    const move = b.kind === 'rot' ? { angle0: 0, angle1: num(d * Math.PI / 180) } : { offset0: 0, offset1: num(d) };
    mine.push({ name: `ach_${b.name}${b.track ? '_' + (++n) : ''}`, props: {
      type: q(b.kind === 'rot' ? 'rotation' : 'translation'), source: q(SOURCE), selection: q(b.name), axis: q(axisName(b)),
      memory: 1, sourceAddress: q('clamp'), minValue: num(p0), maxValue: num(p1), ...move } });
  }
}

const anim = (name, type, source, selection, axis, extra) => mine.push({ name, props: { type: q(type), source: q(source), selection: q(selection), axis: q(axis), memory: 1, ...extra } });
const TURN = num(2 * Math.PI);
// Карта BFT: у RHS эти анимации на антеннах, а они сняты. Источник есть у машины, только пока на него ссылается анимация,
// иначе rhs_bft_update сыплет ошибками. Угол нулевой, кость любая живая.
for (const [name, source] of [['bft_map_scale', 'bft_map_scale'], ['bft_map_rotate', 'direction'], ['bft_map_move_x', 'bft_map_move_x'], ['bft_map_move_y', 'bft_map_move_y']])
  anim(name, 'rotationY', source, A.crew.parent, 'osaveze', { minValue: -TURN, maxValue: TURN, angle0: 0, angle1: 0 });
anim('MainTurret', 'rotationY', 'mainTurret', A.crew.parent, 'osaveze', { minValue: -TURN, maxValue: TURN, angle0: -TURN, angle1: TURN });
for (const c of crew) {
  const own = `ach_crew_${c.who}`, deck = (x) => num((x - c.turn[0]) / (c.turn[1] - c.turn[0]));
  c.path.slice(1).forEach(([phase, p], i) => {              // звенья ломаной — сдвиги одной кости, складываются
    const [from, p0] = c.path[i];
    anim(`ach_crew_${c.who}_path_${i + 1}`, 'translation', own, `crew_${c.who}_path`, `ach_crew_${c.who}_path_${i + 1}_axis`,
      { sourceAddress: q('clamp'), minValue: deck(from), maxValue: deck(phase), offset0: 0, offset1: num(Math.hypot(...vec(p, p0))) });
  });
  anim(`ach_crew_${c.who}_turn`, 'rotation', own, `crew_${c.who}`, `ach_crew_${c.who}_axis`,
    { sourceAddress: q('clamp'), minValue: 0, maxValue: 1, angle0: 0, angle1: num((c.stand_yaw - c.bench_yaw) * Math.PI / 180) });
  const hatch = c.who[0].toUpperCase() + c.who.slice(1);
  anim(`hatch_stub_hatch${c.who}`, 'rotation', 'hatch' + hatch, `crew_${c.who}`, `ach_crew_${c.who}_axis`, { minValue: 0, maxValue: 1, angle0: 0, angle1: 0 });
}

anim('MainGun', 'rotationX', 'mainGun', 'otochlaven', 'osahlavne', { minValue: -TURN, maxValue: TURN, angle0: -TURN, angle1: TURN });
// прицел смотрит под своим углом, как у RHS M119: источник камеры, а не ствола
anim('MainGunOptics', 'rotationX', 'camElev', 'gunnerview', 'osahlavne', { minValue: -TURN, maxValue: TURN, angle0: -TURN, angle1: TURN });
{
  const back = num(Math.hypot(...A.gun.recoil.shift));     // источники recoil_source и muzzle_hide_arty объявляются в config.cpp (этап 7), доли хода — RHS
  anim('recoil_begin', 'translation', 'recoil_source', 'recoil', 'recoil_axis', { minValue: 0.85, maxValue: 0.99, offset0: 0, offset1: -back });
  anim('recoil_end', 'translation', 'recoil_source', 'recoil', 'recoil_axis', { minValue: 0.99, maxValue: 1, offset0: 0, offset1: back });
  mine.push({ name: 'artillery_muzzle_flash', props: { type: q('hide'), source: q('muzzle_hide_arty'), selection: q('muzzleflash'), minValue: 0, maxValue: 1, hideValue: 0, unHideValue: 0.99 } });
}
// цилиндры: угол по возвышению — ломаная по таблице axes.json (отклонение не больше 0,15° — 1,3 мм на конце штока), звенья складываются
for (const b of ['body', 'rod']) {
  const T = A.cylinder.table, keep = new Set([0, T.length - 1]), rad = Math.PI / 180;
  (function thin(i, j) {
    let worst = 0.15, at = -1;
    for (let k = i + 1; k < j; k++) { const e = Math.abs(T[k][b] - T[i][b] - (T[j][b] - T[i][b]) * (T[k].e - T[i].e) / (T[j].e - T[i].e)); if (e > worst) { worst = e; at = k; } }
    if (at >= 0) { keep.add(at); thin(i, at); thin(at, j); }
  })(0, T.length - 1);
  const zero = T.findIndex(r => r.e === 0);
  keep.add(zero);                                          // модель построена при возвышении 0: звенья считаются от него
  const N = [...keep].sort((x, y) => x - y).map(k => T[k]);
  for (let i = 0; i + 1 < N.length; i++) {
    const [lo, hi] = [N[i], N[i + 1]], d = num((hi[b] - lo[b]) * rad), below = hi.e <= 0;
    anim(`ach_cyl_${b}_${i + 1}`, 'rotation', 'mainGun', 'cyl_' + b, `ach_cyl_${b}_axis`,
      { sourceAddress: q('clamp'), minValue: num(lo.e * rad), maxValue: num(hi.e * rad), angle0: below ? -d : 0, angle1: below ? 0 : d });
  }
}

// ---------- какие анимации RHS живы: есть точки хоть в одном LOD (или у потомка) ----------
const present = new Set();
for (const L of model.lods) for (const s of M_.selections(L)) if (s.pts.length) present.add(s.name.toLowerCase());
const parents = new Map(skeleton.map(([b, p]) => [b.toLowerCase(), p.toLowerCase()]));
for (const b of [...present]) for (let p = parents.get(b); p; p = parents.get(p)) present.add(p);
const kept = [], dropped = [];
for (const a of anims) (present.has(str(a.props.selection).toLowerCase()) && !/^bft_map_/i.test(a.name) ? kept : dropped).push(a);

// ---------- вывод ----------
const lines = [
  '// Собрано ACH_HMMWV/hawkeye/src/tools/deploy_cfg.js из model.cfg rhsusf_m1152 (Dep3d). Руками не править.',
  '// Источник ach_deploy (0 — поход, 1 — боевое) объявляется в config.cpp: source = "user"; animPeriod = ' + A.period + ';',
  '// Источники ach_crew_gunner / ach_crew_loader (0 — скамья, 1 — площадка) там же; их ставит fn_hkWatch.',
  'class CfgSkeletons', '{', `\tclass ${SKELETON}`, '\t{', `\t\tisDiscrete = ${isd};`, '\t\tskeletonInherit = "";', '\t\tskeletonBones[] =', '\t\t{',
  [...skeleton, ...ordered.map(b => [b.name, b.parent]), ...crewBones, ...gunBones].map(([b, p]) => `\t\t\t"${b}", "${p}"`).join(',\n'),
  '\t\t};', '\t};', '};', '',
  'class CfgModels', '{', '\tclass Default', '\t{', '\t\tsectionsInherit = "";', '\t\tsections[] = {};', '\t\tskeletonName = "";', '\t};',
  `\tclass ${CLASS}: Default`, '\t{', `\t\tskeletonName = "${SKELETON}";`, '\t\tsections[] =', '\t\t{',
  sections.map(s => `\t\t\t"${s}"`).join(',\n'),
  '\t\t};', '\t\tclass Animations', '\t\t{',
];
for (const a of [...kept, ...mine]) {
  lines.push(`\t\t\tclass ${a.name}`, '\t\t\t{');
  for (const [k, v] of Object.entries(a.props)) lines.push(`\t\t\t\t${k} = ${v};`);
  lines.push('\t\t\t};');
}
lines.push('\t\t};', '\t};', '};', '');
fs.writeFileSync(CFG, lines.join('\n'));

// ---------- точки осей обратно из файла ----------
const back = M_.read(OUT).lods.find(l => l.name === 'Memory');
const dump = {};
for (const s of M_.selections(back)) if (/^(ach_.*_axis|osaveze|osahlavne|recoil_axis)$/.test(s.name)) dump[s.name] = s.pts.map(i => M_.pt(back, i).map(x => +x.toFixed(6)));
for (const b of ordered) if ((dump[axisName(b)] || []).length !== 2) throw new Error('ось не записалась: ' + axisName(b));
for (const [name] of [...crewAxes, ...gunAxes]) if ((dump[name] || []).length !== 2) throw new Error('ось не записалась: ' + name);
fs.writeFileSync(OUT.replace(/\.p3d$/i, '') + '.memory.json', JSON.stringify(dump, null, 1));
console.log(`костей RHS ${skeleton.length} + своих ${ordered.length} + орудия и расчёта ${crewBones.length + gunBones.length}; анимаций RHS оставлено ${kept.length}, убрано ${dropped.length} (${dropped.map(a => a.name).join(', ')}); своих ${mine.length}`);
