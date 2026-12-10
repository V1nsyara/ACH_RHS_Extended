// Что убирается из донора на этапе 1: кормовые дымовые мортирки, правый кормовой ящик, блок у маски орудия
// (ящик с кронштейном, связанный с ним тягой прибор и два кабеля с хомутами).
// Куски отбираются целиком: связный кусок, габарит которого лежит в коробке узла. Координаты MLOD.
'use strict';
const m = require('../../../_kit/lib/mlod.js');
const E = require('../../../_kit/lib/mlod_edit.js');

// [x0,x1, y0,y1, z0,z1]
const inside = (b, [x0, x1, y0, y1, z0, z1]) => b.mn[0] >= x0 && b.mx[0] <= x1 && b.mn[1] >= y0 && b.mx[1] <= y1 && b.mn[2] >= z0 && b.mx[2] <= z1;

const MORTAR = [[0.19, 0.60, 2.04, 2.50, 0.92, 1.22], [-0.60, -0.19, 2.04, 2.50, 0.92, 1.22]];
const BOX = [-1.30, -0.57, 2.00, 2.34, 0.55, 1.18];
const BOX_SHADOW = [-1.36, -0.57, 2.00, 2.34, 0.55, 1.18];
const BLOCK = [-0.50, -0.10, 1.85, 2.30, -1.99, -1.28];     // качается с орудием (autoloader)
const BARREL = [-0.35, -0.30, 1.97, 2.03, -1.75, -1.35];    // ствол спаренного ПКТ — остаётся
const NUB = [-0.235, -0.225, 1.98, 2.03, -1.50, -1.43];     // деталь цапф, симметричная левой, — остаётся
const CABLE = [-0.85, -0.20, 1.75, 2.28, -1.80, -1.23];     // на башне (damagevez)
const EYE = [-0.55, -0.44, 1.92, 2.03, -1.39, -1.29];       // грузовая проушина — остаётся

const RULES = [
  { id: 'mortars', title: 'кормовые дымовые мортирки', test: (k) => k.every((s) => /^smokecap\d$/.test(s)) || MORTAR.some((b) => inside(k.box, b)) },
  { id: 'box', title: 'правый кормовой ящик', test: (k) => inside(k.box, k.shadow ? BOX_SHADOW : BOX) },
  { id: 'block', title: 'блок у маски орудия', test: (k) => k.has('autoloader') && inside(k.box, BLOCK) && !inside(k.box, BARREL) && !inside(k.box, NUB) },
  { id: 'cables', title: 'кабели блока', test: (k) => k.has('damagevez') && inside(k.box, CABLE) && !inside(k.box, EYE) },
];

// связные куски LOD (по совпадающим координатам точек)
function islands(L) {
  const par = new Map();
  const find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
  const key = (i) => m.pt(L, i).map((c) => Math.round(c * 2000)).join(',');
  const fk = L.faces.map((f) => f.v.slice(0, f.n).map((v) => key(v[0])));
  for (const ks of fk) { for (const k of ks) if (!par.has(k)) par.set(k, k); for (const k of ks) par.set(find(k), find(ks[0])); }
  const out = new Map();
  fk.forEach((ks, i) => { const r = find(ks[0]); if (!out.has(r)) out.set(r, []); out.get(r).push(i); });
  return [...out.values()];
}

function describe(L, faces) {
  const pts = [...new Set(faces.flatMap((i) => L.faces[i].v.slice(0, L.faces[i].n).map((v) => v[0])))];
  const P = pts.map((i) => m.pt(L, i));
  const box = { mn: [0, 1, 2].map((k) => Math.min(...P.map((p) => p[k]))), mx: [0, 1, 2].map((k) => Math.max(...P.map((p) => p[k]))) };
  const sels = L.tags.filter((t) => !t.name.startsWith('#') && pts.every((i) => t.data[i])).map((t) => t.name);
  const names = sels.filter((s) => /^smokecap\d$/.test(s));
  return {
    faces, pts, box, sels, shadow: L.name.startsWith('Shadow'),
    has: (s) => sels.includes(s),
    every: (fn) => names.length > 0 && names.every(fn),
  };
}

const SMOKE_POINTS = /^smoke[1-6](_dir)?$/;
const VISIBLE = /^(res |Shadow )/;

// убирает узлы из всех LOD'ов модели; возвращает отчёт { LOD: { правило: [грани, куски] } }
function removeNodes(model) {
  const report = {};
  for (const L of model.lods) {
    const rep = {};
    const full = new Set(L.tags.filter((t) => !t.name.startsWith('#') && t.data.some((b) => b)).map((t) => t.name));
    if (VISIBLE.test(L.name)) {
      const del = new Uint8Array(L.faces.length), delP = new Uint8Array(L.points.length / 3);
      for (const faces of islands(L)) {
        const k = describe(L, faces);
        if (k.sels.some((s) => s.startsWith('proxy:'))) continue;
        const rule = RULES.find((r) => r.test(k));
        if (!rule) continue;
        for (const i of faces) del[i] = 1;
        for (const i of k.pts) delP[i] = 1;
        const e = rep[rule.id] || (rep[rule.id] = [0, 0]);
        e[0] += faces.length; e[1] += 1;
      }
      E.deleteInLod(L, del, delP);
    } else if (L.name === 'Fire Geometry') {
      // у правого ящика своё тело
      const t = L.tags.find((x) => x.name.toLowerCase() === 'component15');
      const k = t && describe(L, m.selections(L).find((s) => s.tag === t).faces);
      if (!k || !inside(k.box, [-1.32, -0.57, 2.00, 2.34, 0.55, 1.18])) throw new Error('Fire Geometry: component15 не тело правого ящика');
      const del = new Uint8Array(L.faces.length), delP = new Uint8Array(L.points.length / 3);
      for (const i of k.faces) del[i] = 1;
      for (const i of k.pts) delP[i] = 1;
      E.deleteInLod(L, del, delP);
      E.dropTags(L, [t.name]);
      rep.box = [k.faces.length, 1];
    } else if (L.name === 'Memory') {
      // точки пуска кормовых мортирок
      const tags = L.tags.filter((t) => SMOKE_POINTS.test(t.name));
      if (tags.length !== 12) throw new Error('Memory: ожидалось 12 точек дымов, есть ' + tags.length);
      const delP = new Uint8Array(L.points.length / 3);
      for (const t of tags) for (let i = 0; i < delP.length; i++) if (t.data[i]) delP[i] = 1;
      E.deleteInLod(L, new Uint8Array(L.faces.length), delP);
      E.dropTags(L, tags.map((t) => t.name));
      rep.mortars = [0, 12];
    }
    // опустевшие выделения убранных узлов
    const empty = L.tags.filter((t) => full.has(t.name) && !t.data.some((b) => b));
    for (const t of empty) if (!/^(smokecap\d|zbytek)$/i.test(t.name)) throw new Error(`${L.name}: неожиданно опустело выделение ${t.name}`);
    if (empty.length) E.dropTags(L, empty.map((t) => t.name));
    if (Object.keys(rep).length) report[L.name] = rep;
  }
  return report;
}

module.exports = { removeNodes, islands, describe, RULES };
