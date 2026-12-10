// Модель этапа 1 (res 1) -> OBJ по костям для этапа 2: объект «dn|<самая глубокая кость>», вне костей — «dn|hull».
// Плюс точки осей из Memory. Координаты замеров (z -> -z). Прокси и antiwater выброшены.
// node stage2_donor.js <выход.obj> <выход.json> [модель.p3d] [model.cfg]
'use strict';
const fs = require('fs'), path = require('path');
const m = require('../../../_kit/lib/mlod.js');

const [outObj, outJson, p3d = path.join(__dirname, '../../addons/ACH_Sprut/ACH_Sprut_SDM.p3d'), cfgFile = path.join(__dirname, '../../addons/ACH_Sprut/model.cfg')] = process.argv.slice(2);
if (!outJson) throw new Error('node stage2_donor.js <выход.obj> <выход.json> [модель.p3d] [model.cfg]');
const cfg = fs.readFileSync(cfgFile, 'latin1');
const list = /skeletonBones\[\]\s*=\s*\{([\s\S]*?)\};/g;
let bones = null, x;
while ((x = list.exec(cfg))) { const s = [...x[1].matchAll(/"([^"]*)"/g)].map((q) => q[1].toLowerCase()); if (s.length > 4) { bones = new Map(); for (let i = 0; i < s.length; i += 2) bones.set(s[i], s[i + 1]); } }
const depth = (b) => { let d = 0; while (bones.get(b)) { b = bones.get(b); d++; } return d; };

const M = m.read(p3d), L = M.lods.find((l) => l.name === 'res 1');
const sels = L.tags.filter((t) => !t.name.startsWith('#'));
const mine = sels.filter((t) => bones.has(t.name.toLowerCase()));
const proxy = new Set(m.selections(L).filter((s) => s.name.startsWith('proxy:')).flatMap((s) => s.faces));
const lines = [];
for (let i = 0; i < L.points.length / 3; i++) { const p = m.pt(L, i); lines.push(`v ${p[0].toFixed(5)} ${p[1].toFixed(5)} ${(-p[2]).toFixed(5)}`); }
// damagehide — не узел, а признак «прячется при уничтожении»: на нём и корпус, и башня
const moving = mine.filter((t) => t.name.toLowerCase() !== 'damagehide');
const pointBone = (i) => moving.filter((t) => t.data[i]).map((t) => t.name.toLowerCase()).sort((a, b) => depth(b) - depth(a))[0] || '';
const chain = (b) => { const c = []; while (b) { c.push(b); b = bones.get(b); } return c; };
const groups = new Map();
L.faces.forEach((f, i) => {
  if (proxy.has(i) || /antiwater/i.test(f.tex + f.mat)) return;
  const own = f.v.slice(0, f.n).map((v) => pointBone(v[0]));
  if (own.includes('antena2')) return;                 // правый штырь донора целиком заменяется толстой антенной
  // грань на стыке костей (корень антенны) едет с общим предком
  const common = chain(own[0]).find((b) => own.every((o) => chain(o).includes(b)));
  const bone = common || 'hull';
  if (!groups.has(bone)) groups.set(bone, []);
  groups.get(bone).push(f);
});
for (const [bone, faces] of groups) { lines.push('o dn|' + bone); for (const f of faces) lines.push('f ' + f.v.slice(0, f.n).map((v) => v[0] + 1).join(' ')); }
fs.mkdirSync(path.dirname(path.resolve(outObj)), { recursive: true });
fs.writeFileSync(outObj, lines.join('\n') + '\n');
const mem = M.lods.find((l) => l.name === 'Memory');
const points = {};
for (const s of m.selections(mem)) if (/osa|axis|konec|usti|commander_gun/i.test(s.name)) points[s.name] = s.pts.map((i) => { const p = m.pt(mem, i); return [p[0], p[1], -p[2]]; });
fs.writeFileSync(outJson, JSON.stringify({ points, bones: Object.fromEntries(bones) }, null, 1));
console.log([...groups].map(([b, f]) => `${b} ${f.length}`).join(', '));
