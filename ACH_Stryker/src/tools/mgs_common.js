// Общие вещи сборки MGS: системы координат, чтение OBJ из экспорта BA, построитель LOD'ов MLOD.
//
// Системы координат
//   BA (экспорт OBJ):  X влево, Y вверх, Z вперёд.
//   модель машины:     MLOD RHS m1126 (X влево, Y вверх, нос в -Z). Из BA: (x, y - 0.05, -z + 0.10).
// Модель держится в системе RHS, чтобы память, колёса и геометрия RHS остались на месте.
'use strict';
const fs = require('fs'), path = require('path');
const TY = path.join(__dirname, '../../../ACH_Typhoon/src/tools');
const E = require(path.join(TY, 'mlod_edit.js'));
const SRC = path.join(__dirname, '..');

const SHIFT = { y: 0.05, z: 0.10 };
const fromBA = (p) => [p[0], p[1] - SHIFT.y, -p[2] + SHIFT.z];          // точка BA -> модель
const toBA = (p) => [p[0], p[1] + SHIFT.y, -p[2] + SHIFT.z];            // точка модели -> BA
// задняя крыша MGS ниже, чем у M1126: всё, что взято из RHS, опускается за перегородкой моторного отсека
const SQUASH = { z0: 0.40, z1: 0.15, base: 1.35, from: 2.12, to: 1.89 };   // координаты BA
function squashModel(p) {
  const b = toBA(p);
  if (b[2] >= SQUASH.z0 || b[1] <= SQUASH.base) return p;
  const t = Math.min(1, (SQUASH.z0 - b[2]) / (SQUASH.z0 - SQUASH.z1));
  const k = (SQUASH.to - SQUASH.base) / (SQUASH.from - SQUASH.base);
  return [p[0], SQUASH.base + (b[1] - SQUASH.base) * (1 + (k - 1) * t) - SHIFT.y, p[2]];
}

// OBJ экспорта: объекты "<префаб>|<лод>|<меш>|<кость>[|off]"
function loadObj(file) {
  const v = [], vt = [], vn = [], objects = [];
  let cur, mtl = '';
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const k = line.slice(0, 2);
    if (k === 'v ') v.push(line.slice(2).split(' ').map(Number));
    else if (k === 'vt') vt.push(line.slice(3).split(' ').map(Number));
    else if (k === 'vn') vn.push(line.slice(3).split(' ').map(Number));
    else if (k === 'o ') {
      const [prefab, lod, mesh, bone] = line.slice(2).trim().split('|');
      objects.push(cur = { prefab, lod, mesh, bone: bone || '', faces: [] });
    } else if (line.startsWith('usemtl ')) mtl = line.slice(7).trim();
    else if (k === 'f ') {
      const c = line.slice(2).trim().split(' ').map(s => s.split('/').map(Number));
      cur.faces.push({ mtl, p: c.map(i => v[i[0] - 1]), uv: c.map(i => vt[i[1] - 1]), n: c.map(i => vn[i[2] - 1]) });
    }
  }
  return objects;
}
// грань BA -> грань модели: порядок вершин сохраняется, нормали MLOD смотрят внутрь, V текстуры сверху вниз
const faceFromBA = (f) => ({
  p: f.p.map(fromBA),
  n: f.n.map(n => [-n[0], -n[1], n[2]]),
  uv: f.uv.map(t => [t[0], 1 - t[1]]),
});

