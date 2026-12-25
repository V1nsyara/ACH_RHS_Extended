// Этап 7: классы ACH_LAV_AD_* в config.cpp семейства. Вставляет блоки между маркерами (повторный запуск заменяет прежнее).
// node stage7_config.js <config.cpp семейства>
// 2026-12-17: вариант Hydra убран; пушка, магазины, Stinger, звуки и сенсоры — по MDE LAV-AD (автор thomasmeunier, разрешение получено).
// Числа не придуманы: всё, что не взято из документов этапов 2–6, наследуется от LAV-25 / RHS или задано пользователем (STAGE7.md).
'use strict';
const fs = require('fs');
const [FILE] = process.argv.slice(2);
if (!FILE) throw new Error('node stage7_config.js <config.cpp>');
let text = fs.readFileSync(FILE, 'utf8');
const EOL = text.includes('\r\n') ? '\r\n' : '\n';
text = text.replace(/\r\n/g, '\n');

const T = (n) => '\t'.repeat(n);
const arr = (n, name, list) => `${T(n)}${name}[]=\n${T(n)}{\n${list.map((s, i) => `${T(n + 1)}"${s}"${i < list.length - 1 ? ',' : ''}`).join('\n')}\n${T(n)}};\n`;

// ---------- Damage: список LAV-25 плюс пары ach_lav_ad* ----------
const baseDamage = /class Damage\s*\{\s*tex\[\]=\{\};\s*mat\[\]=\s*\{([^}]*)\}/.exec(text.slice(text.indexOf('class ACH_LAV_Base: Wheeled_APC_F')))[1];
const mats = [...baseDamage.matchAll(/"([^"]+)"/g)].map(m => m[1]);
for (const n of ['ach_lav_ad', 'ach_lav_ad_glass']) for (const s of ['', '_damage', '_destruct']) mats.push(`ACH_LAV\\data\\${n}${s}.rvmat`);

// ---------- раскраски ----------
const SCHEMES = {
  DES: { name: 'Desert', t: ['lavbody_des_co', 'lavbody2_des_co', 'lavalfa_des_ca'], eq: ['us_des_backpacks_co', 'cied_dome_des_co'], ad: 'ach_lav_ad_des_co' },
  MDC_S: { name: 'Horizon Island Defence Force - MERDC Summer', t: ['lavbody_hidf_co', 'lavbody2_hidf_co', 'lavalfa_hidf_ca'], eq: ['hidf_backpacks_co', 'cied_dome_hidf_g_co'], ad: 'ach_lav_ad_mdc_co' },
  OLI: { name: 'Olive', t: ['lavbody_oli_co', 'lavbody2_oli_co', 'lavalfa_oli_ca'], eq: ['us_backpacks_co', 'cied_dome_wdl_co'], ad: 'ach_lav_ad_oli_co' },
  WDL: { name: 'Woodland', t: ['lavbody_wdl_co', 'lavbody2_wdl_co', 'lavalfa_wdl_ca'], eq: ['us_backpacks_co', 'cied_dome_wdl_co'], ad: 'ach_lav_ad_wdl_co' },
};
const texList = (k) => { const s = SCHEMES[k]; return [...s.t.map(f => `\\ACH_LAV\\data\\${f}.paa`), ...s.eq.map(f => `\\ACH_LAV\\equipment\\${f}.paa`), `\\ACH_LAV\\data\\${s.ad}.paa`]; };
const textureSources = Object.keys(SCHEMES).map(k => `${T(3)}class ${k}\n${T(3)}{\n${T(4)}displayName="${SCHEMES[k].name}";\n${T(4)}author="ACH";\n${arr(4, 'textures', texList(k))}${T(4)}factions[]={};\n${T(3)}};\n`).join('');

const ATTRIBUTES = `${T(2)}class Attributes
${T(2)}{
${T(3)}class ACH_LAV_enableRandomisation
${T(3)}{
${T(4)}property="ACH_LAV_enableRandomisation";
${T(4)}control="Checkbox";
${T(4)}displayName="Enable randomisation";
${T(4)}tooltip="Enable randomisation. This overrides any Eden assigned skins";
${T(4)}expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
${T(4)}typeName="BOOL";
${T(4)}condition="objectControllable";
${T(4)}defaultValue="(true)";
${T(3)}};
${T(3)}class ACH_LAV_enableTI
${T(3)}{
${T(4)}property="ACH_LAV_enableTI";
${T(4)}control="Checkbox";
${T(4)}displayName="Enable Thermal Imaging";
${T(4)}tooltip="Enable Thermal Imaging in the turret";
${T(4)}expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
${T(4)}typeName="BOOL";
${T(4)}condition="objectVehicle";
${T(4)}defaultValue="(false)";
${T(3)}};
${T(2)}};
`;

