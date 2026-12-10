// Этап 9 (2026-12-09, решение пользователя: «решётку секциями, как ДЗ на Bradley RHS; выбитая секция должна выглядеть уничтоженной»).
// 25 секций вместо 5 зон: борта по 7 + клин у носа, нос — 3, башня — по 3 на сторону. Сплошные листы за решётками — обычные плиты без зоны.
// Устройство, как у ДЗ RHS: у секции своя кость ach_sl_<id> (видимые брусья, тень, тела Fire Geometry, точки HitPoints) —
// прячется, когда зона выбита; кость ach_sl_<id>_d (разорванные и погнутые брусья с обгоревшей краской) в этот момент появляется.
// Обе кости — дети ach_armor / ach_armor_turret, поэтому флажок «Скрыть навесную броню» прячет и их.
// Делает: MLOD (res 1/2/4/8, Shadow 10000/10010, Fire Geometry, HitPoints) и model.cfg (кости, анимации). Geometry не трогает.
// Повторный запуск на готовой модели ничего не меняет. Порядок после этапа 6: stage8_pano_elev.js, затем этот (stage8_slat_zones.js не нужен).
// node src/tools/stage9_slat_sections.js <ACH_Sprut_SDM.p3d> <model.cfg>
'use strict';
const fs = require('fs');
const path = require('path');
const kit = path.resolve(__dirname, '..', '..', '..', '_kit', 'lib');
const M = require(path.join(kit, 'mlod_edit.js'));
const G = require(path.join(kit, 'mlod_mesh.js'));

const BS = String.fromCharCode(92);
const DATA = 'ACH_Sprut' + BS + 'data' + BS;
const BURNT_TEX = DATA + 'ach_sprut_burnt_co.paa';
const BURNT_MAT = DATA + 'ach_sprut_burnt.rvmat';

const SIDE_IDS = (s) => [1, 2, 3, 4, 5, 6, 7].map(n => s + n).concat(s + 'f');
const IDS = [...SIDE_IDS('l'), ...SIDE_IDS('r'), 'nl', 'nc', 'nr', 'tla', 'tlb', 'tlc', 'tra', 'trb', 'trc'];
const sel = (id) => 'ach_sl_' + id;
const parentOf = (id) => (id[0] === 't' ? 'ach_armor_turret' : 'ach_armor');

// границы боковых секций по z (нос −Z): середины между парами стоек соседних панелей
const JOINTS = [-2.282, -1.459, -0.627, 0.200, 1.030, 1.852];
const NOSE_CUT = 0.355;

// куда гнётся выбитая секция (к машине) и на сколько, м
function inward(id) {
  const x = id[0] === 'l' || id[1] === 'l' ? -1 : 1;                 // лево +X, к машине — в −X
  if (id[0] === 'n') return { d: [0, 0, 1], depth: 0.085 };
  if (id[0] !== 't') return { d: [x, 0, 0], depth: id.endsWith('f') ? 0.10 : 0.13 };
  if (id[2] === 'a') return { d: [x * 0.8, 0, 0.6], depth: 0.08 };
  if (id[2] === 'b') return { d: [x * 0.3, -0.95, 0], depth: 0.06 };
  return { d: [x, 0, 0], depth: 0.09 };
}

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const len = (a) => Math.hypot(a[0], a[1], a[2]);
const norm = (a) => mul(a, 1 / (len(a) || 1));
const mix = (a, b, t) => add(a, mul(sub(b, a), t));
const posKey = (p) => p.map(x => Math.round(x * 2000)).join(',');

