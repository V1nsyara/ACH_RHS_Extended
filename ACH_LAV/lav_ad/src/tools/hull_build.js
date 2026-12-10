// Этапы 1 и 3: корпус LAV-AD из нашего LAV-25 — убрать башню LAV-25, десант и кормовые верхние люки,
// отодвинуть то, что на крыше мешает вращению новой башни (этап 1); вырезать палубу под погон, убрать интерьер
// под башней и поставить замкнутое отделение, воротник по левому борту, подрезать ребро бортов (этап 3, turret_well.js).
// node hull_build.js <ACH_LAV_25.p3d> <выход.p3d> [--dump <выход.json>]
// Если есть models/uv/hull_uv.json (этап 4), добавленные грани получают свой атлас (hull_paint.js).
// --no-own — без своего атласа (краска донора, как на этапе 3; для сверки).
// --dump — выгрузить добавленные грани (из View Gunner) для развёртки и запекания.
// MLOD: X влево, Y вверх от земли, нос в -Z. Числа ниже — в замерах (Z вперёд, z = -Z MLOD).
'use strict';
const fs = require('fs'), path = require('path');
const M_ = require('../../../../_kit/lib/mlod.js');
const G = require('../../../../_kit/lib/mlod_mesh.js');
const { ranker, misplaced } = require('../../../../_kit/lib/face_order.js');
const well = require('./turret_well.js');
const paint = require('./hull_paint.js');

const [IN, OUT] = process.argv.slice(2);
if (!OUT) throw new Error('node hull_build.js <lav25.p3d> <out.p3d> [--dump <out.json>]');
const DUMP = process.argv.includes('--dump') ? process.argv[process.argv.indexOf('--dump') + 1] : null;
const LAYOUT_FILE = path.join(__dirname, '..', '..', 'models', 'uv', 'hull_uv.json');
const LAYOUT = !DUMP && !process.argv.includes('--no-own') && fs.existsSync(LAYOUT_FILE) ? JSON.parse(fs.readFileSync(LAYOUT_FILE, 'utf8')) : null;
const ORDER = { own: 'ach_lav_ad', interior: 'lav_int' };                // свой материал — сразу за салоном донора, до стёкол

// кости башни LAV-25: всё, что целиком в них, уходит (вместе с прокси на них)
const TURRET = ['otocvez', 'otochlaven', 'recoilhlaven', 'otocvelitele', 'otochlavenvelitele', 'hatch_commander',
  'hatch_gunner', 'damagevez', 'basket', 'aerial_1', 'aerial_2', 'zasleh_1', 'zasleh_cannon'];
const LIDS = ['top_hatch_left', 'top_hatch_right'];
const DEL_PROXY = /crew_tank01\\(gunner|commander)|passenger_hunter_back|muzzle_flash|bottleplastic|sleeping_bag|flags\\flag/i;
// перенос навесного назад (м): новая башня на оси LAV-25 заметает радиус до 1,41 у палубы
const MOVE = { tow_rope: { back: 0.36 }, tools: { back: 0.30 }, sparewheel_1: { back: 0.07 } };
const VISUAL = (L) => L.res < 1e4 || /^(View (Gunner|Cargo|Pilot)|Shadow)/.test(L.name);
const COLLIDE = /^(Geometry|Geometry PhysX|Fire Geometry|View Geometry)$/;

// ---------- крыша над гнёздами кормовых крышек ----------
// контур гнезда (левое, x < 0; правое — зеркально), замер по стенкам гнезда в res 1
const SEAT = [[-0.667, -2.484], [-0.179, -2.484], [-0.148, -2.493], [-0.126, -2.515], [-0.118, -2.546], [-0.118, -3.034],
  [-0.126, -3.065], [-0.148, -3.087], [-0.179, -3.095], [-0.668, -3.095], [-0.698, -3.087], [-0.720, -3.065],
  [-0.728, -3.034], [-0.728, -2.546], [-0.720, -2.515], [-0.698, -2.493]];
const GROW = 0.006, SLOPE = 0.1035;
const roofY = (x) => 2.1412 - SLOPE * Math.abs(x);                     // скат кормовой крыши от гребня к бортам
// развёртка крыши на lavbody: плоская проекция сверху, как у соседних граней
const roofUV = (x, z) => [0.763 + (-1.717 - z) * 0.1533, x > 0 ? 0.373 + (x - 0.025) * 0.1528 : 0.364 + (x + 0.030) * 0.1529];

