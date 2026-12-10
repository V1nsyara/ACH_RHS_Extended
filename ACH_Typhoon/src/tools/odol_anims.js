// Extract skeleton + animations (+ per-LOD bone binding and axes) from an ODOL v73 p3d.
// usage: node odol_anims.js <odol.p3d> <out.json>
'use strict';
const fs = require('fs');
const [, , file, out] = process.argv;
const b = fs.readFileSync(file);
if (b.toString('latin1', 0, 4) !== 'ODOL') throw new Error('not ODOL');
const ver = b.readUInt32LE(4);
let o = 8;
const u32 = () => { const v = b.readUInt32LE(o); o += 4; return v; };
const i32 = () => { const v = b.readInt32LE(o); o += 4; return v; };
const f32 = () => { const v = b.readFloatLE(o); o += 4; return v; };
const asciiz = () => { const e = b.indexOf(0, o); const s = b.toString('latin1', o, e); o = e + 1; return s; };
const printable = (s) => /^[\x20-\x7e]*$/.test(s);

u32(); // appID
if (ver >= 75) o += 8; // v75 (current Binarize) has 8 extra header bytes; v73 (MMM release) has none
asciiz(); // muzzleFlash
const nLods = u32();
const resolutions = []; for (let i = 0; i < nLods; i++) resolutions.push(f32());

// Skeleton: find "<name>\0" + isDiscrete(byte) + nBones(u32) + pairs
const skelNameEnd = b.indexOf(Buffer.from('_skeleton\0', 'latin1'), o);
let s = skelNameEnd; while (b[s - 1] >= 0x20 && b[s - 1] < 0x7f) s--;
o = s;
const skeletonName = asciiz();
const isDiscrete = b[o]; o += 1;
const nBones = u32();
const bones = [];
for (let i = 0; i < nBones; i++) bones.push({ name: asciiz(), parent: asciiz() });
const skelEnd = o;

const TYPES = ['rotation', 'rotationX', 'rotationY', 'rotationZ', 'translation', 'translationX', 'translationY', 'translationZ', 'direct', 'hide'];
const ADDR = ['clamp', 'mirror', 'loop'];

function tryParse(start) {
  o = start;
  if (b[o] !== 1) return null; o += 1; // hasAnims
  const n = u32(); if (n === 0 || n > 2000) return null;
  const anims = [];
  for (let i = 0; i < n; i++) {
    const t = u32(); if (t > 9) return null;
    const name = asciiz(), source = asciiz();
    if (!name || !printable(name) || !printable(source) || name.length > 120) return null;
    const a = { type: TYPES[t], name, source, f: [f32(), f32(), f32(), f32()], period: f32(), initPhase: f32(), address: ADDR[u32()] || '?' };
    if (t <= 3) { a.angle0 = f32(); a.angle1 = f32(); }
    else if (t <= 7) { a.offset0 = f32(); a.offset1 = f32(); }
    else if (t === 8) { a.axisPos = [f32(), f32(), f32()]; a.axisDir = [f32(), f32(), f32()]; a.angle = f32(); a.axisOffset = f32(); }
    else { a.hideValue = f32(); a.unhideValue = f32(); }
    anims.push(a);
  }
  const nRes = u32(); if (nRes !== nLods) return null;
  const bones2anims = [];
  for (let l = 0; l < nRes; l++) {
    const nb = u32(); if (nb > 5000) return null;
    const per = [];
    for (let k = 0; k < nb; k++) { const c = u32(); const arr = []; for (let j = 0; j < c; j++) arr.push(u32()); per.push(arr); }
    bones2anims.push(per);
  }
  const anims2bones = [];
  for (let l = 0; l < nRes; l++) {
    const per = [];
    for (let j = 0; j < n; j++) {
      const bi = i32(); const e = { bone: bi };
      if (bi !== -1 && anims[j].type !== 'direct' && anims[j].type !== 'hide') { e.axisPos = [f32(), f32(), f32()]; e.axisDir = [f32(), f32(), f32()]; }
      per.push(e);
    }
    anims2bones.push(per);
  }
  return { anims, bones2anims, anims2bones, end: o };
}

let res = null;
for (let p = skelEnd; p < skelEnd + 200000 && !res; p++) res = tryParse(p);
if (!res) throw new Error('anim block not found');
const result = { ver, resolutions, skeletonName, isDiscrete, bones, ...res };
fs.writeFileSync(out, JSON.stringify(result, null, 1));
console.log(`ODOL v${ver}, ${nLods} LODs, skeleton ${skeletonName} (${bones.length} bones, discrete=${isDiscrete}), ${res.anims.length} anims, block ends @${res.end}`);
