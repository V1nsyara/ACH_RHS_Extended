// MLOD P3D summary: LODs, counts, textures, selections, named properties, proxies, memory points.
// usage: node mlod_info.js <file.p3d> [--sel <lodResolution>]  (prints selections of one LOD in detail)
const fs = require('fs');
const file = process.argv[2];
const buf = fs.readFileSync(file);
let o = 0;
const u32 = () => { const v = buf.readUInt32LE(o); o += 4; return v; };
const f32 = () => { const v = buf.readFloatLE(o); o += 4; return v; };
const str = (n) => { const s = buf.toString('latin1', o, o + n); o += n; return s; };
const asciiz = () => { const e = buf.indexOf(0, o); const s = buf.toString('latin1', o, e); o = e + 1; return s; };

function lodName(r) {
  const special = {
    1e3: 'View Gunner', 1.1e3: 'View Pilot', 1.2e3: 'View Cargo', 1e4: 'Shadow 10000', 1.0001e4: 'Shadow 10001',
    1.1e4: 'Shadow 11000', 1.1001e4: 'Shadow 11001', 1e13: 'Geometry', 1e15: 'Memory', 2e15: 'LandContact', 3e15: 'Roadway',
    4e15: 'Paths', 5e15: 'HitPoints', 6e15: 'View Geometry', 7e15: 'Fire Geometry', 8e15: 'View Cargo Geometry',
    9e15: 'View Cargo Fire Geometry', 1e16: 'View Commander', 1.1e16: 'View Commander Geometry', 1.2e16: 'View Commander Fire Geometry',
    1.3e16: 'View Pilot Geometry', 1.4e16: 'View Pilot Fire Geometry', 1.5e16: 'View Gunner Geometry', 1.6e16: 'View Gunner Fire Geometry',
    1.7e16: 'Sub Parts', 1.8e16: 'Shadow Volume - View Cargo', 1.9e16: 'Shadow Volume - View Pilot', 2e16: 'Shadow Volume - View Gunner',
    2.1e16: 'Wreck', 2e13: 'Geometry Buoyancy', 4e13: 'Geometry PhysX'
  };
  for (const k of Object.keys(special)) if (Math.abs(r - Number(k)) / Number(k) < 1e-4) return special[k];
  if (r >= 1e4 && r < 2e4) return 'Shadow ' + (r - 1e4).toFixed(0);
  return 'res ' + +r.toFixed(3);
}

if (str(4) !== 'MLOD') throw new Error('not MLOD');
const ver = u32(); const nLods = u32();
const detailRes = process.argv.includes('--sel') ? process.argv[process.argv.indexOf('--sel') + 1] : null;
console.log(`MLOD v${ver}, ${nLods} LODs`);
const allTex = new Map(), allMat = new Map();
for (let l = 0; l < nLods; l++) {
  const sig = str(4); const maj = u32(); const min = u32();
  const nP = u32(), nN = u32(), nF = u32(); u32(); // flags
  if (sig !== 'P3DM') throw new Error('bad lod sig ' + sig);
  o += nP * 16 + nN * 12;
  const tex = new Set(), mat = new Set();
  for (let f = 0; f < nF; f++) {
    o += 4 + 4 * 16 + 4; // nVerts, 4 vertices, flags
    const t = asciiz(), m = asciiz();
    if (t) { tex.add(t); allTex.set(t, (allTex.get(t) || 0) + 1); }
    if (m) { mat.add(m); allMat.set(m, (allMat.get(m) || 0) + 1); }
  }
  if (str(4) !== 'TAGG') throw new Error('no TAGG');
  const sels = [], props = [], proxies = [];
  let res;
  for (;;) {
    o += 1; // active flag
    const name = asciiz(); const size = u32();
    if (name === '#EndOfFile#') { o += size; break; }
    if (name === '#Property#') { const k = buf.toString('latin1', o, o + 64).split('\0')[0]; const v = buf.toString('latin1', o + 64, o + 128).split('\0')[0]; props.push(`${k}=${v}`); o += size; continue; }
    if (name.startsWith('#')) { o += size; continue; }
    // selection: size = nP + nF bytes (vertex weights then face flags)
    let nv = 0; for (let i = 0; i < nP; i++) if (buf[o + i]) nv++;
    o += size;
    if (name.startsWith('proxy:')) proxies.push(name); else sels.push(`${name}(${nv})`);
  }
  res = f32();
  const ln = lodName(res);
  console.log(`\n[${l}] ${ln}  (res=${res})  P3DM ${maj}.${min}  points=${nP} faces=${nF}`);
  if (props.length) console.log('  props: ' + props.join(', '));
  if (proxies.length) console.log(`  proxies(${proxies.length}): ` + [...new Set(proxies.map(p => p.replace(/\.\d+$/, '')))].join(' | '));
  const isDetail = detailRes && (ln === detailRes || String(res) === detailRes);
  if (isDetail || /Memory|Geometry$|Fire Geometry|HitPoints|LandContact/.test(ln)) console.log(`  selections(${sels.length}): ` + sels.join(', '));
  else console.log(`  selections: ${sels.length}`);
  if (tex.size && /^res/.test(ln) && l === 0) console.log('  textures: ' + [...tex].join(' | ') + '\n  materials: ' + [...mat].join(' | '));
}
console.log('\nAll textures:'); for (const [t, n] of allTex) console.log(`  ${n}\t${t}`);
console.log('All materials:'); for (const [t, n] of allMat) console.log(`  ${n}\t${t}`);
