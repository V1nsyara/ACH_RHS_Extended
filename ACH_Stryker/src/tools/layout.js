// Компоновка MGS до сборки: салон RHS, подогнанный под корпус из Broken Arrow, и манекены экипажа.
// node layout.js <MLOD RHS m1126 (Dep3d)> <папка анимаций rhsusf_c_stryker> <выходная папка>
// Выход в координатах экспорта BA (X влево, Y вверх, Z вперёд): interior.obj, men_in.obj, men_out.obj,
// layout.json (все числа). Будущий MLOD машины = (x, y, -z) от этих координат.
'use strict';
const fs = require('fs'), path = require('path');
const TY = path.join(__dirname, '../../../ACH_Typhoon/src');
const M = require(path.join(TY, 'tools/mlod.js'));
const ANIM = path.join(TY, 'tools/anim');
const B = require(path.join(ANIM, 'bmtr.js')), F = require(path.join(ANIM, 'fk.js')), S = require(path.join(ANIM, 'skel.js'));
const MALE = path.join(TY, 'models/k4386_dshkm/anim/Male.p3d');
const [rhsFile, animDir, out] = process.argv.slice(2);

// ---- совмещение (blender/overlay.py, tools/sections.py, 2026-11-30): оси колёс RHS -> оси колёс MGS ------------
const SHIFT = { y: 0.05, z: 0.10 };
const toBA = (p) => [p[0], p[1] + SHIFT.y, -p[2] + SHIFT.z];          // точка MLOD RHS -> координаты BA
// ---- задняя крыша MGS ниже, чем у M1126: потолок салона опускается за перегородкой моторного отсека ------------
const SQUASH = { z0: 0.40, z1: 0.15, base: 1.35, from: 2.12, to: 1.89 };   // плавно между z0 и z1
// ---- люки экипажа в погоне башни (turret_0_0 и вид сверху export_v2/top.png) ---------------------------------------
const HATCH = { commander: { x: -0.67, z: -0.76 }, gunner: { x: 0.67, z: -0.76 }, radius: 0.30 };
const CREW = [                       // proxy — начало прокси в координатах BA, лицом вперёд
  { role: 'driver', proxy: toBA([0.438, 1.041, -1.741]), in: ['driver_in', 0], out: ['driver_out', 0] },
  // cargo01.001 RHS стоит на 0,22 м ниже своей крыши; погон MGS ≈ 2,11 м
  { role: 'commander', proxy: [HATCH.commander.x, 1.90, -0.95], in: ['tc_in', 0], out: ['tc_turnout', -1] },
  { role: 'gunner', proxy: [HATCH.gunner.x, 1.90, -0.80], in: ['tc_in', 0], out: ['tc_turnout', -1] },
];
// выделения RHS, которые в салон не идут: колёса, свет, CROWS, решётки, крышки люков
const SKIP = /^(proxy:|camo_[34]$|camo_(acc|duke|fc|wc)|wheel|light|otocvez|otochlaven|obsturret|obsgun|hatch|callsign|dec_|spz|vis_optic_(crows|comperiscope)|antenna|zasleh|usti|nabojnice|magazine|ammo|feedtray|recoil|.*mirror)/i;
// общие с наружной обшивкой текстуры (camo_1 / camo_2): такая грань идёт в салон, только если она внутри корпуса BA
const SHARED = /rhsusf_m1126_(hull|parts)_co/i;
const INSIDE_GAP = 0.025;

fs.mkdirSync(out, { recursive: true });
const info = { shift: SHIFT, squash: SQUASH, hatch: HATCH, crew: {} };

function writeObj(file, objects) {
  const lines = [];
  let nv = 0, nt = 0;
  for (const o of objects) {
    lines.push('o ' + o.name);
    for (const p of o.points) lines.push('v ' + p.map(x => x.toFixed(5)).join(' '));
    let cur;
    for (const f of o.faces) {
      if (f.mtl !== cur) { cur = f.mtl; lines.push('usemtl ' + cur); }
      const c = f.v.map(([p, u, v]) => { lines.push(`vt ${u.toFixed(6)} ${v.toFixed(6)}`); return `${p + nv + 1}/${++nt}`; });
      lines.push('f ' + c.join(' '));
    }
    nv += o.points.length;
  }
  fs.writeFileSync(file, lines.join('\n') + '\n');
}

