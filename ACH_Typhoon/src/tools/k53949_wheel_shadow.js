// Тени колёс К-53949 (2026-12-17). Жалоба после теста: колёса «Тайфун-К» темнее, чем у «Тайфун-ВДВ», «как будто дополнительно затенены».
// Причина (замер MLOD): в Shadow 10000 колесо — глухой цилиндр r 0,601 на всю ширину (x 0,973…1,337 при колесе 0,953…1,357):
// утопленный диск и боковина у обода внутри объёма и всегда в тени; в Shadow 11000 колесо — копия видимого res 2 на самой
// поверхности шины (самозатенение). Та же ошибка, что была у колёс K4386 (wiki/04_shadows.md, «Колёса мигают на ходу»).
// Исправление: тень колеса — тело вращения по профилю самого колеса (res 1), утопленное на INSET внутрь со всех сторон;
// только пояс, где колесо толще 2·INSET + MIN_T (шина и обод), тонкий диск тени не отбрасывает. Обе тени (10000 и 11000) — эта сетка.
// Шаг vehicle.json; правит копию модели перед Binarize, MLOD в addons не меняется.
'use strict';
const E = require('../../../_kit/lib/mlod_edit.js');

const WHEELS = ['1_1', '1_2', '2_1', '2_2'];
const INSET = 0.025;   // как у авторских теней колёс KamAZ (2,5 см)
const MIN_T = 0.01;    // минимальная толщина объёма
const BINS = 12;       // пояса профиля по радиусу
const SEG = 16;        // сегменты по окружности

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// Знак объёма замкнутой сетки: > 0 — нормали по обходу наружу
function signedVolume(pts, faces) {
  let v = 0;
  for (const f of faces) for (let k = 1; k + 1 < f.length; k++) v += dot(pts[f[0]], cross(pts[f[k]], pts[f[k + 1]]));
  return v / 6;
}

// Профиль колеса лучами: на радиусе r под углом a линия вдоль оси колеса пересекает его грани; наружная граница —
// самое дальнее пересечение, внутренняя — самое ближнее. По радиусу берётся самое утопленное из всех углов
// (спицы, болты, выступы не затягивают объём наружу). u — от оси колеса наружу машины.
const DR = 0.005, ANGLES = 24;
function profile(L, sel, c, out) {
  const tris = [];
  for (const fi of sel.faces) {
    const f = L.faces[fi], p = f.v.slice(0, f.n).map(v => E.pt(L, v[0]));
    for (let k = 1; k + 1 < p.length; k++) tris.push([p[0], p[k], p[k + 1]]);
  }
  let R = 0;
  for (const t of tris) for (const p of t) R = Math.max(R, Math.hypot(p[1] - c[1], p[2] - c[2]));
  // пересечение линии (y, z) = const с треугольником: барицентрика в плоскости YZ
  const hits = (y, z) => {
    const us = [];
    for (const [A, B, C] of tris) {
      const d = (B[1] - A[1]) * (C[2] - A[2]) - (C[1] - A[1]) * (B[2] - A[2]);
      if (Math.abs(d) < 1e-12) continue;
      const l1 = ((y - A[1]) * (C[2] - A[2]) - (C[1] - A[1]) * (z - A[2])) / d;
      const l2 = ((B[1] - A[1]) * (z - A[2]) - (y - A[1]) * (B[2] - A[2])) / d;
      if (l1 < -1e-9 || l2 < -1e-9 || l1 + l2 > 1 + 1e-9) continue;
      us.push(((A[0] + l1 * (B[0] - A[0]) + l2 * (C[0] - A[0])) - c[0]) * out);
    }
    return us;
  };
  // все радиусы от шины вниз; годный — луч на всех углах проходит через толщу не тоньше 2·INSET + MIN_T
  const all = [];
  for (let r = R - INSET; r > 0.02; r -= DR) {
    let uo = 1e9, ui = -1e9, ok = true;
    for (let i = 0; i < ANGLES && ok; i++) {
      const a = (2 * Math.PI * (i + 0.5)) / ANGLES;
      const us = hits(c[1] + r * Math.cos(a), c[2] + r * Math.sin(a));
      if (us.length < 2) { ok = false; break; }
      uo = Math.min(uo, Math.max(...us)); ui = Math.max(ui, Math.min(...us));
    }
    all.push({ r, uo: uo - INSET, ui: ui + INSET, ok: ok && uo - ui - 2 * INSET >= MIN_T });
  }
  // самый длинный непрерывный годный пояс (у протектора луч на части углов идёт между грунтозацепами — верх шины может выпасть)
  let rows = [], cur = [];
  for (const q of all) { if (q.ok) cur.push(q); else { if (cur.length > rows.length) rows = cur; cur = []; } }
  if (cur.length > rows.length) rows = cur;
  if (rows.length < 3) return null;
  // объём — от последнего годного радиуса до шины; ещё INSET вглубь снизу (нижняя граница тоже под поверхностью)
  const rBot = rows[rows.length - 1].r + INSET, rTop = rows[0].r;
  const usable = rows.filter(q => q.r >= rBot - 1e-9);
  // BINS поясов: в каждом — самая утопленная граница по поясу и соседям
  const step = (rTop - rBot) / BINS, rs = [];
  for (let i = 0; i <= BINS; i++) rs.push(rBot + i * step);
  const at = (r) => { const q = usable.filter(x => Math.abs(x.r - r) <= step + 1e-9); return { uo: Math.min(...q.map(x => x.uo)), ui: Math.max(...q.map(x => x.ui)) }; };
  const ring = [];   // кольца профиля (u, r): снаружи снизу вверх, затем внутри сверху вниз
  const bands = rs.map(r => ({ r, ...at(r) }));
  for (const b of bands) ring.push({ u: b.uo, r: b.r });
  for (const b of bands.slice().reverse()) ring.push({ u: b.ui, r: b.r });
  return { ring, R, rBot, rTop };
}

