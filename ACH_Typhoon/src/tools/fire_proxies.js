// Crew proxies into the Fire Geometry (2026-11-15). The engine hits crew members with bullets only through their proxies
// in the Fire Geometry LOD: the K4386 Kord/DShKM gunner (added by kord_merge.js to the visual LODs only) could not be
// shot even in the open hatch, and the K-53949 had no crew proxies there at all. Together with crewVulnerable=0
// (config.cpp, no damage transfer from hull hits to the crew) a crew member is hurt only by a bullet that actually gets
// through the 22 mm hull (fire_armor.js) or hits him in the open.
// Every crew proxy (driver / gunner / commander / cargo) of res 0 missing in the Fire Geometry is copied there with the
// bone selections it belongs to (e.g. otocvez for the turret gunner), when that selection exists in the Fire Geometry.
// build.js applies this to the sandbox copies only. usage: node fire_proxies.js <in.p3d> [out.p3d]
'use strict';
const E = require('./mlod_edit.js');
const CREW = /^proxy:.*\\(driver|gunner|commander|cargo\d*|pilot)\.\d+$/i;

function addProxies(file, out = file) {
  const M = E.read(file);
  const R0 = M.lods.find(l => l.name === 'res 0'), FG = M.lods.find(l => l.name === 'Fire Geometry');
  if (!R0 || !FG) return [];
  const have = new Set(E.selections(FG).filter(s => s.faces.length).map(s => s.name.toLowerCase()));
  const fgTags = new Set(FG.tags.map(t => t.name.toLowerCase()));
  const sels0 = E.selections(R0); const added = [];
  for (const p of sels0.filter(s => CREW.test(s.name) && s.faces.length)) {
    if (have.has(p.name.toLowerCase())) continue;
    const f = R0.faces[p.faces[0]]; const vs = f.v.slice(0, f.n).map(v => v[0]);
    const bones = sels0.filter(s => s !== p && !/^proxy:|^component\d+$/i.test(s.name) && s.pts.includes(vs[0]) && fgTags.has(s.name.toLowerCase())).map(s => s.name);
    E.appendGeometry(FG, { points: vs.map(i => E.pt(R0, i)), faces: [{ v: vs.map((_, k) => k), uv: null, n: null, tex: '', mat: '', sels: [p.name, ...bones] }] });
    added.push(p.name.replace(/^proxy:.*\\/, '') + (bones.length ? `(${bones.join(',')})` : ''));
  }
  if (added.length) E.write(M, out);
  return added;
}

if (require.main === module) { const [, , inp, out] = process.argv; console.log(addProxies(inp, out || inp).join(' ') || 'nothing to add'); }
module.exports = { addProxies };
