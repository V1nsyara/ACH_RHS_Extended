// BMTR <-> global skinning matrices (RTM space). Matrix = {R: 3x3 row-major (R[i][j]), t: [3]}; apply: R x + t
const S = require('./skel.js');
const mul = (A, B) => ({ R: [0,1,2].map(i => [0,1,2].map(j => A.R[i][0]*B.R[0][j] + A.R[i][1]*B.R[1][j] + A.R[i][2]*B.R[2][j])), t: [0,1,2].map(i => A.R[i][0]*B.t[0] + A.R[i][1]*B.t[1] + A.R[i][2]*B.t[2] + A.t[i]) });
const inv = (A) => { const Rt = [0,1,2].map(i => [0,1,2].map(j => A.R[j][i])); return { R: Rt, t: [0,1,2].map(i => -(Rt[i][0]*A.t[0] + Rt[i][1]*A.t[1] + Rt[i][2]*A.t[2])) }; };
const I = () => ({ R: [[1,0,0],[0,1,0],[0,0,1]], t: [0,0,0] });
const app = (A, p) => [0,1,2].map(i => A.R[i][0]*p[0] + A.R[i][1]*p[1] + A.R[i][2]*p[2] + A.t[i]);
const q2R = (q) => { const [x, y, z, w] = q; return [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]; };
const R2q = (m) => { const tr = m[0][0] + m[1][1] + m[2][2]; let x, y, z, w;
  if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; w = s / 4; x = (m[2][1] - m[1][2]) / s; y = (m[0][2] - m[2][0]) / s; z = (m[1][0] - m[0][1]) / s; }
  else if (m[0][0] > m[1][1] && m[0][0] > m[2][2]) { const s = Math.sqrt(1 + m[0][0] - m[1][1] - m[2][2]) * 2; w = (m[2][1] - m[1][2]) / s; x = s / 4; y = (m[0][1] + m[1][0]) / s; z = (m[0][2] + m[2][0]) / s; }
  else if (m[1][1] > m[2][2]) { const s = Math.sqrt(1 + m[1][1] - m[0][0] - m[2][2]) * 2; w = (m[0][2] - m[2][0]) / s; x = (m[0][1] + m[1][0]) / s; y = s / 4; z = (m[1][2] + m[2][1]) / s; }
  else { const s = Math.sqrt(1 + m[2][2] - m[0][0] - m[1][1]) * 2; w = (m[1][0] - m[0][1]) / s; x = (m[0][2] + m[2][0]) / s; y = (m[1][2] + m[2][1]) / s; z = s / 4; }
  return w < 0 ? [-x, -y, -z, -w] : [x, y, z, w]; };
const C = { R: [[-1,0,0],[0,1,0],[0,0,-1]], t: [0,0,0] };
// BMTR local (q, t) -> local matrix in RTM space: C * [R(conj q) | t] * C
const localFromB = (q, t) => mul(mul(C, { R: q2R([-q[0], -q[1], -q[2], q[3]]), t }), C);
const BFromLocal = (L) => { const M = mul(mul(C, L), C); const q = R2q(M.R); return { q: [-q[0], -q[1], -q[2], q[3]], t: M.t }; };
function globals(names, tr) {   // tr[i] = {q, t}
  const idx = Object.fromEntries(names.map((n, i) => [n.toLowerCase(), i])); const G = {};
  const get = (b) => { if (G[b]) return G[b]; const par = S.parent[b]; const P = par ? get(par) : I(); const T = tr[idx[b]]; G[b] = mul(P, T ? localFromB(T.q, T.t) : I()); return G[b]; };
  names.forEach(n => get(n.toLowerCase())); return G;
}
function locals(names, G) { return names.map(n => { const b = n.toLowerCase(); const par = S.parent[b]; const L = par ? mul(inv(G[par]), G[b]) : G[b]; return BFromLocal(L); }); }
module.exports = { mul, inv, I, app, q2R, R2q, globals, locals, localFromB, BFromLocal };
