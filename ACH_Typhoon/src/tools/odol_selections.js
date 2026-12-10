// Read the named selections of one ODOL LOD WITH their vertex lists and weights, and compare them to an MLOD LOD.
// usage: node odol_selections.js <odol.p3d> <anims.json> <lodIndex> <mlod.p3d> <mlodLodName> [--json out.json]
'use strict';
const fs = require('fs'), path = require('path');
const { reader } = require('./odol.js');
const m = require('./mlod.js');
const args = process.argv.slice(2);
const [odolFile, animsFile, lodIdxS, mlodFile, mlodLod] = args;
const b = fs.readFileSync(odolFile);
const J = JSON.parse(fs.readFileSync(animsFile, 'utf8'));
const nLods = J.resolutions.length, lodIdx = Number(lodIdxS);
let r = reader(b, J.end); const st = [], en = [];
for (let i = 0; i < nLods; i++) st.push(r.u32()); for (let i = 0; i < nLods; i++) en.push(r.u32());

function readSel(rr) {
  const name = rr.asciiz();
  const faces = rr.array(4);
  const unk = rr.i32();
  const sectional = b[rr.o]; rr.o += 1;
  const sections = rr.array(4);
  const verts = rr.intArray(4);
  const wsize = rr.u32(); const w = rr.compressed(wsize);
  return { name, nFaces: faces.n, unk, sectional, nSections: sections.n, verts, weights: w };
}
// find the table: u32 count followed by parseable selections, containing a known name
const M = m.read(mlodFile);
const L = M.lods.find(l => l.name === mlodLod);
const known = m.selections(L).map(s => s.name.toLowerCase());
let table = null;
for (let p = st[lodIdx]; p < en[lodIdx] - 8 && !table; p++) {
  const n = b.readUInt32LE(p); if (n < 1 || n > 1000 || !(b[p + 4] >= 0x20 && b[p + 4] < 0x7f)) continue;
  try { const rr = reader(b, p + 4); const list = [];
    for (let i = 0; i < n; i++) { const s = readSel(rr); if (!/^[\x20-\x7e]+$/.test(s.name) || s.unk !== 0 || s.sectional > 1) throw 0; list.push(s); }
    if (list.filter(s => known.includes(s.name.toLowerCase())).length >= Math.min(5, n)) table = { at: p, list, end: rr.o };
  } catch (e) { /* next */ }
}
if (!table) throw new Error('selection table not found');
const nP = L.points.length / 3;
console.log(`ODOL LOD ${lodIdx}: ${table.list.length} selections @${table.at}; MLOD ${mlodLod}: ${nP} points`);
const out = {}; let diffs = 0;
for (const s of table.list) {
  const ml = m.selections(L).find(x => x.name.toLowerCase() === s.name.toLowerCase());
  const ov = new Set(s.verts); out[s.name] = { verts: Array.from(s.verts), weights: Array.from(s.weights) };
  if (!ml) { console.log(`  ${s.name}: only in ODOL (${ov.size} verts)`); continue; }
  const mp = new Set(ml.pts);
  const onlyO = [...ov].filter(v => !mp.has(v)).length, onlyM = [...mp].filter(v => !ov.has(v)).length;
  if (onlyO || onlyM) { diffs++; console.log(`  ${s.name.padEnd(24)} odol=${ov.size} mlod=${mp.size} onlyODOL=${onlyO} onlyMLOD=${onlyM} maxIdx=${Math.max(...ov)}`); }
}
console.log(`selections differing: ${diffs} of ${table.list.length}`);
const ji = args.indexOf('--json'); if (ji >= 0) fs.writeFileSync(args[ji + 1], JSON.stringify(out));
