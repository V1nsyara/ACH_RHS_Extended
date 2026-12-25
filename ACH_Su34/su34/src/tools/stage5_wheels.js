// Этап 5: колёса по размерам образца. Вызывается из stage1_build.js сразу после чтения донора,
// поэтому точки колёс PhysX, LandContact и Geometry PhysX считаются уже по новым колёсам.
// Из образца взяты только размеры (диаметр, ширина, колея, база тележки); профиль свой, развёртка на донорский wheels_co.
// Стойки сдвигаются ровно настолько, чтобы колёса остались на своих осях; статическая земля y = -3,106 не меняется.
'use strict';
const M = require('../../../../_kit/lib/mlod.js');

const GROUND = -3.106, MAIN_STATIC = 0.40;
const MAIN = { r: 0.485, w: 0.35, x: 2.205, z: [1.56, 2.67] };   // z: передняя и задняя оси тележки
const NOSE = { r: 0.33, w: 0.22, x: 0.20 };                       // z носовой оси не меняется
const DONOR = { mainX: 2.037, mainZ: [1.792, 2.733], mainY: -3.078, noseY: -2.81 };
const NOSE_SPREAD = 0.04;   // наружные щитки носовой вилки (|x| 0,28…0,29) отодвинуть за более широкое колесо

const DX = MAIN.x - DONOR.mainX;
const Z0 = (DONOR.mainZ[0] + DONOR.mainZ[1]) / 2, Z1 = (MAIN.z[0] + MAIN.z[1]) / 2;
const DZ = Z1 - Z0, ZS = (MAIN.z[1] - MAIN.z[0]) / (DONOR.mainZ[1] - DONOR.mainZ[0]);
const DY = (GROUND + MAIN.r - MAIN_STATIC) - DONOR.mainY;          // подъём всего, что ниже стойки
const NY = (GROUND + NOSE.r) - DONOR.noseY;

// ---- сдвиг стоек -------------------------------------------------------------------------------------
// кто как двигается; порядок важен: берётся первое совпавшее имя выделения (самая глубокая кость впереди)
function moveOf(name) {
  let m;
  if ((m = /^wheel_[23]_([12])/.exec(name))) return null;                                  // колёса строятся заново
  if ((m = /^gear_2_([12])_rot(_axis)?$/.exec(name))) return ['beam', m[1]];
  if ((m = /^gear_2_([12])_(damper|stabil|main|damper_axis|stabil_axis)$/.exec(name))) return ['low', m[1]];
  if ((m = /^gear_2_([12])(_axis|_modifier_axis|_special2?|_turn)?$/.exec(name))) return ['strut', m[1]];
  if (name === 'gear_1_1_damper' || name === 'gear_1_1_stabil') return ['noseLow'];
  return undefined;
}
const ORDER = ['beam', 'low', 'strut', 'noseLow'];

function moved(p, kind, side, name) {
  const s = side === '1' ? 1 : -1;
  if (kind === 'strut') return [p[0] + s * DX, p[1], p[2] + DZ];
  if (kind === 'low') return [p[0] + s * DX, p[1] + DY, p[2] + DZ];
  if (kind === 'beam') return [p[0] + s * DX, p[1] + DY, Z1 + (p[2] - Z0) * ZS];
  const spread = name === 'gear_1_1_stabil' && Math.abs(p[0]) > 0.2 ? Math.sign(p[0]) * NOSE_SPREAD : 0;
  return [p[0] + spread, p[1] + NY, p[2]];
}

function moveGear(model) {
  for (const L of model.lods) {
    const res = L.name.startsWith('res ') || /^(View (Pilot|Gunner)|Shadow 10000|Memory|Geometry|LandContact|Fire Geometry|View Geometry)$/.test(L.name);
    if (!res) continue;
    const plan = new Map();   // точка -> [порядок, kind, side, name]
    for (const s of M.selections(L)) {
      const how = moveOf(s.name.toLowerCase());
      if (!how) continue;
      const rank = ORDER.indexOf(how[0]);
      for (const i of s.pts) { const old = plan.get(i); if (!old || rank < old[0]) plan.set(i, [rank, how[0], how[1], s.name.toLowerCase()]); }
    }
    for (const [i, [, kind, side, name]] of plan) L.points.set(moved(M.pt(L, i), kind, side, name), i * 3);
  }
}

