// Позы из poses.json (poses.py) -> RTM (BMTR v5 без сжатия) в ../addons/ACH_Stryker/anim, переходы «высунуться/забраться»,
// src/models/crew/crew.json (прокси, кости, состояния и действия CfgMoves для этапа 7) и дамп записанных RTM для проверок.
// node write_rtm.js <папка anims rhsusf_c_stryker> <poses.json> <выход anim> <выход crew.json> <дамп.json>
'use strict';
const fs = require('fs'), path = require('path');
const AN = path.join(__dirname, '../../../../../ACH_Typhoon/src/tools/anim');
const B = require(path.join(AN, 'bmtr.js')), F = require(path.join(AN, 'fk.js')), S = require(path.join(AN, 'skel.js'));

const [rhs, posesFile, outDir, crewFile, dumpFile] = process.argv.slice(2);
if (!dumpFile) throw new Error('node write_rtm.js <anims> <poses.json> <anim> <crew.json> <dump.json>');
const POSES = JSON.parse(fs.readFileSync(posesFile, 'utf8'));
const TEMPLATE = path.join(rhs, 'stryker_m1126_gunner_in.rtm');
const T = B.read(TEMPLATE);
const names = T.names.map(n => n.toLowerCase());
const face = (n) => /^(face_|eye)/.test(n);

// глобальные матрицы из poses.json -> локальные в порядке костей шаблона; чего нет — как в шаблоне
function locals(G) {
  const g = {};
  for (const [b, [R, t]] of Object.entries(G)) g[b] = { R, t };
  return names.map((n, i) => {
    const par = S.parent[n];
    if (face(n) || !g[n] || (par && !g[par])) return { q: T.phases[0][i].q, t: T.phases[0][i].t };
    return F.BFromLocal(par ? F.mul(F.inv(g[par]), g[n]) : g[n]);
  });
}
// кадры чужого RTM в порядке костей шаблона
function foreign(file) {
  const r = B.read(path.join(rhs, file));
  const at = Object.fromEntries(r.names.map((n, i) => [n.toLowerCase(), i]));
  return r.phases.map(ph => names.map((n, i) => (n in at ? { q: ph[at[n]].q, t: ph[at[n]].t } : { q: T.phases[0][i].q, t: T.phases[0][i].t })));
}

const toHalf = (v) => { const f = new Float32Array([v]), i = new Uint32Array(f.buffer)[0]; const s = (i >>> 16) & 0x8000; let e = ((i >>> 23) & 0xff) - 127 + 15, m = i & 0x7fffff;
  if (e <= 0) { if (e < -10) return s; m = (m | 0x800000) >> (1 - e); return s | ((m + 0x1000) >> 13); } if (e >= 31) return s | 0x7c00; const hv = s | (e << 10) | (m >> 13); return (m & 0x1000) ? hv + 1 : hv; };
function write(file, frames, times) {
  const src = fs.readFileSync(TEMPLATE); let o = 4; const u32 = () => { const v = src.readUInt32LE(o); o += 4; return v; };
  u32(); o++; o += 12; u32(); u32(); u32(); const nb = u32(); for (let i = 0; i < nb; i++) { while (src[o]) o++; o++; } u32(); u32();
  const head = Buffer.from(src.subarray(0, o)); head.writeUInt32LE(frames.length, 21);
  const tb = Buffer.alloc(5 + 4 * times.length); tb.writeUInt32LE(times.length, 0); times.forEach((t, i) => tb.writeFloatLE(t, 5 + 4 * i));
  const body = frames.map((loc) => {
    const arr = Buffer.alloc(5 + loc.length * 14); arr.writeUInt32LE(loc.length, 0);
    loc.forEach((L, i) => { const p = 5 + i * 14; L.q.forEach((v, k) => arr.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(v * 16384))), p + 2 * k)); L.t.forEach((v, k) => arr.writeUInt16LE(toHalf(v), p + 8 + 2 * k)); });
    return arr;
  });
  fs.writeFileSync(file, Buffer.concat([head, tb, ...body]));
}
const slerp = (a, b, s) => { let c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; const bb = c < 0 ? b.map(v => -v) : b; c = Math.abs(c);
  if (c > 0.9995) { const q = a.map((v, k) => v + (bb[k] - v) * s); const n = Math.hypot(...q); return q.map(v => v / n); }
  const th = Math.acos(c), s1 = Math.sin((1 - s) * th) / Math.sin(th), s2 = Math.sin(s * th) / Math.sin(th); return a.map((v, k) => v * s1 + bb[k] * s2); };