function rng(seed) {
  let s = 2166136261;
  for (const ch of seed) s = Math.imul(s ^ ch.charCodeAt(0), 16777619) >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// связные куски внутри кости (по совпадающим положениям вершин)
function islands(mesh, bone) {
  const parent = new Map();
  const find = (x) => { while (parent.get(x) !== x) { parent.set(x, parent.get(parent.get(x))); x = parent.get(x); } return x; };
  const faces = mesh.faces.filter(f => f.v.every(c => mesh.points[c.i].w[bone]));
  for (const f of faces) {
    const ks = f.v.map(c => { const k = posKey(mesh.points[c.i].p); if (!parent.has(k)) parent.set(k, k); return k; });
    for (const k of ks) parent.set(find(k), find(ks[0]));
  }
  const comp = new Map();
  for (const f of faces) {
    const r = find(posKey(mesh.points[f.v[0].i].p));
    if (!comp.has(r)) comp.set(r, { faces: [], pos: new Map() });
    const c = comp.get(r);
    c.faces.push(f);
    for (const v of f.v) c.pos.set(posKey(mesh.points[v.i].p), mesh.points[v.i].p);
  }
  return [...comp.values()].map(c => {
    const P = [...c.pos.values()];
    const lo = [0, 1, 2].map(k => Math.min(...P.map(p => p[k]))), hi = [0, 1, 2].map(k => Math.max(...P.map(p => p[k])));
    return { ...c, lo, hi, c: mix(lo, hi, 0.5), box: P.length === 8 };
  });
}

// к какой секции относится кусок: null — не решётка
function sectionOf(bone, is) {
  const [x, y, z] = is.c, ax = Math.abs(x), s = x > 0 ? 'l' : 'r';
  if (bone === 'ach_armor') {
    if (is.box && y < 1.35 && z < -3.62 && ax < 1.45 && is.hi[0] < 1.33) return 'nose';   // нижний лист носа в дальних LOD шире решётки (±1,36)
    if (is.box && ax > 1.6 && z < -3.095 && y < 1.5) return s + 'f';
    // на бортовых решётках кроме брусьев — болты стыков (не «ящики»): уходят вместе с секцией
    if (ax > 1.86 && z >= -3.095) return s + (1 + JOINTS.filter(j => z > j).length);
    return null;
  }
  if (!is.box) return null;
  if (y < 1.96 && z < -0.55 && ax > 0.65 && ax < 1.52) return 't' + s + 'a';
  if (y >= 2.09 && y <= 2.45 && ax < 1.30 && z < -0.38 && is.hi[2] - is.lo[2] < 1.1) return 't' + s + 'b';   // в дальних LOD скула башни тоже «ящик», но длиннее
  if (ax > 1.42 && z > -0.52) return 't' + s + 'c';
  return null;
}

// «ящик» из 8 вершин: два торца A и B вдоль длинной оси, попарно
function boxOf(is) {
  const P = [...is.pos.entries()];
  const mean = mul(P.reduce((a, [, p]) => add(a, p), [0, 0, 0]), 1 / P.length);
  const power = (skip) => {
    let v = [0.57, 0.58, 0.59];
    for (let it = 0; it < 60; it++) {
      let w = [0, 0, 0];
      for (const [, p] of P) { let d = sub(p, mean); if (skip) d = sub(d, mul(skip, dot(d, skip))); w = add(w, mul(d, dot(d, v))); }
      v = norm(w);
    }
    return v;
  };
  const u = power(null), v = power(u);
  const T = P.map(([k, p]) => ({ k, p, t: dot(sub(p, mean), u), q: sub(sub(p, mean), mul(u, dot(sub(p, mean), u))) })).sort((a, b) => a.t - b.t);
  const A = T.slice(0, 4), rest = T.slice(4);
  const role = new Map(), pairs = [];
  A.forEach((a, j) => {
    let best = 0;
    for (let i = 1; i < rest.length; i++) if (len(sub(rest[i].q, a.q)) < len(sub(rest[best].q, a.q))) best = i;
    const b = rest.splice(best, 1)[0];
    pairs.push([a.p, b.p]);
    role.set(a.k, { end: 0, j }); role.set(b.k, { end: 1, j });
  });
  const mid = [0, 1].map(e => mul(pairs.reduce((s, pr) => add(s, pr[e]), [0, 0, 0]), 0.25));
  return { pairs, role, mid, u, v, mean, length: len(sub(mid[1], mid[0])) };
}

// Кусок ящика от t0 до t1: кольца сечения сдвигаются целиком (disp(t) -> вектор), грани и UV — от исходных.
// look = { sels: Set, tex, mat, w: {выделение: 1} }
function piece(mesh, is, box, t0, t1, disp, look, step = look.step || 0.11) {
  const n = Math.max(1, Math.ceil((t1 - t0) * box.length / step));
  const made = new Map(), created = [];
  const point = (j, k) => {
    const key = j + '_' + k;
    if (!made.has(key)) {
      const t = t0 + (t1 - t0) * k / n;
      const p = add(mix(box.pairs[j][0], box.pairs[j][1], t), disp(t));
      made.set(key, G.addPoint(mesh, p, { ...look.w }));
      created.push(made.get(key));
    }
    return made.get(key);
  };
  for (const f of is.faces) {
    const R = f.v.map(c => box.role.get(posKey(mesh.points[c.i].p)));
    const O = f.v.map(c => mesh.points[c.i].p);
    const cross = (p) => (p.length === 4 ? G.cross(sub(p[2], p[0]), sub(p[3], p[1])) : G.cross(sub(p[1], p[0]), sub(p[2], p[0])));
    const sign = dot(f.v[0].n, cross(O)) < 0 ? -1 : 1;
    const emit = (ks, ts) => {                       // ks — номер кольца для вершины, ts — параметр кольца для UV
      const ids = f.v.map((_, i) => point(R[i].j, ks[i]));
      if (new Set(ids).size < 3) return;
      const nr = mul(norm(cross(ids.map(i => mesh.points[i].p))), sign);
      const v = f.v.map((c, i) => {
        const partner = R.findIndex((r, q) => q !== i && r.j === R[i].j && r.end !== R[i].end);
        let uv = c.uv, uvFace = c.uvFace;
        if (partner >= 0) {
          const a = R[i].end === 0 ? c : f.v[partner], b = R[i].end === 0 ? f.v[partner] : c;
          uv = a.uv.map((x, q) => G.lerp(x, b.uv[q], ts[i]));
          uvFace = G.lerp(a.uvFace, b.uvFace, ts[i]);
        }
        return { i: ids[i], n: nr, uv, uvFace };
      });
      mesh.faces.push({ v, tex: look.tex === undefined ? f.tex : look.tex, mat: look.mat === undefined ? f.mat : look.mat, flags: f.flags, sel: new Set(look.sels), added: true });
      for (let i = 0; i < ids.length; i++) mesh.sharp.add(G.edgeKey(ids[i], ids[(i + 1) % ids.length]));
    };
    const tOf = (k) => t0 + (t1 - t0) * k / n;
    if (R.every(r => r.end === 0)) emit(R.map(() => 0), R.map(() => t0));
    else if (R.every(r => r.end === 1)) emit(R.map(() => n), R.map(() => t1));
    else for (let k = 0; k < n; k++) { const ks = R.map(r => (r.end === 0 ? k : k + 1)); emit(ks, ks.map(tOf)); }
  }
  return created;
}

// выбитые брусья секции: дыра вокруг точки попадания, обрывки загнуты к машине и провисают, остальное покорёжено
function wreck(mesh, id, parts, look) {
  const rand = rng('slat ' + id);
  const { d, depth } = inward(id);
  const boxes = parts.map(p => ({ ...p, box: p.box }));
  const all = boxes.map(b => b.box.mean);
  const lo = [0, 1, 2].map(k => Math.min(...all.map(p => p[k]))), hi = [0, 1, 2].map(k => Math.max(...all.map(p => p[k])));
  const hit = [0, 1, 2].map(k => lo[k] + (hi[k] - lo[k]) * (0.32 + rand() * 0.36));
  const bell = (x) => (x >= 1 ? 0 : (1 - x * x) ** 2);
  for (const { is, box } of boxes) {
    const [a, b] = box.mid, L = box.length;
    const ab = sub(b, a);
    const tc = Math.max(0, Math.min(1, dot(sub(hit, a), ab) / (dot(ab, ab) || 1)));
    const r = len(sub(mix(a, b, tc), hit));
    const down = [0, -1, 0];
    if (r < 0.36 && L > 0.12) {
      const gap = (0.12 + rand() * 0.22) * (1 - r / 0.55) / L;
      for (const [t0, t1, edge] of [[0, tc - gap, tc - gap], [tc + gap, 1, tc + gap]]) {
        if ((t1 - t0) * L < 0.05 || rand() < 0.22) continue;          // короткий обрубок или оторван совсем
        // часть обрывков вывернута наружу «лепестками» — видна по силуэту
        const out = rand() < 0.3 ? -0.7 : 1;
        const push = depth * (0.7 + rand() * 0.3) * out, sag = 0.02 + rand() * 0.16, twist = (rand() - 0.5) * 0.12;
        piece(mesh, is, box, t0, t1, (t) => {
          const w = Math.max(0, 1 - Math.abs(t - edge) * L / 0.42) ** 2;
          return add(add(mul(d, push * w), mul(down, sag * w)), mul(box.v, twist * w));
        }, look);
      }
    } else {
      const k = bell(Math.max(0, r - 0.25) / 0.6);
      const push = depth * 0.95 * k * (0.6 + rand() * 0.4), sag = (0.01 + rand() * 0.045) * (0.4 + k), phase = rand() * 6.3;
      piece(mesh, is, box, 0, 1, (t) => {
        const along = bell(Math.abs(t - tc) * L / 0.5);
        const end = Math.min(1, Math.min(t, 1 - t) * L / 0.12);       // концы держатся за стойки
        const wave = Math.sin(t * L * 13 + phase) * 0.008 * (0.3 + k);
        return add(add(mul(d, (push * along + wave) * end), mul(down, sag * along * end)), [0, 0, 0]);
      }, look);
    }
  }
}

// дальние виды и тени: от выбитой пластины остаются две узкие полосы по краям
function strips(mesh, id, parts, look) {
  for (const { is, box } of parts) {
    const half = Math.max(...[...is.pos.values()].map(p => Math.abs(dot(sub(p, box.mean), box.v))));
    for (const edge of [-1, 1]) {
      const squeeze = (p) => add(p, mul(box.v, (dot(sub(p, box.mean), box.v) - edge * half) * (0.12 - 1)));
      const moved = { ...box, pairs: box.pairs.map(pr => pr.map(squeeze)) };
      piece(mesh, is, moved, 0, 1, () => [0, 0, 0], look, 10);
    }
  }
}

function visualLook(is, mesh, name, extra) {
  const src = new Set();
  for (const f of is.faces) for (const s of f.sel) src.add(s);
  const drop = (s) => s === 'camo_ach' || s.startsWith('ach_') || /^component\d+$/i.test(s);
  const sels = new Set([...src].filter(s => !drop(s)));
  sels.add(name);
  const w = { [name]: 1 };
  for (const s of sels) w[s] = 1;
  return { sels, w, ...extra };
}

function ensureSel(mesh, name) { if (!mesh.selNames.includes(name)) mesh.selNames.push(name); }

function processLod(L, report) {
  const kind = /^res [1248]$/.test(L.name) ? 'vis' : /^Shadow/i.test(L.name) ? 'shadow' : L.name === 'Fire Geometry' ? 'fire' : null;
  if (!kind) return L;
  const mesh = G.fromLod(L);
  const found = Object.fromEntries(IDS.map(id => [id, []]));
  const nose = [];
  for (const bone of ['ach_armor', 'ach_armor_turret']) {
    for (const is of islands(mesh, bone)) {
      const id = sectionOf(bone, is);
      if (!id) continue;
      if (id === 'nose') nose.push(is); else found[id].push(is);
    }
  }
  let nextComp = 1 + Math.max(0, ...mesh.selNames.map(s => +(/^component(\d+)$/i.exec(s) || [0, 0])[1]));
  const dead = new Set();
  const centers = Object.fromEntries(IDS.map(id => [id, []]));

  // носовые брусья идут во всю ширину: режутся на три части по стойкам
  for (const is of nose) {
    const box = boxOf(is);
    const [a, b] = box.mid;
    const dx = b[0] - a[0];
    let spans;
    if (Math.abs(is.hi[0] - is.lo[0]) > 0.8) {
      const at = (x) => (x - a[0]) / dx;
      const cuts = [at(-NOSE_CUT), at(NOSE_CUT)].sort((p, q) => p - q);
      spans = [[0, cuts[0]], [cuts[0], cuts[1]], [cuts[1], 1]].map(([t0, t1]) => {
        const x = mix(a, b, (t0 + t1) / 2)[0];
        return { t0, t1, id: x > NOSE_CUT ? 'nl' : x < -NOSE_CUT ? 'nr' : 'nc' };
      });
    } else {
      const x = is.c[0];
      const id = x > 0.37 ? 'nl' : x < -0.37 ? 'nr' : 'nc';
      found[id].push(is);
      continue;
    }
    for (const sp of spans) {
      ensureSel(mesh, sel(sp.id));
      const look = visualLook(is, mesh, sel(sp.id), {});
      for (const f of is.faces) for (const s of f.sel) if (s === 'camo_ach') { look.sels.add(s); look.w[s] = 1; }
      const first = mesh.faces.length;
      const pts = piece(mesh, is, box, sp.t0, sp.t1, () => [0, 0, 0], look, 10);
      if (kind === 'fire') { const comp = 'component' + String(nextComp++).padStart(2, '0'); ensureSel(mesh, comp); for (const i of pts) mesh.points[i].w[comp] = 1; }
      // новый кусок — тоже «кусок секции»: из него дальше делается разрушенный вид
      const faces = mesh.faces.slice(first);
      const pos = new Map();
      for (const i of pts) pos.set(posKey(mesh.points[i].p), mesh.points[i].p);
      const P = [...pos.values()];
      const lo = [0, 1, 2].map(k => Math.min(...P.map(p => p[k]))), hi = [0, 1, 2].map(k => Math.max(...P.map(p => p[k])));
      found[sp.id].push({ faces, pos, lo, hi, c: mix(lo, hi, 0.5), box: P.length === 8, cut: true });
    }
    for (const f of is.faces) dead.add(f);
  }

  for (const id of IDS) {
    const name = sel(id), list = found[id];
    if (!list.length) continue;
    ensureSel(mesh, name);
    ensureSel(mesh, name + '_d');
    const parent = parentOf(id);
    // целая секция: из кости брони — в свою дочернюю
    for (const is of list) {
      for (const f of is.faces) {
        f.sel.delete(parent); f.sel.add(name);
        for (const c of f.v) { const w = mesh.points[c.i].w; delete w[parent]; w[name] = 1; }
      }
      centers[id].push(is.c);
    }
    if (kind === 'fire') continue;
    const parts = list.filter(is => is.box).map(is => ({ is, box: boxOf(is) }));
    const look = visualLook(list[0], mesh, name + '_d', kind === 'vis' ? { tex: BURNT_TEX, mat: BURNT_MAT } : { tex: '', mat: '' });
    look.step = L.name === 'res 2' ? 0.25 : 0.11;      // дальше — грубее изгиб
    if (L.name === 'res 1' || L.name === 'res 2') wreck(mesh, id, parts, look);
    else strips(mesh, id, parts, look);
  }

  mesh.faces = mesh.faces.filter(f => !dead.has(f));
  if (kind === 'vis') {
    // порядок материалов (wiki: порядок граней): новые грани — в блок своих (ach_sprut*), перед материалами пулемёта RHS в конце
    const added = mesh.faces.filter(f => f.added), rest = mesh.faces.filter(f => !f.added);
    let at = rest.length;
    while (at > 0 && !/ach_sprut/i.test(rest[at - 1].mat)) at--;
    mesh.faces = rest.slice(0, at).concat(added, rest.slice(at));
  }
  if (kind === 'fire') mesh.selNames = mesh.selNames.filter(s => !s.startsWith('ach_slat_'));
  const used = new Set(mesh.faces.flatMap(f => f.v.map(c => c.i)));
  report.push(`${L.name}: секций ${IDS.filter(id => centers[id].length).length}, кусков ${IDS.reduce((s, id) => s + centers[id].length, 0)}, граней ${L.faces.length} -> ${mesh.faces.length}`);
  const out = G.toLod(mesh, (i) => !used.has(i) && false);
  out.centers = centers;
  return out;
}

function hitPoints(L, centers) {
  const S = M.selections(L);
  const old = new Set(S.filter(s => s.name.startsWith('ach_slat_')).flatMap(s => s.pts));
  const del = new Uint8Array(L.points.length / 3);
  for (const i of old) del[i] = 1;
  M.deleteInLod(L, new Uint8Array(L.faces.length), del);
  M.dropTags(L, L.tags.filter(t => t.name.startsWith('ach_slat_')).map(t => t.name));
  const pts = [], sels = {};
  for (const id of IDS) for (const c of centers[id]) (sels[sel(id)] = sels[sel(id)] || []).push(pts.push(c) - 1);
  M.appendGeometry(L, { points: pts, faces: [], pointSels: sels });
}

// гусеница: та же развёртка и материал донора, своя текстура без ржавого оттенка (src/tools/stage9_textures.py)
function retrack(m) {
  let n = 0;
  for (const L of m.lods) for (const f of L.faces) if (/bmd34track_co\.paa$/i.test(f.tex) && !/ach_sprut_track/i.test(f.tex)) { f.tex = DATA + 'ach_sprut_track_co.paa'; n++; }
  return n;
}

function fixModel(file) {
  const m = M.read(file);
  const report = [];
  const tracks = retrack(m);
  if (tracks) report.push(`гусеница: граней с новой текстурой ${tracks}`);
  const fg = m.lods.find(l => l.name === 'Fire Geometry');
  if (M.selections(fg).some(s => s.name === sel('l1'))) { if (tracks) M.write(m, file); return report; }
  let centers = null;
  for (let i = 0; i < m.lods.length; i++) {
    const L = m.lods[i];
    if (L.name === 'HitPoints') continue;
    const out = processLod(L, report);
    if (out === L) continue;
    if (L.name === 'Fire Geometry') {
      centers = out.centers;
      const empty = IDS.filter(id => !centers[id].length);
      if (empty.length) throw new Error('пустые секции в Fire Geometry: ' + empty.join(' '));
    } else if (L.name === 'res 1') {
      const empty = IDS.filter(id => !out.centers[id].length);
      if (empty.length) throw new Error('пустые секции в res 1: ' + empty.join(' '));
    }
    delete out.centers;
    m.lods[i] = out;
  }
  hitPoints(m.lods.find(l => l.name === 'HitPoints'), centers);
  M.write(m, file);
  return report;
}

function fixModelCfg(file) {
  let t = fs.readFileSync(file, 'utf8');
  if (t.includes('"ach_sl_l1"')) return false;
  const eol = t.includes('\r\n') ? '\r\n' : '\n';
  const boneAt = /("ach_armor_turret"\s*,\s*"otocvez"\s*,)/;
  if (!boneAt.test(t)) throw new Error('model.cfg: нет кости ach_armor_turret');
  const bones = IDS.map(id => `\t\t\t"${sel(id)}", "${parentOf(id)}", "${sel(id)}_d", "${parentOf(id)}",`).join(eol);
  t = t.replace(boneAt, (m0) => m0 + eol + bones);
  const anim = (name, selection, source, extra) => ['\t\t\tclass ' + name, '\t\t\t{', '\t\t\t\ttype = "hide";', `\t\t\t\tsource = "${source}";`,
    `\t\t\t\tselection = "${selection}";`, '\t\t\t\tminValue = 0;', '\t\t\t\tmaxValue = 1;', ...extra.map(x => '\t\t\t\t' + x), '\t\t\t};'].join(eol);
  const list = ['\t\t\t// ---- stage 9: slat sections (source = Hit on HitSlat_*): intact hidden, wreck shown at 0.9 ----',
    ...IDS.flatMap(id => [anim(sel(id) + '_hide', sel(id), sel(id) + '_source', ['hideValue = 0.9;']),
      anim(sel(id) + '_wreck', sel(id) + '_d', sel(id) + '_source', ['hideValue = 0;', 'unHideValue = 0.9;'])])].join(eol);
  const animAt = /([\t ]*\/\/ ---- caps of the new smoke tubes)/;
  if (!animAt.test(t)) throw new Error('model.cfg: нет места для анимаций');
  t = t.replace(animAt, (m0) => list + eol + m0);
  fs.writeFileSync(file, t);
  return true;
}

if (require.main === module) {
  const r = fixModel(process.argv[2]);
  console.log(r.length ? r.join('\n') : 'модель уже с секциями, без изменений');
  console.log(fixModelCfg(process.argv[3]) ? 'model.cfg: добавлены кости и анимации' : 'model.cfg: уже есть');
}
module.exports = { IDS, fixModel, fixModelCfg };
