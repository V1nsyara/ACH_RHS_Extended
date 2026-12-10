// Turret faces into the body damage selection (2026-11-16).
// Config Damage mat[] swaps a material only on the faces of a HitPoints "visual" selection, by that hit point's damage.
// The hull follows HitBody (visual="zbytek"). kord_merge.js added the DShKM turret (shields, turret glass, the RHS DShKM
// and its mount) to the visual LODs without "zbytek", so a damaged ACH_Typhoon_K4386_DShKM had a holed hull and a clean
// turret. On the BM-30-D / 2S41 the turret faces are in "zbytek" already.
// Every face of a visual LOD (res, View *) with one of the materials below is added to "zbytek" (face + its points;
// zbytek is a section, not a bone). Materials outside Damage mat[] would not change anyway; the list keeps interior parts
// out. build.js applies this to the sandbox copies only. usage: node damage_sel.js <in.p3d> [out.p3d]
'use strict';
const E = require('./mlod_edit.js');
const SEL = 'zbytek';
const MATS = /\\(ach_typhoon_kord|ach_typhoon_kord_glass|dshk|tripod_dshk)\.rvmat$/i;

function fix(file, out = file) {
  const M = E.read(file); const res = [];
  for (const L of M.lods.filter(l => /^(res |View )/.test(l.name))) {
    const t = L.tags.find(x => x.name.toLowerCase() === SEL); if (!t) continue;
    const nP = L.points.length / 3; let n = 0;
    L.faces.forEach((f, i) => {
      if (!MATS.test(f.mat) || t.data[nP + i]) return;
      t.data[nP + i] = 1; for (let k = 0; k < f.n; k++) if (!t.data[f.v[k][0]]) t.data[f.v[k][0]] = 1;
      n++;
    });
    if (n) res.push(`${L.name} +${n}`);
  }
  if (res.length) E.write(M, out);
  return res;
}

if (require.main === module) { const [, , inp, out] = process.argv; console.log(fix(inp, out || inp).join(', ') || 'nothing to add'); }
module.exports = { fix };
