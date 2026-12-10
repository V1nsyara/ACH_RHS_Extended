// Grey paint scheme for every Typhoon texture set. v1 (2026-11-16) = the light "grey" of the Ural-63095; v2 (same day,
//  user: "тёмно-серый как у Квиллина") = the dark grey of the vanilla Qilin Black (CSAT_LSV_01_black_co), see QILIN below.
// v1 notes:
//  The Ural grey differs from its green only in colour: same luminance (~57), neutral (57.4, 57.5, 57.2). So the grey
//  scheme here is the Green scheme with its olive paint desaturated:
//   - paint = pixels that differ between <set>_co and <set>_tan_co (|dRGB| > 30), olive-like (B lowest, low chroma) and
//     not bright (lum < 100: the white interior panels of the K4386 green stay white);
//   - grey = luminance of the green pixel x K, K = 40 / mean paint luminance of the set. 40 is the Ural grey brought to
//     the Typhoon materials: the Ural rvmat has a neutral DT (0.5), the Typhoon body/turret DT is white (x2 diffuse),
//     so linear 57.4 / 2 -> sRGB ~40. Check: the K4386 green (38, 39, 34) x2 matches the Ural green (53, 59, 49);
//   - dirty: <set>_dirt_co + (grey - green) x (1 - mud), mud = |dirt - clean| / 60 (mud keeps its own colour).
//  Writes <set>_grey_co.paa / <set>_grey_dirt_co.paa into the data folder (ImageToPAA).
// usage: node grey_scheme.js <addons/ACH_Typhoon/data> <work dir>
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'), cp = require('child_process');
const { decode } = require('./png.js');
const [, , DATA, WORK] = process.argv;
if (!DATA || !WORK) throw new Error('usage: node grey_scheme.js <data dir> <work dir>');
const I2P = 'D:\\SteamLibrary\\steamapps\\common\\Arma 3 Tools\\ImageToPAA\\ImageToPAA.exe';
const SETS = ['ACH_Typhoon_K4386_body', 'ACH_Typhoon_K4386_turret', 'ach_typhoon_kord', 'ach_2s41_turret', 'ach_2s41_bed', 'ACH_Typhoon_K53949_body'];
// v2 target: Qilin Black paint, median of the big panels of CSAT_LSV_01_black_co = sRGB (42.5, 43.5, 47.5), slightly blue.
//  Brought to the Typhoon materials: the Qilin rvmat (CSAT_LSV_01.rvmat) has DT 0.5 (neutral) but diffuse 0.4 /
//  ambient 0.5; the Typhoon body/turret rvmats have diffuse 1 / ambient 1 and a white DT (x2). Linear factor
//  = mean(0.4, 0.5) / 2 = 0.225 -> about sRGB (17, 18, 20). Detail: per channel, pixel lum x K_c (sRGB multiply =
//  linear multiply), so the Qilin tint is kept.
const QILIN = [42.5, 43.5, 47.5], FACTOR = (0.4 + 0.5) / 2 / 2;
const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
const srgb = (l) => 255 * (l <= 0.0031308 ? l * 12.92 : 1.055 * l ** (1 / 2.4) - 0.055);
// v3 hue correction from the in-game test (2026-11-16, user: "серый выглядит тёмно-синим по сравнению с Квиллином"):
//  screenshot medians in one scene: Qilin Black hood 47,47,51; K4386 grey hood 40,45,52; K-53949 36,40,46. Relative to G
//  (linear) the Typhoon grey came out R x0.82, B x1.12 against the Qilin -> texture R x1.22, B x0.89 (linear). The same
//  factors are used for the Chaborz grey (ACH_Chaborz/src/blender/chaborz_schemes.py, GREY_CORR).
const GREY_CORR = [1.22, 1.0, 0.89];
const TARGET = QILIN.map((v, c) => srgb(lin(v) * FACTOR * GREY_CORR[c]));
console.log('target sRGB', TARGET.map((v) => v.toFixed(1)).join(', '));

const crcT = new Int32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c; });
const crc = (b) => { let c = -1; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return (c ^ -1) >>> 0; };
const chunk = (t, d) => { const l = Buffer.alloc(4); l.writeUInt32BE(d.length); const td = Buffer.concat([Buffer.from(t, 'latin1'), d]); const c = Buffer.alloc(4); c.writeUInt32BE(crc(td)); return Buffer.concat([l, td, c]); };
function encode(file, { w, h, ch, data }) {
  const st = w * ch, raw = Buffer.alloc((st + 1) * h);
  for (let y = 0; y < h; y++) data.copy(raw, y * (st + 1) + 1, y * st, y * st + st);
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = ch === 4 ? 6 : 2;
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw, { level: 6 })), chunk('IEND', Buffer.alloc(0))]));
}
const toPng = (name) => { const out = path.join(WORK, name + '.png'); if (!fs.existsSync(out)) cp.execFileSync(I2P, [path.join(DATA, name + '.paa'), out]); return decode(out); };
const toPaa = (name, img) => { const png = path.join(WORK, name + '.png'); encode(png, img); cp.execFileSync(I2P, [png, path.join(DATA, name + '.paa')]); };
const lum = (d, i) => d[i] * 0.299 + d[i + 1] * 0.587 + d[i + 2] * 0.114;

fs.mkdirSync(WORK, { recursive: true });
for (const set of SETS) {
  const G = toPng(set + '_co'), T = toPng(set + '_tan_co'), D = toPng(set + '_dirt_co');
  if (T.w !== G.w || D.w !== G.w || T.h !== G.h || D.h !== G.h) throw new Error(set + ': sizes differ');
  const n = G.w * G.h, mask = new Uint8Array(n);
  let sum = 0, cnt = 0;
  for (let p = 0; p < n; p++) {
    const i = p * G.ch, j = p * T.ch, g = G.data;
    const d = Math.abs(g[i] - T.data[j]) + Math.abs(g[i + 1] - T.data[j + 1]) + Math.abs(g[i + 2] - T.data[j + 2]);
    const r = g[i], gg = g[i + 1], b = g[i + 2], L = lum(g, i), chroma = Math.max(r, gg, b) - Math.min(r, gg, b);
    if (d > 30 && L < 100 && b <= Math.min(r, gg) + 2 && chroma <= 40) { mask[p] = 1; sum += L; cnt++; }
  }
  const K = TARGET.map((t) => t / (sum / cnt));
  const grey = { w: G.w, h: G.h, ch: G.ch, data: Buffer.from(G.data) };
  const dirty = { w: D.w, h: D.h, ch: D.ch, data: Buffer.from(D.data) };
  for (let p = 0; p < n; p++) {
    if (!mask[p]) continue;
    const i = p * G.ch, k = p * D.ch, L = lum(G.data, i);
    const mud = Math.min(1, (Math.abs(D.data[k] - G.data[i]) + Math.abs(D.data[k + 1] - G.data[i + 1]) + Math.abs(D.data[k + 2] - G.data[i + 2])) / 60);
    for (let c = 0; c < 3; c++) {
      const v = Math.min(255, Math.round(L * K[c]));
      grey.data[i + c] = v;
      dirty.data[k + c] = Math.max(0, Math.min(255, Math.round(D.data[k + c] + (v - G.data[i + c]) * (1 - mud))));
    }
  }
  toPaa(set + '_grey_co', grey);
  toPaa(set + '_grey_dirt_co', dirty);
  console.log(`${set} ${G.w}x${G.h}: paint ${(cnt / n * 100).toFixed(1)}%, mean lum ${(sum / cnt).toFixed(1)} -> x${K.map((k) => k.toFixed(3)).join('/')}`);
}