const mix = (A, Bp, s) => A.map((a, i) => ({ q: slerp(a.q, Bp[i].q, s), t: a.t.map((v, k) => v + (Bp[i].t[k] - v) * s) }));
const ease = (s) => s * s * (3 - 2 * s);
const N = 21, TIMES = Array.from({ length: N }, (_, i) => i / (N - 1));

fs.mkdirSync(outDir, { recursive: true });
const FILES = {
  gunner: { out: 'Gunner', out_kia: 'Gunner_Dead', in: 'Gunner_In', in_kia: 'Gunner_In_Dead' },
  loader: { out: 'Loader', out_kia: 'Loader_Dead', in: 'Loader_In', in_kia: 'Loader_In_Dead' },
  commander: { out: 'Cmdr', out_kia: 'Cmdr_Dead', in: 'Cmdr_In', in_kia: 'Cmdr_In_Dead' },
  cargo5: { in: 'Cargo5_In', in_kia: 'Cargo5_In_Dead' },
};
const loc = {}, written = [];
const emit = (name, frames, times) => { const f = `ACH_Stryker_M1129_${name}.rtm`; write(path.join(outDir, f), frames, times); written.push(f); };
const TRANS = POSES._transitions || {};
delete POSES._transitions;
for (const k of Object.keys(POSES)) if (POSES[k].state === 'mid') delete POSES[k];
for (const P of Object.values(POSES)) {
  const name = FILES[P.role][P.state], l = locals(P.G);
  loc[`${P.role}.${P.state}`] = l;
  if (P.state.endsWith('kia')) emit(name, [l], [0]); else emit(name, [l, l], [0, 1]);
}
// переходы своих поз — кадры transitions.py (ступни поверху); пятый номер — кадры RHS, у «своего» конца подменённые сдвинутой позой
for (const [role, base] of [['gunner', 'Gunner'], ['loader', 'Loader'], ['commander', 'Cmdr']]) {
  const own = TRANS[base + '_TurnOut'];
  if (!own || own.length !== N) throw new Error('нет кадров ' + base + '_TurnOut: запустить transitions.py');
  const up = own.map(locals);
  emit(base + '_TurnOut', up, TIMES);
  emit(base + '_TurnIn', up.slice().reverse(), TIMES);
}
for (const [file, name, ownAtStart] of [['stryker_m1126_tc_turnout.rtm', 'Cargo5_TurnOut', true], ['stryker_m1126_tc_turnin.rtm', 'Cargo5_TurnIn', false]]) {
  const fr = foreign(file), n = fr.length, times = B.read(path.join(rhs, file)).times;
  emit(name, fr.map((ph, i) => { const s = i / (n - 1), dist = ownAtStart ? s : 1 - s; return mix(loc['cargo5.in'], ph, ease(Math.min(1, dist / 0.4))); }), times);
}
console.log('RTM:', written.length, '| костей', names.length);

