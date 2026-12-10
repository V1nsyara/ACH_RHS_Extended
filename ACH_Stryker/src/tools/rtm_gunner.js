// Поза наводчика под нашу корзину (2026-12-04, окончательная v1). Основа — поза оператора CROWS RHS (gunner_in): кисти остаются
// на панели и рукоятке, корпус с головой опущен на DROP (голова не лезет в потолок корзины 1,85), ступни подняты на пол корзины
// (поза RHS выше нашей корзины: ступни были на 8 см ниже пола). Руки и ноги пересчитаны двухзвенной обратной кинематикой, локти и
// колени сгибаются в ту же сторону, что в позе RHS. Переходы наружу и обратно — кадры RHS (gunner_turnout / turnin) с плавным
// переходом от своей позы; поза в открытом люке — без изменений (ванильная vehicle_turnout_2_Idle).
// node rtm_gunner.js <папка anims rhsusf_c_stryker> <выход: addons/ACH_Stryker/anim>
'use strict';
const fs = require('fs'), path = require('path');
const AN = path.join(__dirname, '../../../ACH_Typhoon/src/tools/anim');
const B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js')), S = require(path.join(AN, 'skel.js'));

const DROP = Number(process.env.DROP || 0.047);        // корпус вниз, м
const LIFT = Number(process.env.LIFT || 0.095);        // голеностопы вверх, м
const FWD = Number(process.env.FWD || 0.14);           // голеностопы вперёд, м (чтобы колени не поднялись к пульту)

const ELBOW = Number(process.env.ELBOW || 35);         // левый локоть наружу и вверх, градусы: иначе поднятое колено заходит в предплечье

