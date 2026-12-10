// Порядок граней видимых LOD'ов «как у RHS» (2026-12-02, подробности — wiki-src.md, раздел про тёмные окна водителя).
// hull_build.js и interior_cut.js пересобирают грань за гранью по островам, и порядок материалов в LOD'е получается другой, чем у модели RHS
// (у RHS: прокси, внешние детали, стёкла перископов, салон, остальная обшивка, декали). Draw-порядок секций следует порядку граней,
// и окна водителя в игре были чёрными. Здесь грани переставляются стабильной сортировкой по рангу материала: индекс первого появления
// материала в соответствующем LOD'е RHS; свои материалы (ach_st_*) идут сразу за салоном RHS (stryker_interior), прочие неизвестные — в конец.
'use strict';
const G = require('./mlod_mesh.js');
const bs = String.fromCharCode(92);
const key = (f) => ((f.tex || '').split(bs).pop() + '|' + (f.mat || '').split(bs).pop()).toLowerCase();
const isProxy = (f) => [...f.sel].some(n => n.startsWith('proxy:'));

function ranker(rhsLod) {
  const R = G.fromLod(rhsLod), rank = new Map();
  for (const f of R.faces) { const k = key(f); if (!rank.has(k)) rank.set(k, rank.size + 1); }
  let after = 0;                                       // последний ранг салона RHS
  for (const [k, v] of rank) if (/stryker_interior/.test(k)) after = Math.max(after, v);
  return (f) => {
    if (isProxy(f)) return 0;
    const k = key(f);
    if (rank.has(k)) return rank.get(k);
    if (/ach_st_/.test(k)) return after + 0.5;
    return rank.size + 1;
  };
}
// L — LOD (формат mlod.js), rhsLod — тот же по имени LOD у RHS; возвращает новый LOD
function reorderLike(L, rhsLod) {
  const rk = ranker(rhsLod), M = G.fromLod(L);
  const idx = new Map(M.faces.map((f, i) => [f, i]));
  M.faces.sort((a, b) => rk(a) - rk(b) || idx.get(a) - idx.get(b));
  return G.toLod(M);
}
module.exports = { reorderLike };
