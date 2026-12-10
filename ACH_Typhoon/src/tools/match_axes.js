// Match ODOL animation axes (LOD 0) to Memory-LOD selections of the MLOD.
// usage: node match_axes.js <anims.json> <mlod.p3d> <out.json>
'use strict';
const m = require('./mlod.js');
const [, , animsFile, mlodFile, out] = process.argv;
const J = require(require('path').resolve(animsFile));
const M = m.read(mlodFile);
const mem = M.lods.find(l => l.name === 'Memory');
const sels = m.selections(mem).filter(s => s.pts.length >= 1);
const sub = (a, b) => a.map((x, i) => x - b[i]);
const len = (a) => Math.hypot(...a);
const near = (a, b, e = 2e-3) => len(sub(a, b)) < e;
const norm = (a) => { const l = len(a); return l ? a.map(x => x / l) : a; };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const sim = (a, b) => { // crude name similarity: shared tokens
  const ta = new Set(a.toLowerCase().split(/[^a-z0-9]+/)), tb = b.toLowerCase().split(/[^a-z0-9]+/);
  return tb.filter(t => ta.has(t)).length;
};

const result = [];
J.anims.forEach((a, i) => {
  const ab = J.anims2bones[0][i];
  const bone = ab.bone >= 0 ? J.bones[ab.bone].name : null;
  const r = { i, name: a.name, type: a.type, bone, axis: null, begin: null, end: null, note: '' };
  if (!ab.axisPos) { result.push(r); return; }
  const P = ab.axisPos, D = ab.axisDir;
  const cands = [];
  for (const s of sels) {
    const pts = s.pts.map(p => m.pt(mem, p));
    if (a.type.startsWith('translation')) {
      if (pts.length !== 2) continue;
      const v = sub(pts[1], pts[0]);
      if (near(v, D, 3e-3)) cands.push({ s, how: 'axis', score: sim(s.name, bone + ' ' + a.name) });
      else if (near(v.map(x => -x), D, 3e-3)) cands.push({ s, how: 'axis-reversed', score: sim(s.name, bone + ' ' + a.name) });
    } else if (a.type === 'rotation') {
      if (pts.length !== 2) continue;
      for (const [p0, p1, how] of [[pts[0], pts[1], 'axis'], [pts[1], pts[0], 'axis-reversed']]) {
        if (near(p0, P) && Math.abs(dot(norm(sub(p1, p0)), norm(D)) - 1) < 1e-3) cands.push({ s, how, score: sim(s.name, bone + ' ' + a.name) });
      }
    } else { // rotationX/Y/Z: only a center point matters
      const c = pts.length === 1 ? pts[0] : pts.reduce((acc, p) => acc.map((x, k) => x + p[k] / pts.length), [0, 0, 0]);
      if (near(c, P)) cands.push({ s, how: 'center', score: sim(s.name, bone + ' ' + a.name) });
      else if (pts.length === 2 && (near(pts[0], P) || near(pts[1], P))) cands.push({ s, how: 'endpoint', score: sim(s.name, bone + ' ' + a.name) - 0.5 });
    }
  }
  cands.sort((x, y) => y.score - x.score);
  if (len(D) === 0) r.note = 'zero axis in ODOL (axis missing in source)';
  else if (!cands.length) r.note = 'NO MATCH';
  else {
    r.axis = cands[0].s.name; r.how = cands[0].how;
    if (cands.length > 1) r.alt = cands.slice(1).map(c => `${c.s.name}(${c.how},${c.score})`).join(' ');
  }
  r.axisPos = P; r.axisDir = D;
  result.push(r);
});
require('fs').writeFileSync(out, JSON.stringify(result, null, 1));
for (const r of result) if (r.axisPos) console.log(r.i, r.name, '->', r.axis, r.how || '', r.note, r.alt ? '| alt: ' + r.alt : '');
