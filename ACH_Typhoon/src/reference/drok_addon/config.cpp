// ACH_2S41_Drok — 2S41 "Drok" 82 mm self-propelled mortar on the KamAZ-4386 Typhoon-VDV.
// Body model, sounds, physics and textures: MMM_RU_TyphoonVDV (Makarov Ivan Andreyavich), used with the author's
// permission. Turret, mortar, open rear platform and this config: ACH.
class CfgPatches
{
	class ACH_2S41_Drok
	{
		name="ACH 2S41 Drok";
		author="ACH";
		units[]={"ACH_2S41_Drok"};
		weapons[]={};
		requiredVersion=2.18;
		requiredAddons[]=
		{
			"MMM_RU_TyphoonVDV",
			"rhs_c_heavyweapons"
		};
	};
};

class CfgVehicles
{
	// --- declarations, exactly as in MMM_RU_TyphoonVDV ---
	class LandVehicle;
	class Car: LandVehicle
	{
		class NewTurret;
	};
	class Car_F: Car
	{
		class AnimationSources;
		class Turrets
		{
			class MainTurret: NewTurret
			{
				class Components;
				class ViewGunner;
			};
		};
		class HitPoints
		{
			class HitLFWheel;
			class HitLF2Wheel;
			class HitRFWheel;
			class HitRF2Wheel;
			class HitGlass1;
			class HitGlass2;
			class HitGlass3;
			class HitGlass4;
			class HitGlass5;
			class HitGlass6;
		};
		class ViewCargo;
	};
	class MRAP_01_base_F: Car_F
	{
		class Components;
	};
	class MRAP_01_gmg_base_F: MRAP_01_base_F
	{
		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
				class ViewOptics;
				class ViewGunner;
				class HitPoints;
				class MFD;
			};
		};
		class EventHandlers;
	};
	class MMM_KamAZ4386_BM30D_base: MRAP_01_gmg_base_F
	{
		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
			};
		};
	};

	// --- 2S41 Drok ---
	class ACH_2S41_Drok_base: MMM_KamAZ4386_BM30D_base
	{
		_generalMacro="ACH_2S41_Drok_base";
		author="ACH / Makarov Ivan Andreyavich (MMM_RU_TyphoonVDV)";
		scope=1;
		scopeCurator=0;
		displayName="2S41 Drok";
		TextSingular="82 mm SP mortar";
		TextPlural="82 mm SP mortars";
		model="\ACH_2S41_Drok\ACH_2S41_Drok.p3d";
		editorPreview="\ACH_2S41_Drok\data\ui\ach_2s41_drok_preview.jpg";
		vehicleClass="rhs_vehclass_artillery";
		editorSubcategory="rhs_EdSubcat_artillery";
		class Library
		{
			libTextDesc="2S41 Drok: 82 mm self-propelled mortar on the KamAZ-4386 Typhoon-VDV airborne armoured vehicle. Remote-controlled turret with an automatic-loading 82 mm mortar and 902A smoke grenade launchers; crew compartment for the crew and ammunition, open rear platform.";
		};

		// artillery computer (vanilla) + ACE artillery tables / gun laying / corrections
		artilleryScanner=1;
		ace_artillerytables_showRangetable=1;
		ace_artillerytables_showGunLaying=1;
		ace_artillerytables_applyCorrections=1;

		hiddenSelections[]=
		{
			"camo1",
			"camo2",
			"camo3",
			"camo4"
		};
		hiddenSelectionsTextures[]=
		{
			"MMM_RU_TyphoonVDV\data\MMM_K4386_body_dirt_co.paa",
			"MMM_RU_TyphoonVDV\data\MMM_K4386_turret_dirt_co.paa",
			"ACH_2S41_Drok\data\ach_2s41_turret_dirt_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_bed_dirt_co.paa"
		};
		class textureSources
		{
			class Green
			{
				displayName="Green";
				author="ACH / Makarov Ivan Andreyavich";
				textures[]=
				{
					"MMM_RU_TyphoonVDV\data\MMM_K4386_body_co.paa",
					"MMM_RU_TyphoonVDV\data\MMM_K4386_turret_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_turret_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_bed_co.paa"
				};
				factions[]={};
			};
			class Green_Dirt: Green
			{
				displayName="Green (Dirty)";
				textures[]=
				{
					"MMM_RU_TyphoonVDV\data\MMM_K4386_body_dirt_co.paa",
					"MMM_RU_TyphoonVDV\data\MMM_K4386_turret_dirt_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_turret_dirt_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_bed_dirt_co.paa"
				};
			};
			class Tan: Green
			{
				displayName="Tan";
				textures[]=
				{
					"MMM_RU_TyphoonVDV\data\MMM_K4386_body_tan_co.paa",
					"MMM_RU_TyphoonVDV\data\MMM_K4386_turret_tan_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_turret_tan_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_bed_tan_co.paa"
				};
			};
			class Tan_Dirt: Green
			{
				displayName="Tan (Dirty)";
				textures[]=
				{
					"MMM_RU_TyphoonVDV\data\MMM_K4386_body_tan_dirt_co.paa",
					"MMM_RU_TyphoonVDV\data\MMM_K4386_turret_tan_dirt_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_turret_tan_dirt_co.paa",
					"ACH_2S41_Drok\data\ach_2s41_bed_tan_dirt_co.paa"
				};
			};
		};
		textureList[]=
		{
			"Green_Dirt",1,
			"Green",1,
			"Tan_Dirt",0,
			"Tan",0
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"MMM_RU_TyphoonVDV\data\mmm_kamaz_glass.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"MMM_RU_TyphoonVDV\data\MMM_K4386_body.rvmat",
				"MMM_RU_TyphoonVDV\data\MMM_K4386_body_damage.rvmat",
				"MMM_RU_TyphoonVDV\data\MMM_K4386_body_destroy.rvmat",
				"MMM_RU_TyphoonVDV\data\MMM_K4386_turret.rvmat",
				"MMM_RU_TyphoonVDV\data\MMM_K4386_turret_damage.rvmat",
				"MMM_RU_TyphoonVDV\data\MMM_K4386_turret_destroy.rvmat",
				"ACH_2S41_Drok\data\ach_2s41_turret.rvmat",
				"ACH_2S41_Drok\data\ach_2s41_turret_damage.rvmat",
				"ACH_2S41_Drok\data\ach_2s41_turret_destroy.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default_destruct.rvmat"
			};
		};

		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
				gunnerName="Mortar operator";
				// 82 mm mortar (RHS 2B14 ballistics) + 902A smoke launchers
				weapons[]=
				{
					"rhs_weap_2b14",
					"rhs_weap_902a"
				};
				magazines[]=
				{
					"rhs_mag_3vo18_10",
					"rhs_mag_3vo18_10",
					"rhs_mag_3vo18_10",
					"rhs_mag_d832du_10",
					"rhs_mag_3vs25m_10",
					"rhs_mag_3d17_6"
				};
				memoryPointGun="usti hlavne";
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				memoryPointGunnerOptics="gunnerview";
				selectionFireAnim="";
				turretInfoType="RscWeaponRangeArtilleryAuto";
				discreteDistance[]={};
				discreteDistanceInitIndex=0;
				minElev=0;
				maxElev=85;
				initElev=15;
				maxHorizontalRotSpeed=0.6;
				maxVerticalRotSpeed=0.3;
				stabilizedInAxes=0;
				// own optics block (no inheritance): the BM-30-D "AUTOTRACK" mode is left out
				class OpticsIn
				{
					class Wide: ViewOptics
					{
						opticsDisplayName="WIDE";
						initAngleX=0;
						minAngleX=-30;
						maxAngleX=30;
						initAngleY=0;
						minAngleY=-100;
						maxAngleY=100;
						initFov=0.233333;
						minFov=0.233333;
						maxFov=0.233333;
						visionMode[]=
						{
							"Normal",
							"Ti"
						};
						thermalMode[]={0,1};
						gunnerOpticsModel="\rhsafrf\addons\rhs_optics\vehicles\rhs_thermalscreen_empty.p3d";
					};
					class Medium: Wide
					{
						opticsDisplayName="MEDIUM";
						initFov=0.0583333;
						minFov=0.0583333;
						maxFov=0.0583333;
					};
					class Narrow: Medium
					{
						opticsDisplayName="NARROW";
						initFov=0.0291667;
						minFov=0.0291667;
						maxFov=0.0291667;
					};
				};
			};
		};
	};

	class ACH_2S41_Drok: ACH_2S41_Drok_base
	{
		_generalMacro="ACH_2S41_Drok";
		scope=2;
		scopeCurator=2;
		side=0;
		faction="rhs_faction_vdv";
		crew="rhs_vdv_driver_armored";
		typicalCargo[]=
		{
			"rhs_vdv_driver_armored"
		};
		editorSubcategory="rhs_EdSubcat_artillery";
	};
};
