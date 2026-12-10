// Разрушенные колёса К-53949 (проверка 2026-12-09, AUDIT_2026-12-09.md): visual узлов колёс ссылался на выделения
// wheel_X_Y_hide, которых в модели не было, и пробитое колесо выглядело целым. Как у Урала: целое колесо — в
// wheel_X_Y_hide, рваная копия — в wheel_X_Y_unhide (анимации wheel_X_Y_destruct* в model_k53949.cfg).
// Копия берётся из облегчённой сетки колеса (res 2), покрышка смята к диску неровно. Шаг vehicle.json.
'use strict';
const E = require('../../../_kit/lib/mlod_edit.js');

const WHEELS = ['1_1', '1_2', '2_1', '2_2'];
const RIM = 0.62;   // диск: доля наружного радиуса

function wheels(file) {
  if (!/K53949/i.test(file)) return [];
  const M = E.read(file);
  const mem = M.lods.find(l => l.name === 'Memory');
  const visual = M.lods.filter(l => /^(res |View )/.test(l.name));
  const find = (L, n) => E.selections(L).find(s => s.name.toLowerCase() === n);
  const light = visual.find(l => l.name === 'res 2');
  const done = [];
  for (const w of WHEELS) {
    const axis = find(mem, `wheel_${w}_axis`);
    if (!axis) continue;
    const c = E.pt(mem, axis.pts[0]);
    // сетка для копии снимается до правок
    const take = (L) => { const s = find(L, `wheel_${w}`); return s && s.faces.length ? { L, faces: s.faces.map(i => L.faces[i]) } : null; };
    const src = new Map(visual.map(L => [L, take(L)]));
    const lightSrc = light && take(light);
    for (const L of visual) {
      const own = src.get(L);
      if (!own || find(L, `wheel_${w}_unhide`)) continue;
      const mesh = lightSrc && own.faces.length > lightSrc.faces.length ? lightSrc : own;
      const R = Math.max(...mesh.faces.flatMap(f => [...Array(f.n).keys()].map(k => { const p = E.pt(mesh.L, f.v[k][0]); return Math.hypot(p[1] - c[1], p[2] - c[2]); })));
      const bend = (p) => {
        const dy = p[1] - c[1], dz = p[2] - c[2], r = Math.hypot(dy, dz), rim = R * RIM;
        if (r <= rim) return p.slice();
        const a = Math.atan2(dz, dy), t = (r - rim) / (R - rim);
        const torn = Math.min(0.95, Math.max(0.2, 0.55 + 0.35 * Math.sin(5 * a + 1.3) * Math.sin(3 * a + 0.4) + 0.12 * Math.sin(11 * a)));
        const k = (r - (r - rim) * torn * 0.8) / r;
        return [p[0] + 0.05 * Math.sin(7 * a) * t, c[1] + dy * k, c[2] + dz * k];
      };
      const index = new Map(), points = [];
      const local = (pi) => { if (!index.has(pi)) { index.set(pi, points.length); points.push(bend(E.pt(mesh.L, pi))); } return index.get(pi); };
      const faces = mesh.faces.map(f => {
        const k = [...Array(f.n).keys()];
        return {
          v: k.map(i => local(f.v[i][0])), uv: k.map(i => [f.v[i][2], f.v[i][3]]),
          n: k.map(i => { const j = f.v[i][1] * 3; return [mesh.L.normals[j], mesh.L.normals[j + 1], mesh.L.normals[j + 2]]; }),
          tex: f.tex, mat: f.mat, sels: [`wheel_${w}`, `wheel_${w}_unhide`],
        };
      });
      // целое колесо — в wheel_X_Y_hide (точки и грани), копия добавляется после
      const body = find(L, `wheel_${w}`);
      L.tags.splice(L.tags.findIndex(t => t.name.startsWith('#')), 0, { active: 1, name: `wheel_${w}_hide`, data: Buffer.from(body.tag.data) });
      E.appendGeometry(L, { points, faces });
      done.push(`${L.name} ${w}`);
    }
  }
  if (done.length) E.write(M, file);
  return done.length ? [`${done.length} копий колёс`] : [];
}

module.exports = { wheels };
