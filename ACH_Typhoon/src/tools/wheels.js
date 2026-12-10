// Wheels (proxies of the KamAZ): clean the decompiled MLOD for Binarize.
// The decompile holds the shadow LODs several times: the author's ones and the shadow-buffer copies Binarize appended
// after the Geometry LOD. They are Binarize-processed (split points, zero-area edge quads) and must not go back into
// Binarize, so all of them are dropped and rebuilt from the author's meshes, un-processed:
//   10000 / 10010 <- the author's "Shadow 10000" / "Shadow 10010": points welded, zero-area and duplicate triangles
//                    dropped, oriented like the visual LODs (negative signed volume). Must come out closed.
//   11000 / 11010 <- the same two meshes (in the original the shadow buffer was a copy of the shadow volume).
// 2026-11-17: the first rebuild used a closed cylinder (nearly the full tyre width) for the volume and the res 4 / res 7
// visual meshes for the buffer. In game the wheels flickered while driving: the buffer lay on the visible tyre surface
// (self-shadowing that crawls as the wheel turns) and the hub sat inside the cylinder (always in shadow under the
// volume). The author's mesh is a lathe of the tyre profile with the hub recess, 2.5 cm inside the tread.
// usage: node wheels.js <in mlod.p3d> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, outFile] = process.argv;
const M = E.read(inFile);
const tmpl = M.lods.find(l => l.name === 'Geometry');
const sub = (a, b) => a.map((x, k) => x - b[k]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

function authorMesh(name) {
  const S = M.lods.find(l => l.name === name); if (!S) throw new Error('no ' + name);
  const key = (p) => p.map(x => Math.round(x * 2e4)).join(',');
  const map = new Map(), pts = [], nP = S.points.length / 3, rep = new Int32Array(nP);
  for (let i = 0; i < nP; i++) { const p = E.pt(S, i), k = key(p); if (!map.has(k)) { map.set(k, pts.length); pts.push(p); } rep[i] = map.get(k); }
  let tris = []; const seen = new Set();
  for (const f of S.faces) { const v = f.v.slice(0, f.n).map(x => rep[x[0]]);
    for (let k = 1; k + 1 < v.length; k++) { const t = [v[0], v[k], v[k + 1]]; if (new Set(t).size < 3) continue;
      if (Math.hypot(...cross(sub(pts[t[1]], pts[t[0]]), sub(pts[t[2]], pts[t[0]]))) < 1e-9) continue;
      const kk = [...t].sort((a, b) => a - b).join('_'); if (seen.has(kk)) continue; seen.add(kk); tris.push(t); } }
  // closed, manifold, consistently wound — otherwise stop (an open shadow volume hangs Binarize / renders garbage)
  const ed = new Map(); for (const t of tris) for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3], kk = a < b ? `${a}_${b}` : `${b}_${a}`; const e = ed.get(kk) || [0, 0]; e[a < b ? 0 : 1]++; ed.set(kk, e); }
  const bad = [...ed.values()].filter(e => e[0] !== 1 || e[1] !== 1).length;
  if (bad) throw new Error(`${name}: ${bad} open / non-manifold / mis-wound edges`);
  // visual-LOD winding of this model: negative signed volume
  const vol = tris.reduce((s, t) => { const [p, q, w] = t.map(i => pts[i]); return s + (p[0] * (q[1] * w[2] - q[2] * w[1]) - p[1] * (q[0] * w[2] - q[2] * w[0]) + p[2] * (q[0] * w[1] - q[1] * w[0])) / 6; }, 0);
  if (vol > 0) tris = tris.map(t => [t[0], t[2], t[1]]);
  return { pts, tris, vol: Math.abs(vol) };
}
function lod(mesh, res, props) {
  const { pts, tris } = mesh, nP = pts.length, nF = tris.length;
  const L = { major: tmpl.major, minor: tmpl.minor, flags: tmpl.flags, points: new Float32Array(pts.flat()), pflags: new Uint32Array(nP), normals: new Float32Array([0, 1, 0]),
    faces: tris.map(t => ({ n: 3, v: [[t[0], 0, 0, 0], [t[1], 0, 0, 0], [t[2], 0, 0, 0], [0, 0, 0, 0]], flags: 0, tex: '', mat: '' })), tags: [], res, name: E.lodName(res) };
  L.tags.push({ active: 1, name: '#UVSet#', data: Buffer.alloc(4 + nF * 24) }, { active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) });
  E.setProps(L, props); return L;
}
const S0 = authorMesh('Shadow 10000'), S10 = authorMesh('Shadow 10010');
const dropped = M.lods.filter(l => l.res >= 1e4 && l.res < 2e4).length;
M.lods = M.lods.filter(l => !(l.res >= 1e4 && l.res < 2e4));
const gi = M.lods.indexOf(tmpl);
M.lods.splice(gi, 0, lod(S0, 10000, {}), lod(S10, 10010, { lodnoshadow: 1 }));
M.lods.push(lod(S0, 11000, {}), lod(S10, 11010, { lodnoshadow: 1 }));
E.write(M, outFile);
console.log(`${inFile.split(/[\\/]/).pop()}: ${dropped} decompiled shadow LODs dropped; author's 10000 ${S0.pts.length} pts / ${S0.tris.length} tris (vol ${S0.vol.toFixed(3)}), 10010 ${S10.pts.length} / ${S10.tris.length}; LODs: ${M.lods.map(l => l.name).join(', ')}`);
