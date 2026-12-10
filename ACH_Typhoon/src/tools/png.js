// minimal PNG decoder (8-bit, ctype 2/6, non-interlaced) -> {w,h,ch,data}
const fs=require('fs'),zlib=require('zlib');
function decode(file){const b=fs.readFileSync(file);let o=8,w,h,ct,idat=[];while(o<b.length){const len=b.readUInt32BE(o),type=b.toString('latin1',o+4,o+8),d=b.subarray(o+8,o+8+len);if(type==='IHDR'){w=d.readUInt32BE(0);h=d.readUInt32BE(4);ct=d[9];}else if(type==='IDAT')idat.push(d);else if(type==='IEND')break;o+=12+len;}
const ch=ct===6?4:ct===2?3:ct===0?1:ct===4?2:0;const raw=zlib.inflateSync(Buffer.concat(idat));const st=w*ch;const out=Buffer.alloc(w*h*ch);let p=0;
for(let y=0;y<h;y++){const f=raw[p++];for(let x=0;x<st;x++){const a=x>=ch?out[y*st+x-ch]:0,up=y?out[(y-1)*st+x]:0,c=(x>=ch&&y)?out[(y-1)*st+x-ch]:0;let v=raw[p++];
 if(f===1)v+=a;else if(f===2)v+=up;else if(f===3)v+=(a+up)>>1;else if(f===4){const pp=a+up-c,pa=Math.abs(pp-a),pb=Math.abs(pp-up),pc=Math.abs(pp-c);v+=(pa<=pb&&pa<=pc)?a:(pb<=pc?up:c);}out[y*st+x]=v&255;}}return{w,h,ch,data:out};}
module.exports={decode};
if(require.main===module){for(const f of process.argv.slice(2)){const im=decode(f);let s=[0,0,0],n=0;for(let i=0;i<im.w*im.h;i+=101){for(let k=0;k<3;k++)s[k]+=im.data[i*im.ch+k];n++;}console.log(f.split('/').pop(),im.w,im.h,'ch',im.ch,'mean',s.map(v=>(v/n).toFixed(1)).join(','));}}
