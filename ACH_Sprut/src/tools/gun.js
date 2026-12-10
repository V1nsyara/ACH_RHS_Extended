// Этап 3: пулемёт модуля — ПКТ RHS (rhs_heavyweapons\mg\rhs_pkt.p3d) и звенья ленты с патронами из ПКМ RHS
// (rhs_weapons\pkm\pkm.p3d, выделения bullet004–006), поставленные на место модуля. Геометрия, развёртка и
// материалы — RHS; на этапе 6 те же грани вклеиваются в MLOD. Координаты расчёта — MLOD (X влево, нос в -Z).
// node gun.js <папка prepare.sh> <выход.obj> <выход.json>      (OBJ в координатах замеров: z -> -z)
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');

// координаты замеров (Z вперёд)
const MUZZLE = [0.406, 2.970, -0.470];                 // дуло, как у образца (module_muzzle этапа 2)
const BORE = [0.003, 0.0535, -0.6023];                  // дуло rhs_pkt в его MLOD
const FEED = [0.358, 3.013];                            // патрон на приёмном окне (ПКТ питается справа)
const BELT_Z = -1.170;                                  // середина патрона вдоль ствола
const PITCH = 0.0172;                                   // шаг звеньев
// лента от горловины рукава к приёмному окну (XY), затем рукав под пулемётом к коробу слева
const BELT = [[0.329, 2.926], [0.325, 2.955], [0.326, 2.981], [0.333, 3.001], [0.344, 3.012], FEED];
const CHUTE = { path: [[0.542, 2.874], [0.492, 2.860], [0.440, 2.857], [0.390, 2.857], [0.352, 2.868], [0.334, 2.894], [0.329, 2.930]], z: BELT_Z, depth: 0.082, thick: 0.024 };

const SHIFT = [MUZZLE[0] - BORE[0], MUZZLE[1] - BORE[1], -MUZZLE[2] - BORE[2]];

function placedPkt(model) {
  const L = model.lods.find((l) => l.name === 'res 0');
  return { L, faces: L.faces.map((f, i) => i), move: (p) => p.map((x, k) => x + SHIFT[k]), turn: (n) => n };
}

// ПКМ лежит стволом по -X: поворот вокруг Y в положение машины (ствол в -Z, подача справа)
const upright = (p) => [-p[2], p[1], p[0]];

function pointSet(L, name) {
  const s = m.selections(L).find((x) => x.name === name);
  if (!s) throw new Error('pkm: нет выделения ' + name);
  return new Set(s.pts);
}

function centre(L, set) {
  const P = [...set].map((i) => upright(m.pt(L, i)));
  return [0, 1, 2].map((k) => (Math.min(...P.map((p) => p[k])) + Math.max(...P.map((p) => p[k]))) / 2);
}

// точки ленты на расстоянии s от начала и направление в них
function along(line, s) {
  for (let i = 0; i + 1 < line.length; i++) {
    const d = [line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]], len = Math.hypot(...d);
    if (s <= len || i + 2 === line.length) return { p: [line[i][0] + d[0] * s / len, line[i][1] + d[1] * s / len], a: Math.atan2(d[1], d[0]) };
    s -= len;
  }
  return null;
}

function belt(model) {
  const L = model.lods.find((l) => l.name === 'res 1');
  const set = pointSet(L, 'bullet005'), c = centre(L, set);
  const a = centre(L, pointSet(L, 'bullet004')), b = centre(L, pointSet(L, 'bullet006'));
  const ref = Math.atan2(b[1] - a[1], b[0] - a[0]);                     // направление ленты у образцового патрона
  const faces = L.faces.map((f, i) => i).filter((i) => L.faces[i].v.slice(0, L.faces[i].n).every((v) => set.has(v[0])));
  const total = BELT.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - BELT[i][0], p[1] - BELT[i][1]), 0);
  const rounds = [];
  for (let s = total; s > 0; s -= PITCH) {
    const q = along(BELT, s), t = q.a - ref, co = Math.cos(t), si = Math.sin(t);
    const turn = (n) => { const r = upright(n); return [r[0] * co - r[1] * si, r[0] * si + r[1] * co, r[2]]; };
    const move = (p) => { const r = upright(p), x = r[0] - c[0], y = r[1] - c[1]; return [q.p[0] + x * co - y * si, q.p[1] + x * si + y * co, -BELT_Z + r[2] - c[2]]; };
    rounds.push({ L, faces, move, turn });
  }
  return rounds;
}

