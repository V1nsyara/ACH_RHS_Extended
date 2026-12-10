// Fire Geometry armour remap: vanilla penetration materials -> ACH_Typhoon fixed-thickness ones.
// The vanilla armour/glass_armored materials use the modelled thickness, and the hull plates are only 7-10 mm thick in
// the Fire Geometry, so 7.62x54R went through. The ACH materials count every plate as 22 mm RHA (see the README,
// section "Бронирование"). metal_plate (gun, boxes, engine block), glass_plate (lights, mirrors), tyre_armored and
// vehicle_interior stay vanilla.
// build.js applies this to the sandbox copies, so the MLODs in addons/ keep the vanilla materials.
// usage: node fire_armor.js <in.p3d> [out.p3d]   (in place when out is omitted)
'use strict';
const mlod = require('./mlod');

const MAP = {
  'a3\\data_f\\penetration\\armour.rvmat': 'ACH_Typhoon\\data\\ACH_Typhoon_pen_armour.rvmat',
  'a3\\data_f\\penetration\\glass_armored.rvmat': 'ACH_Typhoon\\data\\ACH_Typhoon_pen_glass.rvmat',
  // 2026-11-16, Ural-63095 (the only model with them): its fixed 5/12/20/30 mm plates -> the same 22 mm as the K-53949
  'a3\\data_f\\penetration\\armour_plate_5mm.rvmat': 'ACH_Typhoon\\data\\ACH_Typhoon_pen_armour.rvmat',
  'a3\\data_f\\penetration\\armour_plate_12mm.rvmat': 'ACH_Typhoon\\data\\ACH_Typhoon_pen_armour.rvmat',
  'a3\\data_f\\penetration\\armour_plate_20mm.rvmat': 'ACH_Typhoon\\data\\ACH_Typhoon_pen_armour.rvmat',
  'a3\\data_f\\penetration\\armour_plate_30mm.rvmat': 'ACH_Typhoon\\data\\ACH_Typhoon_pen_armour.rvmat',
};

// 2026-11-15: hull metal_plate too (the thin lower front panel by the engine let 7.62 into the engine bay and on through
// the open firewall to the driver). metal_plate of the turret / gun (bones otocvez, otochlaven) stays vanilla.
const HULL_METAL = 'a3\\data_f\\penetration\\metal_plate.rvmat';
const MOVING = /^(otocvez|otochlaven|vez|zbran)$/i;
function remap(file, out = file) {
  const M = mlod.read(file);
  const counts = {};
  for (const L of M.lods) {
    if (L.name !== 'Fire Geometry') continue;
    const moving = new Uint8Array(L.faces.length);
    for (const s of mlod.selections(L)) if (MOVING.test(s.name)) s.faces.forEach(i => { moving[i] = 1; });
    L.faces.forEach((f, i) => {
      const m = f.mat.replace(/^\\/, '').toLowerCase();
      const to = MAP[m] || (m === HULL_METAL && !moving[i] ? MAP['a3\\data_f\\penetration\\armour.rvmat'] : null);
      if (to) { counts[to] = (counts[to] || 0) + 1; f.mat = to; }
    });
  }
  mlod.write(M, out);
  return counts;
}

if (require.main === module) {
  const [, , inp, out] = process.argv;
  console.log(JSON.stringify(remap(inp, out || inp)));
}
module.exports = { remap, MAP };