const [dir, out] = process.argv.slice(2);
if (!out) throw new Error('node rtm_gunner.js <anims> <out>');
fs.mkdirSync(out, { recursive: true });
const rtm = (n) => path.join(dir, `stryker_m1126_${n}.rtm`);
const P = S.pivot;
const sub = (a, b) => a.map((x, k) => x - b[k]), add = (a, b) => a.map((x, k) => x + b[k]), sc = (a, s) => a.map(x => x * s);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a), nrm = (a) => sc(a, 1 / len(a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const T = (v) => ({ R: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t: v });
const rotAxis = (ax, ang) => { const [x, y, z] = nrm(ax), c = Math.cos(ang), s = Math.sin(ang), C = 1 - c;
  return { R: [[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]], t: [0, 0, 0] }; };
const rotBetween = (a, b) => { a = nrm(a); b = nrm(b); const ax = cross(a, b), sn = len(ax), cs = dot(a, b); return sn < 1e-9 ? T([0, 0, 0]) : rotAxis(ax, Math.atan2(sn, cs)); };
const rotV = (M, v) => F.app({ R: M.R, t: [0, 0, 0] }, v);

// двухзвенная цепь: корень -> новый корень, конец -> новый конец, средний сустав сгибается в сторону исходного
function chain(G, NG, root, mid, end, rootBones, midBones, newRoot, newEnd, label, spread) {
  const oR = F.app(G[root], P[root]), oM = F.app(G[mid], P[mid]), oE = F.app(G[end], P[end]);
  const L1 = len(sub(P[mid], P[root])), L2 = len(sub(P[end], P[mid]));
  const d = Math.min(len(sub(newEnd, newRoot)), L1 + L2 - 1e-4), u = nrm(sub(newEnd, newRoot));
  const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
  const ur = nrm(sub(oE, oR)), poleR = sub(sub(oM, oR), sc(ur, dot(sub(oM, oR), ur)));
  let pole = nrm(sub(poleR, sc(u, dot(poleR, u))));
  if (spread && spread.deg) {                                              // повернуть сустав вокруг оси корень—конец в сторону spread.out
    let w = sub(spread.out, sc(u, dot(spread.out, u))); w = nrm(sub(w, sc(pole, dot(w, pole))));
    pole = add(sc(pole, Math.cos(spread.deg * Math.PI / 180)), sc(w, Math.sin(spread.deg * Math.PI / 180)));
  }
  const nM = add(add(newRoot, sc(u, a)), sc(pole, h));
  const R1 = rotBetween(sub(oM, oR), sub(nM, newRoot));
  const upM = F.mul(T(newRoot), F.mul(R1, T(sc(oR, -1))));
  const R2 = rotBetween(rotV(R1, sub(oE, oM)), sub(newEnd, nM));
  const loM = F.mul(T(nM), F.mul(F.mul(R2, R1), T(sc(oM, -1))));
  for (const b of rootBones) if (G[b]) NG[b] = F.mul(upM, G[b]);
  for (const b of midBones) if (G[b]) NG[b] = F.mul(loM, G[b]);
  const gap = len(sub(F.app(NG[mid], P[end]), newEnd));
  if (label) console.log(`  ${label}: средний сустав ${oM.map(x => x.toFixed(3))} -> ${nM.map(x => x.toFixed(3))}, невязка конца ${(gap * 1000).toFixed(1)} мм`);
}

function posed(r, verbose) {
  const G = F.globals(r.names, r.phases[0]), NG = {};
  const down = T([0, -DROP, 0]);
  for (const b of Object.keys(G)) NG[b] = /hand/.test(b) || /(arm|forearm)(roll)?$/.test(b) || /(upleg|leg|foot|toebase)(roll)?$/.test(b) ? G[b] : F.mul(down, G[b]);
  for (const s of ['left', 'right']) {
    // рука: плечо опущено вместе с корпусом, кисть на месте
    const shoulder = F.app(G[s + 'arm'], P[s + 'arm']);
    chain(G, NG, s + 'arm', s + 'forearm', s + 'hand', [s + 'arm', s + 'armroll'], [s + 'forearm', s + 'forearmroll'],
      add(shoulder, [0, -DROP, 0]), F.app(G[s + 'hand'], P[s + 'hand']), verbose && s + ' рука', s === 'left' && { out: [1, 1, 0], deg: ELBOW });
    // нога: бедро опущено, голеностоп поднят и вынесен вперёд (в системе RTM вперёд — это -z); ступня только переносится
    const hip = F.app(G[s + 'upleg'], P[s + 'upleg']), ankle = F.app(G[s + 'foot'], P[s + 'foot']);
    const na = add(ankle, [0, LIFT, -FWD]);
    chain(G, NG, s + 'upleg', s + 'leg', s + 'foot', [s + 'upleg', s + 'uplegroll'], [s + 'leg', s + 'legroll'],
      add(hip, [0, -DROP, 0]), na, verbose && s + ' нога');
    for (const b of [s + 'foot', s + 'toebase']) if (G[b]) NG[b] = F.mul(T(sub(na, ankle)), G[b]);
  }
  return F.locals(r.names, NG);
}

const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };
function write(template, file, phases, times) {
  const src = fs.readFileSync(template); let o = 4; const u32 = () => { const v = src.readUInt32LE(o); o += 4; return v; };
  u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (src[o]) o++; o++; } u32(); u32();
  const head = Buffer.from(src.subarray(0, o)); head.writeUInt32LE(phases.length, 21);
  const tb = Buffer.alloc(5 + 4 * times.length); tb.writeUInt32LE(times.length, 0); times.forEach((t, i) => tb.writeFloatLE(t, 5 + 4 * i));
  const frames = phases.map((loc) => {
    const arr = Buffer.alloc(5 + loc.length * 14); arr.writeUInt32LE(loc.length, 0);
    loc.forEach((L, i) => { const p = 5 + i * 14; L.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
    return arr;
  });
  fs.writeFileSync(file, Buffer.concat([head, tb, ...frames]));
}
const slerp = (a, b, s) => { let c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; const bb = c < 0 ? b.map(v => -v) : b; c = Math.abs(c);
  if (c > 0.9995) { const q = a.map((v, k) => v + (bb[k] - v) * s); const n = Math.hypot(...q); return q.map(v => v / n); }
  const th = Math.acos(c), s1 = Math.sin((1 - s) * th) / Math.sin(th), s2 = Math.sin(s * th) / Math.sin(th); return a.map((v, k) => v * s1 + bb[k] * s2); };
const mix = (A, Bp, s) => ({ q: slerp(A.q, Bp.q, s), t: A.t.map((v, k) => v + (Bp.t[k] - v) * s) });
const ease = (s) => s * s * (3 - 2 * s);

const rIn = B.read(rtm('gunner_in'));
console.log('поза внутри:');
const inLoc = posed(rIn, true);
const inBy = Object.fromEntries(rIn.names.map((n, i) => [n, inLoc[i]]));
write(rtm('gunner_in'), path.join(out, 'ACH_Stryker_Gunner_In.rtm'), rIn.phases.map(() => inLoc), rIn.times);
// переходы: кадры RHS, у «своего» конца подменённые нашей позой с плавным переходом на первых/последних 40 % движения
for (const [name, file, ownAtStart] of [['gunner_turnout', 'ACH_Stryker_Gunner_TurnOut.rtm', true], ['gunner_turnin', 'ACH_Stryker_Gunner_TurnIn.rtm', false]]) {
  const r = B.read(rtm(name)), n = r.phases.length;
  const frames = r.phases.map((ph, i) => {
    const s = i / (n - 1), dist = ownAtStart ? s : 1 - s;                    // расстояние от «нашего» конца
    const w = ease(Math.min(1, dist / 0.4));                                 // 0 — наша поза, 1 — кадр RHS
    return r.names.map((b, k) => (inBy[b] ? mix(inBy[b], ph[k], w) : ph[k]));
  });
  write(rtm(name), path.join(out, file), frames, r.times);
  console.log(name, 'кадров', n);
}
console.log(`корпус вниз ${DROP}, голеностопы вверх ${LIFT} и вперёд ${FWD}`);