// ---------- crew.json ----------
const A = (n) => `ACH_Stryker_M1129_${n}`;
const anim = (n) => `ACH_Stryker\\anim\\ACH_Stryker_M1129_${n}.rtm`;
const crew = {
  coords: 'замеры: X влево, Y вверх от земли, Z вперёд, метры; MLOD = (x, y, -z). yaw — курс лица от носа, влево положительный. Прокси и позы на круге — в походном положении (ствол назад, mainTurret 180°); в модели круг в покое развёрнут (src/tools/turret_home.js)',
  proxy_triangle: 'прокси экипажа: короткий катет вдоль направления «+Z прокси» (у прокси без поворота — MLOD +Z, лицом вперёд); поворот прокси на yaw — вокруг вертикали',
  roles: {
    driver: { source: 'RHS без изменений', proxy: [0.438, 1.041, 1.741], yaw: 0, bone: '', actions: { in: 'RHS_Stryker_M1126_Driver_in', out: 'RHS_Stryker_M1126_Driver_out' } },
  },
};
const pose = (n) => POSES[n];
for (const [role, key] of [['gunner', 'gunner'], ['loader', 'loader'], ['commander', 'commander']]) {
  const p = pose(`${key}_out`);
  crew.roles[role] = { proxy: p.proxy, proxy_mlod: [p.proxy[0], p.proxy[1], +(-p.proxy[2]).toFixed(3)], yaw: p.yaw, bone: p.bone };
}
const c5 = pose('cargo_in');
crew.roles.cargo5 = { proxy: c5.proxy, proxy_mlod: [c5.proxy[0], c5.proxy[1], +(-c5.proxy[2]).toFixed(3)], yaw: c5.yaw, bone: '', rhs_proxy: 'cargo01.001 (без изменений)', hatch: 'Hatch_Front', in_shift_z: c5.q.shift_z };
const st = {
  gunner: { turret: 'MainTurret (миномёт)', gunnerAction: A('Gunner_Out'), gunnerInAction: A('Gunner_In'), isPersonTurret: 0,
    gunnerLeftLegAnimName: 'otocvez', gunnerRightLegAnimName: 'otocvez', note: 'башня наводчика: ровно одно орудие (ACE), elevationMode=3' },
  loader: { turret: 'CargoTurret на кости круга', gunnerAction: A('Loader_Out'), gunnerInAction: A('Loader_In'), isPersonTurret: 0,
    gunnerLeftLegAnimName: 'otocvez', gunnerRightLegAnimName: 'otocvez', note: 'личного оружия нет (2026-12-05): при isPersonTurret=1 движок сразу ставил ванильный полуприсед vehicle_turnout_2' },
  commander: { turret: 'турель M240B', gunnerAction: A('Cmdr_Out'), gunnerInAction: A('Cmdr_In'), isPersonTurret: 0, inGunnerMayFire: 0,
    gunnerLeftLegAnimName: 'mg_turret', gunnerRightLegAnimName: 'mg_turret', gunnerLeftHandAnimName: 'mg_gun', gunnerRightHandAnimName: 'mg_gun', note: 'кисти ведутся IK за mg_gun при возвышении' },
  cargo5: { turret: 'CargoTurret_01 (как RHS «Troop Commander»)', gunnerInAction: A('Cargo5_In'), gunnerAction: 'RHS_Stryker_M1126_TC_out', isPersonTurret: 2 },
};
for (const [r, v] of Object.entries(st)) crew.roles[r].config = v;
for (const [role, base] of [['gunner', 'Gunner'], ['loader', 'Loader'], ['commander', 'Cmdr'], ['cargo5', 'Cargo5']]) {
  const states = [];
  const s = (name, file, kind, extra) => states.push(Object.assign({ state: A(name), file: anim(file || name), kind }, extra));
  if (role !== 'cargo5') s(base, null, 'live', { dead: A(base + '_Dead') });
  s(base + '_In', null, 'live', { dead: A(base + '_In_Dead') });
  if (role !== 'cargo5') s(base + '_Dead', null, 'dead');
  s(base + '_In_Dead', null, 'dead');
  const outState = role === 'cargo5' ? 'vehicle_turnout_2_Idle' : A(base);
  s(base + '_TurnOut', null, 'transition', { from: A(base + '_In'), to: outState, frames: N, dead: role === 'cargo5' ? A(base + '_In_Dead') : A(base + '_Dead') });
  s(base + '_TurnIn', null, 'transition', { from: outState, to: A(base + '_In'), frames: N, dead: A(base + '_In_Dead') });
  crew.roles[role].states = states;
  crew.roles[role].poses = {};
  for (const P of Object.values(POSES)) if (P.role === role) crew.roles[role].poses[P.state] = { rtm: anim(FILES[role][P.state]) };
}
crew.cfgmoves = {
  решение: 'свои состояния в CfgMovesMaleSdr >> States одним фиксированным блоком; первым — неиспользуемое ACH_Stryker_M1129_Anchor (схема ACH_Chaborz)',
  states_order: ['ACH_Stryker_M1129_Anchor', ...Object.values(crew.roles).flatMap(r => (r.states || []).map(x => x.state))],
  ManActions: {
    ACH_Stryker_M1129_Gunner: 'ACH_Stryker_M1129_Gunner', ACH_Stryker_M1129_Gunner_In: 'ACH_Stryker_M1129_Gunner_In', ACH_Stryker_M1129_Gunner_Out: 'ACH_Stryker_M1129_Gunner_TurnOut',
    ACH_Stryker_M1129_Loader: 'ACH_Stryker_M1129_Loader', ACH_Stryker_M1129_Loader_In: 'ACH_Stryker_M1129_Loader_In', ACH_Stryker_M1129_Loader_Out: 'ACH_Stryker_M1129_Loader_TurnOut',
    ACH_Stryker_M1129_Cmdr: 'ACH_Stryker_M1129_Cmdr', ACH_Stryker_M1129_Cmdr_In: 'ACH_Stryker_M1129_Cmdr_In', ACH_Stryker_M1129_Cmdr_Out: 'ACH_Stryker_M1129_Cmdr_TurnOut',
    ACH_Stryker_M1129_Cargo5_In: 'ACH_Stryker_M1129_Cargo5_In',
  },
  Actions: {
    'ACH_Stryker_M1129_{Gunner,Loader,Cmdr}_In_actions: CargoActions': 'действия сидячих поз: ACH_Stryker_M1129_<роль>_Out -> ACH_Stryker_M1129_<роль>_TurnOut',
    'ACH_Stryker_M1129_{Gunner,Loader,Cmdr}_actions: CargoActions': 'действия своих поз «снаружи»: ACH_Stryker_M1129_<роль>_In -> ACH_Stryker_M1129_<роль>_TurnIn',
    'ACH_Stryker_M1129_Cargo5_In_actions: CargoActions': { RHS_Stryker_M1126_TC_out: 'ACH_Stryker_M1129_Cargo5_TurnOut' },
    FFV_BaseActions: { ACH_Stryker_M1129_Cargo5_In: 'ACH_Stryker_M1129_Cargo5_TurnIn' },
  },
  сделано_на_этапе_7: 'config.cpp и functions/fn_watch.sqf: gunnerAction — действие ..._Out (идёт через переход ..._TurnOut), позы по створкам, возврат и запор круга, M240B в 0° при командире внутри',
  проверить_в_игре: ['getIn-действия и позы по умолчанию (створки открыты — стоя)', 'запрет огня и возврат круга назад при закрытых створках (позы In верны только в исходном положении круга)',
    'кронштейн M240B в курсе 0° при командире внутри', 'состояния чужих модов после добавления своих (RHS в люках, ACH_Typhoon, ACH_Chaborz, ACH_Stryker)'],
};
// ограничения, найденные проверками этапа 5 (src/renders/stage5/contacts.md)
crew.ограничения_для_этапа_7 = [
  'Позы In наводчика и заряжающего верны только при круге в исходном положении (ствол назад): при закрытых створках башню вернуть и запереть',
  'Створки закрывать после того, как расчёт сел: стоящего заряжающего створки задевают при раскрытии 0…63°',
  'M240B влево ограничить +63°, пока пятый номер высунут (принято на этапе 6 по настоящему месту его прокси: стоящий задет с +66°; в изготовке голова с +60°, предплечье с +48°); при закрытом его люке остаётся +90°',
  'Командир внутри — кронштейн M240B в курсе 0°',
];
fs.mkdirSync(path.dirname(crewFile), { recursive: true });
fs.writeFileSync(crewFile, JSON.stringify(crew, null, 1) + '\n');

// ---------- дамп записанных файлов для проверок и рендеров ----------
const dump = {};
for (const f of written) {
  const r = B.read(path.join(outDir, f));
  dump[f.replace(/^ACH_Stryker_M1129_|\.rtm$/g, '')] = r.phases.map(ph => {
    const G = F.globals(r.names, ph);
    for (const b of Object.keys(G)) if (face(b)) G[b] = G.head;
    return Object.fromEntries(Object.entries(G).map(([b, m]) => [b, [m.R, m.t]]));
  });
}
fs.writeFileSync(dumpFile, JSON.stringify(dump));
