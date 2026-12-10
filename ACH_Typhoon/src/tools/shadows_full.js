// Shadow LODs for a WHOLE KamAZ-4386 (no cut; the 2S41 uses step3_shadows.js of its own pipeline).
// The decompiled shadow volumes are Binarize-processed (degenerate edge quads) and hang Binarize, so:
//   10000 + 10010 <- the author's "Shadow 10010" un-processed: points welded, zero-area triangles dropped, only
//                    SAME-winding duplicates removed (back-to-back pairs are thin double-sided plates), every closed
//                    piece oriented like the visual LODs (negative signed volume), T-junctions split, holes filled.
//                    Bones (wheels, doors, turret) kept.
//   11000 / 11010 <- res 2 / res 4 meshes, untextured, without glass/flare faces and non-wheel proxies.
// usage: node shadows_full.js <in.p3d> <mlod with the original Shadow 10010> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, srcFile, outFile] = process.argv;
const M = E.read(inFile), SRC = E.read(srcFile);
const log = [];
const sub = (a, b) => a.map((x, k) => x - b[k]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// ---------------- recover the author's shadow mesh
const S0 = SRC.lods.find(l => l.name === 'Shadow 10010');
const sels0 = E.selections(S0).filter(s => !s.name.startsWith('#') && !/^component/i.test(s.name) && !s.name.startsWith('proxy'));
const nP0 = S0.points.length / 3;
const key = (p) => p.map(x => Math.round(x * 2e4)).join(',');
const map = new Map(), pts = [], vb = []; const rep = new Int32Array(nP0);
for (let i = 0; i < nP0; i++) { const p = E.pt(S0, i), k = key(p); if (!map.has(k)) { map.set(k, pts.length); pts.push(p); vb.push(new Set()); } rep[i] = map.get(k); }
for (const s of sels0) for (const p of s.pts) vb[rep[p]].add(s.name);
let tris = []; const seen = new Set();
for (const f of S0.faces) { const v = f.v.slice(0, f.n).map(x => rep[x[0]]); for (let k = 1; k + 1 < v.length; k++) { const t = [v[0], v[k], v[k + 1]]; if (new Set(t).size < 3) continue;
  if (Math.hypot(...cross(sub(pts[t[1]], pts[t[0]]), sub(pts[t[2]], pts[t[0]]))) < 1e-9) continue;
  const i0 = t.indexOf(Math.min(...t)); const kk = [t[i0], t[(i0 + 1) % 3], t[(i0 + 2) % 3]].join('_'); if (seen.has(kk)) continue; seen.add(kk); tris.push(t); } }
log.push(`author's shadow: ${pts.length} points, ${tris.length} triangles`);

// ---------------- repair
{
  const par2 = new Int32Array(pts.length).map((_, i) => i); const f2 = (x) => { while (par2[x] !== x) { par2[x] = par2[par2[x]]; x = par2[x]; } return x; };
  for (const t of tris) { par2[f2(t[0])] = f2(t[1]); par2[f2(t[1])] = f2(t[2]); }
  const vol = new Map(); for (const t of tris) { const r = f2(t[0]); vol.set(r, (vol.get(r) || 0) + dot(pts[t[0]], cross(pts[t[1]], pts[t[2]])) / 6); }
  let flipped = 0; tris = tris.map(t => { if (vol.get(f2(t[0])) > 0) { flipped++; return [t[0], t[2], t[1]]; } return t; });
  let tj = 0;
  for (let pass = 0; pass < 5; pass++) {
    const hs = new Set(); for (const t of tris) for (let k = 0; k < 3; k++) hs.add(`${t[k]}_${t[(k + 1) % 3]}`);
    const openV = new Set(); for (const t of tris) for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3]; if (!hs.has(`${b}_${a}`)) { openV.add(a); openV.add(b); } }
    let changed = false; const out2 = [];
    for (const t of tris) {
      let split = null;
      for (let k = 0; k < 3 && !split; k++) { const a = t[k], b = t[(k + 1) % 3]; if (hs.has(`${b}_${a}`)) continue;
        const ab = sub(pts[b], pts[a]), L2 = dot(ab, ab);
        for (const mv of openV) { if (mv === a || mv === b || t.includes(mv)) continue; const am = sub(pts[mv], pts[a]); const s = dot(am, ab) / L2;
          if (s <= 1e-4 || s >= 1 - 1e-4) continue; const off = sub(am, ab.map(x => x * s)); if (Math.hypot(...off) < 1e-4) { split = [k, mv]; break; } } }
      if (!split) { out2.push(t); continue; }
      const [k, mv] = split; const a = t[k], b = t[(k + 1) % 3], c = t[(k + 2) % 3];
      out2.push([a, mv, c], [mv, b, c]); changed = true; tj++;
    }
    tris = out2; if (!changed) break;
  }
  const has = new Set(); for (const t of tris) for (let k = 0; k < 3; k++) has.add(`${t[k]}_${t[(k + 1) % 3]}`);
  const nxt = new Map(); for (const t of tris) for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3]; if (!has.has(`${b}_${a}`)) nxt.set(b, a); }
  const vis = new Set(); let holes = 0, holeTris = 0;
  for (const s of nxt.keys()) { if (vis.has(s)) continue; const loop = []; let v = s; while (v !== undefined && !vis.has(v)) { vis.add(v); loop.push(v); v = nxt.get(v); }
    if (v !== s || loop.length < 3) continue;
    { let A = [0, 0, 0]; for (let i = 0; i < loop.length; i++) A = A.map((x, k) => x + cross(pts[loop[i]], pts[loop[(i + 1) % loop.length]])[k]); if (Math.hypot(...A) < 1e-8) continue; }
    const c = [0, 1, 2].map(k => loop.reduce((a, i) => a + pts[i][k], 0) / loop.length); const ci = pts.length; pts.push(c); vb.push(new Set(vb[loop[0]]));
    for (let i = 0; i < loop.length; i++) tris.push([loop[i], loop[(i + 1) % loop.length], ci]); holes++; holeTris += loop.length; }
  log.push(`repair: ${flipped} triangles re-oriented, ${tj} T-junction split(s), ${holes} hole(s) filled with ${holeTris} triangles`);
}

