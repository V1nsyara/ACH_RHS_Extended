// Export one MLOD LOD to OBJ+MTL for preview renders (Blender). Arma (x,y,z; LH, y up) -> OBJ (x,-z?) see below.
// Wheels: proxies mmm_kamaz_wheel_l/r are replaced by the wheel models (their res 0), placed by the proxy triangle.
// usage: node export_obj.js <p3d> <outDir> [--lod "res 0"] [--wheels <dir with MMM_KamAZ_wheel_L_mlod.p3d/_R_mlod.p3d>]
//        [--tex <dir with png textures>]  (texture name = basename of the .paa with .png; *_co -> *_dirt_co default look)
'use strict';
const fs = require('fs'), path = require('path');
const m = require('./mlod.js');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const [file, outDir] = args;
const lodName = opt('lod', 'res 0'), wheelDir = opt('wheels'), texDir = opt('tex');
fs.mkdirSync(outDir, { recursive: true });

// Arma LH (x right, y up, z forward) -> Blender RH (x right, y forward, z up): (x, y, z) -> (x, z, y)
const T = (p) => [p[0], p[2], p[1]];
const SKIP_TEX = /r2t\(|clear_empty|car_light_flare|default_flash/i;
const DIRT = { 'mmm_k4386_body_co': 'MMM_K4386_body_dirt_co', 'mmm_k4386_turret_co': 'MMM_K4386_turret_dirt_co',
  'ach_typhoon_k4386_body_co': 'ACH_Typhoon_K4386_body_dirt_co', 'ach_typhoon_k4386_turret_co': 'ACH_Typhoon_K4386_turret_dirt_co' };
const texFile = (tex) => {
  if (!tex || tex.startsWith('#')) return null;
  const base = path.basename(tex.replace(/\\/g, '/'), '.paa'); const want = DIRT[base.toLowerCase()] || base;
  if (!texDir) return null;
  const f = fs.readdirSync(texDir).find(x => x.toLowerCase() === want.toLowerCase() + '.png');
  return f ? path.join(texDir, f) : null;
};

const out = { v: [], vt: [], vn: [], groups: new Map() }; // material -> [face strings]
function addLod(L, xf, skipFace) {
  const sub = (a, b) => a.map((x, k) => x - b[k]);
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  // stored normals: make them agree with the outward geometric normal (majority vote)
  let agree = 0, dis = 0;
  for (let i = 0; i < L.faces.length; i += 5) { const f = L.faces[i]; if (f.n < 3) continue;
    const v = f.v.slice(0, 3).map(x => T(xf(m.pt(L, x[0])))); const g = cross(sub(v[1], v[0]), sub(v[2], v[0]));
    const n = T([0, 1, 2].map(k => L.normals[f.v[0][1] * 3 + k])); const d = g[0] * n[0] + g[1] * n[1] + g[2] * n[2]; if (d > 0) agree++; else if (d < 0) dis++; }
  const ns = agree >= dis ? 1 : -1;
  const v0 = out.v.length, n0 = out.vn.length;
  const nP = L.points.length / 3;
  for (let i = 0; i < nP; i++) out.v.push(T(xf(m.pt(L, i))));
  for (let i = 0; i < L.normals.length / 3; i++) out.vn.push(T([L.normals[i * 3], L.normals[i * 3 + 1], L.normals[i * 3 + 2]].map(x => x * ns)));
  L.faces.forEach((f, fi) => {
    if (skipFace(fi) || SKIP_TEX.test(f.tex) || (!f.tex && !f.mat)) return;
    const tf = texFile(f.tex); const mat = tf ? path.basename(tf, '.png') : (/glass/i.test(f.tex + f.mat) ? 'GLASS' : 'PLAIN');
    const idx = f.v.slice(0, f.n).map(x => { out.vt.push([x[2], 1 - x[3]]); return `${v0 + x[0] + 1}/${out.vt.length}/${n0 + x[1] + 1}`; });
    if (!out.groups.has(mat)) out.groups.set(mat, { tex: tf, faces: [] });
    out.groups.get(mat).faces.push('f ' + idx.join(' '));
  });
}

const M = m.read(file); const L = M.lods.find(l => l.name === lodName);
const S = m.selections(L);
// --elev <deg>: raise the gun (selection otochlaven) about the memory axis axis_gun (muzzle points to -Z)
const elev = Number(opt('elev', 0));
if (elev) {
  const Mem = M.lods.find(l => l.name === 'Memory'); const ax = m.selections(Mem).find(s => s.name === 'axis_gun');
  const g = S.find(s => s.name === 'otochlaven');
  if (ax && g) {
    const c = [0, 1, 2].map(k => ax.pts.reduce((a, p) => a + m.pt(Mem, p)[k], 0) / ax.pts.length);
    const a = elev * Math.PI / 180;
    for (const p of g.pts) { const q = m.pt(L, p); const y = q[1] - c[1], z = q[2] - c[2];
      L.points[p * 3 + 1] = c[1] + y * Math.cos(a) - z * Math.sin(a); L.points[p * 3 + 2] = c[2] + y * Math.sin(a) + z * Math.cos(a); }
    for (const f of L.faces) if (f.v.slice(0, f.n).every(v => g.pts.includes(v[0]))) { /* normals rotate too */ }
  }
}
const proxyFaces = new Set(); S.filter(s => s.name.startsWith('proxy:')).forEach(s => s.faces.forEach(f => proxyFaces.add(f)));
addLod(L, (p) => p, (fi) => proxyFaces.has(fi));
let wheels = 0;
if (wheelDir) {
  const models = {};
  for (const side of ['l', 'r']) {   // MMM decompile or ACH_Typhoon wheel models
    const f = [`MMM_KamAZ_wheel_${side.toUpperCase()}_mlod.p3d`, `ACH_Typhoon_KamAZ_wheel_${side.toUpperCase()}.p3d`].map(n => path.join(wheelDir, n)).find(x => fs.existsSync(x));
    models[side] = m.read(f).lods[0];
  }
  for (const s of S) {
    const mt = s.name.match(/kamaz_wheel_([lr])\.\d+$/i); if (!mt) continue;
    const tri = s.faces.length ? L.faces[s.faces[0]] : null; if (!tri) continue;
    const p = tri.v.slice(0, 3).map(x => m.pt(L, x[0]));
    // proxy triangle: origin = right-angle vertex (opposite the longest edge); axes here are aligned -> translation only
    const d = (a, c) => Math.hypot(a[0] - c[0], a[1] - c[1], a[2] - c[2]);
    const e = [d(p[1], p[2]), d(p[0], p[2]), d(p[0], p[1])]; // edge opposite vertex k
    const o = p[e.indexOf(Math.max(...e))];
    addLod(models[mt[1].toLowerCase()], (q) => [q[0] + o[0], q[1] + o[1], q[2] + o[2]], () => false); wheels++;
  }
}
const lines = ['mtllib model.mtl'];
out.v.forEach(v => lines.push(`v ${v[0].toFixed(5)} ${v[1].toFixed(5)} ${v[2].toFixed(5)}`));
out.vt.forEach(v => lines.push(`vt ${v[0].toFixed(5)} ${v[1].toFixed(5)}`));
out.vn.forEach(v => lines.push(`vn ${v[0].toFixed(4)} ${v[1].toFixed(4)} ${v[2].toFixed(4)}`));
const mtl = [];
for (const [mat, g] of out.groups) {
  lines.push(`usemtl ${mat}`, ...g.faces);
  mtl.push(`newmtl ${mat}`, mat === 'PLAIN' ? 'Kd 0.06 0.06 0.06' : 'Kd 0.45 0.45 0.43'); // PLAIN = vanilla A3 textures not extracted
  if (g.tex) mtl.push(`map_Kd ${g.tex.replace(/\\/g, '/')}`);
  mtl.push('');
}
fs.writeFileSync(path.join(outDir, 'model.obj'), lines.join('\n'));
fs.writeFileSync(path.join(outDir, 'model.mtl'), mtl.join('\n'));
console.log(`OBJ: ${out.v.length} v, ${[...out.groups.values()].reduce((a, g) => a + g.faces.length, 0)} faces, wheels ${wheels}, materials: ${[...out.groups].map(([k, g]) => `${k}(${g.faces.length})`).join(' ')}`);