function patchRoof(mesh) {
  const at = (c) => { const p = mesh.points[c.i].p; return [p[0], p[1], -p[2]]; };
  const visible = mesh.faces.filter(f => !/antiwater/i.test(f.tex + ' ' + f.mat) && ![...f.sel].some(n => n.startsWith('proxy:')));
  const covered = (x, z) => visible.some(f => {
    const p = f.v.map(at);
    for (let k = 1; k + 1 < p.length; k++) {
      const [a, b, c] = [p[0], p[k], p[k + 1]];
      const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
      if (Math.abs(d) < 1e-9) continue;
      const l1 = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d;
      const l2 = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d;
      const l3 = 1 - l1 - l2;
      if (l1 >= 0 && l2 >= 0 && l3 >= 0 && l1 * a[1] + l2 * b[1] + l3 * c[1] > 1.9) return true;
    }
    return false;
  });
  if (covered(0.42, -2.8) && covered(-0.42, -2.8)) return 0;            // крышка в этом LOD'е не вынималась
  const near = (re, y0, y1) => visible.filter(f => re.test(f.tex) && f.v.every(c => {
    const [x, y, z] = at(c); return Math.abs(x) < 0.9 && y > y0 && y < y1 && z > -3.25 && z < -1.65;
  })).sort((a, b) => G.area(mesh, b) - G.area(mesh, a))[0];
  const outer = near(/lavbody(_[a-z]+)?_co/i, 2.03, 2.16);
  const inner = near(/lav_int_0_co/i, 2.0, 2.13);
  if (!outer && !inner) return 0;                                       // в LOD'е этой части крыши нет вовсе
  const sels = ['zbytek', 'camo1'].filter(n => mesh.selNames.includes(n));
  // знак обхода берётся у существующей грани крыши: он должен совпасть и у новых
  const signY = (p) => Math.sign((p[1][2] - p[0][2]) * (p[2][0] - p[0][0]) - (p[1][0] - p[0][0]) * (p[2][2] - p[0][2]));
  const up = outer ? signY(outer.v.map(c => mesh.points[c.i].p)) : -signY(inner.v.map(c => mesh.points[c.i].p));
  let made = 0;
  for (const side of [1, -1]) {
    const cx = -0.423 * side, cz = -2.7895;
    const ring = SEAT.map(([x, z]) => [x * side, z]).map(([x, z]) => [x + Math.sign(x - cx) * GROW, z + Math.sign(z - cz) * GROW]);
    for (const layer of ['outer', 'inner']) {
      const tpl = layer === 'outer' ? outer : inner;
      if (!tpl) continue;
      const inside = layer === 'inner';
      const mid = tpl.v.reduce((s, c) => [s[0] + c.uvFace[0] / tpl.v.length, s[1] + c.uvFace[1] / tpl.v.length], [0, 0]);
      const verts = ring.map(([x, z]) => {
        const p = [x, roofY(x) + (inside ? -0.02 : 0.0015), -z];
        const w = {};
        if (!inside) for (const n of sels) w[n] = 1;
        else if (mesh.selNames.includes('zbytek')) w.zbytek = 1;
        const i = G.addPoint(mesh, p, w);
        const l = Math.hypot(SLOPE, 1), out = [Math.sign(x) * SLOPE / l, 1 / l, 0];
        const n = out.map(v => (inside ? v : -v));                      // нормали MLOD смотрят внутрь видимой стороны
        const uv = inside ? [mid[0] + (x - cx) * 0.012, mid[1] + (z - cz) * 0.012] : roofUV(x, z);
        return { i, n: [n[0], n[1], n[2]], uv: mesh.uvIds.map(() => uv.slice()), uvFace: uv };
      });
      for (let k = 1; k + 1 < verts.length; k++) {
        let v = [verts[0], verts[k], verts[k + 1]];
        if (signY(v.map(c => mesh.points[c.i].p)) !== (inside ? -up : up)) v = [v[0], v[2], v[1]];
        mesh.faces.push({ v, tex: tpl.tex, mat: tpl.mat, flags: tpl.flags,
          sel: new Set(inside ? (mesh.selNames.includes('zbytek') ? ['zbytek'] : []) : sels) });
        made++;
      }
    }
  }
  return made;
}

