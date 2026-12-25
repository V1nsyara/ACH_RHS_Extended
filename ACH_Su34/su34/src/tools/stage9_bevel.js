// Этап 9: фаска 8 мм на твёрдых деталях res 1: шасси, створки, стремянка, балки пилонов, законцовки.
// Вызывается из stage1_build.js перед записью модели. Нужен Blender (модификатор Bevel с harden_normals).
// Берутся только замкнутые куски меша с жёсткими рёбрами; обшивка (открытый меш), колёса и кабина не трогаются.
// Фаска только там, где ребро жёсткое в самой модели: донор сглаживает и восьмигранные стойки (45° между гранями).
// Нормали исходных граней остаются донорскими, полоски фаски получают нормали соседних граней.
'use strict';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const M = require('../../../../_kit/lib/mlod.js');

const BLENDER = 'C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe';
const WIDTH = .008, ANGLE = 40, MAX_SIZE = 4;
const SOFT = Math.cos(5 * Math.PI / 180);   // нормали по обе стороны ребра расходятся меньше — ребро сглажено
const THIN = .02;   // створки — оболочки в 9 мм: фаска с двух сторон перехлёстывается и выворачивает грани
const CABIN = /interier|su34_int|int_new|alfa_ca/i;

const sub = (a, b) => a.map((v, i) => v - b[i]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };

// средняя толщина замкнутого куска: удвоенный объём на площадь
function thickness(L, list) {
  const c0 = M.pt(L, list[0].f.v[0][0]);
  let vol = 0, area = 0;
  for (const x of list) {
    const P = x.f.v.slice(0, x.f.n).map(v => sub(M.pt(L, v[0]), c0));
    for (let k = 2; k < P.length; k++) { vol += dot(P[0], cross(P[k - 1], P[k])) / 6; area += Math.hypot(...cross(sub(P[k - 1], P[0]), sub(P[k], P[0]))) / 2; }
  }
  return 2 * Math.abs(vol) / area;
}

// отдельные куски меша, которые можно отдать в Blender
function solids(L) {
  const sels = M.selections(L);
  const proxy = new Set(sels.filter(s => s.name.startsWith('proxy:')).flatMap(s => s.pts));
  const wheel = new Set(sels.filter(s => /^wheel_/i.test(s.name)).flatMap(s => s.pts));
  const key = (i) => M.pt(L, i).map(v => v.toFixed(4)).join();
  const par = new Map(), find = (a) => { while (par.get(a) !== a) { par.set(a, par.get(par.get(a))); a = par.get(a); } return a; };
  const faces = [];
  L.faces.forEach((f, i) => {
    const v = f.v.slice(0, f.n);
    if (v.some(x => proxy.has(x[0]))) return;
    const k = v.map(x => key(x[0]));
    for (const a of k) if (!par.has(a)) par.set(a, a);
    for (const a of k) par.set(find(a), find(k[0]));
    faces.push({ i, f, k });
  });
  const parts = new Map();
  for (const x of faces) { const r = find(x.k[0]); (parts.get(r) || parts.set(r, []).get(r)).push(x); }

  return [...parts.values()].filter(list => {
    const edges = new Map(), pts = [];
    for (const x of list) {
      if (CABIN.test(x.f.tex) || x.f.v.slice(0, x.f.n).some(v => wheel.has(v[0])) || new Set(x.k).size !== x.k.length) return false;
      const P = x.f.v.slice(0, x.f.n).map(v => M.pt(L, v[0]));
      pts.push(...P);
      const n = unit(cross(sub(P[1], P[0]), sub(P[P.length - 1], P[0])));
      const vn = x.f.v.slice(0, x.f.n).map(c => unit([0, 1, 2].map(k => L.normals[c[1] * 3 + k])));
      x.k.forEach((a, j) => {
        const j2 = (j + 1) % x.k.length, b = x.k[j2], id = a < b ? a + '|' + b : b + '|' + a;
        (edges.get(id) || edges.set(id, []).get(id)).push({ n, from: a, at: { [a]: vn[j], [b]: vn[j2] } });
      });
    }
    if (pts.some(p => [0, 1, 2].some(k => Math.abs(p[k] - pts[0][k]) > MAX_SIZE))) return false;
    const hard = [];
    for (const [id, e] of edges) {
      // замкнутый кусок с согласованным обходом: на каждом ребре две грани, идущие навстречу
      if (e.length !== 2 || e[0].from === e[1].from) return false;
      const a = Math.acos(Math.max(-1, Math.min(1, dot(e[0].n, e[1].n)))) * 180 / Math.PI;
      if (a > ANGLE && id.split('|').some(k => dot(e[0].at[k], e[1].at[k]) < SOFT)) hard.push(id.split('|'));
    }
    list.hard = hard;
    return hard.length > 0 && thickness(L, list) >= THIN;
  });
}

// нормаль многоугольника по всем вершинам (полоска или грань может быть чуть не плоской)
function faceNormal(P) {
  const n = [0, 0, 0];
  P.forEach((a, i) => {
    const b = P[(i + 1) % P.length];
    n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1]);
  });
  return unit(n);
}

