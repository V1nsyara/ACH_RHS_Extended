// Этап 8: интерьер башни по MDE LAV-AD (автор thomasmeunier, разрешение получено), прореженный. Шаг vehicle.json — правит только копию модели.
// Грани — models/interior/interior.json (stage8_pick.js → stage8_decimate.py): треугольники в координатах MLOD нашей модели, с UV и нормалями.
// Добавляются в res 1 и View Gunner (салон виден только изнутри) в выделение otocvez (вращаются с башней).
// Материалы и текстуры: lavad\data\lavad_* → ACH_LAV\data\ach_lav_ad_* (stage8_resources.js, stage8_textures.py).
'use strict';
const fs = require('fs'), path = require('path');
const E = require('../../../../_kit/lib/mlod_edit.js');
const FO = require('../../../../_kit/lib/face_order.js');
const MLOD = require('../../../../_kit/lib/mlod.js');
const DATA = path.join(__dirname, '..', '..', 'models', 'interior', 'interior.json');
const LODS = ['res 1', 'View Gunner'];
const rename = (s) => s.replace(/lavad\\data\\lavad_/gi, 'ACH_LAV\\data\\ach_lav_ad_');

// порядок граней как у эталона RHS (иначе окна чёрные): новые материалы — свои (own), идут сразу за салоном RHS
const PRJ = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', '..', 'vehicle.json'), 'utf8'));
const FACE_ORDER = PRJ.faceOrder;
const REF = path.join(__dirname, '..', '..', '..', FACE_ORDER.reference['ACH_LAV_AD_Stinger.p3d']);

function interior(file) {
  if (!/ACH_LAV_AD_Stinger/i.test(file)) return [];
  const faces = JSON.parse(fs.readFileSync(DATA, 'utf8')).faces;
  const M = E.read(file), done = [];
  for (const name of LODS) {
    const L = M.lods.find(l => l.name === name);
    if (!L || E.selections(L).some(s => s.name === 'ach_interior')) continue;
    const index = new Map(), points = [];
    const idx = (p) => { const k = p.join(','); if (!index.has(k)) { index.set(k, points.length); points.push(p); } return index.get(k); };
    const g = faces.map(f => ({ v: f.v.map(idx), uv: f.uv, n: f.n, tex: rename(f.t), mat: rename(f.m), sels: ['otocvez', 'ach_interior'] }));
    E.appendGeometry(L, { points, faces: g });
    const ref = (global.__refModel || (global.__refModel = MLOD.read(REF))).lods.find(l => l.name === name);
    if (!ref) throw new Error('нет LOD ' + name + ' в эталоне ' + REF);
    M.lods[M.lods.indexOf(L)] = FO.reorderLike(L, ref, FACE_ORDER);
    done.push(`${name}: +${g.length} граней`);
  }
  if (done.length) E.write(M, file);
  return done;
}
module.exports = { interior };
