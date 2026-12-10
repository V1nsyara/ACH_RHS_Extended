// Driver pose ACH_Chaborz_Driver: driver_lsv02 (Qilin) with the wrists solved onto the Chaborz steering wheel rim
// (the vanilla hands are ~0.45 m apart and 0.1 m in front of this rim). Grips at "9:15" on the rim, wrists WRIST_BACK
// towards the driver along the rim normal. Uses tools/anim/seatpose.js (upper body and legs both from driver_lsv02).
// usage: node driver_pose.js <layout.json> <export.json> <out.rtm>
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const [LAY, EXP, OUT] = process.argv.slice(2);
const J = JSON.parse(fs.readFileSync(LAY, 'utf8')), X = JSON.parse(fs.readFileSync(EXP, 'utf8'));
const S = X.steer, t = J.seats.driver.proxy;
const n = S.normal, c = S.center, r = S.radius;
const up = (() => { const u = [0 - n[0] * n[1], 1 - n[1] * n[1], 0 - n[2] * n[1]]; const l = Math.hypot(...u); return u.map(x => x / l); })(); // in the rim plane
const WRIST_BACK = 0.055, GRIP_UP = 0.03;
const grip = (sx) => [c[0] + sx * r, c[1], c[2]].map((v, k) => v + up[k] * GRIP_UP);
const wrist = (g) => g.map((v, k) => v + n[k] * WRIST_BACK);
const targets = { left: wrist(grip(1)).map((v, k) => v - t[k]), right: wrist(grip(-1)).map((v, k) => v - t[k]) };
const tf = OUT + '.targets.json'; fs.writeFileSync(tf, JSON.stringify(targets));
const PO = path.join(__dirname, '..', 'reference', 'poses', 'driver_lsv02.rtm');
console.log(cp.execFileSync('node', [path.join(__dirname, 'anim', 'seatpose.js'), PO, PO, OUT, '--targets', tf]).toString().trim());
fs.unlinkSync(tf);
