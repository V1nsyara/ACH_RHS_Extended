// Этап 11: факел форсажа в соплах, как на МиГ-29СМ RHS. Вызывается из stage1_build.js после фасок.
// Своя геометрия на каждое сопло: диск внутри канала и конус пламени; текстура и материал — из RHS (rhs_air, по ссылке).
// Виден только при включённом форсаже (model.cfg: afterburner_source), хвост конуса вытягивается вместе с ним.
'use strict';

const TEX = 'rhsafrf\\addons\\rhs_air\\t50\\data\\afterburner_ca.paa';
const MAT = 'rhsafrf\\addons\\rhs_air\\t50\\data\\afterburner.rvmat';
const AX = 1.15, AY = -0.98;                                      // ось сопла, как в stage6_nozzles.js
const PROFILE = [[8.05, 0.40], [8.57, 0.36], [12.50, 0.20]];      // [z, r]: стенка в канале, срез, хвост
const N = 32;
const NO_SHADOW = 16;                                             // флаг грани, как у факела МиГ-29СМ

// развёртка afterburner_ca: сверху полоса пламени (u = 1 у сопла), справа снизу круг — диск сопла
const coneU = (z) => 0.986 - 0.974 * (z - PROFILE[0][0]) / (PROFILE[2][0] - PROFILE[0][0]);
const coneV = (i) => 0.012 + 0.476 * i / N;
const diskUV = (c, s) => [0.749 + 0.245 * c, 0.749 - 0.245 * s];

function flame(x0, side) {
  const bone = 'ach_ab_' + side, end = bone + '_end';
  const points = [], faces = [], pointSels = { [bone]: [], [end]: [] };
  const add = (p, sel) => { pointSels[sel].push(points.length); points.push(p); return points.length - 1; };
  const rings = PROFILE.map(([z, r], k) => Array.from({ length: N }, (_, i) => {
    const t = 2 * Math.PI * i / N;
    return add([x0 + r * Math.cos(t), AY + r * Math.sin(t), z], k === 2 ? end : bone);
  }));
  const center = add([x0, AY, PROFILE[0][0]], bone);
  // пламя просвечивает и видно с обеих сторон: каждая грань в двух обходах
  const both = (v, uv, n) => {
    faces.push({ v, uv, n, tex: TEX, mat: MAT });
    faces.push({ v: v.slice().reverse(), uv: uv.slice().reverse(), n: n.slice().reverse(), tex: TEX, mat: MAT });
  };
  const out = (i) => { const t = 2 * Math.PI * i / N; return [-Math.cos(t), -Math.sin(t), 0]; };
  for (let j = 0; j + 1 < PROFILE.length; j++) for (let i = 0; i < N; i++) {
    const a = (i + 1) % N;
    both([rings[j][i], rings[j][a], rings[j + 1][a], rings[j + 1][i]],
      [[coneU(PROFILE[j][0]), coneV(i)], [coneU(PROFILE[j][0]), coneV(i + 1)], [coneU(PROFILE[j + 1][0]), coneV(i + 1)], [coneU(PROFILE[j + 1][0]), coneV(i)]],
      [out(i), out(a), out(a), out(i)]);
  }
  for (let i = 0; i < N; i++) {
    const a = (i + 1) % N, c = (k) => Math.cos(2 * Math.PI * k / N), s = (k) => Math.sin(2 * Math.PI * k / N);
    both([center, rings[0][i], rings[0][a]], [diskUV(0, 0), diskUV(c(i), s(i)), diskUV(c(i + 1), s(i + 1))], [[0, 0, -1], [0, 0, -1], [0, 0, -1]]);
  }
  return { points, faces, pointSels };
}

function addAfterburner(model, E) {
  const sides = [['l', AX], ['r', -AX]];                          // X влево
  for (const L of model.lods) {
    if (!/^res [1-3]$/.test(L.name)) continue;
    for (const [side, x0] of sides) {
      const { nF0 } = E.appendGeometry(L, flame(x0, side));
      for (let i = nF0; i < L.faces.length; i++) L.faces[i].flags = NO_SHADOW;
    }
  }
  // оси: от хвоста к соплу — по ним вытягивается конус и крутится развёртка пламени
  const mem = model.lods.find(l => l.name === 'Memory');
  for (const [side, x0] of sides) {
    E.appendGeometry(mem, { points: [[x0, AY, PROFILE[2][0]], [x0, AY, PROFILE[0][0]]], faces: [], pointSels: { [`ach_ab_${side}_axis`]: [0, 1] } });
  }
  return { length: PROFILE[2][0] - PROFILE[0][0] };
}

module.exports = { addAfterburner };