const model = M_.read(IN), reference = M_.read(IN);
const report = {};
for (let li = 0; li < model.lods.length; li++) {
  const L = model.lods[li];
  if (/^(Memory|HitPoints|LandContact)$/.test(L.name)) continue;      // точки новой башни ставятся на этапе 6
  const sels = M_.selections(L);
  const nP = L.points.length / 3, nF = L.faces.length;
  const turretPt = new Uint8Array(nP), lidPt = new Uint8Array(nP);
  for (const s of sels) {
    const n = s.name.toLowerCase();
    if (TURRET.includes(n)) for (const i of s.pts) turretPt[i] = 1;
    // тела крышек в LOD'ах столкновений остаются неподвижной крышей: там снимается только имя (ниже)
    if (LIDS.includes(n) && VISUAL(L)) for (const i of s.pts) lidPt[i] = 1;
  }
  const delF = new Uint8Array(nF), delP = new Uint8Array(nP);
  const count = { turret: 0, lids: 0, proxy: 0, mixed: 0 };
  for (const s of sels) if (s.name.startsWith('proxy:') && DEL_PROXY.test(s.name)) for (const f of s.faces) if (!delF[f]) {
    delF[f] = 1; count.proxy++;
    for (let k = 0; k < L.faces[f].n; k++) delP[L.faces[f].v[k][0]] = 1;
  }
  L.faces.forEach((f, i) => {
    if (delF[i]) return;
    const pts = f.v.slice(0, f.n).map(v => v[0]);
    for (const [mask, key] of [[turretPt, 'turret'], [lidPt, 'lids']]) {
      if (pts.every(p => mask[p])) { delF[i] = 1; count[key]++; return; }
    }
    if (pts.some(p => turretPt[p] || lidPt[p])) count.mixed++;
  });
  for (let i = 0; i < nP; i++) if (turretPt[i] || lidPt[i]) delP[i] = 1;

  // перенос навесного
  const moved = {};
  for (const [name, mv] of Object.entries(MOVE)) {
    const s = sels.find(x => x.name.toLowerCase() === name);
    if (!s || !s.pts.length) continue;
    for (const i of s.pts) L.points[i * 3 + 2] += mv.back;
    moved[name] = s.pts.length;
  }

  // сборка LOD'а заново: mlod_mesh сохраняет острые рёбра, UV и массу
  const mesh = G.fromLod(L);
  const sum = (pts) => pts.reduce((x, p) => x + p.mass, 0);
  const before = sum(mesh.points);
  const keepLoose = new Set();
  for (let i = 0; i < nP; i++) if (!delP[i]) keepLoose.add(i);           // свободные точки оставленных узлов не теряются
  mesh.faces = mesh.faces.filter((f, i) => !delF[i]);
  if (mesh.hasMass) {                                                    // общая масса пока прежняя; пересчёт с телами башни — этап 6
    const used = new Set(mesh.faces.flatMap(f => f.v.map(c => c.i)));
    const left = mesh.points.reduce((x, p, i) => x + (used.has(i) || keepLoose.has(i) ? p.mass : 0), 0);
    for (const p of mesh.points) p.mass *= before / left;
    count.mass = `${Math.round(before)} (множитель ${(before / left).toFixed(3)})`;
  }
  if (!VISUAL(L)) mesh.selNames = mesh.selNames.filter(n => !LIDS.includes(n.toLowerCase()));
  // кормовая крыша ровная: гнёзда снятых крышек закрываются снаружи и изнутри
  if (L.res < 1e4 || /^View (Gunner|Cargo)$/.test(L.name)) {
    const patched = patchRoof(mesh);
    if (patched) count.patch = patched;
    const done = well.apply(mesh, L);                                    // этап 3: всё под новой башней
    if (done) count.well = done;
    if (done && DUMP && L.name === 'View Gunner') {
      fs.mkdirSync(path.dirname(path.resolve(DUMP)), { recursive: true });
      fs.writeFileSync(DUMP, JSON.stringify(paint.dump(mesh)));
    }
    if (done && LAYOUT) { const own = paint.apply(mesh, LAYOUT); if (own) count.own = own; }
    if (patched || done) {
      for (let i = nP; i < mesh.points.length; i++) keepLoose.add(i);
      const rank = ranker(reference.lods[li], ORDER);                    // порядок материалов как у эталона (иначе окна чёрные)
      const idx = new Map(mesh.faces.map((f, i) => [f, i]));
      mesh.faces.sort((a, b) => rank(a) - rank(b) || idx.get(a) - idx.get(b));
    }
  }
  model.lods[li] = G.toLod(mesh, i => keepLoose.has(i));
  report[L.name] = { ...count, moved: Object.keys(moved).join('+') || undefined, faces: `${nF} -> ${model.lods[li].faces.length}` };
}
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
M_.write(model, OUT);
const wrong = model.lods.map((L, i) => (L.res < 1e4 || /^View (Gunner|Cargo)$/.test(L.name) ? [L.name, misplaced(L, reference.lods[i], ORDER)] : null))
  .filter(x => x && x[1]);
console.log('порядок граней против оригинала:', wrong.length ? JSON.stringify(wrong) : 'без нарушений');
for (const [k, v] of Object.entries(report)) console.log(k.padEnd(22), JSON.stringify(v));
