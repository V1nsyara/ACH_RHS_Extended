// Этап 6: сопла по размерам образца. Вызывается из stage1_build.js сразу после колёс.
// Из образца взяты только размеры: срез 8,57 (был 8,30), диаметр выхода 0,98 (был 0,63), горло 0,82, глубина канала.
// Ось сопел донорская (x = ±1,15, y = −0,98): на ней сидит мотогондола. Развёртка на донорский body1_co.
// res 1–3 — лепестки, кромка, канал и стенка строятся заново; дальние LOD'ы, тени и коллизии только растягиваются.
'use strict';
const M = require('../../../../_kit/lib/mlod.js');

const AX = 1.15, AY = -0.98;
const JOINT = 7.22, END = 8.57;                 // стык с мотогондолой и новый срез
// старый внешний обвод донора [z, r] и куда он переезжает
const OLD_Z = [7.22, 7.67, 8.30], NEW_Z = [7.22, 7.93, END];
const OLD_R = [.59, .51, .315], NEW_R = [.59, .54, .49];
const interp = (x, X, Y) => {
  if (x <= X[0]) return Y[0];
  for (let i = 1; i < X.length; i++) if (x <= X[i]) return Y[i - 1] + (x - X[i - 1]) / (X[i] - X[i - 1]) * (Y[i] - Y[i - 1]);
  return Y[Y.length - 1];
};
const radial = (p) => Math.hypot(Math.abs(p[0]) - AX, p[1] - AY);
// точка сопла: не дальше старого обвода от своей оси
const isNozzle = (p, zMin) => p[2] >= zMin && p[2] <= 8.45 && radial(p) <= interp(p[2], OLD_Z, OLD_R) + .03;

