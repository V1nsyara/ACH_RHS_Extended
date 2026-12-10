// ACH_Typhoon: one place for every rename of paths and files (MMM_RU_TyphoonVDV + ACH_2S41_Drok -> ACH_Typhoon).
// Used by the model remap (face textures/materials, proxy names), the rvmat/config/sqf conversion and the data copy.
//   mmm_ru_typhoonvdv\data\MMM_K4386_body_co.paa   -> ACH_Typhoon\data\ACH_Typhoon_K4386_body_co.paa
//   mmm_ru_typhoonvdv\data\headlight_emit.rvmat    -> ACH_Typhoon\data\headlight_emit.rvmat
//   \mmm_ru_typhoonvdv\mmm_kamaz_wheel_l (proxy)   -> \ACH_Typhoon\ACH_Typhoon_KamAZ_wheel_l
//   MMM_RU_TyphoonVDV\MMM_KamAZ_4386.p3d           -> ACH_Typhoon\ACH_Typhoon_K4386_BM30D.p3d (models: MODELS table)
//   ACH_2S41_Drok\data\ach_2s41_turret.rvmat       -> ACH_Typhoon\data\ach_2s41_turret.rvmat
//   ACH_2S41_Drok\data\ui\ach_2s41_drok_preview.jpg-> ACH_Typhoon\ui\ACH_Typhoon_2S41_preview.jpg
//   ural63095\ural63095.p3d                        -> ACH_Typhoon\ACH_Typhoon_U63095.p3d   (Ural-63095 by lemfy, 2026-11-16)
//   ural63095\data\ext1_green1_co.paa              -> ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_green1_co.paa
//   ural63095\data\ui\ural_prew.jpg                -> ACH_Typhoon\ui\ACH_Typhoon_U63095_preview.jpg (ural_side/top -> _side/_top)
'use strict';
const PREFIX = 'ACH_Typhoon';
const BS = String.fromCharCode(92);
// model files: old base name (lower case, no extension) -> new base name
const MODELS = {
  mmm_kamaz_4386: 'ACH_Typhoon_K4386_BM30D',
  mmm_kamaz_4386_unarmed: 'ACH_Typhoon_K4386',
  ach_2s41_drok: 'ACH_Typhoon_2S41',
  mmm_kamaz_wheel_l: 'ACH_Typhoon_KamAZ_wheel_L',
  mmm_kamaz_wheel_r: 'ACH_Typhoon_KamAZ_wheel_R',
  mmm_kamaz_wheel_damaged: 'ACH_Typhoon_KamAZ_wheel_damaged',
};
const FILES = { 'ach_2s41_drok_preview.jpg': 'ACH_Typhoon_2S41_preview.jpg', 'mmm_sight_bm30d.sqf': 'fn_sight_BM30D.sqf' };

/** new file name (no folder) */
function mapFileName(name) {
  const low = name.toLowerCase();
  if (FILES[low]) return FILES[low];
  const dot = name.lastIndexOf('.'), base = dot >= 0 ? name.slice(0, dot) : name, ext = dot >= 0 ? name.slice(dot) : '';
  if (MODELS[base.toLowerCase()]) return MODELS[base.toLowerCase()] + ext;
  if (/^mmm_/i.test(name)) return 'ACH_Typhoon_' + name.slice(4);
  return name;
}

/** map one game path (with or without leading backslash, any case). Returns the input when it is not ours. */
function mapPath(p) {
  if (!p) return p;
  const lead = p.startsWith(BS) ? BS : '';
  const parts = (lead ? p.slice(1) : p).split(BS);
  const root = parts[0].toLowerCase();
  if (root === 'ural63095') return lead + mapUral(parts.slice(1));
  if (root !== 'mmm_ru_typhoonvdv' && root !== 'ach_2s41_drok') return p;
  let rest = parts.slice(1);
  if (root === 'ach_2s41_drok' && rest[0] && rest[0].toLowerCase() === 'data' && rest[1] && rest[1].toLowerCase() === 'ui') rest = ['ui', ...rest.slice(2)];
  if (root === 'mmm_ru_typhoonvdv' && rest[0] && rest[0].toLowerCase() === 'optic') rest = ['functions', ...rest.slice(1)];
  if (rest.length) rest[rest.length - 1] = mapFileName(rest[rest.length - 1]);
  return lead + [PREFIX, ...rest].join(BS);
}

/** replace every path of ours inside a text (config, rvmat, sqf) */
function mapText(s) {
  return s.replace(/(?<![A-Za-z0-9_])\\?(?:mmm_ru_typhoonvdv|ach_2s41_drok|ural63095)\\[A-Za-z0-9_.\\-]+/gi, (m) => mapPath(m));
}

/** Ural-63095 (ural63095.pbo by lemfy): everything flat into ACH_Typhoon\data with the ACH_Typhoon_U63095_ prefix,
 *  the model to the PBO root, the editor/UI pictures to ui\ */
const URAL_UI = { 'ural_prew.jpg': 'ACH_Typhoon_U63095_preview.jpg', 'ural_side.paa': 'ACH_Typhoon_U63095_side.paa', 'ural_top.paa': 'ACH_Typhoon_U63095_top.paa' };
function mapUral(rest) {
  const low = rest.map(s => s.toLowerCase());
  if (low.length === 1 && low[0].replace(/\.p3d$/, '') === 'ural63095') return [PREFIX, 'ACH_Typhoon_U63095' + rest[0].slice(9)].join(BS);
  if (low[0] === 'data' && low[1] === 'ui' && low.length === 3 && URAL_UI[low[2]]) return [PREFIX, 'ui', URAL_UI[low[2]]].join(BS);
  if (low[0] === 'data' && low.length === 2) return [PREFIX, 'data', 'ACH_Typhoon_U63095_' + rest[1]].join(BS);
  throw new Error('paths.js: no ACH_Typhoon name for ural63095\\' + rest.join(BS));
}

module.exports = { PREFIX, MODELS, mapPath, mapFileName, mapText, mapUral };
