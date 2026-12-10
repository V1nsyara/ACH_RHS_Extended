// Вариант (не принят): два боковых ряда гребней донорской гусеницы заменить одним центральным, как у БМД-4М.
// У «Спрута» гребни в x ±1,27 и ±1,44, а щель между ободьями катка БМД-4М — посередине гусеницы,
// поэтому боковые гребни проходят сквозь ободья. Внутренний ряд переносится в середину, внешний удаляется.
'use strict';
const W = require('./wheel.js');

const INNER = [1.255, 1.285], OUTER = [1.428, 1.460], SHIFT = 1.3545 - 1.2705;

function centerHorns(model, lods = ['res 1', 'res 2', 'res 4', 'res 8']) {
  const report = {};
  for (const name of lods) {
    const i = model.lods.findIndex((L) => L.name === name);
    const M = W.fromLod(model.lods[i]);
    const track = M.faces.filter((f) => /pasoffset|bmd34track/i.test([...f.sel].join(' ') + f.tex));
    const within = (f, [a, b]) => f.v.every((c) => { const x = Math.abs(M.points[c.i].p[0]); return x >= a && x <= b; });
    const inner = track.filter((f) => within(f, INNER)), outer = new Set(track.filter((f) => within(f, OUTER)));
    if (!inner.length && !outer.size) continue;
    const move = new Set(inner.flatMap((f) => f.v.map((c) => c.i)));
    if (M.faces.some((f) => !inner.includes(f) && f.v.some((c) => move.has(c.i)))) throw new Error(name + ': точки гребней общие с другими гранями');
    for (const j of move) { const p = M.points[j].p; p[0] += Math.sign(p[0]) * SHIFT; }
    const gone = new Set([...outer].flatMap((f) => f.v.map((c) => c.i)));
    M.faces = M.faces.filter((f) => !outer.has(f));
    for (const j of gone) if (!M.faces.some((f) => f.v.some((c) => c.i === j))) M.points[j].dead = true;
    model.lods[i] = W.finish(M);
    report[name] = { moved: inner.length, removed: outer.size };
  }
  return report;
}

module.exports = { centerHorns };