const door = (name, point) => `${T(3)}class ${name}\n${T(3)}{\n${T(4)}source="door";\n${T(4)}animPeriod=1;\n${T(4)}initPhase=0;\n${T(4)}sound="MetalOldBigDoorsSound";\n${T(4)}soundPosition="${point}";\n${T(3)}};\n`;

// ---------- башня: наводчик с вложенной башенкой командира ----------
function turrets() {
  return `${T(2)}class Turrets
${T(2)}{
${T(3)}class LAVGunnerTurret: NewTurret
${T(3)}{
${T(4)}proxyType="CPGunner";
${T(4)}proxyIndex=1;
${T(4)}gunnerName="Gunner";
${T(4)}body="mainTurret";
${T(4)}gun="mainGun";
${T(4)}gunBeg="muzzle_1";
${T(4)}gunEnd="chamber_1";
${T(4)}animationSourceBody="mainTurret";
${T(4)}animationSourceGun="mainGun";
${T(4)}animationSourceHatch="hatchGunner";
${T(4)}gunnergetInAction="GetInHigh";
${T(4)}gunnergetOutAction="GetOutHigh";
${T(4)}gunnerCompartments="Compartment1";
${T(4)}weapons[]={"ACH_LAV_AD_weap_GAU12","ACH_LAV_AD_weap_Stinger"};
${T(4)}magazines[]=
${T(4)}{
${T(5)}"ACH_LAV_AD_495Rnd_25mm_HEIT",
${T(5)}"ACH_LAV_AD_495Rnd_25mm_HEIT",
${T(5)}"ACH_LAV_AD_8Rnd_stinger",
${T(5)}"ACH_LAV_AD_8Rnd_stinger"
${T(4)}};
${T(4)}minTurn=-360;
${T(4)}maxTurn=360;
${T(4)}initTurn=0;
${T(4)}minElev=-8;
${T(4)}maxElev=65;
${T(4)}initElev=0;
${T(4)}maxHorizontalRotSpeed=0.9;
${T(4)}maxVerticalRotSpeed=0.8;
${T(4)}soundServo[]=
${T(4)}{
${T(5)}"A3\\Sounds_F\\vehicles\\armor\\APC\\noises\\servo_APC_gunner",
${T(5)}0.56234133,
${T(5)}1,
${T(5)}30
${T(4)}};
${T(4)}soundServoVertical[]=
${T(4)}{
${T(5)}"A3\\Sounds_F\\vehicles\\armor\\APC\\noises\\servo_APC_gunner_vertical",
${T(5)}0.56234133,
${T(5)}1,
${T(5)}30
${T(4)}};
${T(4)}isPersonTurret=1;
${T(4)}personTurretAction="vehicle_turnout_2";
${T(4)}minOutElev=-20;
${T(4)}maxOutElev=20;
${T(4)}initOutElev=0;
${T(4)}minOutTurn=-12;
${T(4)}maxOutTurn=110;
${T(4)}initOutTurn=0;
${T(4)}gunnerForceOptics=0;
${T(4)}gunnerAction="vehicle_turnout_2";
${T(4)}gunnerInAction="ACH_LAV_CommanderIn";
${T(4)}forceHideGunner=0;
${T(4)}gunnerOpticsModel="\\ACH_LAV\\ACH_LAV_scope_7.p3d";
${T(4)}gunnerOutOpticsModel="";
${T(4)}memoryPointGun="machinegun";
${T(4)}memoryPointGunnerOptics="gunnerview";
${T(4)}memoryPointsGetInGunner="pos gunner";
${T(4)}memoryPointsGetInGunnerDir="pos gunner dir";
${T(4)}selectionFireAnim="zasleh_cannon";
${T(4)}stabilizedInAxes=3;
${T(4)}outGunnerMayFire=0;
${T(4)}lodTurnedOut=1000;
${T(4)}lodTurnedIn=1000;
${T(4)}lodOpticsIn=1000;
${T(4)}startEngine=1;
${T(4)}primaryGunner=1;
${T(4)}turretInfoType="RscOptics_ACH_LAV_Gun";
${displays(4, 'Gunner')}${T(4)}gunnerDoor="HatchGunner";
${T(4)}viewGunnerInExternal=0;
${T(4)}class OpticsIn
${T(4)}{
${T(5)}class Sight1
${T(5)}{
${T(6)}initAngleX=0;
${T(6)}minAngleX=0;
${T(6)}maxAngleX=0;
${T(6)}initAngleY=0;
${T(6)}minAngleY=0;
${T(6)}maxAngleY=0;
${T(6)}initFov=0.2;
${T(6)}minFov=0.2;
${T(6)}maxFov=0.2;
${T(6)}directionStabilized=0;
${T(6)}visionMode[]={"Normal","NVG","TI"};
${T(6)}thermalMode[]={2,3};
${T(6)}gunnerOpticsModel="\\ACH_LAV\\ACH_LAV_scope_7_low.p3d";
${T(6)}gunnerOpticsEffect[]={};
${T(5)}};
${T(5)}class Sight5: Sight1
${T(5)}{
${T(6)}initFov=0.050000001;
${T(6)}minFov=0.050000001;
${T(6)}maxFov=0.050000001;
${T(6)}gunnerOpticsModel="\\ACH_LAV\\ACH_LAV_scope_7_high.p3d";
${T(5)}};
${T(5)}class Periscope: Sight1
${T(5)}{
${T(6)}initFov=0.25;
${T(6)}minFov=0.25;
${T(6)}maxFov=0.25;
${T(6)}gunnerOpticsModel="\\rhsusf\\addons\\rhsusf_optics\\data\\rhsusf_vision_block";
${T(5)}};
${T(4)}};
${T(4)}class HitPoints
${T(4)}{
${T(5)}class HitTurret
${T(5)}{
${T(6)}name="vez";
${T(6)}visual="vez";
${T(6)}armor=0.5;
${T(6)}material=-1;
${T(6)}passThrough=0.1;
${T(6)}minimalHit=0.0099999998;
${T(6)}explosionShielding=0.1;
${T(6)}radius=0.15000001;
${T(5)}};
${T(5)}class HitGun
${T(5)}{
${T(6)}name="zbran";
${T(6)}visual="zbran";
${T(6)}armor=0.40000001;
${T(6)}material=-1;
${T(6)}passThrough=0.1;
${T(6)}minimalHit=0.0099999998;
${T(6)}explosionShielding=0.2;
${T(6)}radius=0.1;
${T(5)}};
${T(4)}};
${T(4)}class ViewGunner
${T(4)}{
${T(5)}initAngleX=5;
${T(5)}minAngleX=-65;
${T(5)}maxAngleX=85;
${T(5)}initAngleY=0;
${T(5)}minAngleY=-150;
${T(5)}maxAngleY=150;
${T(5)}initFov=0.69999999;
${T(5)}minFov=0.25;
${T(5)}maxFov=1.1;
${T(4)}};
${T(4)}gunnerOpticsEffect[]=
${T(4)}{
${T(5)}"TankGunnerOptics2",
${T(5)}"OpticsBlur1",
${T(5)}"OpticsCHAbera1"
${T(4)}};
${T(4)}class Turrets
${T(4)}{
${T(5)}class LAVCommanderOptics: NewTurret
${T(5)}{
${T(6)}proxyType="CPCommander";
${T(6)}proxyIndex=1;
${T(6)}gunnerName="Commander";
${T(6)}commanding=2;
${T(6)}primaryGunner=0;
${T(6)}primaryObserver=1;
${T(6)}gunnerOpticsShowCursor=0;
${T(6)}body="obsTurret";
${T(6)}gun="obsGun";
${T(6)}animationSourceBody="obsTurret";
${T(6)}animationSourceGun="obsGun";
${T(6)}animationSourceHatch="hatchCommander";
${T(6)}gunnerCompartments="Compartment1";
${T(6)}weapons[]={"SmokeLauncher"};
${T(6)}magazines[]={"SmokeLauncherMag","SmokeLauncherMag"};
${T(6)}soundServo[]={"A3\\Sounds_F\\vehicles\\armor\\APC\\noises\\servo_APC_comm",1,1,30};
${T(6)}soundServoVertical[]={"A3\\Sounds_F\\vehicles\\armor\\APC\\noises\\servo_APC_comm",1,1,30};
${T(6)}startEngine=0;
${T(6)}gunBeg="";
${T(6)}gunEnd="";
${T(6)}isPersonTurret=1;
${T(6)}personTurretAction="vehicle_turnout_2";
${T(6)}minOutElev=-20;
${T(6)}maxOutElev=20;
${T(6)}initOutElev=0;
${T(6)}minOutTurn=-16;
${T(6)}maxOutTurn=32;
${T(6)}initOutTurn=0;
${T(6)}gunnerOpticsModel="\\ACH_LAV\\ACH_LAV_scope_com.p3d";
${T(6)}gunnerOutOpticsModel="";
${T(6)}gunnerOutOpticsColor[]={0,0,0,1};
${T(6)}gunnerOutForceOptics=0;
${T(6)}gunnerOutOpticsShowCursor=0;
${T(6)}lodTurnedOut=1000;
${T(6)}lodTurnedIn=1000;
${T(6)}lodOpticsOut=1000;
${T(6)}lodOpticsIn=1000;
${T(6)}gunnerAction="vehicle_turnout_2";
${T(6)}gunnerInAction="ACH_LAV_CommanderIn";
${T(6)}gunnergetInAction="GetInHigh";
${T(6)}gunnergetOutAction="GetOutHigh";
${T(6)}outGunnerMayFire=1;
${T(6)}stabilizedInAxes=3;
${T(6)}memoryPointGunnerOptics="commanderview";
${T(6)}memoryPointsGetInGunner="pos commander";
${T(6)}memoryPointsGetInGunnerDir="pos commander dir";
${T(6)}turretInfoType="RscOptics_ACH_LAV";
${displays(6, 'Commander')}${T(6)}forceHideGunner=0;
${T(6)}viewGunnerInExternal=0;
${T(6)}gunnerDoor="HatchCommander";
${T(6)}class ViewOptics: RCWSOptics
${T(6)}{
${T(7)}visionMode[]={"Normal","NVG"};
${T(7)}thermalMode[]={2,3};
${T(7)}initAngleX=0;
${T(7)}minAngleX=-30;
${T(7)}maxAngleX=30;
${T(7)}initAngleY=0;
${T(7)}minAngleY=-100;
${T(7)}maxAngleY=100;
${T(7)}initFov=0.2;
${T(7)}minFov=0.050000001;
${T(7)}maxFov=0.2;
${T(6)}};
${T(6)}class OpticsIn
${T(6)}{
${T(7)}class Wide: ViewOptics
${T(7)}{
${T(8)}initFov=0.234;
${T(8)}minFov=0.234;
${T(8)}maxFov=0.234;
${T(8)}gunnerOpticsModel="\\ACH_LAV\\ACH_LAV_scope_com.p3d";
${T(7)}};
${T(7)}class Narrow: Wide
${T(7)}{
${T(8)}initFov=0.07;
${T(8)}minFov=0.07;
${T(8)}maxFov=0.07;
${T(8)}gunnerOpticsModel="\\ACH_LAV\\ACH_LAV_scope_com.p3d";
${T(7)}};
${T(6)}};
${T(6)}class ViewGunner
${T(6)}{
${T(7)}initAngleX=5;
${T(7)}minAngleX=-65;
${T(7)}maxAngleX=85;
${T(7)}initAngleY=0;
${T(7)}minAngleY=-150;
${T(7)}maxAngleY=150;
${T(7)}initFov=0.69999999;
${T(7)}minFov=0.25;
${T(7)}maxFov=1.1;
${T(6)}};
${T(6)}class HitPoints
${T(6)}{
${T(7)}class HitComTurret
${T(7)}{
${T(8)}name="HitTurretCom";
${T(8)}visual="HitTurretCom";
${T(8)}armor=0.5;
${T(8)}material=-1;
${T(8)}passThrough=0.1;
${T(8)}minimalHit=0.0099999998;
${T(8)}explosionShielding=0.1;
${T(8)}radius=0.15000001;
${T(7)}};
${T(7)}class HitComGun
${T(7)}{
${T(8)}name="HitGunCom";
${T(8)}visual="HitGunCom";
${T(8)}armor=0.40000001;
${T(8)}material=-1;
${T(8)}passThrough=0.1;
${T(8)}minimalHit=0.0099999998;
${T(8)}explosionShielding=0.2;
${T(8)}radius=0.1;
${T(7)}};
${T(6)}};
${T(5)}};
${T(4)}};
${T(3)}};
${T(2)}};
`;
}