// ---------- построитель LOD (как в ACH_Chaborz/src/tools/chaborz_build.js) ----------
function lod(res, props = []) { return { res, P: [], N: [], F: [], sel: new Map(), props: props.slice(), key: new Map() }; }
function sel(L, name) { if (!L.sel.has(name)) L.sel.set(name, { pts: new Set(), faces: new Set() }); return L.sel.get(name); }
function addPoint(L, p, names = []) { const i = L.P.length / 3; L.P.push(p[0], p[1], p[2]); for (const n of names) sel(L, n).pts.add(i); return i; }
// грань { p: [[x,y,z]], n: [[..]], uv: [[u,v]] }; точки свариваются внутри одной группы (первое имя в sels)
function addFace(L, f, tex, mat, sels) {
  const group = sels.join('+');
  const fv = f.p.map((p, k) => {
    const key = group + '|' + p.map(x => Math.round(x * 1e5)).join(',');
    let i = L.key.get(key);
    if (i === undefined) { i = addPoint(L, p); L.key.set(key, i); }
    const ni = L.N.length / 3;
    L.N.push(...(f.n ? f.n[k] : [0, 1, 0]));
    return [i, ni, f.uv ? f.uv[k][0] : 0, f.uv ? f.uv[k][1] : 0];
  });
  if (new Set(fv.map(v => v[0])).size < 3) return;          // вырожденная грань (в OBJ игры такие есть)
  const idx = L.F.length;
  L.F.push({ fv, tex: tex || '', mat: mat || '' });
  for (const n of sels) { const s = sel(L, n); s.faces.add(idx); for (const x of fv) s.pts.add(x[0]); }
}
// выпуклое тело с гранями без нормалей: обход приводится к «крест внутрь», нормаль = этот крест (правило MLOD)
function addSolid(L, points, tris, tex, mat, sels, uv) {
  const c = [0, 1, 2].map(k => points.reduce((s, p) => s + p[k], 0) / points.length);
  for (const t of tris) {
    let q = t.map(i => points[i]);
    const cross = (a, b, d) => { const u = b.map((x, k) => x - a[k]), v = d.map((x, k) => x - a[k]);
      return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; };
    let x = cross(q[0], q[1], q[2]);
    const out = [0, 1, 2].map(k => (q[0][k] + q[1][k] + q[2][k]) / 3 - c[k]);
    if (x[0] * out[0] + x[1] * out[1] + x[2] * out[2] > 0) { q = [q[0], q[2], q[1]]; x = x.map(a => -a); }
    const l = Math.hypot(...x) || 1;
    addFace(L, { p: q, n: q.map(() => x.map(a => a / l)), uv: uv || q.map(() => [0, 0]) }, tex, mat, sels);
  }
}
const BOX_TRIS = [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]];
function boxPoints(min, max) {
  const p = [];
  for (const x of [min[0], max[0]]) for (const y of [min[1], max[1]]) for (const z of [min[2], max[2]]) p.push([x, y, z]);
  return p;
}
const addBox = (L, min, max, tex, mat, sels) => addSolid(L, boxPoints(min, max), BOX_TRIS, tex, mat, sels);
// усечённый конус / цилиндр вдоль оси Z от (cx, cy, z0) радиусом r0 до z1 радиусом r1
function addTubeZ(L, cx, cy, z0, r0, z1, r1, seg, tex, mat, sels) {
  const p = [];
  for (const [z, r] of [[z0, r0], [z1, r1]]) for (let i = 0; i < seg; i++) { const a = 2 * Math.PI * i / seg; p.push([cx + r * Math.cos(a), cy + r * Math.sin(a), z]); }
  const a = p.length; p.push([cx, cy, z0]); const b = p.length; p.push([cx, cy, z1]);
  const t = [];
  for (let i = 0; i < seg; i++) { const j = (i + 1) % seg; t.push([i, j, seg + j], [i, seg + j, seg + i], [a, j, i], [b, seg + i, seg + j]); }
  addSolid(L, p, t, tex, mat, sels);
}
// прокси: начало, +2 вверх, короткий катет: экипаж +Z (назад), вспышки выстрела -X (ACH_Chaborz wiki-src)
function addProxy(L, name, o, sels = [], edge = [0, 0, 1]) {
  const a = addPoint(L, o), b = addPoint(L, [o[0], o[1] + 2, o[2]]), c = addPoint(L, [o[0] + edge[0], o[1] + edge[1], o[2] + edge[2]]);
  const ni = L.N.length / 3; L.N.push(0, 1, 0);
  const idx = L.F.length; L.F.push({ fv: [[b, ni, 0, 0], [c, ni, 0, 0], [a, ni, 0, 0]], tex: '', mat: '' });
  for (const n of ['proxy:' + name, ...sels]) { const s = sel(L, n); s.faces.add(idx); [a, b, c].forEach(x => s.pts.add(x)); }
}
function finish(L) {
  const nP = L.P.length / 3, nF = L.F.length, tags = [];
  for (const [name, s] of L.sel) { const d = Buffer.alloc(nP + nF); for (const p of s.pts) d[p] = 1; for (const f of s.faces) d[nP + f] = 1; tags.push({ active: 1, name, data: d }); }
  for (const [k, v] of L.props) { const d = Buffer.alloc(128); d.write(k, 0, 'latin1'); d.write(v, 64, 'latin1'); tags.push({ active: 1, name: '#Property#', data: d }); }
  if (nF && L.res < 1e4) {
    const parts = [Buffer.alloc(4)];
    for (const f of L.F) { const b = Buffer.alloc(f.fv.length * 8); f.fv.forEach((v, k) => { b.writeFloatLE(v[2], k * 8); b.writeFloatLE(v[3], k * 8 + 4); }); parts.push(b); }
    tags.push({ active: 1, name: '#UVSet#', data: Buffer.concat(parts) });
  }
  tags.push({ active: 1, name: '#EndOfFile#', data: Buffer.alloc(0) });
  const faces = L.F.map(f => { const v = f.fv.map(x => x.slice()); while (v.length < 4) v.push([0, 0, 0, 0]); return { n: f.fv.length, v, flags: 0, tex: f.tex, mat: f.mat }; });
  return { major: 28, minor: 256, flags: 0, points: Float32Array.from(L.P), pflags: new Uint32Array(nP),
    normals: Float32Array.from(L.N.length ? L.N : [0, 1, 0]), faces, tags, res: L.res };
}

module.exports = { E, SRC, SHIFT, SQUASH, fromBA, toBA, squashModel, loadObj, faceFromBA,
  lod, sel, addPoint, addFace, addSolid, addBox, boxPoints, BOX_TRIS, addTubeZ, addProxy, finish };
