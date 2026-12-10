// Reconstruct model.cfg (CfgSkeletons + CfgModels) from data extracted out of the ODOL.
// usage: node gen_modelcfg.js <anims.json> <axes.json> <sections.json> <modelName> <out model.cfg>
'use strict';
const fs = require('fs'), path = require('path');
const [, , animsFile, axesFile, sectionsFile, modelName, out] = process.argv;
const J = JSON.parse(fs.readFileSync(animsFile, 'utf8'));
const AX = JSON.parse(fs.readFileSync(axesFile, 'utf8'));
const SEC = JSON.parse(fs.readFileSync(sectionsFile, 'utf8'));
// optional 6th arg: JSON with { skeletonName, dropBones[], dropAnims[], dropSections[] } to derive a new model from the reference
const X = process.argv[7] ? JSON.parse(fs.readFileSync(process.argv[7], 'utf8')) : null;
if (X) {
  const boneIdx = J.bones.map(b => b.name);
  for (const b of X.dropBones || []) if (J.bones.some(c => c.parent === b && !(X.dropBones || []).includes(c.name))) throw new Error(`bone ${b} has kept children`);
  const keepAnim = J.anims.map((a, i) => !(X.dropAnims || []).includes(a.name));
  const dropBoneUsed = J.anims.filter((a, i) => keepAnim[i] && (X.dropBones || []).includes(J.bones[J.anims2bones[0][i].bone]?.name));
  if (dropBoneUsed.length) throw new Error('kept anims on dropped bones: ' + dropBoneUsed.map(a => a.name));
  const newBones = J.bones.filter(b => !(X.dropBones || []).includes(b.name));
  const remap = (bi) => (bi < 0 ? -1 : newBones.findIndex(b => b.name === boneIdx[bi]));
  J.anims2bones = J.anims2bones.map(per => per.filter((_, i) => keepAnim[i]).map(e => ({ ...e, bone: remap(e.bone) })));
  const oldIdx = J.anims.map((_, i) => i).filter(i => keepAnim[i]);
  J.anims = J.anims.filter((_, i) => keepAnim[i]);
  J.bones = newBones;
  if (X.skeletonName) J.skeletonName = X.skeletonName;
  SEC.sectional = SEC.sectional.filter(s => !(X.dropSections || []).includes(s)).concat(X.addSections || []);
  // axes.json is indexed by original anim index
  const axByName = new Map(AX.map(r => [r.name, r]));
  AX.length = 0; J.anims.forEach((a, i) => { const r = axByName.get(a.name); if (r) AX.push({ ...r, i }); });
  void oldIdx;
}

// Manual axis decisions where the automatic match was ambiguous or failed (see docs/MODELCFG.md).
const OVERRIDE = {
  wheel_1_1_damper: 'posun wheel_1_1', wheel_2_1_damper: 'posun wheel_2_1',
  // the original rear dampers use the FRONT axes (verified by re-binarizing: posun wheel_X_2 has a different direction)
  wheel_1_2_damper: 'posun wheel_1_1', wheel_2_2_damper: 'posun wheel_2_1',
  steering_1_1: 'wheel_1_1_steering_axis', steering_2_1: 'wheel_2_1_steering_axis',
  frontdoorl: 'door_1_1_axis', frontdoorr: 'door_1_2_axis', backdoorl: 'door_2_1_axis',
  zasleh_rot: 'zasleh_axis',
};
const UNRESOLVED = { '2a42recoil': 'ось отката 2А72 в Memory LOD выродилась в одну точку (recoil_axis/recoil_begin/recoil совпадают)' };