// ---------- радар и панель сенсоров: как у ванильной зенитки APC_Tracked_01_AA_F (числа оттуда) ----------
const cls = (n, head, body) => `${T(n)}class ${head}\n${T(n)}{\n${body}${T(n)}};\n`;
const props = (n, list) => list.map(s => T(n) + s + ';\n').join('');
const range = (n, name, r) => cls(n, name, props(n + 1, ['minRange=' + r, 'maxRange=' + r, 'objectDistanceLimitCoef=-1', 'viewDistanceLimitCoef=-1']));
const radar = (n) => cls(n, 'ActiveRadarSensorComponent: SensorTemplateActiveRadar',
  range(n + 1, 'AirTarget', 8000) + range(n + 1, 'GroundTarget', 6000)
  + props(n + 1, ['typeRecognitionDistance=6000', 'angleRangeHorizontal=360', 'angleRangeVertical=100', 'aimDown=-45', 'maxTrackableSpeed=694.44397']))
  + cls(n, 'DataLinkSensorComponent: SensorTemplateDataLink', '');
// ИК и визуальный сенсоры как у MDE LAV-AD (2026-12-17): воздух air, земля ground, сектор 50 × 35°, цель до 420 м/с, по оси орудия
const sensor = (n, head, air, ground) => cls(n, head,
  cls(n + 1, 'AirTarget', props(n + 2, ['minRange=500', 'maxRange=' + air, 'objectDistanceLimitCoef=-1', 'viewDistanceLimitCoef=1']))
  + cls(n + 1, 'GroundTarget', props(n + 2, ['minRange=500', 'maxRange=' + ground, 'objectDistanceLimitCoef=1', 'viewDistanceLimitCoef=1']))
  + props(n + 1, ['angleRangeHorizontal=50', 'angleRangeVertical=35', 'maxTrackableSpeed=420', 'animDirection="mainGun"', 'aimDown=0']));
