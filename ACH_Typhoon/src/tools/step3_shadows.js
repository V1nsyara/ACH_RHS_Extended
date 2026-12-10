// Step 3b: shadow LODs.
//   10000 + 10010 <- the AUTHOR'S shadow volume (decompiled "Shadow 10010", un-processed: zero-area edge faces removed,
//                    points welded), which sits slightly inside the body. Building shadows from Fire Geometry plates
//                    made them touch/poke out of the visual surface -> dark self-shadow patches in game.
//                    BM-30-D turret parts removed; everything behind the bulkhead (z > ZS, except wheels) cut off and
//                    capped (ear-clipped section loops); the low rear is re-filled with three boxes kept 3 cm inside
//                    the visual surfaces (two low side boxes + floor slab). Wheels/doors keep their bones.
//   11000 / 11010 <- res 2 / res 4 meshes without textures (as before).
// The turret's own shadow hulls are added in step 4 (inset there).
// usage: node step3_shadows.js <in.p3d (step 3a)> <source mlod with the original Shadow 10010> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, srcFile, outFile] = process.argv;
const M = E.read(inFile), SRC = E.read(srcFile);
const ZS = 1.0, ZREAR = 1.90, YFLOOR = 1.04, YSIDE = 1.62, XIN = 0.70, YSIDE0 = 1.50;   // all 3 cm inside the visual walls/floor (checked with section2.js)
const TURRET = /^(otocvez|otochlaven|recoil|zbran|vez)$/i;
const log = [];

// ---------------- recover the author's shadow mesh
const S0 = SRC.lods.find(l => l.name === 'Shadow 10010');
const sels0 = E.selections(S0).filter(s => !s.name.startsWith('#') && !/^component/i.test(s.name) && !s.name.startsWith('proxy'));
const nP0 = S0.points.length / 3;
const key = (p) => p.map(x => Math.round(x * 2e4)).join(',');
const map = new Map(), pts = [], vb = []; const rep = new Int32Array(nP0);
for (let i = 0; i < nP0; i++) { const p = E.pt(S0, i), k = key(p); if (!map.has(k)) { map.set(k, pts.length); pts.push(p); vb.push(new Set()); } rep[i] = map.get(k); }
for (const s of sels0) for (const p of s.pts) vb[rep[p]].add(s.name);
const sub = (a, b) => a.map((x, k) => x - b[k]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
let tris = []; const seen = new Set();
for (const f of S0.faces) { const v = f.v.slice(0, f.n).map(x => rep[x[0]]); for (let k = 1; k + 1 < v.length; k++) { const t = [v[0], v[k], v[k + 1]]; if (new Set(t).size < 3) continue;
  if (Math.hypot(...cross(sub(pts[t[1]], pts[t[0]]), sub(pts[t[2]], pts[t[0]]))) < 1e-9) continue;
  // drop only duplicates with the SAME winding; back-to-back pairs are the author's thin double-sided plates (closed)
  const i0 = t.indexOf(Math.min(...t)); const kk = [t[i0], t[(i0 + 1) % 3], t[(i0 + 2) % 3]].join('_'); if (seen.has(kk)) continue; seen.add(kk); tris.push(t); } }
// components; drop the BM-30-D turret
const par = new Int32Array(pts.length).map((_, i) => i); const find = (x) => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
for (const t of tris) { par[find(t[0])] = find(t[1]); par[find(t[1])] = find(t[2]); }
const compBones = new Map(); tris.forEach(t => { const r = find(t[0]); if (!compBones.has(r)) compBones.set(r, new Set()); t.forEach(v => vb[v].forEach(b => compBones.get(r).add(b))); });
const isTurret = (r) => [...compBones.get(r)].some(b => TURRET.test(b));
const isWheel = (r) => [...compBones.get(r)].some(b => /^wheel_/i.test(b));
const before = tris.length; tris = tris.filter(t => !isTurret(find(t[0])));
log.push(`author's shadow: ${pts.length} points, ${before} triangles; BM-30-D turret removed (-${before - tris.length} triangles)`);

// ---------------- cut z > ZS (wheels protected) and cap
const cache = new Map();
const cut = (a, b) => { const k = a < b ? `${a}_${b}` : `${b}_${a}`; if (cache.has(k)) return cache.get(k);
  const pa = pts[a], pb = pts[b], t = (ZS - pa[2]) / (pb[2] - pa[2]); const q = pa.map((x, i) => x + (pb[i] - x) * t); q[2] = ZS;
  const idx = pts.length; pts.push(q); vb.push(new Set(pa[2] <= ZS ? vb[a] : vb[b])); cache.set(k, idx); return idx; };
const out = [];
for (const t of tris) {
  if (isWheel(find(t[0])) || t.every(v => pts[v][2] <= ZS)) { out.push(t); continue; }
  if (t.every(v => pts[v][2] >= ZS)) continue;
  const poly = [];
  for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3], da = pts[a][2] - ZS, db = pts[b][2] - ZS; if (da <= 0) poly.push(a); if ((da < 0 && db > 0) || (da > 0 && db < 0)) poly.push(cut(a, b)); }
  for (let k = 1; k + 1 < poly.length; k++) out.push([poly[0], poly[k], poly[k + 1]]);
}
tris = out;
// boundary edges on the plane -> loops (reversed direction) -> ear clipping in (x, y)
const use = new Map(); for (const t of tris) for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3]; use.set(`${a}_${b}`, 1); }
const next = new Map();
for (const t of tris) for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3];
  if (!use.has(`${b}_${a}`) && Math.abs(pts[a][2] - ZS) < 1e-6 && Math.abs(pts[b][2] - ZS) < 1e-6) next.set(b, a); }
