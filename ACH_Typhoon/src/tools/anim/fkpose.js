const S = require('./skel.js'); const B = require('./bmtr.js'); const F = require('./fk.js');
const r = B.read(process.argv[2]); const G = F.globals(r.names, r.phases[0]);
for (const b of ['pelvis','spine3','head','leftshoulder','leftforearm','lefthand','righthand','leftupleg','leftleg','leftfoot','lefttoebase','rightupleg','rightleg','rightfoot','righttoebase'])
  console.log(b.padEnd(14), F.app(G[b], S.pivot[b] || [0,0,0]).map(x => x.toFixed(3)).join(', '));
