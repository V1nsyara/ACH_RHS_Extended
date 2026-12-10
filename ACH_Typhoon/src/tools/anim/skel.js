// skeleton: parents (OFP2_ManSkeleton) + pivots (ManSkeleton_Pivots.p3d), quaternion math
const fs = require('fs');
const cfg = fs.readFileSync(process.env.SKEL_CFG || require('path').join(__dirname, '../../models/k4386_dshkm/anim/OFP2_ManSkeleton.cfg'), 'utf8');
const body = cfg.slice(cfg.indexOf('class OFP2_ManSkeleton')); const arr = body.slice(body.indexOf('skeletonBones[]'), body.indexOf('};'));
const pairs = [...arr.matchAll(/"([^"]*)"\s*,\s*"([^"]*)"/g)].map(m => [m[1].toLowerCase(), m[2].toLowerCase()]);
const parent = Object.fromEntries(pairs);
const E = require(process.env.MLOD_EDIT || '../mlod_edit.js'); const M = E.read(process.env.PIV || require('path').join(__dirname, '../../models/k4386_dshkm/anim/SkeletonPivots.p3d')); const L = M.lods.find(l => l.name === 'Memory');
const pivot = {}; for (const s of E.selections(L)) if (s.pts.length) pivot[s.name.toLowerCase()] = E.pt(L, s.pts[0]);
const qmul = (a, b) => [a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
const qrot = (q, v) => { const [x, y, z, w] = q; const u = [x, y, z]; const cr = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
  const t = cr(u, v).map(c => 2 * c); const c2 = cr(u, t); return [v[0] + w*t[0] + c2[0], v[1] + w*t[1] + c2[1], v[2] + w*t[2] + c2[2]]; };
const qnorm = (q) => { const n = Math.hypot(...q); return q.map(x => x / n); };
const qaxis = (ax, deg) => { const h = deg * Math.PI / 360, n = Math.hypot(...ax); return [ax[0]/n*Math.sin(h), ax[1]/n*Math.sin(h), ax[2]/n*Math.sin(h), Math.cos(h)]; };
const qconj = (q) => [-q[0], -q[1], -q[2], q[3]];
module.exports = { parent, pivot, pairs, qmul, qrot, qnorm, qaxis, qconj };
