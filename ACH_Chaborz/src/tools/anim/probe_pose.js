// Prints key joints (pose space: front -Z, up +Y) of the first and last phase of BMTR RTMs.
// usage: node probe_pose.js <rtm> [...]
'use strict';
const path = require('path');
const AN = process.env.TYPHOON_ANIM || path.join(__dirname, '../../../../ACH_Typhoon/src/tools/anim');
const S = require(path.join(AN, 'skel.js')), B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js'));
const J = (G, b) => F.app(G[b], S.pivot[b]);
const BONES = ['pelvis', 'spine3', 'neck1', 'head', 'leftarm', 'lefthand', 'righthand', 'leftleg', 'lefttoebase'];
for (const f of process.argv.slice(2)) {
  const r = B.read(f); console.log(path.basename(f), 'phases', r.phases.length);
  for (const pi of [0, r.phases.length - 1]) {
    const G = F.globals(r.names, r.phases[pi]);
    console.log('  phase', pi, BONES.map(b => b + '(' + J(G, b).map(x => x.toFixed(2)).join(',') + ')').join(' '));
  }
}
