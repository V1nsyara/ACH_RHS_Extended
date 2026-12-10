// Step 2: remove the BM-30-D turret (2A72, PKT, turret body, sight, mantlet) from the armed KamAZ-4386 MLOD,
// keep the 902A smoke launchers (tubes, brackets, caps smokecap1..6), fix the broken res-0 smokecap6 selection,
// drop gun memory points and the unusable decompiled shadow LODs.
// usage: node step2_strip_turret.js <in mlod.p3d> <out.p3d>
'use strict';
const E = require('./mlod_edit.js');
const [, , inFile, outFile] = process.argv;
const M = E.read(inFile);

const TURRET = ['otocvez', 'otochlaven', 'damagehlaven', 'recoil', 'damagevez', 'damageturret', 'mainsight', 'zasleh', 'zasleh_1'];
const CAPS = ['smokecap1', 'smokecap2', 'smokecap3', 'smokecap4', 'smokecap5', 'smokecap6'];
const FLASH_PROXY = /^proxy:\\rhsafrf\\addons\\rhs_muzzleflash\\/;
// 902A launcher blocks on both turret sides (tubes 0.96..1.07, brackets 0.93..1.08)
const inLauncherBox = (c) => Math.abs(c[0]) >= 0.92 && Math.abs(c[0]) <= 1.095 && c[1] >= 2.58 && c[1] <= 2.98 && c[2] >= -0.88 && c[2] <= -0.10;
const MEMORY_DROP = ['recoil_axis', 'recoil_begin', 'recoil', 'usti hlavne', 'gun_start', 'gun_end', 'zasleh_axis', 'zasleh_1_axis',
  'machinegun', 'ejector_30mm', 'ejector_30mm_dir', 'mantle', 'maingunview', 'mainsight', 'axis_gun'];
const SEL_DROP = ['recoil', 'zasleh', 'zasleh_1', 'mainsight', 'mainsightv', 'zasleh_1_axis', 'zasleh_axis', 'usti hlavne', 'recoil_axis',
  'recoil_begin', 'gun_start', 'gun_end', 'machinegun', 'ejector_30mm', 'ejector_30mm_dir', 'mantle', 'maingunview', 'axis_gun'];
const log = [];

M.lods = M.lods.filter(L => { const s = L.res >= 1e4 && L.res < 2e4; if (s) log.push(`${L.name}: LOD removed (decompiled shadow, rebuilt in step 3)`); return !s; });

for (const L of M.lods) {
  const S = E.selections(L); const nP = L.points.length / 3, nF = L.faces.length;
  const mask = (names) => { const a = new Uint8Array(nP); for (const s of S) if (names.includes(s.name)) s.pts.forEach(p => { a[p] = 1; }); return a; };
  const visual = /^res|View Pilot/.test(L.name);

  if (L.name === 'Memory') {
    const drop = mask(MEMORY_DROP);
    const keepNames = S.filter(s => !MEMORY_DROP.includes(s.name) && !TURRET.includes(s.name) && s.name !== 'vez' && s.name !== 'zbran');
    const keep = new Uint8Array(nP); keepNames.forEach(s => s.pts.forEach(p => { keep[p] = 1; }));
    const delP = new Uint8Array(nP); for (let i = 0; i < nP; i++) delP[i] = drop[i] && !keep[i] ? 1 : 0;
    const r = E.deleteInLod(L, new Uint8Array(nF), delP);
    E.dropTags(L, SEL_DROP);
    log.push(`${L.name}: -${r.removedPoints} points (${MEMORY_DROP.join(', ')})`);
    continue;
  }
  if (L.name === 'HitPoints' || L.name === 'LandContact') continue;

  // res 0: smokecap6 points are broken by the decompiler -> rebuild from orphan turret-textured faces
  const sc6 = S.find(s => s.name === 'smokecap6');
  const sc6ok = sc6 && sc6.pts.length && sc6.pts.every(p => { const c = E.pt(L, p); return c[0] > 0.9 && c[1] > 2.5 && c[2] > -0.6 && c[2] < -0.3; });
  if (L.name === 'res 0' && sc6ok) log.push('res 0: smokecap6 intact (bones repaired in step 0)');
  if (L.name === 'res 0' && !sc6ok) {
    const known = mask([...TURRET, ...CAPS.slice(0, 5)]);
    const orphan = new Set();
    L.faces.forEach(f => { const pts = f.v.slice(0, f.n).map(v => v[0]); if (/k4386_turret/.test(f.tex) && !pts.every(p => known[p])) pts.forEach(p => orphan.add(p)); });
    // fallback when step 0 (exact repair from the ODOL) was skipped
    const c = [...orphan].map(p => E.pt(L, p));
    const ok = orphan.size === 101 && c.every(p => p[0] > 0.96 && p[0] < 1.08 && p[2] > -0.49 && p[2] < -0.38);
    if (!ok) throw new Error(`res 0 smokecap6 rebuild failed: ${orphan.size} points`);
    E.setSelectionPoints(L, 'smokecap6', [...orphan]);
    log.push('res 0: smokecap6 selection rebuilt from orphan faces (101 points)');
  }

  const S2 = E.selections(L);
  const m2 = (names) => { const a = new Uint8Array(nP); for (const s of S2) if (names.includes(s.name)) s.pts.forEach(p => { a[p] = 1; }); return a; };
  const tur = m2(TURRET), caps = m2(CAPS);
  const flashFaces = new Uint8Array(nF); S2.filter(s => FLASH_PROXY.test(s.name)).forEach(s => s.faces.forEach(fi => { flashFaces[fi] = 1; }));
  const delF = new Uint8Array(nF), delP = new Uint8Array(nP);
  for (let p = 0; p < nP; p++) if (tur[p]) delP[p] = 1; // loose turret points go too; deleteInLod keeps any point a kept face uses
  let kept = 0;
  L.faces.forEach((f, i) => {
    const pts = f.v.slice(0, f.n).map(v => v[0]);
    if (flashFaces[i]) { delF[i] = 1; pts.forEach(p => { delP[p] = 1; }); return; }
    if (!pts.every(p => tur[p] || caps[p])) return;
    if (visual && !/k4386_turret/.test(f.tex)) return; // never touch body-textured faces
    if (visual && pts.every(p => caps[p] || inLauncherBox(E.pt(L, p)))) { kept++; return; } // 902A block stays
    delF[i] = 1; pts.forEach(p => { if (tur[p]) delP[p] = 1; });
  });
  const r = E.deleteInLod(L, delF, delP);
  E.dropTags(L, SEL_DROP.concat(E.selections(L).filter(s => FLASH_PROXY.test(s.name)).map(s => s.name)));
  log.push(`${L.name}: -${r.removedFaces} faces, -${r.removedPoints} points${visual ? `, kept ${kept} launcher faces` : ''}`);
}

E.write(M, outFile);
console.log(log.join('\n'));
