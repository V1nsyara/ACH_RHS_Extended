// Нулевое положение круга миномёта в модели - ВПЕРЁД, походное (ствол назад) - mainTurret = 180° (initTurn в config.cpp).
// Причина (этап 7): ACE (ace_artillerytables, fnc_interactMenuOpened) берёт "нос машины, повёрнутый на угол башни" и
// складывает угол до ствола с minElev / maxElev; у башни, чей ноль смотрит назад, таблица получала 99…137° вместо 47…85°.
// Всё, что висит на круге (геометрия всех LOD, прокси расчёта, тела брони, точки Memory и HitPoints), жёстко
// поворачивается на 180° вокруг оси круга. Замеры, позы и crew.json остаются в походном положении. Поворот сам себе
// обратный. У анимаций rotationX на круге знак от этого меняется (stage6_modelcfg.js).
'use strict';
const M = require('../../../../_kit/lib/mlod.js');
const P = require('../models/mortar/pivots.json');

const BONES = new Set(['otocvez', 'otochlaven', 'recoil', 'mortar_turn', 'mortar_gun', 'strut_low', 'strut_up', 'gunnerview_bone', 'bft_map_rot']);
const CX = P.turret_axis.a[0], CZ = -P.turret_axis.a[2];       // ось круга в MLOD
const HOME = 180;

const point = (p) => [2 * CX - p[0], p[1], 2 * CZ - p[2]];

/** Повернуть на 180° всё, что в LOD принадлежит кругу. Меняет LOD на месте, возвращает число точек. */
function rotate(L) {
  const pts = new Set();
  for (const s of M.selections(L)) if (BONES.has(s.name.toLowerCase())) for (const i of s.pts) pts.add(i);
  if (!pts.size) return 0;
  for (const i of pts) point(M.pt(L, i)).forEach((v, k) => { L.points[i * 3 + k] = v; });
  // нормали общие для граней не гарантированы: повёрнутые грани получают свои копии
  const copy = new Map(), added = [], base = L.normals.length / 3;
  for (const f of L.faces) {
    const on = f.v.slice(0, f.n).filter(v => pts.has(v[0])).length;
    if (!on) continue;
    if (on !== f.n) throw new Error(`${L.name}: грань частично на круге`);
    for (let k = 0; k < f.n; k++) {
      const n = f.v[k][1];
      let j = copy.get(n);
      if (j === undefined) {
        j = base + added.length / 3;
        copy.set(n, j);
        added.push(-L.normals[n * 3], L.normals[n * 3 + 1], -L.normals[n * 3 + 2]);
      }
      f.v[k] = [f.v[k][0], j, f.v[k][2], f.v[k][3]];
    }
  }
  if (added.length) {
    const all = new Float32Array(L.normals.length + added.length);
    all.set(L.normals);
    all.set(added, L.normals.length);
    L.normals = all;
  }
  return pts.size;
}

module.exports = { BONES, HOME, point, rotate };