const sensorDisplay = (n) => cls(n, 'SensorDisplay', props(n + 1, ['componentType="SensorsDisplayComponent"', 'range[]={16000,8000,4000,2000}', 'resource="RscCustomInfoSensors"']));
const displays = (n, seat) => cls(n, 'Components', ['Left', 'Right'].map(side =>
  cls(n + 1, 'VehicleSystemsDisplayManagerComponent' + side + ': VehicleSystemsTemplate' + side + seat,
    (side === 'Right' ? props(n + 2, ['defaultDisplay="SensorDisplay"']) : '') + cls(n + 2, 'Components: components', sensorDisplay(n + 3)))).join(''));

// ---------- базовые классы ----------
const smokes = Array.from({ length: 8 }, (_, i) => 'smoke' + (i + 1));
const base = `${T(1)}class ACH_LAV_AD_Base: ACH_LAV_Base
${T(1)}{
${T(2)}author="ACH";
${T(2)}scope=0;
${T(2)}class Library
${T(2)}{
${T(3)}libTextDesc="LAV-AD: air-defence variant of the LAV-25 with a 25 mm GAU-12 gun and FIM-92 Stinger launchers.";
${T(2)}};
${T(2)}displayName="LAV-AD";
${T(2)}gunnerCanSee=31;
${T(2)}radarType=2;
${T(2)}reportRemoteTargets=1;
${T(2)}receiveRemoteTargets=1;
${T(2)}// 2026-12-20: направление ракет у TankOrCar движок берёт отсюда (Samples Core cfgVehicles.hpp: «1st value is name of point in memory LOD,
${T(2)}// if this point doesn't exist use 2nd one»). По умолчанию spice rakety / usti hlavne и konec rakety / konec hlavne — в нашей модели
${T(2)}// их нет, weaponDirection Stinger был нулевым (0° при стволе 15,7°), захват шёл только у горизонта. Точки на otochlaven
${T(2)}memoryPointMissile[]={"stinger_1_dir","muzzle_1"};
${T(2)}memoryPointMissileDir[]={"stinger_1","chamber_1"};
${T(2)}class Components: Components
${T(2)}{
${T(3)}class SensorsManagerComponent
${T(3)}{
${T(4)}class Components
${T(4)}{
${sensor(5, 'IRSensorComponent: SensorTemplateIR', 7000, 4000)}${sensor(5, 'VisualSensorComponent: SensorTemplateVisual', 5000, 3500)}
${radar(5)}${T(4)}};
${T(3)}};
${T(2)}};
${T(2)}transportSoldier=0;
${T(2)}cargoProxyIndexes[]={};
${T(2)}cargoIsCoDriver[]={};
${T(2)}cargoAction[]={};
${T(2)}cargoDoors[]={};
${T(2)}cargoCompartments[]={};
${T(2)}getInProxyOrder[]={};
${T(2)}smokeLauncherGrenadeCount=8;
${arr(2, 'memoryPointCM', smokes)}${arr(2, 'memoryPointCMDir', smokes.map(s => s + '_dir'))}${T(2)}hiddenSelections[]={"camo1","camo2","camo3","camo5","camo6","camo_ad"};
${arr(2, 'hiddenSelectionsTextures', texList('WDL'))}${T(2)}class TextureSources
${T(2)}{
${textureSources}${T(2)}};
${T(2)}class Damage
${T(2)}{
${T(3)}tex[]={};
${arr(3, 'mat', mats)}${T(2)}};
${T(2)}class AnimationSources: AnimationSources
${T(2)}{
${door('HatchDriver', 'hatch_driver_axis')}${door('HatchGunner', 'hatch_gunner_axis')}${door('HatchCommander', 'hatch_commander_axis')}${T(3)}class Sparewheel_3_Hide
${T(3)}{
${T(4)}displayName="Hide Spare Wheel 3";
${T(4)}author="www.3commandobrigade.com";
${T(4)}source="user";
${T(4)}animPeriod=1e-006;
${T(4)}initPhase=1;
${T(3)}};
${T(3)}class Cannon_Hide_Flash
${T(3)}{
${T(4)}source="reload";
${T(4)}weapon="ACH_LAV_AD_weap_GAU12";
${T(3)}};
${T(3)}class Cannon_Revolving_Flash
${T(3)}{
${T(4)}source="ammorandom";
${T(4)}weapon="ACH_LAV_AD_weap_GAU12";
${T(3)}};
${T(3)}class ad_barrels_spin
${T(3)}{
${T(4)}source="revolving";
${T(4)}weapon="ACH_LAV_AD_weap_GAU12";
${T(3)}};
${T(3)}class ad_stinger_ammo
${T(3)}{
${T(4)}source="ammo";
${T(4)}weapon="ACH_LAV_AD_weap_Stinger";
${T(3)}};
${T(2)}};
${T(2)}class EventHandlers: EventHandlers
${T(2)}{
${T(3)}class ACH_LAV_Init
${T(3)}{
${T(4)}init="_this call ACH_LAV_fnc_initAD";
${T(4)}fired="_this call ACH_LAV_fnc_adFired";
${T(3)}};
${T(2)}};
${ATTRIBUTES}${turrets()}${T(1)}};
`;