// ---- корпус BA без колёс: проверка «точка внутри» лучами вверх, влево и вправо --------------------------------------
function hullTester() {
  const v = [], tris = [];
  let on = false;
  for (const line of fs.readFileSync(path.join(__dirname, '../source/obj/hull.obj'), 'utf8').split('\n')) {
    if (line.startsWith('v ')) v.push(line.slice(2).split(' ').map(Number));
    else if (line.startsWith('o ')) {
      const [, lod, mesh, bone] = line.slice(2).split('|');
      on = lod === '01' && /^(Chassis|BaseArmor)$/.test(mesh) && !/^[LR]R?\d{3}/.test(bone);
    } else if (on && line.startsWith('f ')) {
      const i = line.slice(2).split(' ').map(c => parseInt(c, 10) - 1);
      for (let k = 1; k + 1 < i.length; k++) tris.push([v[i[0]], v[i[k]], v[i[k + 1]]]);
    }
  }
  const CELL = 0.1;
  const grid = (a, b) => {                          // треугольники по клеткам плоскости осей a, b
    const g = new Map();
    for (const t of tris) {
      const lo = [a, b].map(k => Math.floor(Math.min(t[0][k], t[1][k], t[2][k]) / CELL));
      const hi = [a, b].map(k => Math.floor(Math.max(t[0][k], t[1][k], t[2][k]) / CELL));
      for (let i = lo[0]; i <= hi[0]; i++) for (let j = lo[1]; j <= hi[1]; j++) {
        const key = i + ',' + j;
        (g.get(key) || g.set(key, []).get(key)).push(t);
      }
    }
    return g;
  };
  const gy = grid(0, 2), gx = grid(1, 2);
  const hits = (g, a, b, axis, p, dir) => (g.get(Math.floor(p[a] / CELL) + ',' + Math.floor(p[b] / CELL)) || []).some(([A, B_, C]) => {
    const d = (B_[b] - C[b]) * (A[a] - C[a]) + (C[a] - B_[a]) * (A[b] - C[b]);
    if (Math.abs(d) < 1e-12) return false;
    const u = ((B_[b] - C[b]) * (p[a] - C[a]) + (C[a] - B_[a]) * (p[b] - C[b])) / d;
    const w = ((C[b] - A[b]) * (p[a] - C[a]) + (A[a] - C[a]) * (p[b] - C[b])) / d;
    if (u < 0 || w < 0 || u + w > 1) return false;
    return (u * A[axis] + w * B_[axis] + (1 - u - w) * C[axis] - p[axis]) * dir > INSIDE_GAP;
  });
  return (p) => hits(gy, 0, 2, 1, p, 1) && hits(gx, 1, 2, 0, p, 1) && hits(gx, 1, 2, 0, p, -1);
}

