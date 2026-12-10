// write RTM_0101: node mkrtm.js out.rtm  (frames from a JSON: {names:[], frames:[{t, m:{bone:[12 floats]}}]})
const fs = require('fs');
function write(file, names, frames, disp = [0, 0, 0]) {
  const nb = names.length; const size = 8 + 12 + 8 + 32 * nb + frames.length * (4 + nb * (32 + 48));
  const b = Buffer.alloc(size); let o = 0; b.write('RTM_0101', 0, 'latin1'); o = 8;
  for (const v of disp) { b.writeFloatLE(v, o); o += 4; }
  b.writeInt32LE(frames.length, o); o += 4; b.writeInt32LE(nb, o); o += 4;
  for (const n of names) { b.write(n, o, 'latin1'); o += 32; }
  for (const f of frames) { b.writeFloatLE(f.t, o); o += 4;
    for (const n of names) { b.write(n, o, 'latin1'); o += 32; const m = f.m[n] || [1,0,0, 0,1,0, 0,0,1, 0,0,0]; for (const v of m) { b.writeFloatLE(v, o); o += 4; } } }
  fs.writeFileSync(file, b);
}
module.exports = { write };
