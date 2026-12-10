// Missing reflector points in the Memory LOD (2026-11-16).
// The Reflectors of config.cpp (ACH_Typhoon_K4386_BM30D_base, inherited by every Typhoon) use "P svetlo" (RSvetla,
// Right2) and "cargo_light_1" / "cargo_light_1_dir" (cargo_light_1). The K4386 Memory LOD (already in the original
// MMM_KamAZ_4386) has neither: the engine puts such a light at the model origin (autocenter=0 -> on the ground under the
// middle of the truck), so the right headlight and the blue cargo light shone from under the floor of every K4386-based
// model (K4386, BM-30-D, DShKM, 2S41). The K-53949 has its own points (k53949_build.js / k53949_lights.js) and is skipped.
//  - "P svetlo" = mirror of "l svetlo" (x -> -x), in the same bones as "l svetlo" (shortlights);
//  - "cargo_light_1" / "_dir" on the cab ceiling above the driver proxy, as high as cabin_light / cabin_light_dir, in the
//    bone of cabin_light (model.cfg cabinlights_hide hides selection "cabin_light"), so the light is switched with it.
// build.js applies this to the sandbox copies only. usage: node memory_lights.js <in.p3d> [out.p3d]
'use strict';
const E = require('./mlod_edit.js');

function fix(file, out = file) {
  const M = E.read(file);
  const mem = M.lods.find(l => l.name === 'Memory'); if (!mem) return [];
  const sels = () => E.selections(mem);
  const find = (n) => sels().find(s => s.name.toLowerCase() === n.toLowerCase());
  const bonesOf = (pi, own) => sels().filter(s => s.pts.includes(pi) && !own.includes(s.name.toLowerCase())).map(s => s.name);
  const added = [];

  const L = find('l svetlo');
  if (L && !find('p svetlo')) {
    const pi = L.pts[0], p = E.pt(mem, pi);
    const bones = bonesOf(pi, ['l svetlo']);
    E.appendGeometry(mem, { points: [[-p[0], p[1], p[2]]], faces: [], pointSels: Object.fromEntries(['P svetlo', ...bones].map(n => [n, [0]])) });
    added.push(`P svetlo(${bones.join(',')})`);
  }

  const cab = find('cabin_light'), cabDir = find('cabin_light_dir');
  if (cab && cabDir && !find('cargo_light_1')) {
    const R0 = M.lods.find(l => l.name === 'res 0');
    const drv = R0 && E.selections(R0).find(s => /^proxy:.*\\driver\.\d+$/i.test(s.name));
    if (!drv) throw new Error(file + ': no driver proxy in res 0');
    const z = E.pt(R0, drv.pts[0])[2];
    const pos = cab.pts.find(i => !cabDir.pts.includes(i)), dir = cabDir.pts[0];
    const [px, py] = E.pt(mem, pos), [, dy] = E.pt(mem, dir);
    const bone = cab.name; // the cabin_light selection is also the bone hidden by cabinlights_hide
    E.appendGeometry(mem, { points: [[px, py, z], [px, dy, z]], faces: [], pointSels: { cargo_light_1: [0], cargo_light_1_dir: [1], [bone]: [0, 1] } });
    added.push(`cargo_light_1(${bone}) z=${z.toFixed(2)}`);
  }

  if (added.length) E.write(M, out);
  return added;
}

if (require.main === module) { const [, , inp, out] = process.argv; console.log(fix(inp, out || inp).join(' ') || 'nothing to add'); }
module.exports = { fix };