const variantBase = (key, display, model, tube, extraWeapons, mags) => `${T(1)}class ACH_LAV_AD_${key}_Base: ACH_LAV_AD_Base
${T(1)}{
${T(2)}scope=0;
${T(2)}displayName="${display}";
${T(2)}model="${model}";
${T(2)}class Turrets: Turrets
${T(2)}{
${T(3)}class LAVGunnerTurret: LAVGunnerTurret
${T(3)}{
${T(4)}weapons[]={${extraWeapons.map(w => `"${w}"`).join(',')}};
${T(4)}// 2026-12-20: направление ракеты (и головки при захвате) — по точкам ствола, а не труб: с ${tube}_dir / ${tube} головка не поднималась
${T(4)}// с пушкой (захват только до ~7,5° над горизонтом). Трубы параллельны стволу; в трубу снаряд переносит fn_adFired.sqf
${T(4)}missileBeg="muzzle_1";
${T(4)}missileEnd="chamber_1";
${arr(4, 'magazines', mags)}${T(3)}};
${T(2)}};
${T(1)}};
`;
const GUN = ['ACH_LAV_AD_495Rnd_25mm_HEIT', 'ACH_LAV_AD_495Rnd_25mm_HEIT'];   // 2 магазина по 495, как у MDE
const variants = variantBase('Stinger', 'LAV-AD (2x4 Stinger)', '\\ACH_LAV\\ACH_LAV_AD_Stinger.p3d', 'stinger_1', ['ACH_LAV_AD_weap_GAU12', 'ACH_LAV_AD_weap_Stinger'], [...GUN, 'ACH_LAV_AD_8Rnd_stinger', 'ACH_LAV_AD_8Rnd_stinger']);

