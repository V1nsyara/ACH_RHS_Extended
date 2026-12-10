// Alpha faces to the end of every visual LOD (res *, View *), like Object Builder "Sort alpha faces".
// 2026-11-15, user: parts of the vehicle seen through its own glass are white (K53949 cab kit, K4386 Kord/DShKM turret,
// hatch platform), while the same parts seen directly and the terrain behind the glass look right. Common cause: those
// parts were appended by the build scripts AFTER the glass faces; the original MMM order has only chassis faces (never
// seen through glass) after its glass. The engine draws the sections in face order, so opaque faces must come first.
// Order: opaque, then other alpha (interior alpha decals), then glass (outermost) - each group keeps its own order.
// Used by build.js on the sandbox copies (the MLODs in addons stay as they are).
// usage: node sort_alpha.js <in.p3d> [out.p3d]
'use strict';
const mlod = require('./mlod.js');
const ALPHA = /_ca\.paa$|,ca\)$|car_light_flare|clear_empty/i;
const GLASS = /glass/i;
const rank = (f) => (GLASS.test(f.tex) || GLASS.test(f.mat)) && ALPHA.test(f.tex) ? 2 : ALPHA.test(f.tex) ? 1 : 0;

function sortLod(L) {
  const nP = L.points.length / 3, nF = L.faces.length;
  const order = L.faces.map((f, i) => i).sort((a, b) => rank(L.faces[a]) - rank(L.faces[b]) || a - b);
  if (order.every((v, i) => v === i)) return 0;
  const uvOff = []; { let o = 4; for (const f of L.faces) { uvOff.push(o); o += f.n * 8; } }
  for (const t of L.tags) {
    // #SharpEdges# = pairs of point indices (Dep3d 2.0 writes it, e.g. Ural-63095): independent of the face order
    if (t.name === '#Property#' || t.name === '#EndOfFile#' || t.name === '#SharpEdges#') continue;
    if (t.name === '#UVSet#') {
      if (t.data.length <= 4) continue;
      t.data = Buffer.concat([t.data.subarray(0, 4), ...order.map(i => t.data.subarray(uvOff[i], uvOff[i] + L.faces[i].n * 8))]);
    } else if (t.data.length === nP + nF) {
      const d = Buffer.from(t.data); order.forEach((i, j) => { d[nP + j] = t.data[nP + i]; }); t.data = d;
    } else if (t.name !== '#Mass#') throw new Error(`${L.name}: tag ${t.name} (${t.data.length} bytes) not handled`);
  }
  L.faces = order.map(i => L.faces[i]);
  return order.filter((v, i) => v !== i).length;
}

function sort(file, out = file) {
  const M = mlod.read(file); const moved = {};
  for (const L of M.lods) if (/^res |^View /.test(L.name)) { const n = sortLod(L); if (n) moved[L.name] = n; }
  if (Object.keys(moved).length) mlod.write(M, out);
  return moved;
}
module.exports = { sort, rank };
if (require.main === module) console.log(sort(process.argv[2], process.argv[3] || process.argv[2]));