const num = (x) => { const v = Number(Math.fround(x).toPrecision(7)); return Object.is(v, -0) ? '0' : String(v); };
const q = (s) => `"${s}"`;
const L = [];
if (X) L.push(`// ${modelName}: derived from the reconstructed MMM_KamAZ_4386 model.cfg (tools/gen_modelcfg.js + ${path.basename(process.argv[7])}).`);
else L.push('// Reconstructed from the binarized ' + modelName + '.p3d (ODOL v' + J.ver + ') by tools/gen_modelcfg.js.');
L.push('// Bones, animations, values and sections are exact; memory-point axis names are matched by coordinates.');
L.push('class CfgSkeletons', '{', '\tclass Default', '\t{', '\t\tisDiscrete = 1;', '\t\tskeletonInherit = "";', '\t\tskeletonBones[] = {};', '\t};');
L.push(`\tclass ${J.skeletonName}: Default`, '\t{', `\t\tisDiscrete = ${J.isDiscrete};`, '\t\tskeletonInherit = "";', '\t\tskeletonBones[] =', '\t\t{');
J.bones.forEach((b, i) => L.push(`\t\t\t${q(b.name)}, ${q(b.parent)}${i < J.bones.length - 1 ? ',' : ''}`));
L.push('\t\t};', '\t};', '};', '');
L.push('class CfgModels', '{', '\tclass Default', '\t{', '\t\tsectionsInherit = "";', '\t\tsections[] = {};', '\t\tskeletonName = "";', '\t};');
L.push(`\tclass ${modelName}: Default`, '\t{', `\t\tskeletonName = ${q(J.skeletonName)};`, '\t\tsections[] =', '\t\t{');
SEC.sectional.forEach((s, i) => L.push(`\t\t\t${q(s)}${i < SEC.sectional.length - 1 ? ',' : ''}`));
L.push('\t\t};', '\t\tclass Animations', '\t\t{');
J.anims.forEach((a, i) => {
  let bi = -1; for (const per of J.anims2bones) if (per[i].bone >= 0) { bi = per[i].bone; break; }
  const ax = AX.find(r => r.i === i);
  const axis = UNRESOLVED[a.name] ? null : (OVERRIDE[a.name] || (ax && ax.axis));
  L.push(`\t\t\tclass ${a.name}`, '\t\t\t{');
  L.push(`\t\t\t\ttype = ${q(a.type)};`, `\t\t\t\tsource = ${q(a.source)};`, `\t\t\t\tselection = ${q(J.bones[bi].name)};`);
  if (a.type !== 'hide' && a.type !== 'direct') {
    if (axis) L.push(`\t\t\t\taxis = ${q(axis)};`);
    else if (UNRESOLVED[a.name]) L.push(`\t\t\t\t// TODO axis: ${UNRESOLVED[a.name]}; ODOL dir = ${ax.axisDir.map(num).join(', ')}`);
    else L.push('\t\t\t\t// axis: не задана в исходной модели (в ODOL нулевая ось)');
  }
  if (a.address !== 'clamp') L.push(`\t\t\t\tsourceAddress = ${q(a.address)};`);
  L.push(`\t\t\t\tminValue = ${num(a.f[0])};`, `\t\t\t\tmaxValue = ${num(a.f[1])};`);
  if (a.f[2] !== a.f[0] || a.f[3] !== a.f[1]) L.push(`\t\t\t\tminPhase = ${num(a.f[2])};`, `\t\t\t\tmaxPhase = ${num(a.f[3])};`);
  if (a.angle0 !== undefined) L.push(`\t\t\t\tangle0 = ${num(a.angle0)};`, `\t\t\t\tangle1 = ${num(a.angle1)};`);
  if (a.offset0 !== undefined) L.push(`\t\t\t\toffset0 = ${num(a.offset0)};`, `\t\t\t\toffset1 = ${num(a.offset1)};`);
  if (a.hideValue !== undefined) { L.push(`\t\t\t\thideValue = ${num(a.hideValue)};`); if (a.unhideValue !== -1) L.push(`\t\t\t\tunHideValue = ${num(a.unhideValue)};`); }
  if (a.period) L.push(`\t\t\t\tanimPeriod = ${num(a.period)};`);
  if (a.initPhase) L.push(`\t\t\t\tinitPhase = ${num(a.initPhase)};`);
  L.push('\t\t\t};');
});
L.push('\t\t};', '\t};', '};', '');
fs.writeFileSync(out, L.join('\r\n'));
console.log(`model.cfg: ${J.bones.length} bones, ${SEC.sectional.length} sections, ${J.anims.length} animations -> ${out}`);
