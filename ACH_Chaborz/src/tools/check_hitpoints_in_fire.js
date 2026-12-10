// Hit-points vs Fire Geometry (BIKI 10.3): for each HitPoints selection, how many points lie outside every Fire Geometry
// component, and in which components the rest lie. Usage (from src): node tools/check_hitpoints_in_fire.js <model.p3d>
// Components that hold a proxy triangle (otocvez with the gunner proxy) give a too-large hull: ignore them. 2026-12-09.
const m=require('../../../_kit/lib/mlod.js'); const md=m.read(process.argv[2]);
const F=md.lods.find(l=>l.name==='Fire Geometry'), H=md.lods.find(l=>l.name==='HitPoints');
const comps=m.selections(F).filter(s=>s.faces.length && !s.name.startsWith('proxy') && !s.faces.some(i=>F.faces[i].n===3 && !F.faces[i].mat));
const hulls=comps.map(s=>{ const pts=[...new Set(s.faces.flatMap(i=>F.faces[i].v.slice(0,F.faces[i].n).map(v=>v[0])))].map(i=>m.pt(F,i));
  const c=[0,1,2].map(k=>pts.reduce((a,p)=>a+p[k],0)/pts.length);
  const planes=s.faces.map(i=>{const f=F.faces[i]; const a=m.pt(F,f.v[0][0]),b=m.pt(F,f.v[1][0]),d=m.pt(F,f.v[2][0]);
    const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],w=[d[0]-a[0],d[1]-a[1],d[2]-a[2]]; let n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];
    const L=Math.hypot(...n)||1; n=n.map(x=>x/L); let off=n[0]*a[0]+n[1]*a[1]+n[2]*a[2];
    if(n[0]*c[0]+n[1]*c[1]+n[2]*c[2]-off>0){n=n.map(x=>-x);off=-off;} return [n,off];});
  return {name:s.name, mat:F.faces[s.faces[0]].mat.split(/[\\/]/).pop(), planes};});
const inside=(p,h)=>h.planes.every(([n,o])=>n[0]*p[0]+n[1]*p[1]+n[2]*p[2]-o<=0.005);
for (const s of m.selections(H)){ if(!s.pts.length) continue;
  const where={}; let out=0;
  for(const i of s.pts){const p=m.pt(H,i); const hs=hulls.filter(h=>inside(p,h)); if(!hs.length) out++; for(const h of hs) where[h.name+'('+h.mat+')']=(where[h.name+'('+h.mat+')']||0)+1;}
  console.log(s.name.padEnd(24), 'pts',String(s.pts.length).padStart(3),' outside',String(out).padStart(3),' ',JSON.stringify(where));}
