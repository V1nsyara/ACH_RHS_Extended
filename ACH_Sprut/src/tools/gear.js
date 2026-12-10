// Ходовая «Спрут-СДМ»: катки, ведущее, направляющее и ролики RHS БМД-4М на гусенице и осях «Спрута».
// Скелет, оси и корпус донора не меняются. Тени колёс, res 8, коллизии и Memory колёс — донорские.
'use strict';
const W = require('./wheel.js');

const TRACK_X = 1.357;                     // середина гусеницы «Спрута» (и x точек wheel_*_axis)
const ROLLER_DX = 0.07;                    // ролики чередуются по обе стороны середины гусеницы
const ROLLER_Z = [-1.889, -1.116, -0.430, 0.241, 0.934, 1.597];   // ролики донора, спереди назад
const WHEEL_LODS = ['res 1', 'res 2', 'res 4'];
const ROLLER_LODS = ['res 1', 'res 2'];    // в res 4 роликов нет ни у донора, ни у БМД-4М
const SIDES = [{ s: 1, l: 'l' }, { s: -1, l: 'p' }];
const isWheelTex = (f) => /bmd34roadwheel/i.test(f.tex);

// масштаб по радиусу колеса в res 1: колесо БМД-4М -> диаметр колеса «Спрута»
function scales(donor, bmd) {
  const r = (model, bone) => { const M = W.fromLod(model.lods.find((L) => L.name === 'res 1')); return W.rim(M, W.bonePart(M, bone)); };
  const road = r(donor, 'kolol1'), idler = r(donor, 'koll1'), sprocket = r(donor, 'koll2');
  return {
    road: { scale: road.R / r(bmd, 'kolol1').R, rimX: TRACK_X },
    idler: { scale: idler.R / r(bmd, 'koll1').R, rimX: TRACK_X },
    sprocket: { scale: sprocket.R / r(bmd, 'koll2').R, rimX: sprocket.x },    // зубчатые венцы — там же, где у донора
  };
}

// список пересадок: { bone, from, scale, rimX, roller }
function plan(donor, bmd) {
  const k = scales(donor, bmd), list = [];
  for (const { s, l } of SIDES) {
    const p = l === 'l' ? 'kolol' : 'kolop';
    for (let i = 1; i <= 7; i++) list.push({ bone: p + i, from: p + '1', ...k.road, rimX: s * k.road.rimX });
    list.push({ bone: 'kol' + l + '1', from: 'kol' + l + '1', ...k.idler, rimX: s * k.idler.rimX });
    list.push({ bone: 'kol' + l + '2', from: 'kol' + l + '2', ...k.sprocket, rimX: s * Math.abs(k.sprocket.rimX) });
    ROLLER_Z.forEach((z, i) => {
      const outer = i % 2 === 0;           // передний — наружный, как у образца СДМ
      list.push({ bone: 'kol' + l + (3 + i), from: 'kol' + l + (outer ? 4 : 3), scale: 1, rimX: s * (TRACK_X + (outer ? ROLLER_DX : -ROLLER_DX)), roller: { z, s } });
    });
  }
  return list;
}

// неподвижные грани донорского ролика (диск и ось) на позиции z борта s
function staticRoller(M, z, s) {
  const inKol = (f) => Object.keys(M.points[f.v[0].i].w).some((n) => /^kol[olp]*\d$/.test(n) && f.v.every((c) => M.points[c.i].w[n]));
  const faces = M.faces.filter((f) => isWheelTex(f) && !inKol(f) && f.v.every((c) => { const p = M.points[c.i].p; return Math.sign(p[0]) === s && Math.abs(p[2] - z) < 0.16 && Math.abs(p[1] - 0.897) < 0.16; }));
  const hidden = (f) => f.v.every((c) => M.points[c.i].w.damagehide);    // оси роликов прячутся при уничтожении
  const disc = faces.filter((f) => !hidden(f));
  if (disc.length < 20) throw new Error(`${M.L.name}: ролик донора z ${z} борт ${s}: диск ${disc.length}, ось ${faces.length - disc.length}`);
  return { faces, disc };
}

// меняет LOD'ы модели донора на месте; возвращает отчёт
function runningGear(donor, bmd) {
  const list = plan(donor, bmd), report = {};
  for (const name of WHEEL_LODS) {
    const i = donor.lods.findIndex((L) => L.name === name);
    const D = W.fromLod(donor.lods[i]), S = W.fromLod(bmd.lods.find((L) => L.name === name));
    const rows = [];
    for (const o of list) {
      if (o.roller) {
        if (!ROLLER_LODS.includes(name)) continue;
        const old = staticRoller(D, o.roller.z, o.roller.s);
        rows.push({ bone: o.bone, from: o.from, ...W.putWheel(D, S, { ...o, replace: old.faces, template: old.disc }) });
      } else rows.push({ bone: o.bone, from: o.from, ...W.putWheel(D, S, o) });
    }
    const left = D.faces.filter((f) => isWheelTex(f));
    if (left.length) throw new Error(`${name}: остались грани колёс «Спрута»: ${left.length}`);
    donor.lods[i] = W.finish(D);
    report[name] = rows;
  }
  return report;
}

module.exports = { runningGear, plan, TRACK_X, ROLLER_Z, WHEEL_LODS, ROLLER_LODS };