const sub = (a, b) => a.map((v, i) => v - b[i]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
const wrap = (d) => ((d % 360) + 360) % 360;

// развёртка на body1_co (участки донора)
const UV = {
  petal: (z, turn) => [.082 + .25 * turn, interp(z, [JOINT, 7.93, END], [.932, .961, 1])],
  duct: (z, turn) => [.755 + .235 * turn, interp(z, [6.9, END], [.924, .858])],   // у края атласа u > 1 берёт светлую полосу
  disk: (dx, dy, R) => [.9505 + .0375 * dx / R, .812 - .0375 * dy / R],      // картинка турбины
  cone: (dx, dy, R) => [.849 + .020 * dx / R, .8265 - .020 * dy / R],        // тёмный конус
};

// подбор: донорская u на лепестках = 0,082 + 0,25 * ((s·θ + φ) mod 360) / 360
function fitSeam(samples) {
  let best = [1e9, 1, 0];
  for (const s of [1, -1]) for (let f = 0; f < 360; f++) {
    let e = 0;
    for (const [th, u] of samples) e += Math.abs(.082 + .25 * wrap(s * th + f) / 360 - u);
    if (e < best[0]) best = [e, s, f];
  }
  return best;
}

// оболочка вращения вокруг оси сопла. prof — строки [z, r] по порядку обхода; видимая сторона — слева от хода:
// нормаль (nz, nr) = (−dr, dz). kind[j] — развёртка отрезка j.
function shell({ x0, prof, kinds, N, phase, seam, ring0, sign }) {
  const seg = prof.slice(1).map((p, j) => { const dz = p[0] - prof[j][0], dr = p[1] - prof[j][1], l = Math.hypot(dz, dr); return [-dr / l, dz / l]; });
  const vn = (j, end) => {
    const a = seg[j], b = seg[end ? j + 1 : j - 1];
    if (!b || a[0] * b[0] + a[1] * b[1] < Math.cos(40 * Math.PI / 180)) return a;
    const n = [a[0] + b[0], a[1] + b[1]], l = Math.hypot(...n);
    return [n[0] / l, n[1] / l];
  };
  const theta = (i) => phase + 360 * i / N;
  const points = [], ring = prof.map(([z, r], k) => {
    if (r === 0) { points.push([x0, AY, z]); return Array(N).fill(points.length - 1); }
    return Array.from({ length: N }, (_, i) => {
      if (k === 0 && ring0) points.push(ring0(theta(i)));
      else { const t = theta(i) * Math.PI / 180; points.push([x0 + r * Math.cos(t), AY + r * Math.sin(t), z]); }
      return points.length - 1;
    });
  });
  const faces = [];
  for (let j = 0; j + 1 < prof.length; j++) for (let i = 0; i < N; i++) {
    let q = [[j, i], [j, i + 1], [j + 1, i + 1], [j + 1, i]];
    if (prof[j + 1][1] === 0) q = [q[0], q[1], q[2]]; else if (prof[j][1] === 0) q = [q[0], q[2], q[3]];
    const kind = kinds[j];
    // u вдоль окружности считается от начала клетки, чтобы на шве клетка не растягивалась на всю полосу
    const th0 = theta(i);
    const turnAt = (a) => { const s = seam[0], f = seam[1]; const t0 = wrap(s * th0 + f); return (t0 + s * (theta(a) - th0)) / 360; };
    const corner = ([k, a]) => {
      const t = theta(a) * Math.PI / 180, [z, r] = prof[k], [nz, nr] = vn(j, k - j), s = r === 0 ? 0 : 1;
      const inward = [-nr * Math.cos(t) * s, -nr * Math.sin(t) * s, -nz];
      const dx = r * Math.cos(t), dy = r * Math.sin(t);
      let uv;
      if (kind === 'petal') uv = UV.petal(z, turnAt(a));
      else if (kind === 'duct') uv = UV.duct(z, turnAt(a));
      else if (kind === 'disk') uv = UV.disk(dx, dy, prof[j][1]);
      else uv = UV.cone(dx, dy, .49);
      return { p: ring[k][a % N], n: unit(inward), uv };
    };
    let v = q.map(corner);
    const [a, b, d] = [points[v[0].p], points[v[1].p], points[v[2].p]];
    const mid = [0, 1, 2].map(k => v.reduce((s, x) => s + x.n[k], 0));
    if (Math.sign(dot(cross(sub(b, a), sub(d, a)), mid)) !== sign) v = v.slice().reverse();
    faces.push({ v: v.map(x => x.p), n: v.map(x => x.n), uv: v.map(x => x.uv) });
  }
  return { points, faces };
}

// радиальная перемычка форсажного коллектора: брусок от r0 до r1, задняя грань не нужна
function strut({ x0, th, r0, r1, w, z0, z1, sign }) {
  const t = th * Math.PI / 180, e = [Math.cos(t), Math.sin(t), 0], s = [-Math.sin(t), Math.cos(t), 0];
  const P = (r, side, z) => [x0 + e[0] * r + s[0] * side * w / 2, AY + e[1] * r + s[1] * side * w / 2, z];
  const points = [P(r0, -1, z0), P(r1, -1, z0), P(r1, 1, z0), P(r0, 1, z0), P(r0, -1, z1), P(r1, -1, z1), P(r1, 1, z1), P(r0, 1, z1)];
  const sides = [[[4, 5, 6, 7], [0, 0, 1]], [[0, 1, 5, 4], s.map(v => -v)], [[3, 7, 6, 2], s]];
  const faces = sides.map(([q, out]) => {
    const inward = out.map(v => -v);
    let v = q;
    if (Math.sign(dot(cross(sub(points[v[1]], points[v[0]]), sub(points[v[2]], points[v[0]])), inward)) !== sign) v = v.slice().reverse();
    return { v, n: v.map(() => inward), uv: v.map(i => UV.cone(points[i][0] - x0, points[i][1] - AY, .49)) };
  });
  return { points, faces };
}

// выделения анимации створок и веса — как у донора: крайние точки в одной кости, остальные делят вес между
// двумя, в сумме 100 % (доля вертикальной — |sin| / (|sin| + |cos|)). Байт выделения MLOD: 1 — вес целиком,
// иначе вес = (256 − байт) / 255; у пары байты в сумме дают 257.
function exhaustSels(p, x0) {
  const t = Math.atan2(p[1] - AY, p[0] - x0), c = Math.cos(t), s = Math.sin(t);
  const up = s > 0 ? 'exhaust_up' : 'exhaust_down', left = c > 0 ? 'exhaust_left' : 'exhaust_right';
  if (Math.abs(s) <= .13) return [[left, 1]];
  if (Math.abs(c) <= .13) return [[up, 1]];
  const b = Math.round(256 - 255 * Math.abs(s) / (Math.abs(s) + Math.abs(c)));
  return [[up, b], [left, 257 - b]];
}

const PLAN = {
  'res 1': { N: 48, holder: true, petals: [[7.60, .575], [7.93, .54], [8.25, .505]], duct: [[8.20, .43], [7.86, .41], [7.30, .45], [6.90, .48]] },
  'res 2': { N: 24, holder: false, petals: [[7.93, .54]], duct: [[7.86, .41], [6.90, .48]] },
  'res 3': { N: 16, holder: false, petals: [[7.93, .54]], duct: [[7.86, .41], [6.90, .48]] },
};

function rebuild(L, E, sign, plan) {
  const sels = E.selections(L);
  for (const x0 of [AX, -AX]) {
    const mine = (p) => (p[0] > 0) === (x0 > 0) && isNozzle(p, JOINT - .02);
    const old = [];
    L.faces.forEach((f, i) => { if (!/^proxy/i.test(f.tex) && f.v.slice(0, f.n).every(v => mine(M.pt(L, v[0])))) old.push(i); });
    if (!old.length) throw new Error(`${L.name}: не найдено сопло x=${x0}`);
    const pts = [...new Set(old.flatMap(i => L.faces[i].v.slice(0, L.faces[i].n).map(v => v[0])))];
    const { mat } = L.faces[old[0]], tex = L.faces[old[0]].tex;

    // кольцо стыка с мотогондолой: по одной наружной точке донора на каждый угол
    const at = new Map();
    for (const i of pts) {
      const p = M.pt(L, i);
      if (Math.abs(p[2] - JOINT) > .03) continue;
      const th = Math.round(wrap(Math.atan2(p[1] - AY, p[0] - x0) * 180 / Math.PI));
      const key = [...at.keys()].find(k => Math.abs(wrap(k - th + 180) - 180) < 5) ?? th;
      if (!at.has(key) || radial(at.get(key)) < radial(p)) at.set(key, p);
    }
    const keys = [...at.keys()].sort((a, b) => a - b);
    // в res 2 и 3 кольцо донора неровное (6–8 точек): там стык — простая окружность чуть шире гондолы
    const fine = keys.length >= 16;
    if (plan.N >= 40 && !fine) throw new Error(`${L.name}: у стыка сопла только ${keys.length} точек`);
    const phase = fine ? keys[0] : 2;
    // точка кольца под углом th: на ломаной донора, чтобы не было щели с мотогондолой
    const ring0 = !fine ? null : (th) => {
      const a = wrap(th);
      let i = keys.findIndex(k => k > a + .01);
      const k1 = keys[(i < 0 ? 0 : i)], k0 = keys[(i <= 0 ? keys.length : i) - 1];
      const span = wrap(k1 - k0) || 360, f = wrap(a - k0) / span;
      return at.get(k0).map((v, k) => v + (at.get(k1)[k] - v) * f);
    };
    // шов развёртки — там же, где у донора
    const samples = [];
    for (const i of old) for (const [p, n, u, v] of L.faces[i].v.slice(0, L.faces[i].n)) {
      const q = M.pt(L, p);
      if (v > .93 && u < .34) samples.push([Math.atan2(q[1] - AY, q[0] - x0) * 180 / Math.PI, u]);
    }
    const [, s, f] = samples.length ? fitSeam(samples) : [0, 1, 90];
    const seam = [s, f];

    // выделения, в которых было всё сопло (camo1, zbytek), кроме анимации створок
    const also = sels.filter(x => !/^exhaust_/.test(x.name) && pts.filter(p => x.tag.data[p]).length > .95 * pts.length).map(x => x.name);

    const dF = new Uint8Array(L.faces.length), dP = new Uint8Array(L.points.length / 3);
    for (const i of old) dF[i] = 1;
    for (const p of pts) dP[p] = 1;
    E.deleteInLod(L, dF, dP);

    const add = (g, exit) => {
      E.appendGeometry(L, { points: g.points, faces: g.faces.map(fc => ({ ...fc, tex, mat, sels: also })) });
      if (!exit) return;
      const base = L.points.length / 3 - g.points.length;
      g.points.forEach((p, i) => {
        if (Math.abs(p[2] - END) > .02) return;
        for (const [name, weight] of exhaustSels(p, x0)) {
          const t = L.tags.find(x => x.name === name);
          if (!t) throw new Error(`${L.name}: нет выделения ${name}`);
          t.data[base + i] = weight;
        }
      });
    };
    const prof = [[JOINT, fine ? .59 : .61], ...plan.petals, [END, .49], [END, .46], ...plan.duct, [plan.duct[plan.duct.length - 1][0], 0]];
    const nPetal = plan.petals.length + 1;
    const kinds = prof.slice(1).map((_, j) => (j < nPetal ? 'petal' : j === nPetal ? 'lip' : j < prof.length - 2 ? 'duct' : 'disk'));
    add(shell({ x0, prof, kinds, N: plan.N, phase, seam, ring0, sign }), true);

    if (!plan.holder) continue;
    // форсажный коллектор перед стенкой: конус, два кольца и восемь перемычек
    const z = plan.duct[plan.duct.length - 1][0], cone = (n) => Array(n).fill('cone');
    add(shell({ x0, prof: [[z, .17], [z + .10, .12], [z + .23, 0]], kinds: cone(2), N: 24, phase, seam, sign }));
    add(shell({ x0, prof: [[z, .27], [z + .12, .27], [z + .12, .22], [z, .22]], kinds: cone(3), N: 32, phase, seam, sign }));
    add(shell({ x0, prof: [[z, .43], [z + .08, .43], [z + .08, .38], [z, .38]], kinds: cone(3), N: 32, phase, seam, sign }));
    for (let i = 0; i < 8; i++) add(strut({ x0, th: 22.5 + 45 * i, r0: .14, r1: .47, w: .035, z0: z, z1: z + .05, sign }));
  }
}

// коллизии: заднее кольцо тела двигателя только отодвигается к новому срезу, радиус донорский —
// с более широким концом тело становится вогнутым (кольца донора неровные)
function moveEnd(L) {
  for (let i = 0; i < L.points.length / 3; i++) {
    const p = M.pt(L, i);
    if (p[2] >= 8.2 && p[2] <= 8.45 && radial(p) > .28 && radial(p) < .36) L.points[3 * i + 2] = END;
  }
}

// растянуть без перестройки: дальние LOD'ы и тени
function stretch(L) {
  const sels = M.selections(L).filter(s => /elevator|rudder|aileron|flap|gear|hatch|proxy/i.test(s.name));
  const skip = new Set(sels.flatMap(s => s.pts));
  let n = 0;
  for (let i = 0; i < L.points.length / 3; i++) {
    const p = M.pt(L, i);
    if (skip.has(i) || !isNozzle(p, 7.45)) continue;
    const x0 = p[0] > 0 ? AX : -AX, k = interp(p[2], OLD_Z, [1, NEW_R[1] / OLD_R[1], NEW_R[2] / OLD_R[2]]);
    L.points.set([x0 + (p[0] - x0) * k, AY + (p[1] - AY) * k, interp(p[2], OLD_Z, NEW_Z)], i * 3);
    n++;
  }
  return n;
}

function rebuildNozzles(model, E, sign) {
  for (const L of model.lods) {
    if (PLAN[L.name]) rebuild(L, E, sign, PLAN[L.name]);
    else if (/^(res [4-7]|Shadow 100[01]0)$/.test(L.name)) stretch(L);
    else if (/^(Geometry|View Geometry|Fire Geometry)$/.test(L.name)) moveEnd(L);
  }
  // оси анимации створок — к новому срезу (точки выхлопа stage1_build считает по модели сам)
  const mem = model.lods.find(l => l.name === 'Memory');
  for (const s of M.selections(mem).filter(x => /^exhaust_\w+_axis$/i.test(x.name))) for (const i of s.pts) mem.points[3 * i + 2] = END;
}

module.exports = { rebuildNozzles };