// ---------- фракции (как у LAV-25) ----------
const FACTIONS = [
  { id: 'USMC_D', side: 1, sub: 'rhs_EdSubcat_aa', crew: 'rhsusf_usmc_marpat_d_crewman', faction: 'rhs_faction_usmc_d', tex: 'DES', list: ['DES', 1], duke: 0, dukeWeapon: true, dukeArgs: '[0]' },
  { id: 'USMC_WD', side: 1, sub: 'rhs_EdSubcat_aa', crew: 'rhsusf_usmc_marpat_wd_crewman', faction: 'rhs_faction_usmc_wd', tex: 'WDL', list: ['WDL', 0.89999998, 'OLI', 0.1], duke: 0, dukeWeapon: true, dukeArgs: '[0,0]' },
  { id: 'HIDF', side: 1, sub: 'EdSubcat_AAs', crew: 'rhsgref_hidf_crewman', faction: 'rhsgref_faction_hidf', tex: 'MDC_S', list: ['MDC_S', 1], duke: 1, dukeWeapon: false, dukeArgs: '[0,0]' },
];
const preview = { USMC_D: 'ACH_LAV_25_USMC_D', USMC_WD: 'ACH_LAV_25_USMC_WD', HIDF: 'ACH_LAV_25_HIDF' };   // заглушка: картинки LAV-25 (решение пользователя 2026-12-06)
const faction = (v, f) => `${T(1)}class ACH_LAV_AD_${v}_${f.id}: ACH_LAV_AD_${v}_Base
${T(1)}{
${T(2)}side=${f.side};
${T(2)}scope=2;
${T(2)}author="ACH";
${T(2)}editorSubcategory="${f.sub}";
${T(2)}crew="${f.crew}";
${T(2)}editorpreview="\\ACH_LAV\\data\\ui\\${preview[f.id]}.jpg";
${T(2)}faction="${f.faction}";
${T(2)}tf_RadioType="TFAR_rt1523g";
${T(2)}tf_hasLRradio=1;
${T(2)}tf_isolatedAmount=0.30000001;
${T(2)}tf_range=30000;
${arr(2, 'hiddenSelectionsTextures', texList(f.tex))}${T(2)}textureList[]={${f.list.map(x => typeof x === 'string' ? `"${x}"` : x).join(',')}};
${f.dukeWeapon ? `${T(2)}weapons[]={"rhsusf_weap_duke"};\n${T(2)}magazines[]={"rhsusf_mag_duke"};\n` : ''}${T(2)}class AnimationSources: AnimationSources
${T(2)}{
${T(3)}class Duke_Hide
${T(3)}{
${T(4)}displayName="Hide Counter IED";
${T(4)}author="www.3commandobrigade.com";
${T(4)}source="user";
${T(4)}mass=-20;
${T(4)}animPeriod=9.9999997e-006;
${T(4)}initPhase=${f.duke};
${T(4)}onPhaseChanged="_this + ([${f.dukeArgs}]) call rhs_fnc_duke_vg;";
${T(3)}};
${T(2)}};
${T(1)}};
`;
const vehiclesBlock = base + variants + ['Stinger'].map(v => FACTIONS.map(f => faction(v, f)).join('')).join('');

