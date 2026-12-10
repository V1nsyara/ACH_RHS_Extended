const a=require('./addons.json');const re=new RegExp(process.argv[2],'i');
for(const [k,v] of Object.entries(a)){const n=k.split('/').pop();if(!re.test(n)||k.includes('Turrets/'))continue;
const skip=/chassis|tank?trak|track|^lod|_LOD|wheel|Hull_L|glass$/i;
const items=new Map();for(const m of v)if(!skip.test(m.mesh))items.set(m.mesh,m.mesh+(m.off?'*':'')+'('+(m.tris/1000).toFixed(1)+')');
const tur=Object.entries(a).filter(([t])=>t.includes('Turrets/')&&(t.split('/').pop()+'').toUpperCase().startsWith(n.toUpperCase().replace(/_BASE$/,'')));
console.log('##',k,':',[...items.values()].join(' '));
for(const [t,tv] of tur){const it=new Map();for(const m of tv)if(!/box$|^lod/i.test(m.mesh)&&m.tris>300)it.set(m.mesh,m.mesh+(m.off?'*':'')+'('+(m.tris/1000).toFixed(1)+')');console.log('    T',t.split('/').pop(),':',[...it.values()].join(' '))}}
