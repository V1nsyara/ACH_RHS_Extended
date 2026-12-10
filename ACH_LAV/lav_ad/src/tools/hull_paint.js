// Этап 4: краска добавленных граней корпуса (отделение под башней, шахта выреза, воротник) на своём атласе.
// Грани помечены в turret_well.js полем surf. Здесь: развёртка каждой поверхности в метрах (a, b), перенос в атлас
// по раскладке models/uv/hull_uv.json, замена текстуры, материала и выделения. Точки и грани не меняются.
'use strict';
const path = require('path');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const well = require('./turret_well.js');

const BS = String.fromCharCode(92);
const TEX = ['ach_lav', 'data', 'ach_lav_ad_wdl_co.paa'].join(BS);       // раскраска по умолчанию, как у донора
const MAT = ['ach_lav', 'data', 'ach_lav_ad.rvmat'].join(BS);
const SELECTION = 'camo_ad';

const meas = (p) => [p[0], p[1], -p[2]];
const verts = (M, f) => f.v.map(c => meas(M.points[c.i].p));
const mean = (list) => list.reduce((s, q) => s.map((x, k) => x + q[k] / list.length), [0, 0, 0]);

// сечение борта отделения: ломаная (x, y) снизу вверх
function sectionOf(s) {
  const W = well.SECTION.map(([x, y]) => [x * s, y]);
  const cum = [0];
  for (let i = 1; i < W.length; i++) cum.push(cum[i - 1] + Math.hypot(W[i][0] - W[i - 1][0], W[i][1] - W[i - 1][1]));
  return { W, cum };
}

// (a, b) в метрах для точек грани поверхности surf; точки в замерах
function param(surf, pts) {
  const c = mean(pts);
  if (surf === 'floor' || surf === 'ceiling' || surf === 'shelf') return pts.map(p => [p[0], p[2]]);
  if (surf.startsWith('wall_')) return pts.map(p => [p[0], p[1]]);
  if (surf.startsWith('side_')) {
    const { W, cum } = sectionOf(surf === 'side_l' ? 1 : -1);
    const along = (i, p) => {
      const d = [W[i + 1][0] - W[i][0], W[i + 1][1] - W[i][1]], l = Math.hypot(...d);
      const t = ((p[0] - W[i][0]) * d[0] + (p[1] - W[i][1]) * d[1]) / l;
      const off = Math.abs((p[0] - W[i][0]) * d[1] - (p[1] - W[i][1]) * d[0]) / l;
      return { s: cum[i] + t, miss: off + Math.max(0, -t, t - l) };
    };
    let best = 0;
    for (let i = 1; i + 1 < W.length; i++) if (along(i, c).miss < along(best, c).miss) best = i;
    return pts.map(p => [p[2], along(best, p).s]);
  }
  if (surf === 'shaft' || surf === 'collar') {
    const r = surf === 'shaft' ? well.R : well.COLLAR;
    const angle = (p) => Math.atan2(p[2] - well.AXIS[1], p[0] - well.AXIS[0]);
    let mid = angle(c);
    if (surf === 'shaft' && mid < 0) mid += 2 * Math.PI;                  // воротник лежит у левого борта (угол около 0)
    return pts.map(p => {
      let d = angle(p) - mid;
      d -= 2 * Math.PI * Math.round(d / (2 * Math.PI));
      return [(mid + d) * r, p[1]];
    });
  }
  throw new Error('неизвестная поверхность ' + surf);
}

// layout: { surf: [m00, m01, m02, m10, m11, m12] } — (a, b) -> (u, v) атласа, v снизу вверх (как в OBJ)
function apply(M, layout) {
  const faces = M.faces.filter(f => f.surf);
  if (!faces.length) return 0;
  if (!M.selNames.includes(SELECTION)) M.selNames.push(SELECTION);
  const camo = M.selNames.filter(n => /^camo1$/i.test(n));
  const other = new Set(M.faces.filter(f => !f.surf).flatMap(f => f.v.map(c => c.i)));
  for (const f of faces) {
    const m = layout[f.surf];
    if (!m) throw new Error('в раскладке нет поверхности ' + f.surf);
    const ab = param(f.surf, verts(M, f));
    f.v = f.v.map((c, k) => {
      const u = m[0] * ab[k][0] + m[1] * ab[k][1] + m[2], v = 1 - (m[3] * ab[k][0] + m[4] * ab[k][1] + m[5]);
      return { ...c, uv: M.uvIds.map(() => [u, v]), uvFace: [u, v] };
    });
    f.tex = TEX;
    f.mat = MAT;
    for (const n of camo) f.sel.delete(n);
    f.sel.add(SELECTION);
    for (const c of f.v) {
      M.points[c.i].w[SELECTION] = 1;
      if (!other.has(c.i)) for (const n of camo) delete M.points[c.i].w[n];
    }
  }
  return faces.length;
}

// выгрузка добавленных граней LOD'а с их (a, b) для развёртки и запекания
function dump(M) {
  const faces = [];
  for (const f of M.faces) {
    if ([...f.sel].some(n => n.startsWith('proxy:')) || /antiwater/i.test(f.tex + ' ' + f.mat)) continue;
    const pts = verts(M, f);
    if (f.surf) {
      const n = f.v.map(c => [-c.n[0], -c.n[1], c.n[2]]);
      faces.push({ surf: f.surf, pts, n, ab: param(f.surf, pts) });
    }
  }
  return { faces };
}

module.exports = { apply, dump, param, TEX, MAT, SELECTION, name: path.basename(__filename) };
