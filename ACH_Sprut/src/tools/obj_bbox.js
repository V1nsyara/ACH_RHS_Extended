const fs=require('fs');
for (const f of process.argv.slice(2)) {
  const V=[]; let obj='', mat=''; const B={};
  for (const l of fs.readFileSync(f,'utf8').split('\n')) {
    const t=l.split(' ');
    if (t[0]==='v') V.push(t.slice(1,4).map(Number));
    else if (t[0]==='o') obj=t[1];
    else if (t[0]==='usemtl') mat=t[1];
    else if (t[0]==='f') { const k=obj.split('|').slice(0,3).join('|')+' :: '+mat; const b=B[k]||(B[k]={n:0,lo:[1e9,1e9,1e9],hi:[-1e9,-1e9,-1e9]}); b.n++;
      for (const c of t.slice(1)) { const v=V[+c.split('/')[0]-1]; for(let i=0;i<3;i++){b.lo[i]=Math.min(b.lo[i],v[i]);b.hi[i]=Math.max(b.hi[i],v[i]);} } }
  }
  console.log('== '+f.split('/').pop());
  for (const [k,b] of Object.entries(B)) if(b.n>20) console.log(k,'f'+b.n,'x',b.lo[0].toFixed(2),b.hi[0].toFixed(2),'y',b.lo[1].toFixed(2),b.hi[1].toFixed(2),'z',b.lo[2].toFixed(2),b.hi[2].toFixed(2));
}
