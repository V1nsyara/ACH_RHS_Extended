// Binary/ASCII STL: triangle count and bounding box (streams large files).
// usage: node stl_info.js <file.stl>
'use strict';
const fs = require('fs');
const f = process.argv[2];
const fd = fs.openSync(f, 'r'); const size = fs.fstatSync(fd).size;
const head = Buffer.alloc(84); fs.readSync(fd, head, 0, 84, 0);
const n = head.readUInt32LE(80);
const ascii = head.toString('latin1', 0, 5) === 'solid' && 84 + n * 50 !== size;
console.log(`${f.split(/[\\/]/).pop()}: ${size} bytes, header "${head.toString('latin1', 0, 80).replace(/\0+$/, '').trim()}", ${ascii ? 'ASCII?' : 'binary'}, triangles ${n}, expected size ${84 + n * 50}`);
if (ascii) process.exit(0);
const mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
const CH = 50 * 200000; const buf = Buffer.alloc(CH);
for (let off = 84, left = n; left > 0;) {
  const k = Math.min(left, 200000); fs.readSync(fd, buf, 0, k * 50, off);
  for (let t = 0; t < k; t++) for (let v = 0; v < 3; v++) for (let a = 0; a < 3; a++) { const x = buf.readFloatLE(t * 50 + 12 + v * 12 + a * 4); if (x < mn[a]) mn[a] = x; if (x > mx[a]) mx[a] = x; }
  off += k * 50; left -= k;
}
console.log(`  bbox min ${mn.map(x => x.toFixed(2)).join(', ')}  max ${mx.map(x => x.toFixed(2)).join(', ')}  size ${mx.map((x, i) => (x - mn[i]).toFixed(2)).join(' x ')}`);
