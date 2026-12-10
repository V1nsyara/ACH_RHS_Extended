// Read named selections (with IsSectional flag) of LOD 0 from an ODOL v73 p3d.
// usage: node odol_sections.js <odol.p3d> <anims.json>   (anims.json gives the end of the anim block)
'use strict';
const fs = require('fs');
const [, , file, animsFile] = process.argv;
const b = fs.readFileSync(file);
const J = JSON.parse(fs.readFileSync(animsFile, 'utf8'));
const ver = J.ver, nLods = J.resolutions.length;

function lzo1x(src, ip, outLen) {
  const out = Buffer.alloc(outLen); let op = 0;
  const copyMatch = (mpos, n) => { for (let k = 0; k < n; k++) out[op++] = out[mpos + k]; };
  const copyLit = (n) => { src.copy(out, op, ip, ip + n); op += n; ip += n; };
  let t = src[ip++];
  let state = 'loop';
  if (t > 17) { copyLit(t - 17); t = src[ip++]; state = t < 16 ? 'm1lit' : 'match'; }
  for (;;) {
    if (state === 'loop') {
      t = src[ip++];
      if (t >= 16) { state = 'match'; continue; }
      if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 15 + src[ip++]; }
      copyLit(t + 3);
      t = src[ip++];
      if (t >= 16) { state = 'match'; continue; }
      state = 'm1lit';
    }
    if (state === 'm1lit') { // M1 match right after a literal run
      const mpos = op - (1 + 0x0800) - (t >> 2) - (src[ip++] << 2);
      copyMatch(mpos, 3);
    } else { // state === 'match' with t >= 16, or M1 (t < 16) in match context
      if (t >= 64) { const mpos = op - 1 - ((t >> 2) & 7) - (src[ip++] << 3); copyMatch(mpos, (t >> 5) - 1 + 2); }
      else if (t >= 32) {
        t &= 31; if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 31 + src[ip++]; }
        const mpos = op - 1 - ((src[ip] | (src[ip + 1] << 8)) >> 2); ip += 2; copyMatch(mpos, t + 2);
      } else if (t >= 16) {
        let mpos = op - ((t & 8) << 11); t &= 7;
        if (t === 0) { while (src[ip] === 0) { t += 255; ip++; } t += 7 + src[ip++]; }
        mpos -= (src[ip] | (src[ip + 1] << 8)) >> 2; ip += 2;
        if (mpos === op) return { out, ip }; // end marker
        mpos -= 0x4000; copyMatch(mpos, t + 2);
      } else { const mpos = op - 1 - (t >> 2) - (src[ip++] << 2); copyMatch(mpos, 2); }
    }
    t = src[ip - 2] & 3;
    if (t === 0) { state = 'loop'; continue; }
    copyLit(t); t = src[ip++]; state = 'match';
  }
}

let o;
const u32 = () => { const v = b.readUInt32LE(o); o += 4; return v; };
const asciiz = () => { const e = b.indexOf(0, o); const s = b.toString('latin1', o, e); o = e + 1; return s; };
function compressed(size) {
  if (size === 0) return Buffer.alloc(0);
  const flag = b[o]; o += 1; // v>=64 compression flag
  if (!flag) { const d = b.subarray(o, o + size); o += size; return d; }
  const r = lzo1x(b, o, size); o = r.ip; return r.out;
}
const arr = (elem) => { const n = u32(); return { n, data: compressed(n * elem) }; };
const vidx = ver >= 69 ? 4 : 2;

function readSel() {
  const name = asciiz();
  const faces = arr(vidx);
  const unk = b.readInt32LE(o); o += 4;
  const sectional = b[o]; o += 1;
  const sections = arr(4);
  const verts = arr(vidx);
  const wsize = u32(); compressed(wsize);
  return { name, nFaces: faces.n, unk, sectional, nSections: sections.n, nVerts: verts.n };
}

o = J.end ?? 0;
// anim block end is stored by odol_anims.js in J.end
const starts = []; for (let i = 0; i < nLods; i++) starts.push(u32());
const ends = []; for (let i = 0; i < nLods; i++) ends.push(u32());
const lodIdx = Number(process.argv[4] || 0);
const [s0, e0] = [starts[lodIdx], ends[lodIdx]];
// locate the named-selection table: count (u32) followed by a printable name that parses cleanly into the next one
const want = process.argv[5] || 'camo1';
let hit = -1;
for (let p = b.indexOf(Buffer.from(want + '\0', 'latin1'), s0); p >= 0 && p < e0; p = b.indexOf(Buffer.from(want + '\0', 'latin1'), p + 1)) {
  if (b[p - 1] === 0 || b[p - 1] > 0x7e || b[p - 1] < 0x20) { hit = p; break; }
}
if (hit < 0) throw new Error('selection name not found in LOD');
// walk backwards over earlier selections is impossible; instead scan candidate table starts before `hit`
let table = null;
for (let p = hit - 4; p > s0 && p > hit - 2_000_000 && !table; p--) {
  const n = b.readUInt32LE(p);
  if (n < 1 || n > 1000) continue;
  if (!(b[p + 4] >= 0x20 && b[p + 4] < 0x7f)) continue;
  try {
    o = p + 4; const list = [];
    for (let i = 0; i < n; i++) { const s = readSel(); if (!/^[\x20-\x7e]+$/.test(s.name) || s.sectional > 1 || s.unk !== 0) throw 0; list.push(s); }
    if (list.some(s => s.name === want)) table = { at: p, list };
  } catch (e) { /* not a table start */ }
}
if (!table) throw new Error('table not parsed');
console.log(`LOD ${lodIdx} res=${J.resolutions[lodIdx]}: ${table.list.length} named selections @${table.at}`);
console.log('sectional: ' + table.list.filter(s => s.sectional).map(s => s.name).join(', '));
console.log('non-sectional: ' + table.list.filter(s => !s.sectional).map(s => s.name).join(', '));
if (process.argv[6]) fs.writeFileSync(process.argv[6], JSON.stringify({ lod: lodIdx, sectional: table.list.filter(s => s.sectional).map(s => s.name), all: table.list.map(s => s.name) }, null, 1));