function bevelParts(model, E, sign) {
  const L = model.lods.find(l => l.name === 'res 1');
  const flip = (a) => (sign > 0 ? a.slice().reverse() : a);      // обход MLOD -> наружу и обратно
  const list = solids(L);
  const input = list.map(faces => {
    const at = new Map(), v = [], from = [];
    const vertex = (k, i) => {
      if (!at.has(k)) { at.set(k, v.length); v.push(M.pt(L, i)); from.push(i); }
      return at.get(k);
    };
    const out = faces.map(x => {
      const ids = x.k.map((k, j) => vertex(k, x.f.v[j][0]));
      return { v: flip(ids), uv: flip(x.f.v.slice(0, x.f.n).map(c => [c[2], c[3]])) };
    });
    return { v, faces: out, from, hard: faces.hard.map(e => e.map(k => at.get(k))) };
  });

  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'ach_su34_bevel_'));
  const src = path.join(dir, 'in.json'), dst = path.join(dir, 'out.json');
  fs.writeFileSync(src, JSON.stringify({ width: WIDTH, parts: input.map(({ v, faces, hard }) => ({ v, faces, hard })) }));
  cp.execFileSync(BLENDER, ['-b', '--factory-startup', '--python-exit-code', '1', '-P', path.join(__dirname, '../blender/bevel.py'), '--', src, dst], { stdio: ['ignore', 'ignore', 'inherit'] });
  const result = JSON.parse(fs.readFileSync(dst, 'utf8')).parts;
  fs.rmSync(dir, { recursive: true, force: true });

  const sels = M.selections(L).filter(s => !s.name.startsWith('proxy:'));
  const nP = L.points.length / 3;
  const dF = new Uint8Array(L.faces.length), dP = new Uint8Array(nP), add = [];
  let skipped = 0;
  list.forEach((faces, n) => {
    const inp = input[n], res = result[n];
    // ближайшая исходная вершина: с неё берутся выделения (кости)
    const near = res.v.map(p => {
      let best = 0, d = Infinity;
      inp.v.forEach((q, i) => { const e = Math.hypot(...sub(p, q)); if (e < d) { d = e; best = i; } });
      return { i: best, d };
    });
    // Blender прижал ширину почти к нулю (в куске есть очень короткие рёбра): оставить как было
    if (res.faces.length <= faces.length || Math.max(...near.map(x => x.d)) < .002) { skipped++; return; }
    for (const x of faces) { dF[x.i] = 1; for (let j = 0; j < x.f.n; j++) dP[x.f.v[j][0]] = 1; }
    const member = (i) => sels.filter(s => s.tag.data[inp.from[i]]).map(s => s.name);
    const pointSels = {};
    res.v.forEach((_, j) => { for (const name of member(near[j].i)) (pointSels[name] || (pointSels[name] = [])).push(j); });
    // грани, лежащие в плоскости исходной, берут её нормали по ближайшей вершине; полоски фаски — нормали этих граней
    const cornerNormal = (orig, p) => {
      let best = 0, d = Infinity;
      orig.f.v.slice(0, orig.f.n).forEach((c, k) => { const e = Math.hypot(...sub(p, M.pt(L, c[0]))); if (e < d) { d = e; best = k; } });
      return [0, 1, 2].map(k => L.normals[orig.f.v[best][1] * 3 + k]);
    };
    const polys = res.faces.map(f => flip(f.v.map((p, k) => ({ p, uv: f.uv[k] }))));
    const atVertex = new Map();
    const flat = polys.map((poly, j) => {
      const orig = faces[res.faces[j].src];
      const is = dot(faceNormal(poly.map(c => res.v[c.p])), faceNormal(orig.f.v.slice(0, orig.f.n).map(c => M.pt(L, c[0])))) > .98;
      if (is) for (const c of poly) { c.n = cornerNormal(orig, res.v[c.p]); atVertex.set(c.p, c.n); }
      return is;
    });
    polys.forEach((poly, j) => { if (!flat[j]) for (const c of poly) c.n = atVertex.get(c.p) || cornerNormal(faces[res.faces[j].src], res.v[c.p]); });
    const out = [];
    for (const [j, poly] of polys.entries()) {
      const orig = faces[res.faces[j].src];
      const faceSels = sels.filter(s => s.tag.data[nP + orig.i]).map(s => s.name);
      const emit = (c) => out.push({ v: c.map(x => x.p), uv: c.map(x => x.uv), n: c.map(x => x.n), tex: orig.f.tex, mat: orig.f.mat, sels: faceSels, flags: orig.f.flags });
      if (poly.length <= 4) emit(poly);
      else for (let k = 1; k + 1 < poly.length; k++) emit([poly[0], poly[k], poly[k + 1]]);
    }
    add.push({ points: res.v, faces: out, pointSels, pflags: near.map(x => L.pflags[inp.from[x.i]]) });
  });

  const before = L.faces.length;
  E.deleteInLod(L, dF, dP);
  for (const g of add) {
    const { nP0, nF0 } = E.appendGeometry(L, g);
    g.pflags.forEach((v, i) => { L.pflags[nP0 + i] = v; });
    g.faces.forEach((f, i) => { L.faces[nF0 + i].flags = f.flags; });
  }
  return { parts: add.length, skipped, faces: L.faces.length - before };
}

module.exports = { bevelParts, solids };