function read(work) {
  return { pkt: m.read(path.join(work, 'mlod_pkt', 'rhs_pkt.p3d')), pkm: m.read(path.join(work, 'mlod_pkm', 'pkm.p3d')) };
}

function exportObj(work, objFile, jsonFile) {
  const { pkt, pkm } = read(work);
  const items = [['rhs_pkt', placedPkt(pkt)], ...belt(pkm).map((r, i) => ['rhs_belt' + i, r])];
  const lines = ['mtllib ' + path.basename(objFile).replace(/\.obj$/i, '.mtl')], mtl = new Map(), info = { parts: {} };
  let nv = 0, nn = 0, nt = 0;
  const all = { mn: [9, 9, 9], mx: [-9, -9, -9] };
  for (const [name, it] of items) {
    const L = it.L, map = new Map();
    lines.push('o ach_mod_gun|' + name);
    for (const i of it.faces) for (let j = 0; j < L.faces[i].n; j++) {
      const p = L.faces[i].v[j][0];
      if (map.has(p)) continue;
      map.set(p, ++nv);
      const q = it.move(m.pt(L, p)), d = [q[0], q[1], -q[2]];
      for (let k = 0; k < 3; k++) { all.mn[k] = Math.min(all.mn[k], d[k]); all.mx[k] = Math.max(all.mx[k], d[k]); }
      lines.push(`v ${d.map((x) => x.toFixed(5)).join(' ')}`);
    }
    let cur;
    for (const i of it.faces) {
      const f = L.faces[i], key = f.tex ? path.win32.basename(f.tex).replace(/[^\w]+/g, '_') : 'none';
      mtl.set(key, f.tex);
      if (key !== cur) { cur = key; lines.push('usemtl ' + key); }
      const c = [];
      for (let j = 0; j < f.n; j++) {
        const [p, n, u, v] = f.v[j];
        const w = it.turn([L.normals[n * 3], L.normals[n * 3 + 1], L.normals[n * 3 + 2]]);
        lines.push(`vn ${(-w[0]).toFixed(4)} ${(-w[1]).toFixed(4)} ${w[2].toFixed(4)}`);      // нормали MLOD внутрь
        lines.push(`vt ${u.toFixed(6)} ${(1 - v).toFixed(6)}`);
        c.push(`${map.get(p)}/${++nt}/${++nn}`);
      }
      lines.push('f ' + c.join(' '));
    }
    info.parts[name] = { faces: it.faces.length, triangles: it.faces.reduce((s, i) => s + L.faces[i].n - 2, 0) };
  }
  Object.assign(info, { box: all, muzzle: MUZZLE, feed: FEED, beltZ: BELT_Z, rounds: items.length - 1, chute: CHUTE, shiftMlod: SHIFT, textures: Object.fromEntries(mtl) });
  fs.mkdirSync(path.dirname(path.resolve(objFile)), { recursive: true });
  fs.writeFileSync(objFile, lines.join('\n') + '\n');
  fs.writeFileSync(objFile.replace(/\.obj$/i, '.mtl'), [...mtl].map(([k, t]) => `newmtl ${k}\n# ${t}\n`).join(''));
  fs.writeFileSync(objFile.replace(/\.obj$/i, '.textures.json'), JSON.stringify(Object.fromEntries(mtl), null, 1));
  fs.writeFileSync(jsonFile, JSON.stringify(info, null, 1));
  return info;
}

if (require.main === module) {
  const [work, obj, json] = process.argv.slice(2);
  if (!json) throw new Error('node gun.js <папка prepare.sh> <выход.obj> <выход.json>');
  const info = exportObj(work, obj, json);
  const tris = Object.values(info.parts).reduce((s, p) => s + p.triangles, 0);
  console.log(`ПКТ и лента: треугольников ${tris} (ПКТ ${info.parts.rhs_pkt.triangles}), патронов ${info.rounds}`);
  console.log('габарит', info.box.mn.map((x) => x.toFixed(3)).join(' '), '..', info.box.mx.map((x) => x.toFixed(3)).join(' '));
}

module.exports = { read, placedPkt, belt, exportObj, CHUTE, BELT, FEED, BELT_Z, MUZZLE, SHIFT };