const loops = []; const visited = new Set();
for (const s of next.keys()) { if (visited.has(s)) continue; const loop = []; let v = s; while (v !== undefined && !visited.has(v)) { visited.add(v); loop.push(v); v = next.get(v); } if (loop.length >= 3) loops.push(loop); }
const area2 = (L) => { let a = 0; for (let i = 0; i < L.length; i++) { const p = pts[L[i]], q = pts[L[(i + 1) % L.length]]; a += p[0] * q[1] - q[0] * p[1]; } return a; };
function earClip(loop) {
  const V = loop.slice(); const res = []; const s = Math.sign(area2(V));
  const cr = (a, b, c) => (pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1]) - (pts[b][1] - pts[a][1]) * (pts[c][0] - pts[a][0]);
  const inside = (p, a, b, c) => { const d1 = cr(a, b, p) * s, d2 = cr(b, c, p) * s, d3 = cr(c, a, p) * s; return d1 > 1e-12 && d2 > 1e-12 && d3 > 1e-12; };
  let guard = 0;
  while (V.length > 3 && guard++ < 100000) {
    let clipped = false;
    for (let i = 0; i < V.length; i++) { const a = V[(i + V.length - 1) % V.length], b = V[i], c = V[(i + 1) % V.length];
      if (cr(a, b, c) * s <= 1e-12) continue; if (V.some(p => p !== a && p !== b && p !== c && inside(p, a, b, c))) continue;
      res.push([a, b, c]); V.splice(i, 1); clipped = true; break; }
    if (!clipped) { V.splice(0, 1); }   // degenerate remainder
  }
  if (V.length === 3) res.push(V.slice());
  return res;
}
let capTris = 0; let bb = [1e9, -1e9, 1e9, -1e9];
for (const L of loops) { const T = earClip(L); tris.push(...T); capTris += T.length; for (const v of L) { bb = [Math.min(bb[0], pts[v][0]), Math.max(bb[1], pts[v][0]), Math.min(bb[2], pts[v][1]), Math.max(bb[3], pts[v][1])]; } }
log.push(`cut at z = ${ZS}: ${loops.length} section loop(s), ${capTris} cap triangles; section x ${bb[0].toFixed(2)}..${bb[1].toFixed(2)}, y ${bb[2].toFixed(2)}..${bb[3].toFixed(2)}`);

// ---------------- low rear: floor slab + two side boxes (inside the visual surfaces)
// orientation: this model's faces have cross product pointing INSIDE -> list box faces clockwise seen from outside
function box(x0, x1, y0, y1, z0, z1) {
  const b = pts.length; for (const x of [x0, x1]) for (const y of [y0, y1]) for (const z of [z0, z1]) { pts.push([x, y, z]); vb.push(new Set()); }
  const P = (i, j, k) => b + i * 4 + j * 2 + k;   // i:x j:y k:z
  const quads = [[P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], [P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)],
    [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], [P(0, 1, 0), P(0, 1, 1), P(1, 1, 1), P(1, 1, 0)],
    [P(0, 0, 0), P(0, 1, 0), P(1, 1, 0), P(1, 0, 0)], [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)]];   // CCW from outside
  for (const q of quads) { const r = q.slice().reverse(); tris.push([r[0], r[1], r[2]], [r[0], r[2], r[3]]); }
}
// width from the low rear boxes' outer walls (|x| = 1.16), NOT from the section (that is the wheel-arch flare, 1.27):
// boxes sticking out of the visual walls shadowed the rear-left side in game
const XOUT = 1.13;
const X0 = Math.max(bb[0], -XOUT), X1 = Math.min(bb[1], XOUT), Y0 = bb[2] + 0.03;
const XFLOOR = 0.80;   // the floor slab stays between the rear wheel wells (inner well wall |x| = 0.84; wheels below)
box(-XFLOOR, XFLOOR, Y0, YFLOOR, ZS, ZREAR);
box(XIN, X1, YSIDE0, YSIDE, ZS, ZREAR);
box(X0, -XIN, YSIDE0, YSIDE, ZS, ZREAR);
log.push(`rear boxes: floor x ±${XFLOOR} y ${Y0.toFixed(2)}..${YFLOOR}, sides |x| ${XIN}..${X1.toFixed(2)} y ${YSIDE0}..${YSIDE}, z ${ZS}..${ZREAR}`);

