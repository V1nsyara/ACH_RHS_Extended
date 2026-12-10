// Этап 6: детали RHS (дымовые трубы на скулах, ПКТ и лента модуля) в виде граней для E.appendGeometry:
// точки в координатах MLOD, развёртка, материалы и выделения как у донора RHS.
// Положения и повороты — те же функции, что дали принятые формы этапа 3 (mortars.js, gun.js).
'use strict';
const m = require('../../../_kit/lib/mlod.js');
const { placement, MOUTH } = require('./mortars.js');
const gun = require('./gun.js');

const AIM_LEN = 0.12;                                        // длина отрезка _dir у точек smokeN

// трубы k = 1..6 из донорского LOD (res 1 / 2 / 4); у res 8 и теней труб у донора нет
function tubes(donorLod) {
  const g = { points: [], faces: [], pointSels: {} }, info = {};
  for (let k = 1; k <= 6; k++) {
    const T = placement(donorLod, k);
    info[k] = { mouth: T.mouth, axis: T.axis, length: T.length, radius: T.radius };
    for (const p of T.parts) {
      const cap = p.has('smokecap' + k);
      const sels = cap ? ['smokecap' + k] : ['otocvez', ...p.sels.filter((s) => /^(camo\d|zbytek|damagevez)$/.test(s))];
      const map = new Map();
      const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(T.move(m.pt(donorLod, i))); map.set(i, j); } return j; };
      for (const fi of p.faces) {
        const f = donorLod.faces[fi];
        g.faces.push({
          v: f.v.slice(0, f.n).map((c) => point(c[0])),
          uv: f.v.slice(0, f.n).map((c) => [c[2], c[3]]),
          n: f.v.slice(0, f.n).map((c) => T.rot([donorLod.normals[c[1] * 3], donorLod.normals[c[1] * 3 + 1], donorLod.normals[c[1] * 3 + 2]])),
          tex: f.tex, mat: f.mat, sels,
        });
      }
    }
  }
  return { g, info };
}

// точки smokeN / smokeN_dir (координаты MLOD, z = -z замеров): дульный срез трубы и конец отрезка вдоль оси
function smokePoints() {
  const AIM = [0, 0.145, 0.155], l = Math.hypot(...AIM), out = {};
  for (let k = 1; k <= 6; k++) {
    const mo = MOUTH[k];
    out['smoke' + k] = [mo[0], mo[1], -mo[2]];
    out['smoke' + k + '_dir'] = [mo[0] + AIM[0] / l * AIM_LEN, mo[1] + AIM[1] / l * AIM_LEN, -(mo[2] + AIM[2] / l * AIM_LEN)];
  }
  return out;
}

// ПКТ RHS (без ленты: belt = false) и 7 патронов ленты; кость ach_mod_gun
function pkt(work, belt) {
  const { pkt: P, pkm: K } = gun.read(work);
  const items = [placed('rhs_pkt', gun.placedPkt(P))];
  if (belt) gun.belt(K).forEach((r, i) => items.push(placed('rhs_belt' + i, r)));
  const g = { points: [], faces: [], pointSels: {} };
  for (const it of items) {
    const L = it.L, map = new Map();
    const point = (i) => { let j = map.get(i); if (j === undefined) { j = g.points.length; g.points.push(it.move(m.pt(L, i))); map.set(i, j); } return j; };
    for (const fi of it.faces) {
      const f = L.faces[fi];
      g.faces.push({
        v: f.v.slice(0, f.n).map((c) => point(c[0])),
        uv: f.v.slice(0, f.n).map((c) => [c[2], c[3]]),
        n: f.v.slice(0, f.n).map((c) => it.turn([L.normals[c[1] * 3], L.normals[c[1] * 3 + 1], L.normals[c[1] * 3 + 2]])),
        tex: f.tex, mat: f.mat, sels: ['ach_mod_gun'],
      });
    }
  }
  return g;
  function placed(name, it) { return it; }
}

module.exports = { tubes, smokePoints, pkt };
