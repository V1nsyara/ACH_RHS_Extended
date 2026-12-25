// Этап 4: проверки модели после нанесения краски.
// node stage4_check.js <модель этапа 3> <модель с краской> <донор m1152> <model.cfg> <hawkeye/data> <рабочая папка>
// 1) геометрия, порядок граней, выделения костей и Memory не изменились ни в одном LOD; у своих граней сменились
//    только текстура, rvmat, UV и выделения краски; 2) порядок материалов res 1 против донора; 3) UV своих граней в
//    квадрате; 4) все ссылки на текстуры и rvmat существуют; 5) Binarize -> ODOL -> Dep3d: выделения краски и опор
//    на месте. Итог: <папка>/check_model.json и <папка>/odol/deb (позы сверяет blender/stage3_cmp.py).
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const KIT = path.join(__dirname, '../../../../_kit/lib');
const M = require(path.join(KIT, 'mlod.js'));
const G = require(path.join(KIT, 'mlod_mesh.js'));
const { misplaced } = require(path.join(KIT, 'face_order.js'));
const { binarize } = require(path.join(KIT, 'build.js'));
const { need } = require(path.join(KIT, 'env.js'));
const P = require('./paint_parts.js');
const { ORDER, OWN, GUN } = require('./paint_build.js');

const [BEFORE, AFTER, DONOR, CFG, DATA, WORK] = process.argv.slice(2).map(a => path.resolve(a));
if (!WORK) throw new Error('node stage4_check.js <stage3.p3d> <painted.p3d> <donor.p3d> <model.cfg> <data> <work>');
const before = M.read(BEFORE), after = M.read(AFTER), donor = M.read(DONOR);
const out = { checks: [] };
const check = (name, ok, detail) => { out.checks.push({ name, ok: !!ok, detail: String(detail) }); console.log((ok ? 'PASS ' : 'FAIL ') + name + ': ' + detail); };

// ---------- 1. геометрия и выделения ----------
const at = (p) => p.map(v => v.toFixed(4)).join();
const res1 = G.fromLod(before.lods.find(l => l.name === 'res 1'));
const split = P.split(res1, G.fromLod(donor.lods.find(l => l.name === 'res 1')));
const index = new Map(res1.faces.map((f, i) => [f, i]));
const ownF = new Set(split.bodies.flatMap(b => b.faces).map(f => index.get(f))), gunF = new Set(split.gun.map(f => index.get(f)));
const lodBad = [];
let lods = 0, faces = 0, selections = 0;
if (before.lods.length !== after.lods.length) lodBad.push('число LOD');
before.lods.forEach((lb, li) => {
  const la = after.lods[li];
  if (!la || la.name !== lb.name) { lodBad.push(lb.name + ': нет LOD'); return; }
  const a = G.fromLod(lb), b = G.fromLod(la);
  const painted = lb.name === 'res 1' ? new Set([...ownF, ...gunF]) : new Set();
  lods++;
  if (a.points.length !== b.points.length || a.points.some((q, i) => at(q.p) !== at(b.points[i].p) || q.mass !== b.points[i].mass)) lodBad.push(lb.name + ': точки');
  if (a.faces.length !== b.faces.length) { lodBad.push(lb.name + ': число граней'); return; }
  faces += a.faces.length;
  const bad = a.faces.filter((f, i) => {
    const g = b.faces[i];
    if (f.v.length !== g.v.length || f.flags !== g.flags) return true;
    if (f.v.some((c, k) => c.i !== g.v[k].i || c.n.some((x, j) => Math.abs(x - g.v[k].n[j]) > 1e-4))) return true;
    if (painted.has(i)) return false;
    return f.tex !== g.tex || f.mat !== g.mat || f.v.some((c, k) => c.uvFace.some((x, j) => Math.abs(x - g.v[k].uvFace[j]) > 1e-6));
  });
  if (bad.length) lodBad.push(`${lb.name}: грани ${bad.length}`);
  if (JSON.stringify(M.props(lb)) !== JSON.stringify(M.props(la))) lodBad.push(lb.name + ': свойства');
  const sa = new Map(M.selections(lb).map(s => [s.name, s])), sb = new Map(M.selections(la).map(s => [s.name, s]));
  for (const name of new Set([...sa.keys(), ...sb.keys()])) {
    const x = sa.get(name) || { faces: [], pts: [] }, y = sb.get(name) || { faces: [], pts: [] };
    selections++;
    if (/^camo(\d+|_hk(_gun)?)?$/i.test(name) && lb.name === 'res 1') {
      const want = name === OWN.sel ? [...ownF] : name === GUN.sel ? [...gunF] : x.faces.filter(i => !painted.has(i));
      if (want.sort((p, q) => p - q).join() !== y.faces.join()) lodBad.push(`${lb.name}: выделение ${name}`);
    } else if (x.faces.join() !== y.faces.join() || x.pts.join() !== y.pts.join()) lodBad.push(`${lb.name}: выделение ${name}`);
  }
});
check('геометрия, выделения и свойства', !lodBad.length, lodBad.join('; ') || `LOD ${lods}, граней ${faces}, выделений ${selections}: всё как у модели этапа 3`);

