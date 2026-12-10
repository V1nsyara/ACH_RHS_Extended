// MLOD P3D read/write (P3DM 28.256 LODs). Keeps everything needed for a byte-faithful round trip.
'use strict';
const fs = require('fs');

const SPECIAL = {
  'View Gunner': 1e3, 'View Pilot': 1.1e3, 'View Cargo': 1.2e3, 'Geometry': 1e13, 'Geometry PhysX': 4e13, 'Memory': 1e15,
  'LandContact': 2e15, 'Roadway': 3e15, 'Paths': 4e15, 'HitPoints': 5e15, 'View Geometry': 6e15, 'Fire Geometry': 7e15,
  'View Cargo Geometry': 8e15, 'View Pilot Geometry': 1.3e16, 'View Gunner Geometry': 1.5e16, 'Wreck': 2.1e16,
};
function lodName(r) {
  for (const [k, v] of Object.entries(SPECIAL)) if (Math.abs(r - v) / v < 1e-4) return k;
  if (r >= 1e4 && r < 2e4) return 'Shadow ' + Math.round(r); // 10000+ closed shadow volumes, 11000+ second shadow set
  return 'res ' + +r.toFixed(3);
}

function read(file) {
  const buf = fs.readFileSync(file);
  let o = 0;
  const u32 = () => { const v = buf.readUInt32LE(o); o += 4; return v; };
  const asciiz = () => { const e = buf.indexOf(0, o); const s = buf.toString('latin1', o, e); o = e + 1; return s; };
  if (buf.toString('latin1', 0, 4) !== 'MLOD') throw new Error('not MLOD');
  o = 4;
  const version = u32(), nLods = u32();
  const lods = [];
  for (let l = 0; l < nLods; l++) {
    const sig = buf.toString('latin1', o, o + 4); o += 4;
    if (sig !== 'P3DM') throw new Error('bad LOD sig ' + sig);
    const major = u32(), minor = u32(), nP = u32(), nN = u32(), nF = u32(), flags = u32();
    const points = new Float32Array(nP * 3), pflags = new Uint32Array(nP);
    for (let i = 0; i < nP; i++) {
      points[i * 3] = buf.readFloatLE(o); points[i * 3 + 1] = buf.readFloatLE(o + 4); points[i * 3 + 2] = buf.readFloatLE(o + 8);
      pflags[i] = buf.readUInt32LE(o + 12); o += 16;
    }
    const normals = new Float32Array(nN * 3);
    for (let i = 0; i < nN * 3; i++) { normals[i] = buf.readFloatLE(o); o += 4; }
    const faces = new Array(nF);
    for (let f = 0; f < nF; f++) {
      const n = u32();
      const v = new Array(4);
      for (let k = 0; k < 4; k++) { v[k] = [buf.readUInt32LE(o), buf.readUInt32LE(o + 4), buf.readFloatLE(o + 8), buf.readFloatLE(o + 12)]; o += 16; }
      const fl = u32();
      faces[f] = { n, v, flags: fl, tex: asciiz(), mat: asciiz() };
    }
    if (buf.toString('latin1', o, o + 4) !== 'TAGG') throw new Error('no TAGG'); o += 4;
    const tags = [];
    for (;;) {
      const active = buf[o]; o += 1;
      const name = asciiz(); const size = u32();
      const data = Buffer.from(buf.subarray(o, o + size)); o += size;
      tags.push({ active, name, data });
      if (name === '#EndOfFile#') break;
    }
    const res = buf.readFloatLE(o); o += 4;
    lods.push({ major, minor, flags, points, pflags, normals, faces, tags, res, name: lodName(res) });
  }
  const tail = Buffer.from(buf.subarray(o));
  return { version, lods, tail };
}

function write(model, file) {
  const chunks = [];
  const b4 = (v) => { const b = Buffer.alloc(4); b.writeUInt32LE(v >>> 0); chunks.push(b); };
  const str = (s) => chunks.push(Buffer.from(s + '\0', 'latin1'));
  chunks.push(Buffer.from('MLOD', 'latin1')); b4(model.version); b4(model.lods.length);
  for (const L of model.lods) {
    const nP = L.points.length / 3, nN = L.normals.length / 3;
    chunks.push(Buffer.from('P3DM', 'latin1'));
    b4(L.major); b4(L.minor); b4(nP); b4(nN); b4(L.faces.length); b4(L.flags);
    const pb = Buffer.alloc(nP * 16);
    for (let i = 0; i < nP; i++) {
      pb.writeFloatLE(L.points[i * 3], i * 16); pb.writeFloatLE(L.points[i * 3 + 1], i * 16 + 4);
      pb.writeFloatLE(L.points[i * 3 + 2], i * 16 + 8); pb.writeUInt32LE(L.pflags[i], i * 16 + 12);
    }
    chunks.push(pb);
    const nb = Buffer.alloc(nN * 12);
    for (let i = 0; i < nN * 3; i++) nb.writeFloatLE(L.normals[i], i * 4);
    chunks.push(nb);
    for (const f of L.faces) {
      const fb = Buffer.alloc(4 + 64 + 4);
      fb.writeUInt32LE(f.n, 0);
      for (let k = 0; k < 4; k++) {
        const [p, nn, u, v] = f.v[k];
        fb.writeUInt32LE(p, 4 + k * 16); fb.writeUInt32LE(nn, 8 + k * 16); fb.writeFloatLE(u, 12 + k * 16); fb.writeFloatLE(v, 16 + k * 16);
      }
      fb.writeUInt32LE(f.flags >>> 0, 68);
      chunks.push(fb); str(f.tex); str(f.mat);
    }
    chunks.push(Buffer.from('TAGG', 'latin1'));
    for (const t of L.tags) { chunks.push(Buffer.from([t.active])); str(t.name); b4(t.data.length); chunks.push(t.data); }
    const rb = Buffer.alloc(4); rb.writeFloatLE(L.res); chunks.push(rb);
  }
  if (model.tail) chunks.push(model.tail);
  fs.writeFileSync(file, Buffer.concat(chunks));
}

// Named selection helpers: tag data = nPoints weight bytes + nFaces flag bytes.
function selections(L) {
  const nP = L.points.length / 3;
  return L.tags.filter(t => !t.name.startsWith('#')).map(t => {
    const pts = []; for (let i = 0; i < nP; i++) if (t.data[i]) pts.push(i);
    const faces = []; for (let i = 0; i < L.faces.length; i++) if (t.data[nP + i]) faces.push(i);
    return { name: t.name, pts, faces, tag: t };
  });
}
function props(L) {
  return L.tags.filter(t => t.name === '#Property#').map(t => [t.data.toString('latin1', 0, 64).split('\0')[0], t.data.toString('latin1', 64, 128).split('\0')[0]]);
}
function pt(L, i) { return [L.points[i * 3], L.points[i * 3 + 1], L.points[i * 3 + 2]]; }

module.exports = { read, write, selections, props, pt, lodName };