// коллизия: ящики колёс в Geometry (component17 — носовые, 19 — левая тележка, 18 — правая) перетянуть на новые габариты
function fitBox(L, comp, mn, mx) {
  const s = M.selections(L).find(x => x.name.toLowerCase() === comp);
  if (!s) throw new Error('Geometry: нет ' + comp);
  const P = s.pts.map(i => M.pt(L, i));
  const a = [0, 1, 2].map(k => Math.min(...P.map(p => p[k]))), b = [0, 1, 2].map(k => Math.max(...P.map(p => p[k])));
  s.pts.forEach((i, j) => L.points.set([0, 1, 2].map(k => mn[k] + (P[j][k] - a[k]) / (b[k] - a[k]) * (mx[k] - mn[k])), i * 3));
}

function movePoints(model) {
  const lod = (n) => model.lods.find(l => l.name === n);
  const geo = lod('Geometry');
  const bottom = GROUND - MAIN_STATIC, top = bottom + 2 * MAIN.r;
  const nz = -4.656;
  fitBox(geo, 'component17', [-(NOSE.x + NOSE.w / 2), GROUND + 0.1, nz - NOSE.r], [NOSE.x + NOSE.w / 2, GROUND + 2 * NOSE.r, nz + NOSE.r]);
  // низ ящика тележки, как у донора, чуть выше низа колёс
  for (const [comp, side] of [['component19', 1], ['component18', -1]]) {
    const x = [side * (MAIN.x - 0.4), side * (MAIN.x + MAIN.w / 2)].sort((a, b) => a - b);
    fitBox(geo, comp, [x[0], bottom + 0.14, MAIN.z[0] - MAIN.r], [x[1], top - 0.02, MAIN.z[1] + MAIN.r]);
  }
  // LandContact: основные — на новой колее, посередине тележки
  const lc = lod('LandContact');
  for (const s of M.selections(lc)) {
    const m = /^gear_2_([12])_damper$/i.exec(s.name);
    if (m) for (const i of s.pts) lc.points.set([(m[1] === '1' ? 1 : -1) * MAIN.x, bottom + 0.024, Z1], i * 3);
  }
  // остальные точки LandContact без кости — стоят над основными колёсами
  const bound = new Set(M.selections(lc).flatMap(s => s.pts));
  for (let i = 0; i < lc.points.length / 3; i++) {
    const p = M.pt(lc, i);
    if (!bound.has(i) && Math.abs(p[0]) > 1) lc.points.set([p[0] + Math.sign(p[0]) * DX, p[1], p[2] + DZ], i * 3);
  }
}

// ---- новые колёса ------------------------------------------------------------------------------------
// Профиль колеса — пары [x в долях полуширины, r в долях радиуса] от центра наружного диска до края беговой дорожки;
// внутренняя половина зеркальна. Свой профиль: ступица, утопленный диск, реборда, боковина, плечо, дорожка.
const PROFILE = {
  full: [[.86, 0], [.86, .14], [.62, .16], [.56, .45], [.86, .55], [.86, .59], [1, .74], [.96, .88], [.82, .96], [.58, 1]],
  mid: [[.86, 0], [.86, .15], [.56, .45], [.86, .59], [1, .74], [.90, .92], [.60, 1]],
  low: [[.7, 0], [.86, .59], [1, .78], [.65, 1]],
  far: [[.86, 0], [1, .75], [.65, 1]],
  drum: [[1, 0], [1, 1]],
  // тень: замкнутое тело под видимой поверхностью, в том числе под утопленным диском
  shadow: [[.50, 0], [.50, .55], [.90, .72], [.55, .97]],
};
// LOD -> [профиль, граней по окружности основного, носового]
const DETAIL = {
  'res 1': ['full', 48, 40], 'res 2': ['mid', 24, 24], 'res 3': ['low', 16, 16], 'res 4': ['far', 12, 12], 'res 5': ['drum', 8, 8],
  'Shadow 10000': ['shadow', 16, 16], 'View Geometry': ['drum', 12, 12], 'Fire Geometry': ['drum', 12, 12],
};
// развёртка на донорский wheels_co: центр картинки диска, радиус картинки диска и край тёмного поля боковины,
// полоса под беговую дорожку (вдоль окружности, поперёк) — те же участки, что у колёс донора
const UV = {
  main: { c: [.842, .680], rim: .072, out: .150, tread: (k, x) => [.166 + .833 * k, .9595 + .0355 * x] },
  nose: { c: [.1914, .727], rim: .072, out: .108, tread: (k, x) => [.022 + .019 * x, .392 + .602 * k] },
};