// ---------- оружие, магазины, боеприпасы: пушка и Stinger по MDE LAV-AD (автор thomasmeunier, разрешение получено; 2026-12-17) ----------
const MODE = (n) => `		class ${n}: ${n}
		{
			displayName="GAU-12/U 25 mm";
			reloadTime=0.0333;
			dispersion=0.0035;
			sounds[]={"StandardSound"};
			class StandardSound
			{
				soundSetShot[]={"ACH_LAV_AD_GAU12_Shot_SoundSet","ACH_LAV_AD_GAU12_Tail_SoundSet"};
			};
			soundContinuous=0;
			soundBurst=0;
		};
`;
const weapons = `	// ---- LAV-AD (пушка и Stinger по MDE LAV-AD, 2026-12-17) ----
	class CannonCore;
	class gatling_25mm: CannonCore
	{
		class manual;
		class close;
		class short;
		class medium;
		class far;
	};
	class ACH_LAV_AD_weap_GAU12: gatling_25mm
	{
		scope=2;
		displayName="GAU-12/U 25 mm";
		magazines[]={"ACH_LAV_AD_495Rnd_25mm_HEIT"};
		magazineReloadTime=25;
		canLock=0;
		ballisticsComputer="2 + 4 + 16";
		FCSMaxLeadSpeed=300;
		FCSZeroingDelay=0.5;
		class GunParticles
		{
			class Effect
			{
				effectName="AutoCannonFired";
				positionName="muzzle_1";
				directionName="chamber_1";
			};
		};
${['manual', 'close', 'short', 'medium', 'far'].map(MODE).join('')}	};
	class MissileLauncher;
	class missiles_titan: MissileLauncher
	{
		class Player;
	};
	class missiles_titan_AA: missiles_titan
	{
		class Player;
	};
	class ACH_LAV_AD_weap_Stinger: missiles_titan_AA
	{
		scope=2;
		displayName="FIM-92 Stinger";
		magazines[]={"ACH_LAV_AD_8Rnd_stinger"};
		modes[]={"Player"};
		magazineReloadTime=60;
		weaponLockDelay=2.5;
		weaponLockSystem=2;
		canLock=2;
		lockingTargetSound[]={"\\ACH_LAV\\sounds\\ad_stinger_seek.ogg",2,1};
		lockedTargetSound[]={"\\ACH_LAV\\sounds\\ad_stinger_track.ogg",2,1};
		class Player: Player
		{
			displayName="FIM-92 Stinger";
			reloadTime=1.5;
			maxRange=4800;
			sounds[]={"StandardSound"};
			class StandardSound
			{
				soundSetShot[]={"ACH_LAV_AD_Stinger_Tail_SoundSet"};
			};
		};
	};
`;
const magazines = `	// ---- LAV-AD ----
	class 300Rnd_25mm_shells;
	class ACH_LAV_AD_495Rnd_25mm_HEIT: 300Rnd_25mm_shells
	{
		author="ACH (base: MDE LAV-AD)";
		displayName="25 mm HEI-T";
		displayNameShort="HEI-T";
		ammo="ACH_LAV_AD_B_25mm_HEIT";
		count=495;
		initSpeed=1040;
		maxLeadSpeed=300;
		tracersEvery=1;
	};
	class 4Rnd_Titan_long_missiles;
	class ACH_LAV_AD_8Rnd_stinger: 4Rnd_Titan_long_missiles
	{
		author="ACH (base: MDE LAV-AD)";
		displayName="FIM-92 Stinger";
		displayNameShort="Stinger";
		displayNameMFDFormat="STINGER";
		descriptionShort="Infrared-homing surface-to-air missile";
		ammo="ACH_LAV_AD_M_Stinger";
		count=8;
		initSpeed=40;
	};
`;
const ammo = `	// ---- LAV-AD ----
	class B_35mm_AA;
	class ACH_LAV_AD_B_25mm_HEIT: B_35mm_AA
	{
		hit=42;
		indirectHit=9;
		indirectHitRange=1.6;
		caliber=1.7;
		explosive=0.5;
		typicalSpeed=1040;
		airFriction=-0.00068;
		cost=30;
		model="\\A3\\Weapons_f\\Data\\bullettracer\\tracer_red";
		tracerScale=1.5;
		tracerStartTime=0.08;
		tracerEndTime=3;
		nvgOnly=0;
	};
	class M_Titan_AA_long;
	class ACH_LAV_AD_M_Stinger: M_Titan_AA_long
	{
		muzzleEffect="";
		effectsMissileInit="";
		hit=90;
		indirectHit=55;
		indirectHitRange=5;
		maxSpeed=750;
		thrustTime=2.6;
		timeToLive=17;
		missileLockMaxDistance=4800;
		missileLockMinDistance=200;
		missileLockMaxSpeed=420;
		cmImmunity=0.85;
	};
`;
const sounds = fs.readFileSync(require('path').join(__dirname, 'ad_sounds.cpp.txt'), 'utf8').replace(/\r\n/g, '\n');


