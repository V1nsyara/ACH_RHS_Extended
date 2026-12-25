// Этап 4: нанести свою краску на модель этапа 3 (только res 1; остальные LOD — этап 6).
// node paint_build.js <модель этапа 3.p3d> <донор m1152.p3d> <uv/own_uv.json> <выход.p3d>
// Свои грани: атлас ach_hmmwv_hk, UV из развёртки, выделение camo_hk вместо выделений краски донора (zbytek остаётся).
// Грани из M119: та же развёртка, свои текстура и rvmat, выделение camo_hk_gun. Геометрия, кости и порядок граней
// не меняются.
'use strict';
const fs = require('fs'), path = require('path');
const M = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { misplaced } = require('../../../../_kit/lib/face_order.js');
const P = require('./paint_parts.js');

const DATA = 'ach_hmmwv\\data\\ach_hmmwv_hk';
const OWN = { sel: 'camo_hk', tex: DATA + '_wdl_co.paa', mat: DATA + '.rvmat' };
const GUN = { sel: 'camo_hk_gun', tex: DATA + '_m119_wdl_co.paa', mat: DATA + '_m119.rvmat' };
const DONOR_KEY = 'rhsusf_m1151_ext_d_co.paa|rhsusf_m1151_ext.rvmat';        // место своих граней в порядке RHS
const ORDER = {
  keepRuns: true,
  alias: { 'ach_hmmwv_hk_wdl_co.paa|ach_hmmwv_hk.rvmat': DONOR_KEY, 'ach_hmmwv_hk_m119_wdl_co.paa|ach_hmmwv_hk_m119.rvmat': DONOR_KEY },
};

function paint(model, reference, layout) {
  const li = model.lods.findIndex(l => l.name === 'res 1');
  const mesh = G.fromLod(model.lods[li]);
  const ref = reference.lods.find(l => l.name === 'res 1');
  const { gun, bodies } = P.split(mesh, G.fromLod(ref));
  if (bodies.length !== layout.bodies.length) throw new Error(`тел ${bodies.length}, в развёртке ${layout.bodies.length}: пересоберите её (stage4_render.sh)`);
  const set = (f, spec) => {
    f.tex = spec.tex;
    f.mat = spec.mat;
    for (const n of [...f.sel]) if (/^camo\d*$/i.test(n)) f.sel.delete(n);
    f.sel.add(spec.sel);
    for (const c of f.v) {
      const w = mesh.points[c.i].w;
      for (const n of Object.keys(w)) if (/^camo\d*$/i.test(n)) delete w[n];
      w[spec.sel] = 1;
    }
    if (!mesh.selNames.includes(spec.sel)) mesh.selNames.push(spec.sel);
  };
  let own = 0;
  bodies.forEach((b, id) => {
    const L = layout.bodies[id];
    const at = b.hi.map((v, k) => (v + b.lo[k]) / 2);
    if (L.bone !== b.bone || L.uv.length !== b.faces.length || at.some((v, k) => Math.abs(v - L.center[k]) > 1e-3))
      throw new Error(`тело ${id} (${b.bone}) не то, что в развёртке: пересоберите её`);
    b.faces.forEach((f, i) => {
      if (L.uv[i].length !== f.v.length) throw new Error(`тело ${id}, грань ${i}: другое число вершин`);
      f.v.forEach((c, j) => {
        const uv = [L.uv[i][j][0], 1 - L.uv[i][j][1]];
        c.uvFace = uv.slice();
        c.uv = mesh.uvIds.map(() => uv.slice());
      });
      set(f, OWN);
      own++;
    });
  });
  for (const f of gun) set(f, GUN);
  // своих точек нет ни в одной грани донора: чужие выделения краски не тронуты
  const painted = new Set([...bodies.flatMap(b => b.faces), ...gun]);
  const ownPts = new Set([...painted].flatMap(f => f.v.map(c => c.i)));
  for (const f of mesh.faces) if (!painted.has(f) && f.v.some(c => ownPts.has(c.i))) throw new Error('точка общая со гранью донора');
  model.lods[li] = G.toLod(mesh, () => true);
  return { own, gun: gun.length, order: misplaced(model.lods[li], ref, ORDER) };
}

if (require.main === module) {
  const [IN, DONOR, UV, OUT] = process.argv.slice(2);
  if (!OUT) throw new Error('node paint_build.js <model.p3d> <donor.p3d> <own_uv.json> <out.p3d>');
  const model = M.read(IN);
  const r = paint(model, M.read(DONOR), JSON.parse(fs.readFileSync(UV, 'utf8')));
  fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
  M.write(model, OUT);
  console.log(`свои грани ${r.own} -> ${OWN.sel}, из M119 ${r.gun} -> ${GUN.sel}; порядок материалов против донора: ${r.order || 'без нарушений'}`);
}

module.exports = { paint, ORDER, OWN, GUN, DONOR_KEY };
