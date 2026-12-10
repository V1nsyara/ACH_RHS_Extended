// ACH_Chaborz - Chaborz M-6 buggy (model: Broken Arrow lineup, ported by ACH; part of ACH 141 Pack since 2026-11-16).
//   ACH_Chaborz_M6_DShKM   RHS DShKM on the ring + RHS PKP at the front right seat (RHS models used with permission)
//   Physics, sounds and survivability of the vanilla LSV_02 (Qilin). Sources: ACH_Chaborz/src (README.md, wiki-src.md).
class CfgPatches
{
	class ACH_Chaborz
	{
		name="ACH Chaborz";
		author="ACH";
		units[]={"ACH_Chaborz_M6_DShKM","ACH_Chaborz_M6"};
		weapons[]={};
		requiredVersion=2.18;
		requiredAddons[]=
		{
			"A3_Soft_F_Exp_LSV_02",
			"A3_Cargoposes_F_Heli",
			"A3_Cargoposes_F_Exp",
			"rhs_main",
			"rhs_c_weapons",
			"rhs_c_heavyweapons"
		};
	};
};
#include "ffv_moves.hpp"
class CfgVehicles
{
	class LandVehicle;
	class Car: LandVehicle
	{
		class NewTurret;
	};
	class Car_F: Car
	{
		class HitPoints;
		class EventHandlers;
		class AnimationSources;
		class CargoTurret;
	};
	class LSV_02_base_F: Car_F
	{
		class AnimationSources: AnimationSources {};
	};
	class ACH_Chaborz_M6_base: LSV_02_base_F
	{
		_generalMacro="ACH_Chaborz_M6_base";
		author="ACH (model: Broken Arrow; DShKM, PKP: RHS)";
		scope=0;
		scopeCurator=0;
		// ACH 2026-11-22: lamps are children of HitBody for ACE repair (each broken lamp cost up to 2 full-repair
		// steps; now all of them add at most 1 step, the full repair's setDamage 0 fixes them). Field repair: "repair body".
		ace_repair_hitpointGroups[]=
		{
			{"HitBody", {"#light_1", "#light_2", "#light_3", "#light_4", "#reverse_light_hit"}}
		};
		displayName="Чаборз М-6";
		model="\ACH_Chaborz\ACH_Chaborz_M6_DShKM.p3d";
		DLC="";
		mapSize=6.4;
		// ACH 2026-11-30 handling (user: steering too slow, rolls over in fast turns; reference = Qilin but steadier).
		// Mass centre / inertia are in the Geometry LOD (tools/chaborz_build.js); here only the config side.
		class PlayerSteeringCoefficients
		{
			turnIncreaseConst=1.1;		// Qilin 0.7: wheels reach the angle faster at any speed
			turnIncreaseLinear=2.5;		// as Qilin: less sensitive at speed
			turnIncreaseTime=0;
			turnDecreaseConst=8;
			turnDecreaseLinear=0;
			turnDecreaseTime=0;
			maxTurnHundred=0.6;		// Qilin 1: full lock at 100 km/h -> 60 % (full lock still at 0 km/h)
		};
		antiRollbarForceCoef=4;			// Qilin 2.1
		antiRollbarForceLimit=12;		// Qilin 7
		antiRollbarSpeedMin=10;
		antiRollbarSpeedMax=150;
		wheelCircumference=2.582;		// 2*pi*0.411 (Qilin 2.924)
		class Library
		{
			libTextDesc="Чаборз М-6: шестиместный багги сил специальных операций.";
		};
		hiddenSelections[]={"camo1","camo2"};
		// only the ACH_Typhoon schemes (user's decision 2026-11-17; the 5 source skins were removed), list and weights as the Typhoons:
		// K4386 green / tan, Qilin dark grey; dirt painted by 3D position (src/blender/chaborz_schemes.py)
		hiddenSelectionsTextures[]={"\ACH_Chaborz\data\ach_chaborz_m6_green_dirt_co.paa","\ACH_Chaborz\data\ach_chaborz_m6_green_dirt_ca.paa"};
		textureList[]={"Green_Dirt",1,"Green",1,"Tan_Dirt",0,"Tan",0,"Grey_Dirt",0,"Grey",0};
		class TextureSources
		{
			class Green_Dirt
			{
				displayName="Зелёная (грязная)";
				author="ACH";
				textures[]={"\ACH_Chaborz\data\ach_chaborz_m6_green_dirt_co.paa","\ACH_Chaborz\data\ach_chaborz_m6_green_dirt_ca.paa"};
				factions[]={};
			};
			class Green: Green_Dirt
			{
				displayName="Зелёная";
				textures[]={"\ACH_Chaborz\data\ach_chaborz_m6_green_co.paa","\ACH_Chaborz\data\ach_chaborz_m6_green_ca.paa"};
			};
			class Tan_Dirt: Green_Dirt
			{
				displayName="Песочная (грязная)";
				textures[]={"\ACH_Chaborz\data\ach_chaborz_m6_tan_dirt_co.paa","\ACH_Chaborz\data\ach_chaborz_m6_tan_dirt_ca.paa"};
			};
			class Tan: Green_Dirt
			{
				displayName="Песочная";
				textures[]={"\ACH_Chaborz\data\ach_chaborz_m6_tan_co.paa","\ACH_Chaborz\data\ach_chaborz_m6_tan_ca.paa"};
			};
			class Grey_Dirt: Green_Dirt
			{
				displayName="Тёмно-серая (грязная)";
				textures[]={"\ACH_Chaborz\data\ach_chaborz_m6_grey_dirt_co.paa","\ACH_Chaborz\data\ach_chaborz_m6_grey_dirt_ca.paa"};
			};
			class Grey: Green_Dirt
			{
				displayName="Тёмно-серая";
				textures[]={"\ACH_Chaborz\data\ach_chaborz_m6_grey_co.paa","\ACH_Chaborz\data\ach_chaborz_m6_grey_ca.paa"};
			};
		};
		// crew: driver + DShKM gunner + PKP gunner + 2 FFV (no plain cargo seats)
		driverAction="ACH_Chaborz_Driver";
		driverInAction="ACH_Chaborz_Driver";
		driverLeftHandAnimName="drivewheel";
		driverRightHandAnimName="drivewheel";
		// ACH 2026-12-09: педалей в модели нет, унаследованное имя кости убрано
		driverRightLegAnimName="";
		driverLeftLegAnimName="";
		memoryPointsGetInDriver="pos driver";
		memoryPointsGetInDriverDir="pos driver dir";
		memoryPointsGetInCargo="pos cargo l";
		memoryPointsGetInCargoDir="pos cargo l dir";
		transportSoldier=0;
		cargoProxyIndexes[]={};
		getInProxyOrder[]={};
		selectionBackLights="zadni svetlo";
		selectionBrakeLights="brzdove svetlo";
		aggregateReflectors[]={{"Light_1","Light_2"},{"Light_3","Light_4"}};
		class Reflectors
		{
			class Light_1
			{
				color[]={1.9,1.8,1.7};
				ambient[]={5,5,5};
				intensity=100;
				size=1;
				innerAngle=30;
				outerAngle=179;
				coneFadeCoef=10;
				position="Light_1_pos";
				direction="Light_1_dir";
				hitpoint="Light_1";
				selection="Light_1";
				useFlare=1;
				flareSize=1;
				flareMaxDistance=250;
				dayLight=0;
				class Attenuation
				{
					start=1;
					constant=0;
					linear=0;
					quadratic=0.050000001;
					hardLimitStart=50;
					hardLimitEnd=80;
				};
			};
			class Light_2: Light_1
			{
				position="Light_2_pos";
				direction="Light_2_dir";
				hitpoint="Light_2";
				selection="Light_2";
			};
			// outer (fog) lamps: wider, shorter
			class Light_3: Light_1
			{
				intensity=50;
				innerAngle=50;
				position="Light_3_pos";
				direction="Light_3_dir";
				hitpoint="Light_3";
				selection="Light_3";
				flareSize=0.7;
				class Attenuation: Attenuation
				{
					hardLimitStart=25;
					hardLimitEnd=40;
				};
			};
			class Light_4: Light_3
			{
				position="Light_4_pos";
				direction="Light_4_dir";
				hitpoint="Light_4";
				selection="Light_4";
			};
			// reverse lights: Memory points in the bone reverse_light (hidden by the gear animation unless reversing)
			class Reverse_1: Light_1
			{
				intensity=4;
				innerAngle=60;
				outerAngle=150;
				coneFadeCoef=4;
				position="reverse_light_1_pos";
				direction="reverse_light_1_dir";
				hitpoint="reverse_light_hit";
				selection="reverse_light";
				flareSize=0.3;
				flareMaxDistance=60;
				class Attenuation: Attenuation
				{
					hardLimitStart=6;
					hardLimitEnd=12;
				};
			};
			class Reverse_2: Reverse_1
			{
				position="reverse_light_2_pos";
				direction="reverse_light_2_dir";
			};
		};
		class HitPoints: HitPoints
		{
			class HitLFWheel
			{
				radius=0.2; armor=-150; minimalHit=-0.0133333; explosionShielding=4; passThrough=0;
				name="wheel_1_1_steering"; visual="wheel_1_1_hide"; material=-1; armorComponent="wheel_1_1_hide";
			};
			// the parent (LSV_02) calls the rear wheels HitLF2Wheel / HitRF2Wheel: HitLBWheel / HitRBWheel here made a second
			// hit point on each rear wheel (BIKI check 2026-12-09)
			class HitLF2Wheel: HitLFWheel { name="wheel_1_2_steering"; visual="wheel_1_2_hide"; armorComponent="wheel_1_2_hide"; };
			class HitRFWheel: HitLFWheel { name="wheel_2_1_steering"; visual="wheel_2_1_hide"; armorComponent="wheel_2_1_hide"; };
			class HitRF2Wheel: HitLFWheel { name="wheel_2_2_steering"; visual="wheel_2_2_hide"; armorComponent="wheel_2_2_hide"; };
			class HitFuel
			{
				radius=0.25; armor=0.25; explosionShielding=1.5; name="Fuel_hitpoint"; passThrough=0.5; visual="-";
			};
			class HitHull
			{
				radius=0.25; armor=1.5; explosionShielding=0.5; minimalHit=0.1; name="Fuel_hitpoint"; passThrough=0; visual="-";
			};
			class HitEngine
			{
				radius=0.25; armor=0.80000001; explosionShielding=0.5; name="Engine_hitpoint"; passThrough=0.5; visual="-";
			};
			class HitBody
			{
				radius=0.44999999; armor=0.5; explosionShielding=1.5; name="Body_hitpoint"; passThrough=1; visual="zbytek";
			};
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_Chaborz\data\ach_chaborz_m6.rvmat",
				"ACH_Chaborz\data\ach_chaborz_m6_damage.rvmat",
				"a3\data_f\default_destruct.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\dshk.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\dshk_damage.rvmat",
				"a3\data_f\default_destruct.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\tripod_dshk.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\dshk_damage.rvmat",
				"a3\data_f\default_destruct.rvmat",
				"rhsafrf\addons\rhs_weapons\pkp_bis\data\pecheneg.rvmat",
				"rhsafrf\addons\rhs_weapons\pkp_bis\data\pecheneg.rvmat",
				"a3\data_f\default_destruct.rvmat"
			};
		};
		class AnimationSources: AnimationSources
		{
			// ACH 2026-12-09: от LSV_02, дверей у Чаборза нет
			class Unarmed_Doors_Hide
			{
				source="user";
				animPeriod=0.001;
				initPhase=0;
				displayName="";
				scope=0;
			};
			class zaslehRot
			{
				source="ammorandom";
				weapon="rhs_weap_DSHKM";
			};
			class zaslehRot_pkp
			{
				source="ammorandom";
				weapon="rhs_weap_pkt";
			};
		};
		class Turrets
		{
			// ---- DShKM on the ring; the gunner stands on the bed behind the ring and turns with it ----
			class MainTurret: NewTurret
			{
				class ViewOptics;   // from NewTurret (declared like the Car_F MainTurret in the vanilla configs)
				// own turret hit points (NewTurret's default ones look for "turret"/"gun", which this model has not):
				// HitPoints LOD *_point clouds on otocvez/otochlaven, Fire Geometry components hit_dshkm_*; absolute armour
				// (negative), after the vanilla APC_Tracked_01 turrets
				class HitPoints
				{
					class HitTurret
					{
						armor=-40; material=-1; armorComponent="hit_dshkm_turret"; name="hit_dshkm_turret_point"; visual="-";
						passThrough=0; minimalHit=0.03; explosionShielding=0.5; radius=0.15; isTurret=1;
					};
					class HitGun
					{
						armor=-40; material=-1; armorComponent="hit_dshkm_gun"; name="hit_dshkm_gun_point"; visual="-";
						passThrough=0; minimalHit=0.03; explosionShielding=0.3; radius=0.12; isGun=1;
					};
				};
				gunnerName="Пулемётчик (ДШКМ)";
				proxyIndex=1;
				primaryGunner=1;
				primaryObserver=0;
				commanding=1;
				body="mainTurret";
				gun="mainGun";
				animationSourceBody="mainTurret";
				animationSourceGun="mainGun";
				weapons[]={"rhs_weap_DSHKM"};
				magazines[]=
				{
					"rhs_mag_127x108mm_50","rhs_mag_127x108mm_50","rhs_mag_127x108mm_50","rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50","rhs_mag_127x108mm_50","rhs_mag_127x108mm_50","rhs_mag_127x108mm_50"
				};
				memoryPointGun="usti hlavne";
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				memoryPointGunnerOptics="gunnerview";
				selectionFireAnim="zasleh";
				memoryPointsGetInGunner="pos gunner";
				memoryPointsGetInGunnerDir="pos gunner dir";
				gunnerAction="ACH_Chaborz_DShKM_Gunner";
				gunnerInAction="ACH_Chaborz_DShKM_Gunner";
				gunnerLeftHandAnimName="otochlaven";
				gunnerRightHandAnimName="otochlaven";
				gunnerLeftLegAnimName="otocvez";
				gunnerRightLegAnimName="otocvez";
				forceHideGunner=0;
				inGunnerMayFire=1;
				outGunnerMayFire=1;
				viewGunnerInExternal=1;
				castGunnerShadow=1;
				ejectDeadGunner=0;
				LODTurnedIn=-1;
				LODTurnedOut=-1;
				gunnerForceOptics=0;
				gunnerOpticsModel="\A3\weapons_f\reticle\optics_empty";
				turretInfoType="RHS_RscWeaponZeroing";
				discreteDistance[]={100,200,300,400,500,600,800,1000,1200,1500};
				discreteDistanceInitIndex=2;
				minElev=-12;
				maxElev=45;
				initElev=0;
				minTurn=-360;
				maxTurn=360;
				initTurn=0;
				maxHorizontalRotSpeed=1.2;
				maxVerticalRotSpeed=1.2;
				stabilizedInAxes=0;
				soundServo[]={"A3\sounds_f\dummysound",1e-006,1};
				class ViewGunner
				{
					initAngleX=5; minAngleX=-65; maxAngleX=85;
					initAngleY=0; minAngleY=-150; maxAngleY=150;
					initFov=0.9; minFov=0.25; maxFov=1.25;
				};
				class OpticsIn
				{
					class Sight: ViewOptics
					{
						opticsDisplayName="";
						initAngleX=0; minAngleX=-30; maxAngleX=30;
						initAngleY=0; minAngleY=-100; maxAngleY=100;
						initFov=0.7; minFov=0.25; maxFov=1.1;
						visionMode[]={"Normal"};
						gunnerOpticsModel="\A3\weapons_f\reticle\optics_empty";
					};
				};
			};
			// ---- PKP on the pintle in front of the right front seat; the gunner sits (own pose, hands on the PKP) ----
			class PkpTurret: MainTurret
			{
				gunnerName="Пулемётчик (ПКП)";
				// own names: inheriting the MainTurret HitTurret/HitGun gave "Duplicate HitPoint name" (RPT, 2026-11-16)
				class HitPoints
				{
					class HitPkpTurret
					{
						armor=-25; material=-1; armorComponent="hit_pkp_turret"; name="hit_pkp_turret_point"; visual="-";
						passThrough=0; minimalHit=0.03; explosionShielding=0.5; radius=0.1; isTurret=1;
					};
					class HitPkpGun
					{
						armor=-25; material=-1; armorComponent="hit_pkp_gun"; name="hit_pkp_gun_point"; visual="-";
						passThrough=0; minimalHit=0.03; explosionShielding=0.3; radius=0.1; isGun=1;
					};
				};
				proxyIndex=2;
				primaryGunner=0;
				commanding=0;
				body="pkpTurret";
				gun="pkpGun";
				animationSourceBody="pkpTurret";
				animationSourceGun="pkpGun";
				weapons[]={"rhs_weap_pkt"};
				magazines[]={"rhs_mag_762x54mm_250","rhs_mag_762x54mm_250","rhs_mag_762x54mm_250","rhs_mag_762x54mm_250"};
				memoryPointGun="usti hlavne_pkp";
				gunBeg="usti hlavne_pkp";
				gunEnd="konec hlavne_pkp";
				memoryPointGunnerOptics="gunnerview_pkp";
				selectionFireAnim="zasleh_pkp";
				memoryPointsGetInGunner="pos codriver";
				memoryPointsGetInGunnerDir="pos codriver dir";
				gunnerAction="ACH_Chaborz_PKP_Gunner";
				gunnerInAction="ACH_Chaborz_PKP_Gunner";
				gunnerLeftHandAnimName="otochlaven_pkp";
				gunnerRightHandAnimName="otochlaven_pkp";
				gunnerLeftLegAnimName="";
				gunnerRightLegAnimName="";
				minElev=-10;
				maxElev=20;
				minTurn=-30;
				maxTurn=30;
				discreteDistance[]={100,200,300,400,500,600,700,800,900,1000};
				discreteDistanceInitIndex=2;
				class ViewGunner: ViewGunner
				{
					minAngleY=-110; maxAngleY=110;
				};
			};
			// ---- row 2: firing from vehicle, own low-seat FFV set (ACH_Chaborz_FFV_Low) ----
			class CargoTurret_01: CargoTurret
			{
				gunnerAction="ACH_Chaborz_FFV_Low";
				gunnerName="Пассажир (слева)";
				memoryPointsGetInGunner="pos cargo l";
				memoryPointsGetInGunnerDir="pos cargo l dir";
				gunnerCompartments="Compartment1";
				proxyIndex=1;
				isPersonTurret=1;
				class dynamicViewLimits {};
				class TurnIn
				{
					limitsArrayTop[]={{30,-95},{30,95}};
					limitsArrayBottom[]={{-25,-95},{-25,95}};
				};
				class TurnOut: TurnIn {};
			};
			class CargoTurret_02: CargoTurret_01
			{
				gunnerName="Пассажир (справа)";
				memoryPointsGetInGunner="pos cargo r";
				memoryPointsGetInGunnerDir="pos cargo r dir";
				proxyIndex=2;
			};
		};
	};
	class ACH_Chaborz_M6_DShKM: ACH_Chaborz_M6_base
	{
		_generalMacro="ACH_Chaborz_M6_DShKM";
		scope=2;
		scopeCurator=2;
		displayName="Чаборз М-6 (ДШКМ)";
		editorPreview="\ACH_Chaborz\ui\ach_chaborz_m6_dshkm_preview.jpg";
		side=0;
		faction="rhs_faction_vdv";
		vehicleClass="rhs_vehclass_car";
		editorSubcategory="rhs_EdSubcat_car";
		crew="rhs_vdv_rifleman";
		typicalCargo[]={"rhs_vdv_rifleman"};
	};
	// ---- unarmed (2026-11-16): ring and dash bracket stay (frame of the source), no DShKM / PKP / pintle ----
	//   crew: driver + 4 FFV: row 2 x2 (low seats), front right (low seat), one standing in the ring (vanilla Qilin pose)
	class ACH_Chaborz_M6: ACH_Chaborz_M6_base
	{
		_generalMacro="ACH_Chaborz_M6";
		scope=2;
		scopeCurator=2;
		displayName="Чаборз М-6";
		model="\ACH_Chaborz\ACH_Chaborz_M6.p3d";
		editorPreview="\ACH_Chaborz\ui\ach_chaborz_m6_preview.jpg";
		side=0;
		faction="rhs_faction_vdv";
		vehicleClass="rhs_vehclass_car";
		editorSubcategory="rhs_EdSubcat_car";
		crew="rhs_vdv_rifleman";
		typicalCargo[]={"rhs_vdv_rifleman"};
		class Turrets   // no inheritance: none of the armed variant's turrets
		{
			class CargoTurret_01: CargoTurret
			{
				gunnerAction="ACH_Chaborz_FFV_Low";
				gunnerName="Пассажир (сзади слева)";
				memoryPointsGetInGunner="pos cargo l";
				memoryPointsGetInGunnerDir="pos cargo l dir";
				gunnerCompartments="Compartment1";
				proxyIndex=1;
				isPersonTurret=1;
				class dynamicViewLimits {};
				class TurnIn
				{
					limitsArrayTop[]={{30,-95},{30,95}};
					limitsArrayBottom[]={{-25,-95},{-25,95}};
				};
				class TurnOut: TurnIn {};
			};
			class CargoTurret_02: CargoTurret_01
			{
				gunnerName="Пассажир (сзади справа)";
				memoryPointsGetInGunner="pos cargo r";
				memoryPointsGetInGunnerDir="pos cargo r dir";
				proxyIndex=2;
			};
			class CargoTurret_03: CargoTurret_01
			{
				gunnerName="Пассажир (спереди)";
				memoryPointsGetInGunner="pos codriver";
				memoryPointsGetInGunnerDir="pos codriver dir";
				proxyIndex=3;
			};
			// standing in the ring like the Qilin's CargoTurret_06
			class CargoTurret_04: CargoTurret_01
			{
				gunnerAction="vehicle_passenger_stand_2";
				gunnerName="Пассажир (в кольце)";
				memoryPointsGetInGunner="pos gunner";
				memoryPointsGetInGunnerDir="pos gunner dir";
				proxyIndex=4;
				allowLauncherIn=1;
				allowLauncherOut=1;
				class TurnIn
				{
					limitsArrayTop[]={{45,-95},{45,95}};
					limitsArrayBottom[]={{-30,-95},{-20,-30},{-20,30},{-30,95}};
				};
				class TurnOut: TurnIn {};
			};
		};
	};
};