// ---- салон ----------------------------------------------------------------------------------------------------------
{
  const L = M.read(rhsFile).lods.find(l => l.name === 'View Cargo');
  const skip = new Uint8Array(L.faces.length);
  for (const s of M.selections(L)) if (SKIP.test(s.name)) for (const f of s.faces) skip[f] = 1;
  const points = [];
  for (let i = 0; i < L.points.length / 3; i++) {
    const p = toBA(M.pt(L, i));
    if (p[2] < SQUASH.z0 && p[1] > SQUASH.base) {
      const t = Math.min(1, (SQUASH.z0 - p[2]) / (SQUASH.z0 - SQUASH.z1));
      const k = (SQUASH.to - SQUASH.base) / (SQUASH.from - SQUASH.base);
      p[1] = SQUASH.base + (p[1] - SQUASH.base) * (1 + (k - 1) * t);
    }
    points.push(p);
  }
  const mtl = new Map(), faces = [];
  const inside = hullTester();
  const stat = { kept: 0, skipped: 0, outside: 0, hatch: 0 };
  L.faces.forEach((f, i) => {
    if (skip[i] || !f.tex) { stat.skipped++; return; }
    const vs = f.v.slice(0, f.n), c = [0, 1, 2].map(k => vs.reduce((s, v) => s + points[v[0]][k], 0) / vs.length);
    if (Math.abs(c[0]) > 1.22 || c[1] > 2.13 || c[1] < 0.62) { stat.outside++; return; }
    if (SHARED.test(f.tex) && !inside(c)) { stat.outside++; return; }
    // потолок под люками командира и наводчика открыт, чтобы высунувшийся не проходил сквозь обшивку
    if (c[1] > 1.78 && Object.values(HATCH).some(h => h.x !== undefined && Math.hypot(c[0] - h.x, c[2] - h.z) < HATCH.radius)) { stat.hatch++; return; }
    const name = f.tex.startsWith('#') ? 'proc' : path.win32.basename(f.tex).replace(/\.paa$/i, '');
    mtl.set(name, f.tex);
    faces.push({ mtl: name, v: vs.map(v => [v[0], v[2], 1 - v[3]]) });
    stat.kept++;
  });
  const used = new Map(), pts = [];
  for (const f of faces) for (const v of f.v) { if (!used.has(v[0])) { used.set(v[0], pts.length); pts.push(points[v[0]]); } v[0] = used.get(v[0]); }
  writeObj(path.join(out, 'interior.obj'), [{ name: 'interior', points: pts, faces }]);
  fs.writeFileSync(path.join(out, 'interior.textures.json'), JSON.stringify(Object.fromEntries(mtl), null, 1));
  info.interior = stat;
}

// ---- манекены -------------------------------------------------------------------------------------------------------
const male = M.read(MALE).lods[0];
function mannequin(rtm, phase, proxy) {
  const r = B.read(path.join(animDir, 'stryker_m1126_' + rtm + '.rtm'));
  const G = F.globals(r.names, r.phases[(phase + r.phases.length) % r.phases.length]);
  const nP = male.points.length / 3;
  const tags = male.tags.filter(t => !t.name.startsWith('#') && G[t.name.toLowerCase()] && t.data.length >= nP);
  const weighted = new Uint8Array(nP), points = [];
  const world = (q) => [q[0] + proxy[0], q[1] + proxy[1], -q[2] + proxy[2]];     // поза в MLOD: лицо в -Z
  for (let i = 0; i < nP; i++) {
    const p = M.pt(male, i);
    let acc = [0, 0, 0], ws = 0;
    for (const t of tags) {
      const w = t.data[i]; if (!w) continue;
      const wf = w === 1 ? 1 : w / 255, q = F.app(G[t.name.toLowerCase()], p);
      acc = acc.map((v, k) => v + q[k] * wf); ws += wf;
    }
    weighted[i] = ws ? 1 : 0;
    points.push(ws ? world(acc.map(v => v / ws)) : world(p));
  }
  // в Male.p3d есть оружие и пусковая на спине: в компоновке они только мешают
  const prop = new Uint8Array(nP);
  for (const t of male.tags) if (/^(weapon|launcher)$/i.test(t.name)) for (let i = 0; i < nP; i++) if (t.data[i]) prop[i] = 1;
  const faces = male.faces.filter(f => f.v.slice(0, f.n).every(v => weighted[v[0]] && !prop[v[0]]))
    .map(f => ({ mtl: 'man', v: f.v.slice(0, f.n).map(v => [v[0], 0, 0]) }));
  const joint = (b) => world(F.app(G[b], S.pivot[b])).map(x => +x.toFixed(3));
  return { points, faces, joints: { head: joint('head'), pelvis: joint('pelvis'), lefttoe: joint('lefttoebase'),
    lefthand: joint('lefthand'), righthand: joint('righthand') } };
}
for (const state of ['in', 'out']) {
  writeObj(path.join(out, `men_${state}.obj`), CREW.map(c => {
    const m = mannequin(c[state][0], c[state][1], c.proxy);
    (info.crew[c.role] = info.crew[c.role] || { proxy: c.proxy.map(x => +x.toFixed(3)) })[state] = { rtm: c[state][0], ...m.joints };
    return { name: c.role, points: m.points, faces: m.faces };
  }));
}
fs.writeFileSync(path.join(out, 'layout.json'), JSON.stringify(info, null, 1));
console.log(JSON.stringify(info, null, 1));
