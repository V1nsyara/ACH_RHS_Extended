// Куски салона RHS, переехавшие в корзину башни: рамка отбора, откуда, куда, поворот вокруг вертикали.
// Общие для interior_cut.js (грани) и stage6_build.js (точки Memory экранов: разметка MFD и камеры RenderTargets).
// Координаты замеров (X влево, Y вверх, Z вперёд).
'use strict';
const MOVES = [
  { name: 'кресло', box: [[-0.69, -0.22], [0.99, 1.77], [-0.80, -0.36]], tex: /m1126_hull_co/i, from: [-0.455, 1.11, -0.545], to: [[0.565, 0.99, -1.015]] },
  { name: 'монитор', box: [[-0.88, -0.30], [1.50, 1.85], [-0.12, 0.10]], tex: /crows_co|r2t\(/i, from: [-0.555, 1.68, 0.015], to: [[0.54, 1.52, -0.44]],
    points: /^pip_3_/i },
  // 2026-12-01, тест в игре: у оператора CROWS в RHS поза Gunner_in — левая рука на панели, правая на ЕДИНСТВЕННОЙ рукоятке
  // (раньше стояла поза TC_in и две копии рукоятки). Рукоятка — на запястье правой руки + 9 см вперёд, на 2 см выше (как в RHS)
  { name: 'рукоятка', box: [[-0.77, -0.66], [1.29, 1.49], [-0.34, -0.20]], tex: /crows_co/i, from: [-0.715, 1.42, -0.265], to: [[0.291, 1.31, -0.72]] },
  // picturemap — сама грань карты (выделение BFT_screen: скрипт RHS ставит на неё карту местности)
  { name: 'экран BFT', box: [[-0.33, 0.03], [1.53, 1.81], [-0.13, 0.08]], tex: /bft_screen|commkit|picturemap/i, need: /bft_screen|picturemap/i,
    from: [-0.162, 1.673, -0.046], to: [[-0.335, 1.52, -0.73]], yaw: 72, points: /^bft_(tl|tr|bl|br|map_.*|screen_axis)$/i },
];
// выделения перенесённых граней, которые надо сохранить: смена окрасок, урон и экран BFT (hiddenSelections)
const KEEP_FACE_SEL = /^(camo_\d|zbytek|bft_screen)$/i;

// точка куска на новом месте
function place(move, to, p) {
  const a = (move.yaw || 0) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  const q = p.map((x, k) => x - move.from[k]);
  return [q[0] * c + q[2] * s + to[0], q[1] + to[1], q[2] * c - q[0] * s + to[2]];
}
// поворот направления вместе с куском
function turn(move, n) {
  const a = (move.yaw || 0) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  return [n[0] * c + n[2] * s, n[1], n[2] * c - n[0] * s];
}

module.exports = { MOVES, KEEP_FACE_SEL, place, turn };
