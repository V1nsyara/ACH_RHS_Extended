const fs=require('fs');const M=require(process.argv[2]);
const L=M.read(process.argv[3]).lods.find(l=>l.name===process.argv[4]);const out=process.argv[5];
const prox=new Uint8Array(L.faces.length);for(const s of M.selections(L))if(s.name.startsWith('proxy:'))for(const f of s.faces)prox[f]=1;
const lines=[];for(let i=0;i<L.points.length/3;i++)lines.push(`v ${L.points[3*i]} ${L.points[3*i+1]} ${-L.points[3*i+2]}`);
let vt=0,vn=0,cur;L.faces.forEach((f,i)=>{if(prox[i])return;const t=(f.tex||'none').split('\\').pop().replace(/\.paa$/i,'');if(t!==cur){cur=t;lines.push('usemtl '+t)}
const c=[];for(let k=0;k<f.n;k++){const[p,n,u,v]=f.v[k];lines.push(`vt ${u} ${1-v}`);
// нормали MLOD хранятся внутрь; в OBJ — наружу и с тем же разворотом Z, что у точек
lines.push(`vn ${-L.normals[3*n]} ${-L.normals[3*n+1]} ${L.normals[3*n+2]}`);c.push(`${p+1}/${++vt}/${++vn}`)}lines.push('f '+c.join(' '))});
fs.writeFileSync(out,lines.join('\n'));