// ---------------- build the shadow LODs
const used = new Int32Array(pts.length).fill(-1); const P2 = []; tris.forEach(t => t.forEach(v => { if (used[v] < 0) { used[v] = P2.length; P2.push(v); } }));
const tmpl = M.lods.find(l => l.name === 'Geometry');
function shadowLod(res, props) {
  const nP = P2.length, nF = tris.length;
  const L = { major: tmpl.major, minor: tmpl.minor, flags: tmpl.flags, points: new Float32Array(nP * 3), pflags: new Uint32Array(nP), normals: new Float32Array([0, 1, 0]),
    faces: tris.map(t => ({ n: 3, v: [[used[t[0]], 0, 0, 0], [used[t[1]], 0, 0, 0], [used[t[2]], 0, 0, 0], [0, 0, 0, 0]], flags: 0, tex: '', mat: '' })), tags: [], res, name: E.lodName(res) };
  P2.forEach((v, i) => L.points.set(pts[v], i * 3));
  for (const n of [...new Set(P2.flatMap(v => [...vb[v]]))]) { const d = Buffer.alloc(nP + nF); P2.forEach((v, i) => { if (vb[v].has(n)) d[i] = 1; }); L.tags.push({ active: 1, name: n, data: d }); }
  L.tags.push({ active: 1, name: '#UVSet#', data: Buffer.alloc(4 + nF * 24) });
  L.tags.push({ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) }); E.setProps(L, props);
  return L;
}
function bufferFrom(srcName, res, props) {
  const isWheelProxy = (n) => /^proxy:.*kamaz_wheel_[lr]\.\d+$/i.test(n);
  const S = M.lods.find(l => l.name === srcName); const prox = new Set(); E.selections(S).filter(x => x.name.startsWith('proxy:') && !isWheelProxy(x.name)).forEach(x => x.faces.forEach(f => prox.add(f)));
  const V = E.copyLod(S, (i) => !prox.has(i) && !/r2t|clear_empty|car_light_flare|glass/i.test(S.faces[i].tex));
  V.faces.forEach(f => { f.tex = ''; f.mat = ''; });
  E.dropTags(V, E.selections(V).filter(s => (/^proxy:/.test(s.name) && !isWheelProxy(s.name)) || /^(glass\d|zbytek|camo\d*|clan|clan_sign)$/i.test(s.name) || (!s.pts.length && !s.faces.length)).map(s => s.name));
  V.tags = V.tags.filter(t => !(t.name === '#UVSet#' && t.data.length > 4 && t.data.readUInt32LE(0) !== 0));
  V.res = res; V.name = E.lodName(res); E.setProps(V, props); return V;
}
M.lods = M.lods.filter(l => !(l.res >= 1e4 && l.res < 2e4));
const sv0 = shadowLod(10000, { autocenter: 0 }), sv10 = shadowLod(10010, { lodnoshadow: 1, autocenter: 0 });
const vp = M.lods.findIndex(l => l.name === 'View Pilot'); M.lods.splice(vp + 1, 0, sv0, sv10);
M.lods.push(bufferFrom('res 2', 11000, { autocenter: 0 }), bufferFrom('res 4', 11010, { lodnoshadow: 1, autocenter: 0 }));
E.write(M, outFile);
log.push(`shadow 10000/10010: ${P2.length} points, ${tris.length} triangles, bones: ${E.selections(sv0).map(s => s.name).join(' ')}`);
console.log(log.join('\n'));