// ---------- 2. порядок материалов ----------
const painted1 = after.lods.find(l => l.name === 'res 1');
const order = misplaced(painted1, donor.lods.find(l => l.name === 'res 1'), ORDER);
check('порядок материалов res 1 (face_order)', order === 0, order ? `${order} граней не на месте` : 'без нарушений');

// ---------- 3. UV своих граней ----------
const mesh = G.fromLod(painted1);
let outside = 0, flat = 0;
for (const i of [...ownF, ...gunF]) {
  const uv = mesh.faces[i].v.map(c => c.uvFace);
  if (ownF.has(i) && uv.some(([u, v]) => u < -1e-6 || u > 1 + 1e-6 || v < -1e-6 || v > 1 + 1e-6)) outside++;
  let area = 0;
  for (let k = 0; k < uv.length; k++) { const a = uv[k], b = uv[(k + 1) % uv.length]; area += a[0] * b[1] - b[0] * a[1]; }
  if (ownF.has(i) && Math.abs(area) < 1e-10) flat++;
}
check('UV своих деталей', !outside, `граней ${ownF.size}, вне квадрата ${outside}, с нулевой площадью ${flat}`);
out.faces = { own: ownF.size, gun: gunF.size };

// ---------- 4. ссылки ----------
const refs = new Set();
for (const l of after.lods) for (const f of G.fromLod(l).faces) for (const r of [f.tex, f.mat]) if (r && !r.startsWith('#')) refs.add(r.toLowerCase());
for (const f of fs.readdirSync(DATA).filter(f => f.endsWith('.rvmat'))) {
  for (const m of fs.readFileSync(path.join(DATA, f), 'latin1').matchAll(/texture\s*=\s*"([^"]+)"/g)) if (!m[1].startsWith('#')) refs.add(m[1].toLowerCase());
}
const { env } = require(path.join(KIT, 'env.js'));
const listing = new Map();
const inPbo = (pbo, rel) => {
  if (!listing.has(pbo)) {
    const file = path.join(env().mods.rhsusf, pbo + '.pbo');
    const text = fs.existsSync(file) ? cp.execFileSync(need('hemtt').hemtt, ['utils', 'pbo', 'inspect', file], { encoding: 'utf8', maxBuffer: 1 << 28 }) : '';
    listing.set(pbo, new Set(text.split('\n').map(s => (s.split('\u2502')[1] || '').trim().toLowerCase())));
  }
  return listing.get(pbo).has(rel);
};
const known = new Set();                                      // ссылки донорских моделей заведомо действующие
for (const l of donor.lods) for (const f of G.fromLod(l).faces) for (const r of [f.tex, f.mat]) known.add((r || '').toLowerCase());
const lost = [];
const count = { own: 0, rhs: 0, vanilla: 0 };
for (const r of refs) {
  const own = /^ach_hmmwv\\data\\(.+)$/.exec(r), rhs = /^rhsusf\\addons\\([^\\]+)\\(.+)$/.exec(r);
  if (own) { count.own++; if (!fs.existsSync(path.join(DATA, own[1]))) lost.push(r); }
  else if (rhs) { count.rhs++; if (!known.has(r) && !inPbo(rhs[1], rhs[2])) lost.push(r); }
  else if (/^a3\\/.test(r)) count.vanilla++;
  else lost.push(r);
}
check('ссылки на текстуры и rvmat', !lost.length, lost.join(', ') || `своих ${count.own}, RHS ${count.rhs}, ванильных ${count.vanilla} (ванильные не проверялись)`);