const sub = (a, b) => a.map((v, i) => v - b[i]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// тело вращения вокруг оси X. sign — обход грани относительно хранимой (внутрь) нормали
function revolve({ c, R, h, half, N, uv, sign, visual, triangles }) {
  const prof = half.map(([x, r]) => [x * h, r * R]).concat(half.slice().reverse().map(([x, r]) => [-x * h, r * R]));
  // нормали отрезков профиля в плоскости (x, r): наружу
  const seg = [];
  for (let j = 0; j + 1 < prof.length; j++) {
    const dx = prof[j + 1][0] - prof[j][0], dr = prof[j + 1][1] - prof[j][1], l = Math.hypot(dx, dr);
    seg.push([dr / l, -dx / l]);
  }
  // гладко, где излом меньше 40°; в видимой модели нормали радиальные, в коллизии и тени — по отрезку профиля
  const vn = (j, end) => {
    const k = j + end, a = seg[j], b = seg[end ? j + 1 : j - 1];
    if (!visual || !b || k === 0 || k === prof.length - 1 || a[0] * b[0] + a[1] * b[1] < Math.cos(40 * Math.PI / 180)) return a;
    const n = [a[0] + b[0], a[1] + b[1]], l = Math.hypot(...n);
    return [n[0] / l, n[1] / l];
  };
  const points = [], ring = prof.map(([x, r]) => {
    if (r === 0) { points.push([c[0] + x, c[1], c[2]]); return Array(N).fill(points.length - 1); }
    return Array.from({ length: N }, (_, i) => {
      const t = 2 * Math.PI * i / N;
      points.push([c[0] + x, c[1] + r * Math.sin(t), c[2] + r * Math.cos(t)]); return points.length - 1;
    });
  });
  const faces = [];
  const Rr = .59 * R;
  for (let j = 0; j + 1 < prof.length; j++) for (let i = 0; i < N; i++) {
    const tread = prof[j][1] >= .95 * R && prof[j + 1][1] >= .95 * R;
    // вершины клетки: [кольцо профиля, доля окружности]
    let q = [[j, i], [j, i + 1], [j + 1, i + 1], [j + 1, i]];
    if (prof[j][1] === 0) q = [q[0], q[2], q[3]];
    else if (prof[j + 1][1] === 0) q = [q[0], q[1], q[2]];
    const corner = ([k, a]) => {
      const t = 2 * Math.PI * (visual || a < N ? a : 0) / N, [x, r] = prof[k];
      const [nx, nr] = vn(j, k - j);
      // у центра веера нормаль вдоль оси
      const s = r === 0 ? 0 : 1;
      const inward = [-nx, -nr * Math.sin(t) * s, -nr * Math.cos(t) * s];
      let tex = [0, 0];
      if (visual && tread) tex = uv.tread(a / N, Math.max(-1, Math.min(1, x / (.82 * h))));
      else if (visual) {
        const rho = r <= Rr ? uv.rim * r / Rr : uv.rim + (r - Rr) / (R - Rr) * (uv.out - uv.rim);
        tex = [uv.c[0] + rho * Math.cos(t), uv.c[1] + rho * Math.sin(t)];
      }
      return { p: ring[k][a % N], n: inward, uv: tex };
    };
    let v = q.map(corner);
    const [a, b, d] = [points[v[0].p], points[v[1].p], points[v[2].p]];
    const mid = [0, 1, 2].map(k => v.reduce((s, x) => s + x.n[k], 0));
    if (Math.sign(dot(cross(sub(b, a), sub(d, a)), mid)) !== sign) v = v.slice().reverse();
    const push = (vs) => faces.push({ v: vs.map(x => x.p), n: vs.map(x => x.n), uv: vs.map(x => x.uv) });
    if (triangles && v.length === 4) { push([v[0], v[1], v[2]]); push([v[0], v[2], v[3]]); } else push(v);
  }
  return { points, faces };
}

// заменить выделения wheel_X_Y во всех LOD'ах, где у них есть грани; дописать точку оси, которой нет у донора
function rebuildWheels(model, E, sign) {
  const bottom = GROUND - MAIN_STATIC;
  const AT = { wheel_1_1: { nose: true, y: GROUND + NOSE.r, z: -4.656 } };
  for (const [side, sx] of [['1', 1], ['2', -1]]) {
    AT['wheel_2_' + side] = { x: sx * MAIN.x, y: bottom + MAIN.r, z: MAIN.z[0] };
    AT['wheel_3_' + side] = { x: sx * MAIN.x, y: bottom + MAIN.r, z: MAIN.z[1] };
  }
  for (const L of model.lods) {
    const det = DETAIL[L.name];
    if (!det) continue;
    const visual = L.name.startsWith('res '), shadow = L.name === 'Shadow 10000';
    for (const [name, w] of Object.entries(AT)) {
      const s = E.selections(L).find(x => x.name.toLowerCase() === name);
      if (!s) continue;
      // у Dep3d выделения только по точкам: грани колеса — те, у которых все вершины в выделении
      const set = new Set(s.pts);
      const old = [];
      L.faces.forEach((f, i) => { if (f.v.slice(0, f.n).every(v => set.has(v[0]))) old.push(i); });
      if (!old.length) continue;
      const { tex, mat } = L.faces[old[0]];
      // остальные выделения тех же точек (componentNN, wheel_destroy) получают новое колесо целиком
      const also = E.selections(L).filter(x => x.name !== s.name && s.pts.every(p => x.tag.data[p])).map(x => x.name);
      const dF = new Uint8Array(L.faces.length), dP = new Uint8Array(L.points.length / 3);
      for (const i of old) dF[i] = 1;
      for (const p of s.pts) dP[p] = 1;
      E.deleteInLod(L, dF, dP);
      const [profile, nMain, nNose] = det;
      const col = !visual && !shadow;
      const list = !w.nose ? [{ c: [w.x, w.y, w.z], R: MAIN.r, h: MAIN.w / 2, N: nMain, uv: UV.main }]
        // в коллизии оба носовых колеса — один барабан, как у донора
        : col ? [{ c: [0, w.y, w.z], R: NOSE.r, h: NOSE.x + NOSE.w / 2, N: nNose, uv: UV.nose }]
          : [1, -1].map(sx => ({ c: [sx * NOSE.x, w.y, w.z], R: NOSE.r, h: NOSE.w / 2, N: nNose, uv: UV.nose }));
      for (const o of list) {
        const g = revolve({ ...o, half: PROFILE[profile], sign, visual, triangles: !visual });
        E.appendGeometry(L, { points: g.points, faces: g.faces.map(f => ({ ...f, tex, mat, sels: [s.name, ...also] })) });
      }
    }
  }
  // у донора в оси wheel_3_1_axis одна точка вместо двух: добавить внутреннюю, как у остальных колёс
  const mem = model.lods.find(l => l.name === 'Memory');
  // оси сдвига убираемой стойки внутрь (model.cfg, MainGearIn): 1 м от колеса к оси самолёта
  for (const [side, sx] of [['1', 1], ['2', -1]]) {
    E.appendGeometry(mem, { points: [[sx * MAIN.x, -0.7, Z1], [sx * (MAIN.x - 1), -0.7, Z1]], faces: [], pointSels: { [`gear_2_${side}_in_axis`]: [0, 1] } });
  }
  const axis = E.selections(mem).find(x => x.name === 'wheel_3_1_axis');
  if (axis.pts.length === 1) {
    const p = M.pt(mem, axis.pts[0]);
    E.appendGeometry(mem, { points: [[2 * MAIN.x - p[0], p[1], p[2]]], faces: [], pointSels: { wheel_3_1_axis: [0], gear_2_1_rot: [0] } });
  }
}

module.exports = { MAIN, NOSE, DX, DY, DZ, NY, moveGear, movePoints, rebuildWheels };