// CfgVehicles: перед закрывающей скобкой (она стоит сразу перед `class CfgWeapons`)
function insertBefore(t, marker, anchorRe, block) {
  const clean = new RegExp(`\\t// >>> ACH_LAV_AD ${marker}[\\s\\S]*?\\t// <<< ACH_LAV_AD ${marker}\\n`);
  t = t.replace(clean, '');
  const m = anchorRe.exec(t);
  if (!m) throw new Error('нет якоря ' + anchorRe);
  return t.slice(0, m.index) + `\t// >>> ACH_LAV_AD ${marker}\n${block}\t// <<< ACH_LAV_AD ${marker}\n` + t.slice(m.index);
}
// внешние классы панели сенсоров и радара (определены в data_f игры)
const ext = (head) => 'class ' + head + '\n{\n\tclass components;\n};\n';
const externals = ['Left', 'Right'].map(s => ext('DefaultVehicleSystemsDisplayManager' + s)).join('')
  + ['Gunner', 'Commander'].flatMap(seat => ['Left', 'Right'].map(s => ext('VehicleSystemsTemplate' + s + seat + ': DefaultVehicleSystemsDisplayManager' + s))).join('')
  + 'class SensorTemplateActiveRadar;\nclass SensorTemplateDataLink;\n';
text = insertBefore(text, 'externals', /class CfgVehicles\n/, externals);
text = insertBefore(text, 'vehicles', /\};\nclass CfgWeapons\n/, vehiclesBlock);
text = insertBefore(text, 'weapons', /\};\n\nclass CfgMagazines\n/, weapons);
text = insertBefore(text, 'magazines', /\};\nclass CfgAmmo\n/, magazines);
text = insertBefore(text, 'ammo', /\};\s*$/, ammo);
text = insertBefore(text, 'sounds', /class CfgVehicles\n/, sounds);

fs.writeFileSync(FILE, text.replace(/\n/g, EOL));
console.log('классов AD:', (vehiclesBlock.match(/\n\tclass ACH_LAV_AD_/g) || []).length);