// ---------- 5. ODOL ----------
const NAME = path.basename(AFTER), PREFIX = 'ACH_HMMWV_s4', work = path.join(WORK, 'odol'), mark = path.join(work, '.stage4_odol');
if (fs.existsSync(work) && fs.readdirSync(work).length && !fs.existsSync(mark)) throw new Error('папка не пуста и создана не этим скриптом: ' + work);
fs.rmSync(work, { recursive: true, force: true });
const src = path.join(work, 'src', PREFIX), tex = path.join(work, 'src', 'ach_hmmwv', 'data');
fs.mkdirSync(src, { recursive: true });
fs.mkdirSync(tex, { recursive: true });
fs.writeFileSync(mark, '');
fs.copyFileSync(AFTER, path.join(src, NAME));
fs.copyFileSync(CFG, path.join(src, 'model.cfg'));
for (const f of fs.readdirSync(DATA)) fs.copyFileSync(path.join(DATA, f), path.join(tex, f));
const made = binarize({ prefix: PREFIX, models: [NAME] }, work, path.join(work, 'src'));
const deb = path.join(work, 'deb');
cp.execFileSync(need('dep3d').dep3d, ['-o', deb, '--no-pause', path.join(made, NAME)], { stdio: 'ignore' });
const back = M.read(path.join(deb, NAME));
const memory = {};
const mem = back.lods.find(l => l.name === 'Memory');
for (const s of M.selections(mem)) memory[s.name] = s.pts.map(i => M.pt(mem, i).map(x => +x.toFixed(6)));
fs.writeFileSync(path.join(deb, 'memory.json'), JSON.stringify(memory));

const MOVING = /^(gun_rest|platform|platform_legs|(jack|jack_leg|spade|spade_yaw|brace|brace_rod|step|step_plate)_[lr])$/;
const sel = (m) => new Map(M.selections(m.lods.find(l => l.name === 'res 1')).map(s => [s.name.toLowerCase(), s]));
const x = sel(after), y = sel(back);
const moving = [...x.keys()].filter(k => MOVING.test(k));
const lostBones = moving.filter(k => !y.has(k) || y.get(k).pts.length !== x.get(k).pts.length);
check('ODOL: выделения опор res 1', !lostBones.length, lostBones.join(', ') || `${moving.length} выделений, числа точек совпали`);
fs.writeFileSync(path.join(work, 'odol.json'), JSON.stringify({ selections: moving.length, lost: lostBones }));   // дополняет stage3_cmp.py
const paintBad = [OWN.sel, GUN.sel].filter(k => !y.has(k) || y.get(k).faces.length !== x.get(k).faces.length);
check('ODOL: выделения краски', !paintBad.length, [OWN.sel, GUN.sel].map(k => `${k} ${y.has(k) ? y.get(k).faces.length : 0} из ${x.get(k).faces.length} граней`).join(', '));
const res = back.lods.find(l => l.name === 'res 1');
const own = (spec, list) => list.every(i => res.faces[i].tex.toLowerCase().endsWith(path.win32.basename(spec.tex)) && res.faces[i].mat.toLowerCase().endsWith(path.win32.basename(spec.mat)));
const texOk = !paintBad.length && own(OWN, y.get(OWN.sel).faces) && own(GUN, y.get(GUN.sel).faces);
check('ODOL: текстуры и rvmat секций краски', texOk, texOk ? 'у всех граней выделения свои _co и rvmat' : 'расходятся');
const cfg = fs.readFileSync(CFG, 'utf8');
const sections = (/sections\[\]\s*=\s*\{([^}]*"zbytek"[^}]*)\}/.exec(cfg) || ['', ''])[1];
check('model.cfg: sections', [OWN.sel, GUN.sel].every(k => sections.includes(`"${k}"`)), `${OWN.sel} и ${GUN.sel} в sections[]`);

fs.writeFileSync(path.join(WORK, 'check_model.json'), JSON.stringify(out, null, 1));
if (out.checks.some(c => !c.ok)) process.exitCode = 1;
