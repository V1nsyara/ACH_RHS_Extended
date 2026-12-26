// Порядок граней видимых LOD'ов «как у RHS» (обобщение ACH_Stryker/src/tools/face_order.js; wiki 02, «Тёмные окна водителя»).
// Движок рисует секции в порядке граней. Если пересборка поменяла порядок материалов относительно модели RHS,
// окна водителя в игре чёрные. Ранг материала = место его первого появления в том же LOD модели RHS; прокси — первыми;
// свои материалы (own) — сразу за салоном RHS (interior); прочие неизвестные — в конец.
'use strict';
const G = require('./mlod_mesh.js');
const { BS } = require('./util.js');

const key = (f) => ((f.tex || '').split(BS).pop() + '|' + (f.mat || '').split(BS).pop()).toLowerCase();
const isProxy = (f) => [...f.sel].some(n => n.startsWith('proxy:'));
// opts.alias: { "наша.paa|наш.rvmat": "эталонная.paa|эталонный.rvmat" } — материал, поставленный на место другого
const keyer = (opts) => {
  const alias = new Map(Object.entries(opts.alias || {}).map(([a, b]) => [a.toLowerCase(), b.toLowerCase()]));
  return (f) => { const k = key(f); return alias.get(k) || k; };
};
// куски одного материала подряд: «последовательность материалов» без числа граней
const runs = (faces, k) => faces.map(k).filter((x, i, a) => i === 0 || x !== a[i - 1]);
function isSubsequence(a, b) { let j = 0; for (const x of b) if (x === a[j]) j++; return j === a.length; }

function ranker(refLod, opts = {}) {
  const mine = keyer(opts);
  const interior = opts.interior ? new RegExp(opts.interior, 'i') : null, own = opts.own ? new RegExp(opts.own, 'i') : null;
  const rank = new Map();
  for (const f of G.fromLod(refLod).faces) { const k = key(f); if (!rank.has(k)) rank.set(k, rank.size + 1); }
  let after = rank.size;
  if (interior) { after = 0; for (const [k, v] of rank) if (interior.test(k)) after = Math.max(after, v); }
  return (f) => {
    if (isProxy(f)) return 0;
    const k = mine(f);
    if (rank.has(k)) return rank.get(k);
    if (own && own.test(k)) return after + 0.5;
    return rank.size + 1;
  };
}

// сколько граней стоят раньше своего места
function misplaced(L, refLod, opts) {
  const faces = G.fromLod(L).faces, ref = G.fromLod(refLod).faces;
  // та же последовательность материалов, что в эталоне, — порядок не менялся, даже если один материал идёт несколькими кусками
  if (faces.length === ref.length && faces.every((f, i) => key(f) === key(ref[i]))) return 0;
  // opts.keepRuns: модель правилась вырезанием и заменой на месте, а сам донор по рангам не идёт —
  // достаточно, чтобы куски материалов шли в порядке эталона (часть кусков могла исчезнуть)
  if (opts && opts.keepRuns && isSubsequence(runs(faces, keyer(opts)), runs(ref, key))) return 0;
  const rk = ranker(refLod, opts);
  // opts.floating: материалы, чьё место задано намеренно и по эталону не сверяется (плоскость antiwater — после своих граней)
  const free = opts && opts.floating ? new RegExp(opts.floating, 'i') : null;
  let max = 0, n = 0;
  for (const f of faces) { if (free && free.test(key(f))) continue; const r = rk(f); if (r < max) n++; else max = r; }
  return n;
}

// новый LOD с гранями в порядке модели RHS (стабильная сортировка)
function reorderLike(L, refLod, opts) {
  const rk = ranker(refLod, opts), M = G.fromLod(L);
  const idx = new Map(M.faces.map((f, i) => [f, i]));
  M.faces.sort((a, b) => rk(a) - rk(b) || idx.get(a) - idx.get(b));
  return G.toLod(M);
}

module.exports = { ranker, misplaced, reorderLike };
