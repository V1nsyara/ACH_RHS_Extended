// Урал-63095 (проверка 2026-12-09, AUDIT_2026-12-09.md). Шаги vehicle.json, только копии моделей.
//  lods   — res 2 / 4 / 6 заменяются упрощёнными и добавляется res 8 из models/ural63095/audit_lods.p3d
//           (tools/audit_ural_lods.js), вид водителя — копия View Cargo, loddensitycoef = 25 убирается.
//  damage — выделение zbytek на кузове: HitBody ссылается на него, без выделения повреждения кузова не видны.
'use strict';
const fs = require('fs'), path = require('path');
const E = require('../../../_kit/lib/mlod_edit.js');

const FILE = path.join(__dirname, '..', 'models', 'ural63095', 'audit_lods.p3d');
const isUral = (f) => /U63095/i.test(f);

function lods(file) {
  if (!isUral(file)) return [];
  if (!fs.existsSync(FILE)) throw new Error('нет ' + FILE + ' — запустить tools/audit_ural_lods.js');
  const M = E.read(file), extra = E.read(FILE);
  const out = [];
  for (const L of extra.lods) {
    const i = M.lods.findIndex(l => l.res === L.res);
    if (i >= 0) M.lods[i] = L;
    else M.lods.splice(M.lods.reduce((n, l, k) => (/^res /.test(l.name) ? k + 1 : n), 0), 0, L);
    out.push(`${L.name}: ${L.faces.length}`);
  }
  const cargo = M.lods.find(l => l.name === 'View Cargo');
  if (cargo && !M.lods.some(l => l.name === 'View Pilot')) {
    const copy = { ...cargo, points: cargo.points.slice(), pflags: cargo.pflags.slice(), normals: cargo.normals.slice(), faces: cargo.faces.map(f => ({ ...f, v: f.v.map(v => v.slice()) })), tags: cargo.tags.map(t => ({ ...t, data: Buffer.from(t.data) })), res: 1100, name: 'View Pilot' };
    M.lods.splice(M.lods.indexOf(cargo), 0, copy);
    out.push('View Pilot из View Cargo');
  }
  const geo = M.lods.find(l => l.name === 'Geometry');
  const before = geo.tags.length;
  geo.tags = geo.tags.filter(t => !(t.name === '#Property#' && t.data.toString('latin1', 0, 64).split('\0')[0] === 'loddensitycoef'));
  if (geo.tags.length < before) out.push('loddensitycoef убран');
  E.write(M, file);
  return out;
}

const BODY = /ACH_Typhoon_U63095_(ext1|ext2|int|cabin|reflectors)\.rvmat$/i;
function damage(file) {
  if (!isUral(file)) return [];
  const M = E.read(file), out = [];
  for (const L of M.lods.filter(l => /^(res |View )/.test(l.name))) {
    if (L.tags.some(t => t.name.toLowerCase() === 'zbytek')) continue;
    const wheel = new Set(E.selections(L).filter(s => /^wheel_/i.test(s.name)).flatMap(s => s.pts));
    const nP = L.points.length / 3, data = Buffer.alloc(nP + L.faces.length);
    let n = 0;
    L.faces.forEach((f, i) => {
      if (!BODY.test(f.mat) || wheel.has(f.v[0][0])) return;
      data[nP + i] = 1; for (let k = 0; k < f.n; k++) data[f.v[k][0]] = 1;
      n++;
    });
    if (!n) continue;
    L.tags.splice(L.tags.findIndex(t => t.name.startsWith('#')), 0, { active: 1, name: 'zbytek', data });
    out.push(`${L.name} +${n}`);
  }
  if (out.length) E.write(M, file);
  return out;
}

module.exports = { lods, damage };