// ---------------- repair: orientation like the visual LODs (negative signed volume), fill small holes
{
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const par2 = new Int32Array(pts.length).map((_, i) => i); const f2 = (x) => { while (par2[x] !== x) { par2[x] = par2[par2[x]]; x = par2[x]; } return x; };
  for (const t of tris) { par2[f2(t[0])] = f2(t[1]); par2[f2(t[1])] = f2(t[2]); }
  const vol = new Map(); for (const t of tris) { const r = f2(t[0]); vol.set(r, (vol.get(r) || 0) + dot(pts[t[0]], cross(pts[t[1]], pts[t[2]])) / 6); }
  let flipped = 0; tris = tris.map(t => { if (vol.get(f2(t[0])) > 0) { flipped++; return [t[0], t[2], t[1]]; } return t; });
  // T-junctions: an open edge a->b with a vertex m of other open edges lying on it -> split that triangle at m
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
  // holes: directed edges without their opposite -> loops -> fan around the loop centroid (new point)
  const has = new Set(); for (const t of tris) for (let k = 0; k < 3; k++) has.add(`${t[k]}_${t[(k + 1) % 3]}`);
  const nxt = new Map(); for (const t of tris) for (let k = 0; k < 3; k++) { const a = t[k], b = t[(k + 1) % 3]; if (!has.has(`${b}_${a}`)) nxt.set(b, a); }
  const vis = new Set(); let holes = 0, holeTris = 0;
  for (const s of nxt.keys()) { if (vis.has(s)) continue; const loop = []; let v = s; while (v !== undefined && !vis.has(v)) { vis.add(v); loop.push(v); v = nxt.get(v); }
    if (v !== s || loop.length < 3) continue;   // only closed loops
    { let A = [0, 0, 0]; for (let i = 0; i < loop.length; i++) A = A.map((x, k) => x + cross(pts[loop[i]], pts[loop[(i + 1) % loop.length]])[k]); if (Math.hypot(...A) < 1e-8) continue; }   // degenerate (collinear)
    const c = [0, 1, 2].map(k => loop.reduce((a, i) => a + pts[i][k], 0) / loop.length); const ci = pts.length; pts.push(c); vb.push(new Set(vb[loop[0]]));
    for (let i = 0; i < loop.length; i++) tris.push([loop[i], loop[(i + 1) % loop.length], ci]); holes++; holeTris += loop.length; }
  log.push(`repair: ${flipped} triangles re-oriented to the visual-LOD winding, ${tj} T-junction split(s), ${holes} hole(s) filled with ${holeTris} triangles`);
}

// ---------------- build the shadow LODs
const used = new Int32Array(pts.length).fill(-1); const P2 = []; tris.forEach(t => t.forEach(v => { if (used[v] < 0) { used[v] = P2.length; P2.push(v); } }));
const tmpl = M.lods.find(l => l.name === 'Geometry');
function shadowLod(res, props) {
  const nP = P2.length, nF = tris.length;
  const L = { major: tmpl.major, minor: tmpl.minor, flags: tmpl.flags, points: new Float32Array(nP * 3), pflags: new Uint32Array(nP), normals: new Float32Array([0, 1, 0]),
    faces: tris.map(t => ({ n: 3, v: [[used[t[0]], 0, 0, 0], [used[t[1]], 0, 0, 0], [used[t[2]], 0, 0, 0], [0, 0, 0, 0]], flags: 0, tex: '', mat: '' })), tags: [], res, name: E.lodName(res) };
  P2.forEach((v, i) => L.points.set(pts[v], i * 3));
  const names = [...new Set(P2.flatMap(v => [...vb[v]]))].filter(n => !TURRET.test(n));
  for (const n of names) { const d = Buffer.alloc(nP + nF); P2.forEach((v, i) => { if (vb[v].has(n)) d[i] = 1; }); L.tags.push({ active: 1, name: n, data: d }); }
  const uv = Buffer.alloc(4 + nF * 24); L.tags.push({ active: 1, name: '#UVSet#', data: uv });
  L.tags.push({ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) }); E.setProps(L, props);
  return L;
}
function bufferFrom(srcName, res, props) {   // 11000 / 11010 as before
  const isWheelProxy = (n) => /^proxy:.*mmm_kamaz_wheel_[lr]\.\d+$/i.test(n);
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