// Тело вращения профиля вокруг оси колеса (ось X). Нижнее кольцо — по описанной окружности (хорды не выходят в отверстие ступицы),
// верхние — по вписанной (хорды внутри шины)
function revolve(prof, c, out) {
  const n = prof.ring.length, cosH = Math.cos(Math.PI / SEG);
  const points = [], faces = [];
  for (let s = 0; s < SEG; s++) {
    const a = (2 * Math.PI * s) / SEG;
    for (const q of prof.ring) {
      const r = q.r <= prof.rBot + 1e-6 ? q.r / cosH : q.r;
      points.push([c[0] + q.u * out, c[1] + r * Math.cos(a), c[2] + r * Math.sin(a)]);
    }
  }
  const id = (s, k) => (s % SEG) * n + (k % n);
  for (let s = 0; s < SEG; s++) for (let k = 0; k < n; k++) {
    const a = id(s, k), b = id(s, k + 1), cc = id(s + 1, k + 1), d = id(s + 1, k);
    faces.push([a, b, cc], [a, cc, d]);
  }
  // вырожденные треугольники (две точки профиля на одном месте) убрать
  const ok = faces.filter(f => Math.hypot(...cross(sub(points[f[1]], points[f[0]]), sub(points[f[2]], points[f[0]]))) > 1e-10);
  return { points, faces: ok };
}

function wheelShadow(file) {
  if (!/K53949/i.test(file)) return [];
  const M = E.read(file);
  const mem = M.lods.find(l => l.name === 'Memory');
  const vis = M.lods.find(l => l.name === 'res 1');
  const shadows = M.lods.filter(l => /^Shadow 1[01]000$/.test(l.name));
  const find = (L, n) => E.selections(L).find(s => s.name.toLowerCase() === n);
  const report = [];
  const meshes = {};
  for (const w of WHEELS) {
    const axis = find(mem, `wheel_${w}_axis`), sel = find(vis, `wheel_${w}`);
    if (!axis || !sel) continue;
    const c = E.pt(mem, axis.pts[0]), out = Math.sign(c[0]) || 1;
    const prof = profile(vis, sel, c, out);
    if (!prof) { report.push(`${w}: профиль не построен`); continue; }
    meshes[w] = { ...revolve(prof, c, out), prof };
  }
  for (const L of shadows) {
    for (const w of Object.keys(meshes)) {
      const sels = E.selections(L);   // заново после каждой замены: номера точек и граней меняются
      const s = sels.find(x => x.name.toLowerCase() === `wheel_${w}`);
      if (!s || !s.faces.length) continue;
      // обход как у старой тени колеса: знак объёма её граней
      const oldPts = [], oldMap = new Map();
      const oldFaces = s.faces.map(fi => { const f = L.faces[fi]; return f.v.slice(0, f.n).map(v => { if (!oldMap.has(v[0])) { oldMap.set(v[0], oldPts.length); oldPts.push(E.pt(L, v[0])); } return oldMap.get(v[0]); }); });
      const want = Math.sign(signedVolume(oldPts, oldFaces)) || 1;
      const mesh = meshes[w];
      const flip = Math.sign(signedVolume(mesh.points, mesh.faces)) !== want;
      const f0 = L.faces[s.faces[0]];
      // выделения, в которых были грани старой тени колеса (кости), — те же у новой
      const keepSels = sels.filter(x => x.faces.some(fi => s.faces.includes(fi))).map(x => x.name);
      const delF = new Uint8Array(L.faces.length); s.faces.forEach(fi => { delF[fi] = 1; });
      const delP = new Uint8Array(L.points.length / 3); s.pts.forEach(pi => { delP[pi] = 1; });
      const before = s.faces.length;
      E.deleteInLod(L, delF, delP);
      E.appendGeometry(L, {
        points: mesh.points,
        faces: mesh.faces.map(f => ({ v: flip ? [f[0], f[2], f[1]] : f, uv: null, n: null, tex: f0.tex, mat: f0.mat, sels: keepSels })),
      });
      report.push(`${L.name} ${w}: ${before} -> ${mesh.faces.length} граней (r ${mesh.prof.rBot.toFixed(3)}…${mesh.prof.rTop.toFixed(3)})`);
    }
  }
  if (report.length) E.write(M, file);
  return report;
}

module.exports = { wheelShadow, profile, revolve };
