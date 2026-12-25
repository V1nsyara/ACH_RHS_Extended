// ACH_Typhoon - KamAZ-4386 "Typhoon-VDV" family (one PBO, depends on RHS only).
//   ACH_Typhoon_K4386        unarmed          (from MMM_RU_TyphoonVDV, rebuilt with the author's permission)
//   ACH_Typhoon_K4386_BM30D  BM-30-D module   (from MMM_RU_TyphoonVDV)
//   ACH_Typhoon_2S41         2S41 "Drok" 82 mm SP mortar (ACH)
//   ACH_Typhoon_K53949       KamAZ-53949 "Typhoon-K" 4x4, unarmed (ACH, new model)
//   ACH_Typhoon_U63095(_B/_I) Ural-63095 "Typhoon-U" (ural63095.pbo by lemfy, author's permission 2026-11-16)
// Merged once by src/tools/build_config.js; edit this file by hand from now on.
class CfgPatches
{
	class ACH_Typhoon
	{
		name="ACH Typhoon";
		author="ACH";
		units[]=
		{
			"ACH_Typhoon_K4386_base",
			"ACH_Typhoon_K4386",
			"ACH_Typhoon_K4386_DShKM_base",
			"ACH_Typhoon_K4386_DShKM",
			"ACH_Typhoon_K4386_BM30D_base",
			"ACH_Typhoon_K4386_BM30D",
			"ACH_Typhoon_2S41_base",
			"ACH_Typhoon_2S41",
			"ACH_Typhoon_K53949_base",
			"ACH_Typhoon_K53949",
			"ACH_Typhoon_U63095_base",
			"ACH_Typhoon_U63095",
			"ACH_Typhoon_U63095_B",
			"ACH_Typhoon_U63095_I"
		};
		weapons[]=
		{
			"ACH_Typhoon_weap_902v"
		};
		requiredVersion=2.18;
		requiredAddons[]=
		{
			"rhs_main",
			"rhs_tigr",
			"rhs_optics",
			"rhs_vehiclesounds",
			"rhs_c_cars",
			"rhs_c_bmp3",
			"rhs_c_weapons",
			"rhs_c_heavyweapons",
			"A3_Soft_F_Beta"
		};
	};
};
class RscText;
class RscControlsGroup;
class RscOpticsValue;
class RscPicture;
class RscEdit;
class RscInGameUI
{
	class RscUnitInfo;
	class ACH_Typhoon_RscWeaponBM30D: RscUnitInfo
	{
		idd=300;
		onLoad="['onLoad',_this,'RscUnitInfo','IGUI'] call (uinamespace getvariable 'BIS_fnc_initDisplay'); _this call ACH_Typhoon_fnc_sight_BM30D";
		controls[]=
		{
			"CA_OpticsZoom",
			"CA_IGUI_elements_group"
		};
		class CA_OpticsZoom: RscText
		{
			idc=180;
			style=1;
			colorText[]={0.70599997,0.074500002,0.0196,1};
			sizeEx="0.038*SafezoneH";
			shadow=0;
			font="EtelkaMonospacePro";
			text=4.5;
			x="43.85 *   (0.01875 * SafezoneH)";
			y="19.6 *   (0.025 * SafezoneH)";
			w="0*   (0.01875 * SafezoneH)";
			h="0 *   (0.025 * SafezoneH)";
		};
		class CA_IGUI_elements_group: RscControlsGroup
		{
			x="0 *   (0.01875 * SafezoneH) +   (SafezoneX + ((SafezoneW - SafezoneH) / 2))";
			y="0 *   (0.025 * SafezoneH) +   (SafezoneY)";
			w="53.5 *   (0.01875 * SafezoneH)";
			h="40 *   (0.025 * SafezoneH)";
			idc=170;
			class VScrollbar
			{
				autoScrollSpeed=-1;
				autoScrollDelay=5;
				autoScrollRewind=0;
				color[]={1,1,1,0};
				width=0.001;
			};
			class HScrollbar
			{
				color[]={1,1,1,0};
				height=0.001;
			};
			class Controls
			{
				class CA_Distance: RscOpticsValue
				{
					idc=151;
					style=1;
					shadow=0;
					colorBackground[]={0,0,0,0};
					colorText[]={1,1,1,1};
					font="PuristaLight";
					sizeEx="0.018*SafezoneH";
					x="28.14 *   (0.01875 * Safezoneh)";
					y="30.14 *   (0.025 * SafezoneH)";
					w="0";
					h="0";
				};
				class CA_OpticsMode: CA_OpticsZoom
				{
					idc=154;
				};
				class RHS_Sight: RscPicture
				{
					idc=1;
					style="0x30 + 0x800";
					sizeEx="0.038*SafezoneH";
					colorText[]={1,1,1,1};
					shadow=0;
					font="PuristaMedium";
					text="rhsafrf\addons\rhs_optics\vehicles\data\rhs_essa_narrow.paa";
					x="9.15 *   (0.01875 * Safezoneh)";
					y="4.5 *   (0.025 * SafezoneH)";
					w="35 *   (0.01875 * SafezoneH)";
					h="35 *   (0.025 * SafezoneH)";
				};
				class RHS_SSU_ReadyText: RscEdit
				{
					idc=6;
					sizeEx="0.018*SafezoneH";
					colorBackground[]={0,0,0,1};
					colorText[]={1,1,1,1};
					colorSelection[]={0,0,0,1};
					font="PuristaMedium";
					text="ССУ ВКЛ";
					style=2;
					shadow=0;
					type="VSoft";
					x="12.14 *   (0.01875 * SafezoneH)";
					y="30.14 *   (0.025 * SafezoneH)";
					w="2.7 *   (0.01875 * SafezoneH)";
					h="1.0 *   (0.025 * SafezoneH)";
				};
				class RHS_ModeText: RHS_SSU_ReadyText
				{
					idc=5;
					x="35.14 *   (0.01875 * SafezoneH)";
					w="1.6 *   (0.01875 * SafezoneH)";
					text="ОСН";
				};
				class RHS_AutoTrackerText: RHS_SSU_ReadyText
				{
					idc=21;
					x="35.14 *   (0.01875 * SafezoneH)";
					y="11.84 *   (0.025 *    SafezoneH)";
					w="1.6 *   (0.01875 * SafezoneH)";
					text="АСЦ";
				};
				class RHS_AutoTrackerMode: RHS_AutoTrackerText
				{
					idc=22;
					y="13.14 *   (0.025 * SafezoneH)";
					text="ВЫКЛ";
				};
				class RHS_Gun_ReadyText: RHS_ModeText
				{
					idc=2;
					x="16.14 *   (0.01875 * SafezoneH)";
					text="ГОТ";
				};
				class RHS_Ammo: CA_Distance
				{
					idc=3;
					text="Б";
					font="PuristaMedium";
					x="21.14 *   (0.01875 * Safezoneh)";
					y="30.14 *   (0.025 * SafezoneH)";
					w="1.2 *   (0.01875 * SafezoneH)";
					h="1.0 *   (0.025 * SafezoneH)";
				};
				class RHS_Distance: CA_Distance
				{
					idc=4;
					text="----";
					font="PuristaMedium";
					w="3.5 *   (0.01875 * SafezoneH)";
					h="1 *   (0.025 * SafezoneH)";
				};
			};
		};
	};
};
// Gunner pose of the K4386 DShKM (v9, 2026-11-15): upper body of the RHS DShKM gunner (hands on the spade grips),
// legs rebuilt upright with the feet side by side on the turret platform (src/tools/anim/mkpose.js, binarized BMTR v5).
class CfgMovesBasic
{
	class ManActions
	{
		ACH_Typhoon_DShKM_Gunner="ACH_Typhoon_DShKM_Gunner";
	};
};
class CfgMovesMaleSdr: CfgMovesBasic
{
	class States
	{
		class RHS_DShKM_Gunner;
		class ACH_Typhoon_DShKM_Gunner: RHS_DShKM_Gunner
		{
			file="\ACH_Typhoon\anim\ACH_Typhoon_DShKM_Gunner.rtm";
		};
	};
};
class CfgFunctions
{
	class ACH_Typhoon
	{
		tag="ACH_Typhoon";
		class functions
		{
			class sight_BM30D
			{
				file="ACH_Typhoon\functions\fn_sight_BM30D.sqf";
				description="FCS Catherine for BMD4 & BMP3M";
			};
			// 2026-11-17: 902V "Tucha" of the KamAZ-53949 (driver's weapon, no turret)
			class smokeShell
			{
				file="ACH_Typhoon\functions\fn_smokeShell.sqf";
				description="902V: one 3D17 shell from Memory smoke<i> / smoke<i>_dir";
			};
			class smokeFired
			{
				file="ACH_Typhoon\functions\fn_smokeFired.sqf";
				description="902V: fired handler of ACH_Typhoon_ammo_3d17";
			};
			class smokeSalvo
			{
				file="ACH_Typhoon\functions\fn_smokeSalvo.sqf";
				description="902V: full salvo from the user action (driver or commander)";
			};
		};
	};
};
// 2026-11-17: 902V "Tucha" smoke launchers of the KamAZ-53949. RHS 3D17 shells, but an own fired handler:
// RHS_fnc_effectFiredSmokeLauncher creates the shell only where turret [0] is local, and the K-53949 has no turrets.
class CfgAmmo
{
	class rhs_ammo_3d17;
	class ACH_Typhoon_ammo_3d17: rhs_ammo_3d17
	{
		class EventHandlers
		{
			class RHS_CM
			{
				fired="_this call ACH_Typhoon_fnc_smokeFired";
			};
		};
	};
};
class CfgMagazines
{
	class rhs_mag_3d17_6;
	class ACH_Typhoon_mag_902v: rhs_mag_3d17_6
	{
		ammo="ACH_Typhoon_ammo_3d17";
		count=6;
		displayName="3Д17 (902В)";
		displayNameShort="3Д17";
	};
};
class CfgWeapons
{
	class rhs_weap_902a;
	class ACH_Typhoon_weap_902v: rhs_weap_902a
	{
		displayName="902В «Туча»";
		magazines[]={"ACH_Typhoon_mag_902v"};
	};
};
class CfgVehicles
{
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
	// Ural-63095 base (as declared by the original ural63095 config)
	class Truck_F: Car_F
	{
		class ViewPilot;
		class HitPoints: HitPoints
		{
			class HitHull;
			class HitEngine;
			class HitFuel;
			class HitLFWheel;
			class HitLMWheel;
			class HitLF2Wheel;
			class HitRFWheel;
			class HitRMWheel;
			class HitRF2Wheel;
		};
		class AnimationSources;
	};
	class ACH_Typhoon_K4386_BM30D_base: MRAP_01_gmg_base_F
	{
		_generalMacro="ACH_Typhoon_K4386_BM30D_base";
		author="ACH";
		editorPreview="\ACH_Typhoon\ui\ACH_Typhoon_K4386_BM30D_preview.jpg";
		category="Car";
		scope=1;
		scopeCurator=0;
		insideSoundCoef=0.40000001;
		// ACH 2026-11-22: lamps are children of HitBody for ACE repair. Every reflector is its own hitpoint entry
		// (L/P svetlo and reverse_light_hit come twice) and each broken one cost up to 2 full-repair steps;
		// now they add at most 1 step and the full repair's setDamage 0 fixes them. Field repair: "repair body".
		ace_repair_hitpointGroups[]=
		{
			{"HitBody", {"#l svetlo", "#p svetlo", "#reverse_light_hit", "#cabin_light", "#cargo_light_1"}}
		};
		slingLoadCargoMemoryPoints[]=
		{
			"SlingLoadCargo1",
			"SlingLoadCargo2",
			"SlingLoadCargo3",
			"SlingLoadCargo4"
		};
		canfloat=0;
		castDriverShadow=1;
		headAimDown=10;
		class ViewOptics
		{
			initFov=0.69999999;
			minFov=0.41999999;
			maxFov=0.85000002;
			initAngleX=0;
			minAngleX=-30;
			maxAngleX=30;
			initAngleY=0;
			minAngleY=-100;
			maxAngleY=100;
			minMoveX=0;
			maxMoveX=0;
			minMoveY=0;
			maxMoveY=0;
			minMoveZ=0;
			maxMoveZ=0;
			speedZoomMaxSpeed=1e+010;
			speedZoomMaxFOV=0;
		};
		class ViewPilot
		{
			initAngleX=-5;
			initAngleY=0;
			initFov=0.89999998;
			minFov=0.25;
			maxFov=1.25;
			minAngleX=-65;
			maxAngleX=85;
			minAngleY=-150;
			maxAngleY=150;
			minMoveX=-0.2;
			maxMoveX=0.2;
			minMoveY=-0.1;
			maxMoveY=0.1;
			minMoveZ=-0.1;
			maxMoveZ=0.2;
		};
		class Library
		{
			libTextDesc="The KamAZ-4386, also known as Taifun K-4386, or Taifun VDV is a Russian mine protected vehicle. This is a smaller 3-door version of the KamAZ-53949. Some automotive parts are interchangeable. It was designed for airborne units. Development began in 2015. The main goal was to provide troops with light and fast armored vehicle, capable of air-droppable insertion. First prototype was ready for testing in 2015 or 2016. This vehicle was first publicly revealed in 2017. Production contract was signed in 2018. Production commenced in 2020 and it is in limited service with the Russian military.";
		};
		faction="";
		crew="";
		tf_hasLRradio_api=1;
		driverRightLegAnimName="pedalR";
		driverLeftLegAnimName="pedalL";
		normalSpeedForwardCoef=0.89999998;
		slowSpeedForwardCoef=0.44999999;
		turnCoef=3;
		terrainCoef=0.5;
		waterSpeedFactor=0.40000001;
		simulation="carx";
		dampersBumpCoef=6;
		precision=9;
		brakeDistance=6;
		acceleration=15;
		fireResistance=5;
		maxSpeed=105;
		fuelCapacity=26;
		RHS_fuelCapacity=192;
		wheelCircumference=3.924;
		brakeIdleSpeed=1.78;
		maxFordingDepth=1.5;
		waterResistance=1;
		waterLeakiness=10;
		class complexGearbox
		{
			GearboxRatios[]=
			{
				"R1",
				-4.9349999,
				"N",
				0,
				"D1",
				5.7140002,
				"D2",
				3.0829999,
				"D3",
				1.939,
				"D4",
				1.228,
				"D5",
				1
			};
			TransmissionRatios[]=
			{
				"High",
				3.835
			};
			gearBoxMode="auto";
			moveOffGear=1;
			driveString="D";
			neutralString="N";
			reverseString="R";
		};
		changeGearMinEffectivity[]={0.94999999,0,0.94999999,0.94999999,0.94999999,0.94999999,0.94999999};
		switchTime=0.31;
		latency=1;
		differentialType="all_limited";
		frontRearSplit=0.5;
		frontBias=1.3;
		rearBias=1.3;
		centreBias=1.3;
		clutchStrength=20;
		transmissionLosses=9;
		dampingRateFullThrottle=0.079999998;
		dampingRateZeroThrottleClutchEngaged=1.35;
		dampingRateZeroThrottleClutchDisengaged=0.34999999;
		torqueCurve[]=
		{
			{0.25925899,0.32653099},
			{0.37037,0.65306097},
			{0.444444,0.92925203},
			{0.51851898,1},
			{0.62963003,1},
			{0.74074101,0.963265},
			{0.851852,0.884354},
			{1.18519,0}
		};
		enginePower=200;
		peakTorque=1470;
		maxOmega=282.73999;
		minOmega=60;
		idleRpm=700;
		redRPM=2700;
		engineLosses=11;
		thrustDelay=0.1;
		engineBrakeCoef=0.30000001;
		antiRollbarForceCoef=12;
		antiRollbarForceLimit=10;
		antiRollbarSpeedMin=20;
		antiRollbarSpeedMax=50;
		class Wheels
		{
			class LF
			{
				boneName="wheel_1_1_damper";
				center="wheel_1_1_axis";
				boundary="wheel_1_1_bound";
				suspForceAppPointOffset="wheel_1_1_axis";
				tireForceAppPointOffset="wheel_1_1_axis";
				side="left";
				suspTravelDirection[]={-0.125,-1,0};
				width=0.31999999;
				steering=1;
				mass=60;
				MOI=10;
				dampingRate=3.0999999;
				dampingRateDamaged=1;
				dampingRateDestroyed=1000;
				maxBrakeTorque=12000;
				maxHandBrakeTorque=0;
				maxCompression=0.13;
				maxDroop=0.11;
				sprungMass=-1;
				springStrength=135000;
				springDamperRate=12471;
				longitudinalStiffnessPerUnitGravity=4800;
				latStiffX=2.5;
				latStiffY=18;
				frictionVsSlipGraph[]=
				{
					{0.17,0.94999999},
					{0.40000001,0.85000002},
					{1,0.75}
				};
			};
			class LR: LF
			{
				boneName="wheel_1_2_damper";
				center="wheel_1_2_axis";
				boundary="wheel_1_2_bound";
				suspForceAppPointOffset="wheel_1_2_axis";
				tireForceAppPointOffset="wheel_1_2_axis";
				steering=0;
				maxHandBrakeTorque=20000;
			};
			class RF: LF
			{
				boneName="wheel_2_1_damper";
				center="wheel_2_1_axis";
				boundary="wheel_2_1_bound";
				suspForceAppPointOffset="wheel_2_1_axis";
				tireForceAppPointOffset="wheel_2_1_axis";
				side="right";
				suspTravelDirection[]={0.125,-1,0};
				steering=1;
			};
			class RR: RF
			{
				boneName="wheel_2_2_damper";
				center="wheel_2_2_axis";
				boundary="wheel_2_2_bound";
				suspForceAppPointOffset="wheel_2_2_axis";
				tireForceAppPointOffset="wheel_2_2_axis";
				steering=0;
				maxHandBrakeTorque=20000;
			};
		};
		class Sounds
		{
			class Idle_ext
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\rhs_tigr_idle_ext",
					0.698107,
					1,
					250
				};
				frequency="0.75 + ((rpm/ 2700) factor[(610/ 2700),(2700/ 2700)])*0.95";
				volume="engineOn*camPos*(((rpm/ 2700) factor[(10/ 2700),(50/ 2700)]) * ((rpm/ 2700) factor[(800/ 2700),(600/ 2700)]))*1.0";
			};
			class Engine
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\rhs_tigr_idle_ext",
					"db-7",
					1,
					350
				};
				frequency="0.75 + ((rpm/ 2700) factor[(610/ 2700),(2700/ 2700)])*0.95";
				volume="engineOn*camPos*(((rpm/ 2700) factor[(620/ 2700),(820/ 2700)]) * ((rpm/ 2700) factor[(2700/ 2700),(2700/ 2700)]))*1.0";
			};
			class EngineThrust
			{
				sound[]=
				{
					"A3\Sounds_F\vehicles\soft\MRAP_01\MRAP_01_ext_exhaust_low1",
					0.5,
					1,
					250
				};
				frequency="0.65 + ((rpm/ 2700) factor[(610/ 2700),(6400/ 2700)])*0.75";
				volume="engineOn*camPos*(0.4+(0.6*(thrust factor[0.4,1])))*(((rpm/ 2700) factor[(620/ 2700),(820/ 2700)]) * ((rpm/ 2700) factor[(2700/ 2700),(2700/ 2700)]))*1.0";
			};
			class GearboxWhine_Ext
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\rhs_axle_whine_ext",
					0.34999999,
					1,
					250
				};
				frequency="0.85 + ((rpm/ 2700) factor[(610/ 2700),(2700/ 2700)])*0.95";
				volume="engineOn*camPos*(((rpm/ 2700) factor[(700/ 2700),(850/ 2700)]) * ((rpm/ 2700) factor[(2700/ 2700),(2700/ 2700)]))*1.0";
			};
			class Turbo_Ext
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\turbo_ext",
					0.2,
					1,
					50
				};
				frequency="0.85 + ((rpm/ 2700) factor[(610/ 2700),(2700/ 2700)])*0.95";
				volume="engineOn*camPos*(((rpm/ 2700) factor[(620/  2700),(820/ 2700)]) * ((rpm/  2700) factor[(2700/ 2700),(2700/  2700)]))*2.0";
			};
			class Idle_int
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\rhs_tigr_idle_int",
					0.60000002,
					1
				};
				frequency="0.75 + ((rpm/  2700) factor[(610/  2700),(2700/  2700)])*0.95";
				volume="engineOn*(1-camPos)*(((rpm/ 2700) factor[(10/ 2700),(50/  2700)]) * ((rpm/  2700) factor[(800/  2700),(600/ 2700)]))*1.0";
			};
			class Engine_int
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\rhs_tigr_idle_int",
					0.60000002,
					1
				};
				frequency="0.75 + ((rpm/  2700) factor[(610/  2700),(2700/  2700)])*0.95";
				volume="engineOn*(1-camPos)*(((rpm/ 2700) factor[(620/  2700),(820/ 2700)]) * ((rpm/  2700) factor[(2700/ 2700),(2700/  2700)]))*1.0";
			};
			class EngineThrust_int
			{
				sound[]=
				{
					"A3\Sounds_F\vehicles\soft\MRAP_01\MRAP_01_int_exhaust_low1",
					0.40000001,
					1
				};
				frequency="0.85 + ((rpm/ 2700) factor[(610/ 2700),(2700/ 2700)])*0.75";
				volume="engineOn*(1-camPos)*(0.4+(0.6*(thrust factor[0.4,1])))*(((rpm/  2700) factor[(620/  2700),(820/ 2700)]) * ((rpm/  2700) factor[(2700/ 2700),(2700/  2700)]))*1.0";
			};
			class GearboxWhine_Int
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\rhs_axle_whine_int",
					0.2,
					1
				};
				frequency="0.85 + ((rpm/  2700) factor[(610/  2700),(2700/  2700)])*0.95";
				volume="engineOn*(1-camPos)*(((rpm/ 2700) factor[(700/  2700),(850/ 2700)]) * ((rpm/  2700) factor[(2700/ 2700),(2700/  2700)]))*1.0";
			};
			class Turbo_Int
			{
				sound[]=
				{
					"rhsafrf\addons\rhs_vehiclesounds\sounds\soft\Tigr\turbo_ext",
					0.15000001,
					1
				};
				frequency="0.85 + ((rpm/  2700) factor[(610/  2700),(2700/  2700)])*0.75";
				volume="engineOn*(1-camPos)*(0.4+(0.6*(thrust factor[0.1,1])))*(((rpm/  2700) factor[(620/  2700),(820/ 2700)]) * ((rpm/  2700) factor[(2700/ 2700),(2700/  2700)]))*1.0";
			};
		};
		armor=200;
		armorStructural=5;
		armorGlass=0.89999998;
		armorWheels=4.9000001;
		minTotalDamageThreshold=0.2;
		damageResistance=0.00562;
		secondaryExplosion=-1;
		fuelExplosionPower=0.1;
		class TransportMagazines
		{
		};
		class TransportWeapons
		{
		};
		class TransportItems
		{
		};
		hiddenSelections[]=
		{
			"camo1",
			"camo2"
		};
		hiddenSelectionsTextures[]=
		{
			"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
			"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa"
		};
		class textureSources
		{
			class Green
			{
				displayName="Green";
				author="ACH";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_co.paa"
				};
				factions[]={};
			};
			class Green_Dirt: Green
			{
				displayName="Green (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa"
				};
			};
			class Tan: Green
			{
				displayName="Tan";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_co.paa"
				};
			};
			class Tan_Dirt: Green
			{
				displayName="Tan (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_dirt_co.paa"
				};
			};
			class Grey: Green
			{
				displayName="Grey";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_grey_co.paa"
				};
			};
			class Grey_Dirt: Green
			{
				displayName="Grey (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_grey_dirt_co.paa"
				};
			};
		};
		textureList[]={};
		class Attributes
		{
			class Door_LF
			{
				displayName="Open front left door";
				property="Door_LF";
				control="CheckboxNumber";
				expression="_this animateDoor ['%s',_value,true]";
				defaultValue="0";
			};
			class Door_RF: Door_LF
			{
				displayName="Open front right door";
				property="Door_RF";
			};
			class Door_Rear: Door_LF
			{
				displayName="Open rear door";
				property="Door_Rear";
			};
		};
		destrType="DestructDefault";
		displayName="КамАЗ-4386 (БМ-30-Д)";
		driverAction="rhs_tigr_driver";
		driverInAction="rhs_tigr_driver";
		// 2026-11-15: 0 - hull hits are not passed on to the crew (with 1 PKP hits on the bonnet killed the driver and
		// the gunner). The crew is hit only through its proxies in the Fire Geometry (build: tools/fire_proxies.js)
		// by a bullet that gets through the 22 mm hull (tools/fire_armor.js) or in the open hatch.
		crewVulnerable=0;
		hideProxyInCombat=0;
		enableManualFire=0;
		forceHideDriver=1;
		viewDriverInExternal=1;
		driverIsCommander=1;
		enableGPS=0;
		getInAction="GetInLow";
		getOutAction="GetOutLow";
		Icon="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_mapicon_ca.paa";
		mapSize=6;
		model="\ACH_Typhoon\ACH_Typhoon_K4386_BM30D.p3d";
		picture="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_icon_ca.paa";
		selectionBackLights="zadni svetlo";
		selectionBrakeLights="brzdove svetlo";
		selectionDashboard="light";
		side=0;
		attenuationEffectType="RHS_CarAttenuation";
		TextPlural="VDV Typhoons";
		TextSingular="VDV Typhoon";
		vehicleClass="rhs_vehclass_car";
		editorSubcategory="EdSubcat_Cars";
		weapons[]=
		{
			"TruckHorn"
		};
		magazines[]={};
		memoryPointsGetInDriver="pos driver";
		memoryPointsGetInDriverDir="pos driver dir";
		memoryPointsGetInCargo[]=
		{
			"pos codriver",
			"pos cargo"
		};
		memoryPointsGetInCargoDir[]=
		{
			"pos codriver dir",
			"pos cargo dir"
		};
		driverDoor="Door_LF";
		cargoDoors[]=
		{
			"Door_RF",
			"Door_Rear"
		};
		soundGear[]=
		{
			"",
			"db-85",
			1
		};
		class RenderTargets
		{
			class gunner_display
			{
				renderTarget="rendertarget0";
				class CameraViewGunner
				{
					pointPosition="PIP0_pos";
					pointDirection="PIP0_dir";
					renderVisionMode=0;
					renderQuality=2;
					fov=0.305731;
					turret[]={0,0};
				};
			};
			class LeftMirror1
			{
				renderTarget="rendertarget1";
				class LeftMirror1view
				{
					pointPosition="pp1";
					pointDirection="pd1";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.69999999;
				};
				BBoxes[]=
				{
					"PIP_1_TL",
					"PIP_1_TR",
					"PIP_1_BL",
					"PIP_1_BR"
				};
			};
			class RightMirror1
			{
				renderTarget="rendertarget2";
				class RightMirror1view
				{
					pointPosition="pp2";
					pointDirection="pd2";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.69999999;
				};
				BBoxes[]=
				{
					"PIP_2_TL",
					"PIP_2_TR",
					"PIP_2_BL",
					"PIP_2_BR"
				};
			};
			class LeftMirror2
			{
				renderTarget="rendertarget3";
				class LeftMirror2view
				{
					pointPosition="pp3";
					pointDirection="pd3";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.69999999;
				};
				BBoxes[]=
				{
					"PIP_3_TL",
					"PIP_3_TR",
					"PIP_3_BL",
					"PIP_3_BR"
				};
			};
			class RightMirror2
			{
				renderTarget="rendertarget4";
				class RightMirror2view
				{
					pointPosition="pp4";
					pointDirection="pd4";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.69999999;
				};
				BBoxes[]=
				{
					"PIP_4_TL",
					"PIP_4_TR",
					"PIP_4_BL",
					"PIP_4_BR"
				};
			};
			class driver_rear_display
			{
				renderTarget="rendertarget5";
				class DriverRearView
				{
					pointPosition="pp5";
					pointDirection="pd5";
					renderVisionMode=0;
					renderQuality=2;
					fov=0.69999999;
					turret[]={-1};
				};
				BBoxes[]=
				{
					"PIP_5_TL",
					"PIP_5_TR",
					"PIP_5_BL",
					"PIP_5_BR"
				};
			};
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_Typhoon\data\ACH_Typhoon_kamaz_glass.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_destroy.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_destroy.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default_destruct.rvmat"
			};
		};
		class HitPoints
		{
			class HitLFWheel
			{
				radius=0.33000001;
				visual="wheel_1_1_damage";
				armorComponent="wheel_1_1_hide";
				name="wheel_1_1_steering";
				armor=-250;
				minimalHit=-0.016000001;
				explosionShielding=4;
				passThrough=0;
			};
			class HitLBWheel: HitLFWheel
			{
				visual="wheel_1_2_hide";
				armorComponent="wheel_1_2_hide";
				name="wheel_1_2_steering";
			};
			class HitRFWheel: HitLFWheel
			{
				visual="wheel_2_1_hide";
				armorComponent="wheel_2_1_hide";
				name="wheel_2_1_steering";
			};
			class HitRBWheel: HitLFWheel
			{
				visual="wheel_2_2_hide";
				armorComponent="wheel_2_2_hide";
				name="wheel_2_2_steering";
			};
			class HitHull
			{
				armor=1;
				material=-1;
				armorComponent="hit_hull";
				name="hit_hull_point";
				visual="-";
				passThrough=0.5;
				minimalHit=0.2;
				explosionShielding=0.60000002;
				radius=0.25;
			};
			class HitBody
			{
				armor=6;
				material=-1;
				name="karoserie";
				visual="zbytek";
				passThrough=1;
				minimalHit=0.0142; // ACH: hits below 17 (12.7 mm only) ignored; was 0.01 (ACE killed the engine from PKP)
				explosionShielding=1.5;
				radius=0.44999999;
			};
			class HitFuel
			{
				armor=0.5;
				material=-1;
				armorComponent="hit_fuel";
				name="palivo";
				visual="-";
				passThrough=0.5;
				minimalHit=0.17; // ACH: hit >= 17
				explosionShielding=0.2;
				radius=0.25;
			};
			class HitEngine
			{
				armor=0.5;
				material=-1;
				armorComponent="hit_engine";
				name="motor";
				visual="-";
				passThrough=0.30000001;
				minimalHit=0.17; // ACH: hit >= 17
				explosionShielding=0.2;
				radius=0.44999999;
				class DestructionEffects
				{
					ammoExplosionEffect="";
					class RHS_Engine_Smoke
					{
						simulation="particles";
						type="SmallWreckSmoke";
						position="engine_smoke";
						intensity=0.5;
						interval=1;
						lifeTime=60;
					};
					class RHS_Engine_Smoke_small1: RHS_Engine_Smoke
					{
						type="WeaponWreckSmoke";
						position="engine_smoke2";
					};
					class RHS_Engine_Smoke_small2: RHS_Engine_Smoke_small1
					{
						position="engine_smoke3";
					};
					class RHS_Engine_Sounds: RHS_Engine_Smoke
					{
						simulation="sound";
						type="SmokeWreck1";
					};
				};
			};
			class HitGlass1
			{
				armor=1.5;
				radius=0.25;
				material=-1;
				name="glass1";
				visual="glass1";
				passThrough=0;
				explosionShielding=3;
			};
			class HitGlass2: HitGlass1
			{
				name="glass2";
				visual="glass2";
			};
			class HitGlass3: HitGlass1
			{
				name="glass3";
				visual="glass3";
			};
			class HitGlass4: HitGlass1
			{
				name="glass4";
				visual="glass4";
			};
			class HitGlass5: HitGlass1
			{
				name="glass5";
				visual="glass5";
			};
			class HitGlass6: HitGlass1
			{
				name="glass6";
				visual="glass6";
			};
			class HitMainSight
			{
				armor=-40;
				material=-1;
				minimalHit=-0.1;
				passThrough=0;
				explosionShielding=0.30000001;
				name="mainSight";
				visual="mainSight";
				armorComponent="Hit_MainSight";
				radius=0.050000001;
			};
		};
		class AnimationSources
		{
			class hatch_left_door
			{
				mass=1;
				source="door";
				animPeriod=1;
				initPhase=0;
			};
			class hatch_right_door: hatch_left_door
			{
			};
			class Door_LF
			{
				source="door";
				animPeriod=0.80000001;
				sound="RHS_UAZ_Door";
				soundPosition="door_1_1_axis";
			};
			class Door_RF: Door_LF
			{
				soundPosition="door_1_2_axis";
			};
			class Door_Rear: Door_LF
			{
				soundPosition="door_2_1_axis";
			};
			class cabinlights_hide
			{
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class smokecap_revolving_source
			{
				source="revolving";
				weapon="rhs_weap_902a";
			};
			class HitMainSight
			{
				source="Hit";
				hitpoint="HitMainSight";
			};
			class recoil_source_2a42
			{
				source="reload";
				weapon="rhs_weap_2a72_btr";
			};
			class muzzle_hide: recoil_source_2a42
			{
			};
			class muzzle_rot: recoil_source_2a42
			{
				source="ammorandom";
			};
			class muzzleMG_rot
			{
				source="ammorandom";
				weapon="rhs_weap_pkt";
			};
			class muzzleMG_hide
			{
				source="ammorandom";
				weapon="rhs_weap_pkt";
			};
			class HideTurret
			{
				source="user";
				initPhase=0;
				animPeriod=0.001;
			};
			class HitEngine_src
			{
				source="Hit";
				hitpoint="HitEngine";
				raw=1;
			};
			class HitFuel_src
			{
				source="Hit";
				hitpoint="HitFuel";
				raw=1;
			};
			class HitHull_src
			{
				source="Hit";
				hitpoint="HitHull";
				raw=1;
			};
			class HitMainGun_src
			{
				source="Hit";
				hitpoint="HitGun";
				raw=1;
			};
			class HitTurret_src
			{
				source="Hit";
				hitpoint="HitTurret";
				raw=1;
			};
			class HitLFWheel
			{
				hitpoint="HitLFWheel";
				source="Hit";
				raw=1;
			};
			class HitRFWheel: HitLFWheel
			{
				hitpoint="HitRFWheel";
			};
			class HitLBWheel: HitLFWheel
			{
				hitpoint="HitLBWheel";
			};
			class HitRBWheel: HitLFWheel
			{
				hitpoint="HitRBWheel";
			};
			class HitLF2Wheel: HitLFWheel
			{
				hitpoint="HitLF2Wheel";
			};
			class HitRF2Wheel: HitLFWheel
			{
				hitpoint="HitRF2Wheel";
			};
			class HitLMWheel: HitLFWheel
			{
				hitpoint="HitLMWheel";
			};
			class HitRMWheel: HitLFWheel
			{
				hitpoint="HitRMWheel";
			};
			class HitGlass1
			{
				hitpoint="HitGlass1";
				source="Hit";
				raw=1;
			};
			class HitGlass2: HitGlass1
			{
				hitpoint="HitGlass2";
			};
			class HitGlass3: HitGlass1
			{
				hitpoint="HitGlass3";
			};
			class HitGlass4: HitGlass1
			{
				hitpoint="HitGlass4";
			};
			class HitGlass5: HitGlass1
			{
				hitpoint="HitGlass5";
			};
			class HitGlass6: HitGlass1
			{
				hitpoint="HitGlass6";
			};
		};
		canHideDriver=0;
		cargoaction[]=
		{
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01"
		};
		cargoIsCoDriver[]={1,0};
		transportSoldier=6;
		cargoProxyIndexes[]={1,2,3,4,5,6};
		getInProxyOrder[]={1,2,3,4,5,6,7,8,9};
		driverCompartments="Compartment1";
		cargoCompartments[]=
		{
			"Compartment1"
		};
		class Reflectors
		{
			class LSvetla
			{
				color[]={800,900,650};
				ambient[]={2,2,2};
				position="L svetlo";
				direction="konec L svetla";
				hitpoint="L svetlo";
				selection="L svetlo";
				size=1;
				innerAngle=50;
				outerAngle=140;
				coneFadeCoef=10;
				intensity=2.5;
				useFlare=1;
				dayLight=0;
				flareSize=0.85000002;
				class Attenuation
				{
					start=1;
					constant=0;
					linear=0;
					quadratic=0.25;
					hardLimitStart=30;
					hardLimitEnd=60;
				};
			};
			class RSvetla: LSvetla
			{
				position="P svetlo";
				direction="konec P svetla";
				hitpoint="P svetlo";
				selection="P svetlo";
			};
			class Right2: RSvetla
			{
				useFlare=1;
				innerAngle=50;
				outerAngle=179;
				coneFadeCoef=51;
				intensity=1;
				class Attenuation
				{
					start=0;
					constant=0;
					linear=1;
					quadratic=50;
					hardLimitStart=0;
					hardLimitEnd=3;
				};
			};
			class Left2: LSvetla
			{
				useFlare=1;
				innerAngle=50;
				outerAngle=179;
				coneFadeCoef=51;
				intensity=1;
				class Attenuation
				{
					start=0;
					constant=0;
					linear=1;
					quadratic=50;
					hardLimitStart=0;
					hardLimitEnd=3;
				};
			};
			class cabin
			{
				color[]={40,350,960};
				ambient[]={5,0,0};
				intensity=4;
				size=1;
				innerAngle=90;
				outerAngle=165;
				coneFadeCoef=1;
				position="cabin_light";
				direction="cabin_light_dir";
				hitpoint="cabin_light";
				selection="cabin_light";
				useFlare=0;
				flareSize=1;
				flareMaxDistance=5;
				dayLight=1;
				blinking=0;
				class Attenuation
				{
					start=0;
					constant=0;
					linear=1;
					quadratic=50;
					hardLimitStart=1;
					hardLimitEnd=1.5;
				};
			};
			class cargo_light_1: cabin
			{
				color[]={40,350,960};
				position="cargo_light_1";
				direction="cargo_light_1_dir";
				hitpoint="cargo_light_1";
				selection="cargo_light_1";
				intensity=3;
				useFlare=0;
				coneFadeCoef=0.1;
				class Attenuation
				{
					start=0;
					constant=0;
					linear=1;
					quadratic=70;
					hardLimitStart=0.5;
					hardLimitEnd=1.5;
				};
			};
			class reverse_light_1: LSvetla
			{
				intensity=0.1;
				useFlare=1;
				innerAngle=50;
				outerAngle=179;
				position="reverse_light_1_pos";
				direction="reverse_light_1_dir";
				hitpoint="reverse_light_hit";
				selection="reverse_light";
			};
			class reverse_light_2: reverse_light_1
			{
				position="reverse_light_2_pos";
				direction="reverse_light_2_dir";
			};
		};
		aggregateReflectors[]=
		{
			
			{
				"LSvetla",
				"RSvetla"
			},
			
			{
				"Left2",
				"Right2"
			},
			
			{
				"reverse_light_1",
				"reverse_light_2"
			}
		};
		armorLights=0.1;
		class UserActions
		{
			class cabinlights_toggle
			{
				position="";
				radius=12;
				priority=1.5;
				showWindow=0;
				onlyForplayer=1;
				condition="(player == driver this) AND (isLightOn this)";
				shortcut="rhs_vehicle_cabinLights";
				displayName="Toggle cabin lights";
				statement="[this,1] call rhs_fnc_carLightToggle";
			};
		};
		class EventHandlers: EventHandlers
		{
			class RHS_EventHandlers
			{
				init="_this call rhs_fnc_tigr_init;";
				postInit="_this call rhs_fnc_reapplyTextures";
				turnIn="";
				turnOut="";
				engine="_this call rhs_fnc_engineCheckDamage;";
				dammaged="_this call rhs_fnc_wheelDamaged";
			};
			class RHS_TigrHandler
			{
				seatSwitched="if(_this select 1 != driver (_this select 0))then{(_this select 1) action ['turnIn',_this select 0]}";
				getIn="if((_this select 3) in [[0],[1]])then{(_this select 2) action ['turnIn',_this select 0]};";
			};
		};
		class MFD
		{
			class MFD_Driver_Heading_text
			{
				topLeft="MFD_Driver_1_TL";
				topRight="MFD_Driver_1_TR";
				bottomLeft="MFD_Driver_1_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={1,1,1};
				alpha=0.5;
				enableParallax=0;
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Driver_Heading
					{
						type="text";
						source="static";
						text="АЗИМУТ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.44999999,0.02},
							1
						};
						right[]=
						{
							{0.69999999,0.02},
							1
						};
						down[]=
						{
							{0.44999999,0.87},
							1
						};
					};
				};
			};
			class MFD_Driver_Heading_second
			{
				topLeft="MFD_Driver_2_TL";
				topRight="MFD_Driver_2_TR";
				bottomLeft="MFD_Driver_2_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={1,1,1};
				alpha=0.5;
				enableParallax=0;
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Driver_Heading
					{
						type="text";
						source="heading";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.44999999,0},
							1
						};
						right[]=
						{
							{0.94999999,0},
							1
						};
						down[]=
						{
							{0.44999999,0.81},
							1
						};
					};
				};
			};
			class MFD_Gunner_Display
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={1,1,1};
				alpha=0.5;
				enableParallax=0;
				turret[]={0};
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Main_armament
					{
						type="text";
						source="static";
						text="ГЛАВНОЕ ОРУДИЕ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,-0.0049999999},
							1
						};
						right[]=
						{
							{0.075000003,-0.0049999999},
							1
						};
						down[]=
						{
							{0.015,0.072999999},
							1
						};
					};
					class Machinegun
					{
						type="text";
						source="static";
						text="ПУЛЕМЕТ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.31},
							1
						};
						right[]=
						{
							{0.075000003,0.31},
							1
						};
						down[]=
						{
							{0.015,0.38800001},
							1
						};
					};
					class Main_armament_ammo_type
					{
						type="text";
						source="static";
						text="ТИП АМУНИЦИИ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.55000001,-0.0049999999},
							1
						};
						right[]=
						{
							{0.61000001,-0.0049999999},
							1
						};
						down[]=
						{
							{0.55000001,0.072999999},
							1
						};
					};
					class Lased_distance_elevation
					{
						type="text";
						source="static";
						text="ДАЛЬНОСТЬ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.83999997},
							1
						};
						right[]=
						{
							{0.075000003,0.83999997},
							1
						};
						down[]=
						{
							{0.015,0.91799998},
							1
						};
					};
					class Azimut
					{
						type="text";
						source="static";
						text="АЗИМУТ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.91500002},
							1
						};
						right[]=
						{
							{0.075000003,0.91500002},
							1
						};
						down[]=
						{
							{0.015,0.99299997},
							1
						};
					};
					class Damage
					{
						type="text";
						source="static";
						text="ПОВРЕЖДЕНИЯ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.38999999},
							1
						};
						right[]=
						{
							{0.075000003,0.38999999},
							1
						};
						down[]=
						{
							{0.015,0.46799999},
							1
						};
					};
					class Heading
					{
						type="text";
						source="[x]turretworld";
						sourceScale=1;
						sourceLength=3;
						scale=0.2;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.34,0.91500002},
							1
						};
						right[]=
						{
							{0.40000001,0.91500002},
							1
						};
						down[]=
						{
							{0.34,0.99299997},
							1
						};
					};
					class Lased_Range
					{
						type="text";
						source="laserDist";
						sourceScale=1;
						sourceLength=4;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.34,0.83999997},
							1
						};
						right[]=
						{
							{0.40000001,0.83999997},
							1
						};
						down[]=
						{
							{0.34,0.91799998},
							1
						};
					};
				};
			};
			class MFD_Gunner_Main_Armament_Ammo_Type
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={0.83999997,0.86000001,0.83999997};
				alpha=0.5;
				turret[]={0};
				enableParallax=0;
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Gunner_AmmoType
					{
						type="text";
						source="ammoFormat";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.55500001,0.064999998},
							1
						};
						right[]=
						{
							{0.63499999,0.064999998},
							1
						};
						down[]=
						{
							{0.55500001,0.185},
							1
						};
					};
				};
			};
			class MFD_Gunner_Coax_Ammo
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={0.83999997,0.86000001,0.83999997};
				alpha=0.5;
				enableParallax=0;
				turret[]={0};
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Gunner_Text_1
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						sourceIndex=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.31,0.31},
							1
						};
						right[]=
						{
							{0.37,0.31},
							1
						};
						down[]=
						{
							{0.31,0.38800001},
							1
						};
					};
				};
			};
			class MFD_Gunner_AmmoIndicator_Main_Armament
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={0.83999997,0.86000001,0.83999997};
				alpha=0.5;
				enableParallax=0;
				turret[]={0};
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Main_Armament_Ammo_Type_1
					{
						type="text";
						source="static";
						text="БР";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.064999998},
							1
						};
						right[]=
						{
							{0.075000003,0.064999998},
							1
						};
						down[]=
						{
							{0.015,0.14300001},
							1
						};
					};
					class Gunner_Text_1
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=2;
						sourceIndex=0;
						sourcePrecision=1;
						scale=1;
						align="left";
						refreshRate=0.1;
						pos[]=
						{
							{0.39500001,0.064999998},
							1
						};
						right[]=
						{
							{0.45500001,0.064999998},
							1
						};
						down[]=
						{
							{0.39500001,0.14300001},
							1
						};
					};
					class Main_Armament_Ammo_Type_2
					{
						type="text";
						source="static";
						text="ОФ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.125},
							1
						};
						right[]=
						{
							{0.075000003,0.125},
							1
						};
						down[]=
						{
							{0.015,0.20299999},
							1
						};
					};
					class Gunner_Text_2
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=2;
						sourceIndex=0;
						scale=1;
						align="left";
						refreshRate=0.1;
						pos[]=
						{
							{0.39500001,0.125},
							1
						};
						right[]=
						{
							{0.45500001,0.125},
							1
						};
						down[]=
						{
							{0.39500001,0.20299999},
							1
						};
					};
					class Main_Armament_Ammo_Type_3
					{
						type="text";
						source="static";
						text="Р";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.185},
							1
						};
						right[]=
						{
							{0.075000003,0.185},
							1
						};
						down[]=
						{
							{0.015,0.26300001},
							1
						};
					};
					class Gunner_Text_3
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=2;
						sourceIndex=2;
						scale=1;
						align="left";
						refreshRate=0.1;
						pos[]=
						{
							{0.39500001,0.185},
							1
						};
						right[]=
						{
							{0.45500001,0.185},
							1
						};
						down[]=
						{
							{0.39500001,0.26300001},
							1
						};
					};
				};
			};
			class MFD_Commander_Second_Display
			{
				topLeft="MFD_7_TL";
				topRight="MFD_7_TR";
				bottomLeft="MFD_7_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={1,1,1};
				alpha=0.5;
				enableParallax=0;
				font="EtelkaMonospacePro";
				turret[]={0,0};
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Crosshair
					{
						type="line";
						width=3;
						points[]=
						{
							
							{
								{0.5,0.42341301},
								1
							},
							
							{
								{0.5,0.34642899},
								1
							},
							{},
							
							{
								{0.5,0.57738101},
								1
							},
							
							{
								{0.5,0.654365},
								1
							},
							{},
							
							{
								{0.55000001,0.50039703},
								1
							},
							
							{
								{0.60000002,0.50039703},
								1
							},
							{},
							
							{
								{0.40000001,0.50039703},
								1
							},
							
							{
								{0.44999999,0.50039703},
								1
							},
							{},
							
							{
								{0.30000001,0.34642899},
								1
							},
							
							{
								{0.30000001,0.26944399},
								1
							},
							{},
							
							{
								{0.30000001,0.26944399},
								1
							},
							
							{
								{0.34999999,0.26944399},
								1
							},
							{},
							
							{
								{0.69999999,0.34642899},
								1
							},
							
							{
								{0.69999999,0.26944399},
								1
							},
							{},
							
							{
								{0.64999998,0.26944399},
								1
							},
							
							{
								{0.69999999,0.26944399},
								1
							},
							{},
							
							{
								{0.69999999,0.654365},
								1
							},
							
							{
								{0.69999999,0.73134899},
								1
							},
							{},
							
							{
								{0.64999998,0.73134899},
								1
							},
							
							{
								{0.69999999,0.73134899},
								1
							},
							{},
							
							{
								{0.30000001,0.654365},
								1
							},
							
							{
								{0.30000001,0.73134899},
								1
							},
							{},
							
							{
								{0.30000001,0.73134899},
								1
							},
							
							{
								{0.34999999,0.73134899},
								1
							},
							{}
						};
					};
					class Heading
					{
						type="text";
						source="[x]turretworld";
						sourceScale=1;
						sourceLength=3;
						scale=0.2;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.82999998,0.25},
							1
						};
						right[]=
						{
							{0.88,0.25},
							1
						};
						down[]=
						{
							{0.82999998,0.33000001},
							1
						};
					};
					class Lased_Range_Background
					{
						color[]={0,0,0};
						class Background
						{
							type="polygon";
							points[]=
							{
								
								{
									
									{
										{0.43000001,0.81},
										1
									},
									
									{
										{0.56999999,0.81},
										1
									},
									
									{
										{0.56999999,0.87},
										1
									},
									
									{
										{0.43000001,0.87},
										1
									}
								}
							};
						};
					};
					class Lased_Range
					{
						type="text";
						source="laserDist";
						sourceScale=1;
						sourceLength=4;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.49399999,0.80000001},
							1
						};
						right[]=
						{
							{0.54400003,0.80000001},
							1
						};
						down[]=
						{
							{0.49399999,0.88},
							1
						};
					};
				};
			};
		};
		class NVGMarkers
		{
		};
		class VehicleTransport
		{
			class Cargo
			{
				parachuteClass="B_Parachute_02_F";
				parachuteHeightLimit=5;
				canBeTransported=1;
				dimensions[]=
				{
					"BBox_1_1_pos",
					"BBox_1_2_pos"
				};
			};
		};
		numberPhysicalWheels=4;
		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
				memoryPointGun="machinegun";
				gunBeg="Gun_start";
				gunEnd="Gun_end";
				animationSourceStickX="turret_control_x";
				animationSourceStickY="turret_control_y";
				gunnerLeftHandAnimName="turret_control_y";
				gunnerRightHandAnimName="turret_control_y";
				memoryPointsGetInGunner="pos gunner";
				memoryPointsGetInGunnerDir="pos gunner dir";
				gunnerDoor="door_2_1";
				turretInfoType="ACH_Typhoon_RscWeaponBM30D";
				discreteDistance[]={};
				discreteDistanceInitIndex=0;
				weapons[]=
				{
					"rhs_weap_2a72_btr",
					"rhs_weap_pkt",
					"rhs_weap_902a",
					"rhs_weap_fcs"
				};
				magazines[]=
				{
					"rhs_mag_3uof8_150",
					"rhs_mag_3ubr11_150",
					"rhs_mag_762x54mm_2000",
					"rhs_mag_3d17_6",
					"rhs_laserfcsmag",
					"rhs_laserfcsmag"
				};
				gunnerInAction="Gunner_MBT_02_cannon_F_in";
				selectionFireAnim="zasleh_1";
				minElev=-10;
				initElev=0;
				maxElev=60;
				maxhorizontalrotspeed=0.85000002;
				maxverticalrotspeed=0.85000002;
				stabilizedInAxes=3;
				class ViewGunner
				{
					initAngleX=-20;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=-35;
					minAngleY=-240;
					maxAngleY=60;
					initFov=0.69999999;
					minFov=0.25;
					maxFov=1.1;
				};
				class OpticsIn
				{
					class Wide: ViewOptics
					{
						opticsDisplayName="DAY3";
						initAngleX=0;
						minAngleX=-30;
						maxAngleX=30;
						initAngleY=0;
						minAngleY=-100;
						maxAngleY=100;
						initFov=0.23333301;
						minFov=0.23333301;
						maxFov=0.23333301;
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
						opticsDisplayName="DAY12";
						initFov=0.0583333;
						minFov=0.0583333;
						maxFov=0.0583333;
					};
					class Narrow: Medium
					{
						opticsDisplayName="DAY24";
						initFov=0.0291667;
						minFov=0.0291667;
						maxFov=0.0291667;
					};
					class Narrow2: Narrow
					{
						opticsDisplayName="AUTOTRACK";
						directionStabilized=1;
					};
				};
				class HitPoints
				{
					class HitTurret
					{
						armor=0.80000001;
						material=-1;
						name="vez";
						visual="-";
						armorComponent="Hit_Main_Turret";
						passThrough=1;
						minimalHit=0.44;
						radius=0.2;
					};
					class HitGun
					{
						armor=0.40000001;
						material=-1;
						name="zbran";
						visual="-";
						armorComponent="Hit_Main_Gun";
						passThrough=0.1;
						minimalHit=0.44;
						radius=0.2;
					};
				};
				startEngine=1;
				class Components
				{
					class VehicleSystemsDisplayManagerComponentLeft
					{
						class EmptyDisplay
						{
							componentType="EmptyDisplayComponent";
						};
						class CrewDisplay
						{
							componentType="CrewDisplayComponent";
							resource="RscCustomInfoCrew";
						};
					};
					class VehicleSystemsDisplayManagerComponentRight
					{
						class EmptyDisplay
						{
							componentType="EmptyDisplayComponent";
						};
						class CrewDisplay
						{
							componentType="CrewDisplayComponent";
							resource="RscCustomInfoCrew";
						};
					};
				};
			};
		};
	};
	class ACH_Typhoon_K4386_BM30D: ACH_Typhoon_K4386_BM30D_base
	{
		scope=2;
		scopeCurator=2;
		faction="rhs_faction_vdv";
		crew="rhs_vdv_driver_armored";
		typicalCargo[]=
		{
			"rhs_vdv_driver_armored"
		};
		editorSubcategory="rhs_EdSubcat_car";
	};
	class ACH_Typhoon_K4386_base: ACH_Typhoon_K4386_BM30D_base
	{
		_generalMacro="ACH_Typhoon_K4386_base";
		editorPreview="\ACH_Typhoon\ui\ACH_Typhoon_K4386_preview.jpg";
		displayName="КамАЗ-4386";
		Icon="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_mapicon_ca.paa";
		model="\ACH_Typhoon\ACH_Typhoon_K4386.p3d";
		picture="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_icon_ca.paa";
		cargoaction[]=
		{
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01"
		};
		cargoIsCoDriver[]={1,0};
		transportSoldier=7;
		cargoProxyIndexes[]={1,2,3,4,5,6,7};
		getInProxyOrder[]={1,2,3,4,5,6,7,8,9};
		class MFD: MFD
		{
			class MFD_Driver_Heading_text
			{
				topLeft="MFD_Driver_1_TL";
				topRight="MFD_Driver_1_TR";
				bottomLeft="MFD_Driver_1_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={1,1,1};
				alpha=0.5;
				enableParallax=0;
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Driver_Heading
					{
						type="text";
						source="static";
						text="АЗИМУТ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.44999999,0.02},
							1
						};
						right[]=
						{
							{0.69999999,0.02},
							1
						};
						down[]=
						{
							{0.44999999,0.87},
							1
						};
					};
				};
			};
			class MFD_Driver_Heading_second
			{
				topLeft="MFD_Driver_2_TL";
				topRight="MFD_Driver_2_TR";
				bottomLeft="MFD_Driver_2_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={1,1,1};
				alpha=0.5;
				enableParallax=0;
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Driver_Heading
					{
						type="text";
						source="heading";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.44999999,0},
							1
						};
						right[]=
						{
							{0.94999999,0},
							1
						};
						down[]=
						{
							{0.44999999,0.81},
							1
						};
					};
				};
			};
			class MFD_Gunner_Display
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={1,1,1};
				alpha=0.5;
				enableParallax=0;
				turret[]={0};
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Main_armament
					{
						type="text";
						source="static";
						text="ГЛАВНОЕ ОРУДИЕ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,-0.0049999999},
							1
						};
						right[]=
						{
							{0.075000003,-0.0049999999},
							1
						};
						down[]=
						{
							{0.015,0.072999999},
							1
						};
					};
					class Machinegun
					{
						type="text";
						source="static";
						text="ПУЛЕМЕТ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.31},
							1
						};
						right[]=
						{
							{0.075000003,0.31},
							1
						};
						down[]=
						{
							{0.015,0.38800001},
							1
						};
					};
					class Main_armament_ammo_type
					{
						type="text";
						source="static";
						text="ТИП АМУНИЦИИ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.55000001,-0.0049999999},
							1
						};
						right[]=
						{
							{0.61000001,-0.0049999999},
							1
						};
						down[]=
						{
							{0.55000001,0.072999999},
							1
						};
					};
					class Lased_distance_elevation
					{
						type="text";
						source="static";
						text="ДАЛЬНОСТЬ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.83999997},
							1
						};
						right[]=
						{
							{0.075000003,0.83999997},
							1
						};
						down[]=
						{
							{0.015,0.91799998},
							1
						};
					};
					class Azimut
					{
						type="text";
						source="static";
						text="АЗИМУТ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.91500002},
							1
						};
						right[]=
						{
							{0.075000003,0.91500002},
							1
						};
						down[]=
						{
							{0.015,0.99299997},
							1
						};
					};
					class Damage
					{
						type="text";
						source="static";
						text="ПОВРЕЖДЕНИЯ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.38999999},
							1
						};
						right[]=
						{
							{0.075000003,0.38999999},
							1
						};
						down[]=
						{
							{0.015,0.46799999},
							1
						};
					};
					class Heading
					{
						type="text";
						source="[x]turretworld";
						sourceScale=1;
						sourceLength=3;
						scale=0.2;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.34,0.91500002},
							1
						};
						right[]=
						{
							{0.40000001,0.91500002},
							1
						};
						down[]=
						{
							{0.34,0.99299997},
							1
						};
					};
					class Lased_Range
					{
						type="text";
						source="laserDist";
						sourceScale=1;
						sourceLength=4;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.34,0.83999997},
							1
						};
						right[]=
						{
							{0.40000001,0.83999997},
							1
						};
						down[]=
						{
							{0.34,0.91799998},
							1
						};
					};
				};
			};
			class MFD_Gunner_Main_Armament_Ammo_Type
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={0.83999997,0.86000001,0.83999997};
				alpha=0.5;
				turret[]={0};
				enableParallax=0;
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Gunner_AmmoType
					{
						type="text";
						source="ammoFormat";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.55500001,0.064999998},
							1
						};
						right[]=
						{
							{0.63499999,0.064999998},
							1
						};
						down[]=
						{
							{0.55500001,0.185},
							1
						};
					};
				};
			};
			class MFD_Gunner_Coax_Ammo
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={0.83999997,0.86000001,0.83999997};
				alpha=0.5;
				enableParallax=0;
				turret[]={0};
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Gunner_Text_1
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						sourceIndex=1;
						align="center";
						refreshRate=0.1;
						pos[]=
						{
							{0.31,0.31},
							1
						};
						right[]=
						{
							{0.37,0.31},
							1
						};
						down[]=
						{
							{0.31,0.38800001},
							1
						};
					};
				};
			};
			class MFD_Gunner_AmmoIndicator_Main_Armament
			{
				topLeft="mfd_gun_TL";
				topRight="mfd_gun_TR";
				bottomLeft="mfd_gun_BL";
				borderLeft=0;
				borderRight=0;
				borderTop=0;
				borderBottom=0;
				color[]={0.83999997,0.86000001,0.83999997};
				alpha=0.5;
				enableParallax=0;
				turret[]={0};
				font="RobotoCondensedLight";
				class material
				{
					ambient[]={1,1,1,1};
					diffuse[]={1,1,1,1};
					emissive[]={1000,1000,1000,1};
				};
				class Bones
				{
				};
				class Draw
				{
					color[]={1,1,1};
					alpha=1;
					condition="1";
					class Main_Armament_Ammo_Type_1
					{
						type="text";
						source="static";
						text="БР";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.064999998},
							1
						};
						right[]=
						{
							{0.075000003,0.064999998},
							1
						};
						down[]=
						{
							{0.015,0.14300001},
							1
						};
					};
					class Gunner_Text_1
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=2;
						sourceIndex=0;
						sourcePrecision=1;
						scale=1;
						align="left";
						refreshRate=0.1;
						pos[]=
						{
							{0.39500001,0.064999998},
							1
						};
						right[]=
						{
							{0.45500001,0.064999998},
							1
						};
						down[]=
						{
							{0.39500001,0.14300001},
							1
						};
					};
					class Main_Armament_Ammo_Type_2
					{
						type="text";
						source="static";
						text="ОФ";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.125},
							1
						};
						right[]=
						{
							{0.075000003,0.125},
							1
						};
						down[]=
						{
							{0.015,0.20299999},
							1
						};
					};
					class Gunner_Text_2
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=2;
						sourceIndex=0;
						scale=1;
						align="left";
						refreshRate=0.1;
						pos[]=
						{
							{0.39500001,0.125},
							1
						};
						right[]=
						{
							{0.45500001,0.125},
							1
						};
						down[]=
						{
							{0.39500001,0.20299999},
							1
						};
					};
					class Main_Armament_Ammo_Type_3
					{
						type="text";
						source="static";
						text="Р";
						sourceScale=1;
						sourceLength=3;
						scale=1;
						align="right";
						refreshRate=0.1;
						pos[]=
						{
							{0.015,0.185},
							1
						};
						right[]=
						{
							{0.075000003,0.185},
							1
						};
						down[]=
						{
							{0.015,0.26300001},
							1
						};
					};
					class Gunner_Text_3
					{
						type="text";
						source="ammo";
						sourceScale=1;
						sourceLength=2;
						sourceIndex=2;
						scale=1;
						align="left";
						refreshRate=0.1;
						pos[]=
						{
							{0.39500001,0.185},
							1
						};
						right[]=
						{
							{0.45500001,0.185},
							1
						};
						down[]=
						{
							{0.39500001,0.26300001},
							1
						};
					};
				};
			};
		};
		class Turrets
		{
		};
	};
	class ACH_Typhoon_K4386: ACH_Typhoon_K4386_base
	{
		scope=2;
		scopeCurator=2;
		faction="rhs_faction_vdv";
		crew="rhs_vdv_driver_armored";
		typicalCargo[]=
		{
			"rhs_vdv_driver_armored"
		};
		editorSubcategory="rhs_EdSubcat_car";
	};

	// --- KamAZ-4386 with a 12.7 mm DShKM on an MCTAGS-style gunner protection (model: src/tools/kord_merge.js) ---
	// v8 (2026-11-15): the DShKM replaced the Kord (RHS DShKM_mg: gun, box, cradle, tripod head; author's permission).
	// Built like the 2S41: BM-30-D base (turret, hitpoints, MFD), the unarmed body, model and seats.
	// Crew: driver + gunner (standing in the roof ring, RHS DShKM gunner pose) + 7 seats like the unarmed K4386.
	class ACH_Typhoon_K4386_DShKM_base: ACH_Typhoon_K4386_BM30D_base
	{
		_generalMacro="ACH_Typhoon_K4386_DShKM_base";
		// the DShKM model and its textures are RHS (DShKM_mg, rhs_heavyweapons; used with the author's permission)
		author="ACH, DShKM model: Red Hammer Studios";
		displayName="КамАЗ-4386 (ДШКМ)";
		model="\ACH_Typhoon\ACH_Typhoon_K4386_DShKM.p3d";
		editorPreview="\ACH_Typhoon\ui\ACH_Typhoon_K4386_DShKM_preview.jpg";
		Icon="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_mapicon_ca.paa";
		picture="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_icon_ca.paa";
		class Library
		{
			libTextDesc="KamAZ-4386 Typhoon-VDV with a 12.7 mm DShKM heavy machine gun in an open roof mount with all-round armour plates and armoured glass.";
		};
		threat[]={0.80000001,0.40000001,0.30000001};
		cargoaction[]=
		{
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01"
		};
		cargoIsCoDriver[]={1,0};
		transportSoldier=7;
		cargoProxyIndexes[]={1,2,3,4,5,6,7};
		getInProxyOrder[]={1,2,3,4,5,6,7,8,9};
		hiddenSelections[]=
		{
			"camo1",
			"camo2",
			"camo_kord"
		};
		hiddenSelectionsTextures[]=
		{
			"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
			"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa",
			"ACH_Typhoon\data\ach_typhoon_kord_dirt_co.paa"
		};
		class textureSources
		{
			class Green
			{
				displayName="Green";
				author="ACH";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_co.paa"
				};
				factions[]={};
			};
			class Green_Dirt: Green
			{
				displayName="Green (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_dirt_co.paa"
				};
			};
			class Tan: Green
			{
				displayName="Tan";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_tan_co.paa"
				};
			};
			class Tan_Dirt: Green
			{
				displayName="Tan (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_dirt_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_tan_dirt_co.paa"
				};
			};
			class Grey: Green
			{
				displayName="Grey";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_grey_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_grey_co.paa"
				};
			};
			class Grey_Dirt: Green
			{
				displayName="Grey (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_grey_dirt_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_grey_dirt_co.paa"
				};
			};
		};
		textureList[]=
		{
			"Green_Dirt",1,
			"Green",1,
			"Tan_Dirt",0,
			"Tan",0,
			"Grey_Dirt",0,
			"Grey",0
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_Typhoon\data\ACH_Typhoon_kamaz_glass.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_destroy.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_destroy.rvmat",
				"ACH_Typhoon\data\ach_typhoon_kord.rvmat",
				"ACH_Typhoon\data\ach_typhoon_kord_damage.rvmat",
				"ACH_Typhoon\data\ach_typhoon_kord_destroy.rvmat",
				"ACH_Typhoon\data\ach_typhoon_kord_glass.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\dshk.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\dshk_damage.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\data\static_destroyed.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\tripod_dshk.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\dshkm\data\tripod_dshk.rvmat",
				"rhsafrf\addons\rhs_heavyweapons\data\static_destroyed.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default_destruct.rvmat"
			};
		};
		class AnimationSources: AnimationSources
		{
			// muzzle flash of the DShKM (model.cfg zasleh_rot / zasleh_hide)
			class muzzle_hide: recoil_source_2a42
			{
				weapon="rhs_weap_DSHKM";
			};
			class muzzle_rot: recoil_source_2a42
			{
				source="ammorandom";
				weapon="rhs_weap_DSHKM";
			};
		};
		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
				gunnerName="Пулемётчик";
				weapons[]=
				{
					"rhs_weap_DSHKM"
				};
				magazines[]=
				{
					// 12 belts of 50 (the DShKM box), 600 rounds like the Kord before
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50",
					"rhs_mag_127x108mm_50"
				};
				memoryPointGun="usti hlavne";
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				selectionFireAnim="zasleh";
				// standing gunner: own pose (RHS DShKM upper body, straight legs, feet on the platform); proxy position from DShKM_mg; hands follow the gun
				gunnerAction="ACH_Typhoon_DShKM_Gunner";
				gunnerInAction="ACH_Typhoon_DShKM_Gunner";
				gunnerLeftHandAnimName="otochlaven";
				gunnerRightHandAnimName="otochlaven";
				// the Crew move state has leg IK on; the proxy sits on otocvez, so the feet must turn with the turret too,
				// otherwise their IK targets stay in the hull and the legs are pulled straight (RHS static DShKM / Tigr do the same)
				gunnerLeftLegAnimName="otocvez";
				gunnerRightLegAnimName="otocvez";
				animationSourceStickX="";
				animationSourceStickY="";
				forceHideGunner=0;
				inGunnerMayFire=1;
				outGunnerMayFire=1;
				viewGunnerInExternal=1;
				castGunnerShadow=1;
				ejectDeadGunner=0;
				LODTurnedIn=-1;
				LODTurnedOut=-1;
				usePip=0;
				gunnerForceOptics=0;
				gunnerOutOpticsShowCursor=0;
				memoryPointGunnerOptics="gunnerview";
				gunnerOpticsModel="\A3\weapons_f\reticle\optics_empty";
				turretInfoType="RHS_RscWeaponZeroing";
				discreteDistance[]={100,200,300,400,500,600,800,1000,1200,1500};
				discreteDistanceInitIndex=2;
				minElev=-10;
				initElev=0;
				// higher up the barrel reaches the cross bar of the shield frame
				maxElev=38;
				maxhorizontalrotspeed=1.2;
				maxverticalrotspeed=1.2;
				stabilizedInAxes=0;
				disableSoundAttenuation=1;
				soundServo[]=
				{
					"A3\sounds_f\dummysound",
					9.9999997e-007,
					1
				};
				class ViewGunner
				{
					initAngleX=5;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=0;
					minAngleY=-150;
					maxAngleY=150;
					initFov=0.89999998;
					minFov=0.25;
					maxFov=1.25;
				};
				// sight view like the RHS static DShKM: gunnerview on the gun (behind the rear sight), RHS FOV (no BM-30-D modes)
				class OpticsIn
				{
					class Sight: ViewOptics
					{
						opticsDisplayName="";
						initAngleX=0;
						minAngleX=-30;
						maxAngleX=30;
						initAngleY=0;
						minAngleY=-100;
						maxAngleY=100;
						initFov=0.69999999;
						minFov=0.25;
						maxFov=1.1;
						visionMode[]=
						{
							"Normal"
						};
						gunnerOpticsModel="\A3\weapons_f\reticle\optics_empty";
					};
				};
			};
		};
	};
	class ACH_Typhoon_K4386_DShKM: ACH_Typhoon_K4386_DShKM_base
	{
		scope=2;
		scopeCurator=2;
		faction="rhs_faction_vdv";
		crew="rhs_vdv_driver_armored";
		typicalCargo[]=
		{
			"rhs_vdv_driver_armored"
		};
		editorSubcategory="rhs_EdSubcat_car";
	};

	// --- KamAZ-53949 "Typhoon-K" (4x4, unarmed; model from src/blender/k53949_*.py + src/tools/k53949_build.js) ---
	// Sounds, gearbox and handling of the K4386; mass 13.7 t, suspension/brakes scaled for it.
	class ACH_Typhoon_K53949_base: ACH_Typhoon_K4386_base
	{
		driverLeftLegAnimName = "";	// ACH 2026-12-09: педалей в модели нет
		driverRightLegAnimName = "";
		_generalMacro="ACH_Typhoon_K53949_base";
		scope=1;
		scopeCurator=0;
		displayName="КамАЗ-53949 «Тайфун-К»";
		model="\ACH_Typhoon\ACH_Typhoon_K53949.p3d";
		editorPreview="\ACH_Typhoon\ui\ACH_Typhoon_K53949_preview.jpg";
		picture="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_icon_ca.paa";
		Icon="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_mapicon_ca.paa";
		TextPlural="Typhoon-Ks";
		TextSingular="Typhoon-K";
		mapSize=7;
		class Library
		{
			libTextDesc="The KamAZ-53949 Typhoon-K is a Russian 4x4 mine-protected vehicle of the Typhoon family. It carries a crew of two and six troops in an armoured capsule with a rear door.";
		};
		// ACE cargo (user, 2026-11-16): 12 cargo space units
		ace_cargo_hasCargo=1;
		ace_cargo_space=12;
		// crew: driver (front left), commander (front right, cargo 1), 6 troops on K4386 Marid seats, 3 along each side
		transportSoldier=7;
		cargoProxyIndexes[]={1,2,3,4,5,6,7};
		getInProxyOrder[]={1,2,3,4,5,6,7};
		cargoIsCoDriver[]={1,0};
		cargoaction[]=
		{
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01"
		};
		// no animated doors, no PIP mirrors, no MFD in this model
		driverDoor="";
		cargoDoors[]={};
		class Attributes {};
		class RenderTargets {};
		class MFD {};
		// 2026-11-15: cabin + troop lights (inherited reflectors cabin / cargo_light_1) are off by default and toggled
		// like on the K4386: memory bone "cabinlights", model.cfg cabinlights_hide (src/tools/k53949_lights.js).
		// Without it they burnt with the headlights and lit the interior white-blue.
		class UserActions
		{
			class cabinlights_toggle
			{
				position="";
				radius=12;
				priority=1.5;
				showWindow=0;
				onlyForplayer=1;
				condition="(player == driver this) AND (isLightOn this)";
				shortcut="rhs_vehicle_cabinLights";
				displayName="Toggle cabin lights";
				statement="[this,1] call rhs_fnc_carLightToggle";
			};
			// 2026-11-17: 902V salvo for the driver and the commander (cargo 0), see ACH_Typhoon_fnc_smokeSalvo
			class ach_smoke_salvo
			{
				position="";
				radius=12;
				priority=5;
				showWindow=0;
				onlyForplayer=1;
				condition="((player == driver this) || {(this getCargoIndex player) == 0}) && {alive this} && {(this magazineTurretAmmo ['ACH_Typhoon_mag_902v', [-1]]) > 0}";
				displayName="<t color='#FFB060'>Дымовая завеса (902В)</t>";
				statement="[this] call ACH_Typhoon_fnc_smokeSalvo";
			};
		};
		// 2026-11-17: 902V "Tucha" (src/tools/k53949_exterior.js: 2 blocks of 3 tubes, Memory smoke1..6): driver's
		// weapon, one magazine = 6 shells = one salvo; rearm refills it
		weapons[]=
		{
			"TruckHorn",
			"ACH_Typhoon_weap_902v"
		};
		magazines[]=
		{
			"ACH_Typhoon_mag_902v"
		};
		class Turrets {};
		// physics: 13.7 t (Geometry LOD), tyres r 0.619 m / 0.40 m
		armor=250;
		// ACH: the same hit >= 17 thresholds as the K4386 family, recomputed for armor 250
		class HitPoints: HitPoints
		{
			class HitBody: HitBody
			{
				minimalHit=0.0113;
			};
			class HitFuel: HitFuel
			{
				minimalHit=0.136;
			};
			class HitEngine: HitEngine
			{
				minimalHit=0.136;
			};
		};
		wheelCircumference=3.889;
		enginePower=257;
		peakTorque=1350;
		maxSpeed=105;
		fuelCapacity=30;
		RHS_fuelCapacity=300;
		class Wheels: Wheels
		{
			class LF: LF
			{
				width=0.40000001;
				mass=100;
				MOI=19;
				maxBrakeTorque=20000;
				springStrength=265000;
				springDamperRate=24000;
			};
			class LR: LR
			{
				width=0.40000001;
				mass=100;
				MOI=19;
				maxBrakeTorque=20000;
				maxHandBrakeTorque=35000;
				springStrength=265000;
				springDamperRate=24000;
			};
			class RF: RF
			{
				width=0.40000001;
				mass=100;
				MOI=19;
				maxBrakeTorque=20000;
				springStrength=265000;
				springDamperRate=24000;
			};
			class RR: RR
			{
				width=0.40000001;
				mass=100;
				MOI=19;
				maxBrakeTorque=20000;
				maxHandBrakeTorque=35000;
				springStrength=265000;
				springDamperRate=24000;
			};
		};
		// paint: same schemes as the K4386 (colours taken from its textures), default = Green (Dirty) like the K4386
		// camo2 = the K4386 dashboard housing in the cab (K4386 UVs, so it takes the K4386 body textures of the same scheme)
		hiddenSelections[]=
		{
			"camo1",
			"camo2"
		};
		hiddenSelectionsTextures[]=
		{
			"ACH_Typhoon\data\ACH_Typhoon_K53949_body_dirt_co.paa",
			"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa"
		};
		class textureSources
		{
			class Green
			{
				displayName="Green";
				author="ACH";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K53949_body_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_co.paa"
				};
				factions[]={};
			};
			class Green_Dirt: Green
			{
				displayName="Green (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K53949_body_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa"
				};
			};
			class Tan: Green
			{
				displayName="Tan";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K53949_body_tan_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_co.paa"
				};
			};
			class Tan_Dirt: Green
			{
				displayName="Tan (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K53949_body_tan_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_dirt_co.paa"
				};
			};
			class Grey: Green
			{
				displayName="Grey";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K53949_body_grey_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_co.paa"
				};
			};
			class Grey_Dirt: Green
			{
				displayName="Grey (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K53949_body_grey_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_dirt_co.paa"
				};
			};
		};
		textureList[]={};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_Typhoon\data\ACH_Typhoon_K53949_glass.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K53949_body.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K53949_body_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_destroy.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K53949_chassis.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K53949_chassis_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_destroy.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K53949_wheel.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K53949_wheel.rvmat",
				"a3\data_f\default_destruct.rvmat"
			};
		};
	};
	class ACH_Typhoon_K53949: ACH_Typhoon_K53949_base
	{
		scope=2;
		scopeCurator=2;
		faction="rhs_faction_vdv";
		crew="rhs_vdv_driver_armored";
		typicalCargo[]=
		{
			"rhs_vdv_driver_armored"
		};
		editorSubcategory="rhs_EdSubcat_car";
	};

	// --- 2S41 Drok ---
	class ACH_Typhoon_2S41_base: ACH_Typhoon_K4386_BM30D_base
	{
		_generalMacro="ACH_Typhoon_2S41_base";
		author="ACH";
		scope=1;
		scopeCurator=0;
		displayName="2С41 Дрок";
		TextSingular="82 mm SP mortar";
		TextPlural="82 mm SP mortars";
		model="\ACH_Typhoon\ACH_Typhoon_2S41.p3d";
		editorPreview="\ACH_Typhoon\ui\ACH_Typhoon_2S41_preview.jpg";
		vehicleClass="rhs_vehclass_artillery";
		editorSubcategory="rhs_EdSubcat_artillery";
		class Library
		{
			libTextDesc="2S41 Drok: 82 mm self-propelled mortar on the KamAZ-4386 Typhoon-VDV airborne armoured vehicle. Remote-controlled turret with an automatic-loading 82 mm mortar and 902A smoke grenade launchers; crew compartment for the crew and ammunition, open rear platform.";
		};

		// artillery computer (vanilla) + ACE artillery tables / gun laying / corrections
		artilleryScanner=1;
		// 2026-12-18: без этого поля машина не числится артиллерией в поддержке / Zeus «Огневая поддержка» (как у ACH_Stryker_M1129 и RHS 2B14)
		availableForSupportTypes[]={"Artillery"};
		ace_artillerytables_showRangetable=1;
		ace_artillerytables_showGunLaying=1;
		ace_artillerytables_applyCorrections=1;

		// 2026-11-17: the 902A smoke launchers moved from the mortar turret to the driver (as on the K-53949).
		// ACE artillerytables adds the range table only when the primaryGunner turret has exactly ONE weapon
		// (fnc_interactMenuOpened: "multiple weapons" -> skipped), so the turret keeps only the 2B14.
		// The gunner fires the salvo with the user action below (ACH_Typhoon_fnc_smokeSalvo, Memory smoke1..6).
		weapons[]=
		{
			"TruckHorn",
			"ACH_Typhoon_weap_902v"
		};
		magazines[]=
		{
			"ACH_Typhoon_mag_902v"
		};
		class UserActions: UserActions
		{
			class ach_smoke_salvo
			{
				position="";
				radius=12;
				priority=5;
				showWindow=0;
				onlyForplayer=1;
				condition="((player == driver this) || {player == gunner this}) && {alive this} && {(this magazineTurretAmmo ['ACH_Typhoon_mag_902v', [-1]]) > 0}";
				displayName="<t color='#FFB060'>Дымовая завеса (902А)</t>";
				statement="[this] call ACH_Typhoon_fnc_smokeSalvo";
			};
		};

		hiddenSelections[]=
		{
			"camo1",
			"camo2",
			"camo3",
			"camo4"
		};
		hiddenSelectionsTextures[]=
		{
			"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
			"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa",
			"ACH_Typhoon\data\ach_2s41_turret_dirt_co.paa",
					"ACH_Typhoon\data\ach_2s41_bed_dirt_co.paa"
		};
		class textureSources
		{
			class Green
			{
				displayName="Green";
				author="ACH";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_co.paa",
					"ACH_Typhoon\data\ach_2s41_turret_co.paa",
					"ACH_Typhoon\data\ach_2s41_bed_co.paa"
				};
				factions[]={};
			};
			class Green_Dirt: Green
			{
				displayName="Green (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa",
					"ACH_Typhoon\data\ach_2s41_turret_dirt_co.paa",
					"ACH_Typhoon\data\ach_2s41_bed_dirt_co.paa"
				};
			};
			class Tan: Green
			{
				displayName="Tan";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_co.paa",
					"ACH_Typhoon\data\ach_2s41_turret_tan_co.paa",
					"ACH_Typhoon\data\ach_2s41_bed_tan_co.paa"
				};
			};
			class Tan_Dirt: Green
			{
				displayName="Tan (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_dirt_co.paa",
					"ACH_Typhoon\data\ach_2s41_turret_tan_dirt_co.paa",
					"ACH_Typhoon\data\ach_2s41_bed_tan_dirt_co.paa"
				};
			};
			class Grey: Green
			{
				displayName="Grey";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_grey_co.paa",
					"ACH_Typhoon\data\ach_2s41_turret_grey_co.paa",
					"ACH_Typhoon\data\ach_2s41_bed_grey_co.paa"
				};
			};
			class Grey_Dirt: Green
			{
				displayName="Grey (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_grey_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_grey_dirt_co.paa",
					"ACH_Typhoon\data\ach_2s41_turret_grey_dirt_co.paa",
					"ACH_Typhoon\data\ach_2s41_bed_grey_dirt_co.paa"
				};
			};
		};
		textureList[]=
		{
			"Green_Dirt",1,
			"Green",1,
			"Tan_Dirt",0,
			"Tan",0,
			"Grey_Dirt",0,
			"Grey",0
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_Typhoon\data\ACH_Typhoon_kamaz_glass.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_destroy.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_destroy.rvmat",
				"ACH_Typhoon\data\ach_2s41_turret.rvmat",
				"ACH_Typhoon\data\ach_2s41_turret_damage.rvmat",
				"ACH_Typhoon\data\ach_2s41_turret_destroy.rvmat",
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
				// 82 mm mortar (RHS 2B14 ballistics) only: a second weapon here hides the ACE range table
				// (902A smoke launchers are the driver weapon, see weapons[] of the vehicle)
				weapons[]=
				{
					"rhs_weap_2b14"
				};
				magazines[]=
				{
					"rhs_mag_3vo18_10",
					"rhs_mag_3vo18_10",
					"rhs_mag_3vo18_10",
					"rhs_mag_d832du_10",
					"rhs_mag_3vs25m_10"
				};
				memoryPointGun="usti hlavne";
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				// 2026-12-17: камера вынесена за кожух башни (было "gunnerview": при подъёме ствола проходила сквозь стенку и крышу кожуха —
				// полоса или закрытый кадр). Точку добавляет шаг сборки src/tools/drok_gunnerview.js (кость otochlaven, +0,14 м вперёд)
				memoryPointGunnerOptics="ach_gunnerview_fwd";
				selectionFireAnim="";
				turretInfoType="RscWeaponRangeArtilleryAuto";
				discreteDistance[]={};
				discreteDistanceInitIndex=0;
				minElev=0;
				maxElev=85;
				initElev=15;
				// 2026-11-22: PgUp/PgDn elevation. MRAP_01 inherits elevationMode=0 (mouse only);
				// 3 = mouse + keys, as on the vanilla Scorcher (MBT_01_arty) with the same RscWeaponRangeArtilleryAuto
				elevationMode=3;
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

	class ACH_Typhoon_2S41: ACH_Typhoon_2S41_base
	{
		_generalMacro="ACH_Typhoon_2S41";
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
	// --- Ural-63095 "Typhoon-U" (ural63095.pbo by lemfy, added with the author's permission 2026-11-16) ---
	class ACH_Typhoon_U63095_base: Truck_F
	{
		ace_repair_hitpointGroups[] = {{"HitBody", {"#light_l", "#light_r"}}};
		author = "ACH";
		_generalMacro = "ACH_Typhoon_U63095_base";
		scope = 1;
		scopeCurator = 0;
		displayName = "Урал-63095 «Тайфун-У»";
		model = "\ACH_Typhoon\ACH_Typhoon_U63095.p3d";
		editorSubcategory = "rhs_EdSubcat_truck";
		editorPreview = "\ACH_Typhoon\ui\ACH_Typhoon_U63095_preview.jpg";
		picture = "\ACH_Typhoon\ui\ACH_Typhoon_U63095_side.paa";
		Icon = "\ACH_Typhoon\ui\ACH_Typhoon_U63095_top.paa";
		cost = 50000;
		supplyRadius = 5;
		memoryPointSupply = "supply";
		memoryPointTaskMarker = "TaskMarker_1_pos";
		slingLoadCargoMemoryPoints[] = {"SlingLoadCargo1","SlingLoadCargo2","SlingLoadCargo3","SlingLoadCargo4"};
		weapons[] = {"TruckHorn3"};
		magazines[] = {};
		damageResistance = 0.00562;
		accuracy = 0.3;
		steerAheadSimul = 0.5;
		steerAheadPlan = 0.38;
		transportAmmo = 0;
		transportRepair = 0;
		// ACH 2026-11-16: damage model of the K-53949 (user: the Ural took several RPG hits). With ACE car damage a car is
		// knocked out by the ACE hull roll, whose effectiveness = structural damage / HitHull minimalHit: armor 300 /
		// armorStructural 15 / minimalHit 0.3 made one PG-7VL ~0.23 effective, the K-53949 values (250 / 5 / 0.2) ~1 (estimate, not tested in game).
		// Fire Geometry plates (vanilla 5-30 mm) = 22 mm like the other Typhoons (tools/fire_armor.js, at build time).
		armor = 250;
		armorStructural = 5;
		armorGlass = 0.89999998;
		armorWheels = 4.9000001;
		minTotalDamageThreshold = 0.2;
		secondaryExplosion = -1;
		fuelExplosionPower = 0.1;
		crewVulnerable = 0;
		crewCrashProtection = 1.35;
		crewExplosionProtection = 0.99989998;
		class HitPoints: HitPoints
		{
			class HitHull: HitHull
			{
				armor = 1;
				material = -1;
				armorComponent = "hit_hull";
				name = "hit_hull_point";
				visual = "-";
				passThrough = 0.5;
				minimalHit = 0.2;
				explosionShielding = 0.60000002;
				radius = 0.25;
			};
			class HitEngine: HitEngine
			{
				armor = 0.5;
				material = -1;
				armorComponent = "hit_engine";
				name = "hit_engine_point";
				visual = "-";
				passThrough = 0.30000001;
				minimalHit = 0.136; // hit >= 17, as on the K-53949
				explosionShielding = 0.2;
				radius = 0.44999999;
				class DestructionEffects
				{
					ammoExplosionEffect = "";
					class Engine_Smoke1
					{
						simulation = "particles";
						type = "SmallWreckSmoke";
						position = "engine_smoke";
						intensity = 0.5;
						interval = 1;
						lifeTime = 60;
					};
					class Engine_Fire: Engine_Smoke1
					{
						type = "SmallFireFPlace";
					};
					class Engine_Sounds: Engine_Smoke1
					{
						simulation = "sound";
						type = "Fire";
					};
					class Engine_Smoke_small1: Engine_Smoke1
					{
						type = "WeaponWreckSmoke";
						position = "engine_fire1";
					};
					class Engine_Smoke_small2: Engine_Smoke_small1
					{
						position = "engine_fire2";
					};
				};
			};
			class HitFuel: HitFuel
			{
				armor = 0.5;
				material = -1;
				armorComponent = "hit_fuel";
				name = "hit_fuel_point";
				visual = "-";
				passThrough = 0.5;
				minimalHit = 0.136; // hit >= 17, as on the K-53949
				explosionShielding = 0.2;
				radius = 0.25;
			};
			class HitLFWheel: HitLFWheel
			{
				radius = 0.3;
				visual = "wheel_1_1_hide";
				armorComponent = "wheel_1_1_hide";
				armor = -250;
				minimalHit = -0.016000001;
				explosionShielding = 4;
				passThrough = 0;
			};
			class HitLF2Wheel: HitLF2Wheel
			{
				radius = 0.3;
				visual = "wheel_1_2_hide";
				armorComponent = "wheel_1_2_hide";
				armor = -250;
				minimalHit = -0.016000001;
				explosionShielding = 4;
				passThrough = 0;
			};
			class HitLMWheel: HitLMWheel
			{
				radius = 0.3;
				visual = "wheel_1_3_hide";
				armorComponent = "wheel_1_3_hide";
				armor = -250;
				minimalHit = -0.016000001;
				explosionShielding = 4;
				passThrough = 0;
			};
			class HitRFWheel: HitRFWheel
			{
				radius = 0.3;
				visual = "wheel_2_1_hide";
				armorComponent = "wheel_2_1_hide";
				armor = -250;
				minimalHit = -0.016000001;
				explosionShielding = 4;
				passThrough = 0;
			};
			class HitRF2Wheel: HitRF2Wheel
			{
				radius = 0.3;
				visual = "wheel_2_2_hide";
				armorComponent = "wheel_2_2_hide";
				armor = -250;
				minimalHit = -0.016000001;
				explosionShielding = 4;
				passThrough = 0;
			};
			class HitRMWheel: HitRMWheel
			{
				radius = 0.3;
				visual = "wheel_2_3_damage";
				armorComponent = "wheel_2_3_hide";
				armor = -250;
				minimalHit = -0.016000001;
				explosionShielding = 4;
				passThrough = 0;
			};
			
			class HitGlass_door_l
			{
				armor = 1.5;
				material = -1;
				name = "glass_door_l";
				visual = "glass_door_l";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.15;
			};
			class HitGlass_door_r
			{
				armor = 1.5;
				material = -1;
				name = "glass_door_r";
				visual = "glass_door_r";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.15;
			};
			class HitGlass_ramp
			{
				armor = 1.5;
				material = -1;
				name = "glass_ramp";
				visual = "glass_ramp";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass_front_l
			{
				armor = 1.5;
				material = -1;
				name = "glass_front_l";
				visual = "glass_front_l";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.15;
			};
			class HitGlass_front_r
			{
				armor = 1.5;
				material = -1;
				name = "glass_front_r";
				visual = "glass_front_r";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.15;
			};
			
			class HitGlass1
			{
				armor = 1.5;
				material = -1;
				name = "glass1";
				visual = "glass1";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass2
			{
				armor = 1.5;
				material = -1;
				name = "glass2";
				visual = "glass2";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass3
			{
				armor = 1.5;
				material = -1;
				name = "glass3";
				visual = "glass3";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass4
			{
				armor = 1.5;
				material = -1;
				name = "glass4";
				visual = "glass4";
				passThrough = 0;
				explosionShielding = 3;
				radius = 0.1;
			};
		};
		wheelDamageThreshold = 0.1;
		wheelDamageRadiusCoef = 0.7;
		wheelDestroyRadiusCoef = 0.5;
		selectionBrakeLights = "brzdove svetlo";
		selectionBackLights = "zadni svetlo";
		driverDoor = "Door_LF";
		cargoDoors[] = {"Door_RF","Door_RF","door_back"};
		class AnimationSources: AnimationSources
		{
			class Door_LF
			{
				source = "door";
				animPeriod = 0.8;
				initPhase = 0;
				sound = "RHS_Ural_Door";
			};
			class Door_RF: Door_LF
			{
				source = "door";
				animPeriod = 0.8;
			};
			class door_back: Door_LF
			{
				source = "door";
				animPeriod = 2.5;
				sound = "";
				soundPosition = "ramp_axis";
			};
			class hatch
			{
				source = "door";
				initPhase = 0;
				animPeriod = 1;
				displayName = "";
				sound = "Van_02_Door_Front";
				soundposition = "Door1_sound";
			};
			class hit_glass_door_l
			{
				hitpoint = "HitGlass_door_l";
				source = "Hit";
			};
			class hit_glass_door_r
			{
				hitpoint = "HitGlass_door_r";
				source = "Hit";
			};
			class hit_glass_ramp
			{
				hitpoint = "HitGlass_ramp";
				source = "Hit";
			};
			class hit_glass_front_l
			{
				hitpoint = "HitGlass_front_l";
				source = "Hit";
			};
			class hit_glass_front_r
			{
				hitpoint = "HitGlass_front_r";
				source = "Hit";
			};
			class hit_glass1
			{
				hitpoint = "HitGlass1";
				source = "Hit";
			};
			class hit_glass2
			{
				hitpoint = "HitGlass2";
				source = "Hit";
			};
			class hit_glass3
			{
				hitpoint = "HitGlass3";
				source = "Hit";
			};
			class hit_glass4
			{
				hitpoint = "HitGlass4";
				source = "Hit";
			};
		};
		class UserActions
		{
			class door3_Open
			{
				displayName = "Открыть люк";
				displayNameDefault = "<img image='\A3\Ui_f\data\IGUI\Cfg\Actions\open_door_ca.paa' size='2.5' />";
				position = "";
				condition = "this doorPhase ""hatch"" < 0.5 and (player in crew this) and ((this getCargoIndex player)==0)";
				statement = "this animateDoor ['hatch', 1]";
				radius = 20;
				showWindow = 0;
				onlyForplayer = "false";
				shortcut = "";
			};
			class door3_Close: door3_Open
			{
				displayName = "Закрыть люк";
				textToolTip = "Close hatch";
				condition = "this doorPhase ""hatch"" > 0.5 and (player in crew this) and ((this getCargoIndex player)==0)";
				statement = "this animateDoor ['hatch', 0]";
			};
		};
		class Exhausts
		{
			class Exhaust1
			{
				position = "exhaust";
				direction = "exhaust_dir";
				effect = "ExhaustEffectHTruck";
			};
		};
		initCargoAngleY = 185;
		simulation = "CarX";
		wheelCircumference = 3.51386;
		brakeIdleSpeed = 2.5;
		maxSpeed = 107;
		normalSpeedForwardCoef = 0.75;
		slowSpeedForwardCoef = 0.44999999;
		turnCoef = 2.8;
		terrainCoef = 1.5;
		dampersBumpCoef = 4.5;
		differentialType = "all_limited";
		frontRearSplit = 0.34999999;
		frontBias = 1.3;
		rearBias = 1.3;
		centreBias = 1.3;
		clutchStrength = 50;
		maxOmega = 251.327;
		minOmega = 83.775803;
		enginePower = 450;
		peakTorque = 3000;
		idleRPM = 800;
		redRPM = 2400;
		thrustDelay = 0.5;
		engineMOI = 7;
		dampingRateFullThrottle = 0.1;
		dampingRateZeroThrottleClutchEngaged = 3;
		dampingRateZeroThrottleClutchDisengaged = 0.1;
		torqueCurve[] = {{"(0/2300)","(0/2260)"},{"(1000/2300)","(1625/2260)"},{"(1400/2300)","(2100/2260)"},{"(1500/2300)","(2200/2260)"},{"(1550/2300)","(2260/2260)"},{"(1600/2300)","(2200/2260)"},{"(2300/2300)","(1700/2260)"},{"(4700/2300)","(0/2260)"}};
		changeGearMinEffectivity[] = {0.5,0.15,0.97,0.97,0.97,0.97,0.97,0.985};
		class complexGearbox
		{
			GearboxRatios[] = {"R1",-3,"N",0,"D1",3.43,"D2",2.01,"D3",1.42,"D4",1,"D5",0.83,"D6",0.59};
			TransmissionRatios[] = {"High",8};
			AmphibiousRatios[] = {"R1",-10,"N",0,"D1",20};
			gearBoxMode = "auto";
			moveOffGear = 1;
			driveString = "D";
			neutralString = "N";
			reverseString = "R";
		};
		switchTime = 0.5;
		latency = 1;
		accelAidForceCoef = 4;
		accelAidForceYOffset = -1.5;
		accelAidForceSpd = 2.5;
		antiRollbarForceCoef = 2;
		antiRollbarForceLimit = 2;
		antiRollbarSpeedMin = 15;
		antiRollbarSpeedMax = 65;
		class Wheels
		{
			class L1
			{
				side = "left";
				suspTravelDirection[] = {-0.125,-1,0};
				boneName = "wheel_1_1_damper";
				center = "wheel_1_1_axis";
				boundary = "wheel_1_1_bound";
				steering = 1;
				width = 0.35;
				mass = 187.5;
				Moi = 60;
				dampingRate = 1;
				dampingRateInAir = 4400;
				dampingRateDamaged = 10;
				dampingRateDestroyed = 1000;
				maxBrakeTorque = 45000;
				maxHandBrakeTorque = 0;
				suspForceAppPointOffset = "wheel_1_1_axis";
				tireForceAppPointOffset = "wheel_1_1_axis";
				maxCompression = 0.1125;
				maxDroop = 0.15;
				sprungMass = 5531;	// ACH 2026-12-09: сумма по колёсам = масса 26500 (по центру масс)
				springStrength = 350000;
				springDamperRate = 54300;
				longitudinalStiffnessPerUnitGravity = 10000;
				latStiffX = 25;
				latStiffY = 180;
				frictionVsSlipGraph[] = {{0,1},{0.5,1},{1,1}};
			};
			class L2: L1
			{
				sprungMass = 4122;
				boneName = "wheel_1_2_damper";
				center = "wheel_1_2_axis";
				boundary = "wheel_1_2_bound";
				suspForceAppPointOffset = "wheel_1_2_axis";
				tireForceAppPointOffset = "wheel_1_2_axis";
				steering = 0;
				springStrength = 225000;
				springDamperRate = 42800;
				maxBrakeTorque = 16000;
				maxHandBrakeTorque = 16000;
				frictionVsSlipGraph[] = {{0,0.5},{0.1,1},{0.5,0.75}};
			};
			class L3: L2
			{
				sprungMass = 3597;
				springDamperRate = 40000;
				boneName = "wheel_1_3_damper";
				center = "wheel_1_3_axis";
				boundary = "wheel_1_3_bound";
				suspForceAppPointOffset = "wheel_1_3_axis";
				tireForceAppPointOffset = "wheel_1_3_axis";
			};
			class R1: L1
			{
				side = "right";
				suspTravelDirection[] = {0.125,-1,0};
				boneName = "wheel_2_1_damper";
				center = "wheel_2_1_axis";
				boundary = "wheel_2_1_bound";
				suspForceAppPointOffset = "wheel_2_1_axis";
				tireForceAppPointOffset = "wheel_2_1_axis";
			};
			class R2: R1
			{
				sprungMass = 4122;
				boneName = "wheel_2_2_damper";
				center = "wheel_2_2_axis";
				boundary = "wheel_2_2_bound";
				suspForceAppPointOffset = "wheel_2_2_axis";
				tireForceAppPointOffset = "wheel_2_2_axis";
				steering = 0;
				springStrength = 225000;
				springDamperRate = 42800;
				maxBrakeTorque = 16000;
				maxHandBrakeTorque = 16000;
				frictionVsSlipGraph[] = {{0,0.5},{0.1,1},{0.5,0.75}};
			};
			class R3: R2
			{
				sprungMass = 3597;
				springDamperRate = 40000;
				boneName = "wheel_2_3_damper";
				center = "wheel_2_3_axis";
				boundary = "wheel_2_3_bound";
				suspForceAppPointOffset = "wheel_2_3_axis";
				tireForceAppPointOffset = "wheel_2_3_axis";
			};
		};
		class RenderTargets
		{
			class mirror_Left
			{
				renderTarget = "rendertarget0";
				class CameraView1
				{
					pointPosition = "pip0_pos";
					pointDirection = "pip0_dir";
					renderVisionMode = 0;
					renderQuality = 2;
					fov = 0.7;
				};
			};
			class mirror_Right
			{
				renderTarget = "rendertarget1";
				class CameraView1
				{
					pointPosition = "pip1_pos";
					pointDirection = "pip1_dir";
					renderVisionMode = 0;
					renderQuality = 2;
					fov = 0.7;
				};
			};
		};
		extCameraPosition[] = {0.5,2.4,-12};
		camShakeCoef = 0.8;
		typicalCargo[] = {"B_Crew_F","B_Crew_F","B_Crew_F"};
		hasGunner = 0;
		driverRightHandAnimName = "";
		driverAction = "Truck_Driver";
		cargoAction[] = 
		{
			"passenger_apc_narrow_generic03",
			"passenger_generic01_leanright",
			"passenger_apc_generic01",
			"passenger_apc_generic01",
			"passenger_apc_generic03",
			"passenger_apc_narrow_generic01",
			"passenger_generic01_leanleft",
			"passenger_apc_generic03",
			"passenger_apc_narrow_generic02",
			"passenger_apc_generic02",
			"passenger_apc_generic01",
			"passenger_generic01_foldhands"
		};
		getInAction = "GetInMRAP_01";
		getOutAction = "GetOutLow";
		cargoIsCoDriver[] = {0,0,0};
		cargoGetInAction[] = {"GetInHemttBack","GetInHemttBack","GetInHemttBack"};
		cargoGetOutAction[] = {"GetOutHighZamak","GetOutHighZamak","GetOutHighZamak"};
		hideWeaponsDriver = 1;
		hideWeaponsCargo = 1;
		driverCompartments = "Compartment1";
		cargoCompartments[] = {"Compartment2","Compartment2","Compartment2","Compartment2","Compartment2","Compartment2"};
		showNVGCargo[] = {0,1};
		soundAttenuationCargo[] = {1,0};
		class Reflectors
		{
			class Left
			{
				color[] = {1000,1000,1000};
				ambient[] = {5,5,5};
				position = "Light_L";
				direction = "Light_L_end";
				hitpoint = "Light_L";
				selection = "Light_L";
				size = 2;
				innerAngle = 22;
				outerAngle = 35;
				coneFadeCoef = 1;
				intensity = 300;
				useFlare = 0;
				dayLight = 0;
				flareSize = 2.5;
				flareMaxDistance = 1500;
				class Attenuation
				{
					start = 0;
					constant = 0.5;
					linear = 0.1;
					quadratic = 1;
					hardLimitStart = 1000;
					hardLimitEnd = 1500;
				};
			};
			class Right: Left
			{
				position = "Light_R";
				direction = "Light_R_end";
				hitpoint = "Light_R";
				selection = "Light_R";
			};
		};
		aggregateReflectors[] = {"Left","Right"};
		class ViewPilot: ViewPilot
		{
			initAngleX = -15;
		};
		class CargoTurret;
		class Turrets
		{
			class CargoTurret_1: CargoTurret
			{
				attenuationEffectType = "CarAttenuation";
				disableSoundAttenuation = 0;
				gunnerName = "Пассажир";
				memoryPointsGetInGunner = "pos codriver";
				memoryPointsGetInGunnerDir = "pos codriver dir";
				proxyIndex = 2;
				gunnerAction = "passenger_apc_narrow_generic03still_ns";
				gunnerinAction = "passenger_apc_narrow_generic03still_ns";
				gunnerCompartments = "Compartment1";
				gunnerGetOutAction = "GetOutHelicopterCargo";
				gunnerGetInAction = "GetInMRAP_01";
				maxTurn = 85;
				minTurn = -85;
				minElev = -30;
				isPersonTurret = 0;
				LODTurnedIn = 1;
				LODTurnedOut = 1100;
				LODOpticsIn = 1100;
				hideWeaponsGunner = 1;
				gunnerDoor = "Door_RF";
			};
			class CargoTurret2: CargoTurret_1
			{
				attenuationEffectType = "CarAttenuation";
				disableSoundAttenuation = 0;
				gunnerName = "Пассажир";
				memoryPointsGetInGunner = "pos codriver";
				memoryPointsGetInGunnerDir = "pos codriver dir";
				proxyIndex = 1;
				gunnerAction = "passenger_apc_narrow_generic03still_ns";
				gunnerinAction = "passenger_apc_narrow_generic03still_ns";
				gunnerCompartments = "Compartment1";
				gunnerGetOutAction = "GetOutHelicopterCargo";
				gunnerGetInAction = "GetInMRAP_01";
				maxTurn = 85;
				minTurn = -85;
				minElev = -30;
				isPersonTurret = 0;
				LODTurnedIn = 1;
				LODTurnedOut = 1100;
				LODOpticsIn = 1100;
				hideWeaponsGunner = 1;
				gunnerDoor = "Door_RF";
			};
		};
		castCargoShadow = 1;
		transportSoldier = 12;
		cargoProxyIndexes[] = {3,4,5,6,7,8,9,10,11,12,13,14};
		getInProxyOrder[] = {1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16};
		class Damage
		{
			tex[] = {};
			mat[] = 
			{
				"ACH_Typhoon\data\ACH_Typhoon_U63095_ext1.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_destruct.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_ext2.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_destruct.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_int.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_int_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_int_destruct.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_cabin.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_destruct.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_reflectors.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_reflectors_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_reflectors_destruct.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_U63095_glass.rvmat",
				"A3\soft_f_beta\Truck_02\Data\Truck_02_glass_damage.rvmat",
				"A3\soft_f_beta\Truck_02\Data\Truck_02_glass_damage.rvmat"
			};
		};
		hiddenSelections[] = {"Camo1","Camo2","camo3"};
		hiddenSelectionsTextures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_green1_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_green1_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_green1_co.paa"};
		class Library{};
		class TextureSources
		{
			class green
			{
				displayName = "Зелёный";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_green1_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_green1_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_green1_co.paa"};
			};
			class olive
			{
				displayName = "Олива";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_olive_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_olive_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_olive_co.paa"};
			};
			class sand
			{
				displayName = "Пустынный";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_sand_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_sand_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_sand_co.paa"};
			};
			class russian
			{
				displayName = "Российский";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_russian_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_russian_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_russian_co.paa"};
			};
			class winter
			{
				displayName = "Зимний";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_winter_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_winter_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_winter_co.paa"};
			};
			class cdf
			{
				displayName = "ЧСО";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_cdf_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_cdf_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_cdf_co.paa"};
			};
			class chdkz
			{
				displayName = "ЧДКЗ";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_chdkz_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_chdkz_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_chdkz_co.paa"};
			};
			class field
			{
				displayName = "Полевой";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_field_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_field_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_field_co.paa"};
			};
			class grey
			{
				displayName = "Серый";
				author = "ACH";
				textures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_grey_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_grey_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_grey_co.paa"};
			};
		};
		attenuationEffectType = "CarAttenuation";
		soundGetIn[] = {"A3\Sounds_F_EPB\Tracked\noises\get_in_out",0.56234133,1};
		soundGetOut[] = {"A3\Sounds_F_EPB\Tracked\noises\get_in_out",0.56234133,1,20};
		soundTurnIn[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundTurnOut[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundTurnInInternal[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundTurnOutInternal[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundDammage[] = {"",0.56234133,1};
		BushCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_01",0.63095737,1,100};
		BushCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_02",0.63095737,1,100};
		BushCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_03",0.63095737,1,100};
		soundBushCrash[] = {"BushCrash1",0.33,"BushCrash2",0.33,"BushCrash3",0.33};
		buildCrash0[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",3.1622777,1,200};
		buildCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",3.1622777,1,200};
		buildCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",3.1622777,1,200};
		buildCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",3.1622777,1,200};
		buildCrash4[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",3.1622777,1,200};
		buildCrash5[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",3.1622777,1,200};
		soundBuildingCrash[] = {"buildCrash0",0.166,"buildCrash1",0.166,"buildCrash2",0.166,"buildCrash3",0.166,"buildCrash4",0.166,"buildCrash5",0.166};
		woodCrash0[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",3.1622777,1,200};
		woodCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",3.1622777,1,200};
		woodCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",3.1622777,1,200};
		woodCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",3.1622777,1,200};
		woodCrash4[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",3.1622777,1,200};
		woodCrash5[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",3.1622777,1,200};
		soundWoodCrash[] = {"woodCrash0",0.166,"woodCrash1",0.166,"woodCrash2",0.166,"woodCrash3",0.166,"woodCrash4",0.166,"woodCrash5",0.166};
		ArmorCrash0[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",3.1622777,1,200};
		ArmorCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",3.1622777,1,200};
		ArmorCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",3.1622777,1,200};
		ArmorCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",3.1622777,1,200};
		ArmorCrash4[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",3.1622777,1,200};
		ArmorCrash5[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",3.1622777,1,200};
		soundArmorCrash[] = {"ArmorCrash0",0.166,"ArmorCrash1",0.166,"ArmorCrash2",0.166,"ArmorCrash3",0.166,"ArmorCrash4",0.166,"ArmorCrash5",0.166};
		soundEngineOnInt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Int_Start",0.501187,1};
		soundEngineOnExt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Ext_Start",1.99526,1,50};
		soundEngineOffInt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Int_stop",0.398107,1};
		soundEngineOffExt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Ext_stop",1.99526,1,50};
		class sounds
		{
			soundSetsExt[] = {"Truck_02_Engine_RPM0_EXT_SoundSet","Truck_02_Engine_RPM1_EXT_SoundSet","Truck_02_Engine_RPM2_EXT_SoundSet","Truck_02_Engine_RPM3_EXT_SoundSet","Truck_02_Engine_RPM4_EXT_SoundSet","Truck_02_Rattling_EXT_SoundSet","Truck_02_Stress_EXT_SoundSet","Truck_02_Tires_Rock_Fast_EXT_SoundSet","Truck_02_Tires_Grass_Fast_EXT_SoundSet","Truck_02_Tires_Sand_Fast_EXT_SoundSet","Truck_02_Tires_Gravel_Fast_EXT_SoundSet","Truck_02_Tires_Mud_Fast_EXT_SoundSet","Truck_02_Tires_Asphalt_Fast_EXT_SoundSet","Truck_02_Tires_Water_Fast_EXT_SoundSet","Truck_02_Tires_Rock_Slow_EXT_SoundSet","Truck_02_Tires_Grass_Slow_EXT_SoundSet","Truck_02_Tires_Sand_Slow_EXT_SoundSet","Truck_02_Tires_Gravel_Slow_EXT_SoundSet","Truck_02_Tires_Mud_Slow_EXT_SoundSet","Truck_02_Tires_Asphalt_Slow_EXT_SoundSet","Truck_02_Tires_Water_Slow_EXT_SoundSet","Truck_02_Tires_Turn_Hard_EXT_SoundSet","Truck_02_Tires_Turn_Soft_EXT_SoundSet","Truck_02_Tires_Brake_Hard_EXT_SoundSet","Truck_02_Tires_Brake_Soft_EXT_SoundSet"};
			soundSetsInt[] = {"Truck_02_Engine_RPM0_INT_SoundSet","Truck_02_Engine_RPM1_INT_SoundSet","Truck_02_Engine_RPM2_INT_SoundSet","Truck_02_Engine_RPM3_INT_SoundSet","Truck_02_Engine_RPM4_INT_SoundSet","Truck_02_Rattling_INT_SoundSet","Truck_02_Stress_INT_SoundSet","Truck_02_Tires_Rock_Fast_INT_SoundSet","Truck_02_Tires_Grass_Fast_INT_SoundSet","Truck_02_Tires_Sand_Fast_INT_SoundSet","Truck_02_Tires_Gravel_Fast_INT_SoundSet","Truck_02_Tires_Mud_Fast_INT_SoundSet","Truck_02_Tires_Asphalt_Fast_INT_SoundSet","Truck_02_Tires_Water_Fast_INT_SoundSet","Truck_02_Tires_Rock_Slow_INT_SoundSet","Truck_02_Tires_Grass_Slow_INT_SoundSet","Truck_02_Tires_Sand_Slow_INT_SoundSet","Truck_02_Tires_Gravel_Slow_INT_SoundSet","Truck_02_Tires_Mud_Slow_INT_SoundSet","Truck_02_Tires_Asphalt_Slow_INT_SoundSet","Truck_02_Tires_Water_Slow_INT_SoundSet","Truck_02_Tires_Turn_Hard_INT_SoundSet","Truck_02_Tires_Turn_Soft_INT_SoundSet","Truck_02_Tires_Brake_Hard_INT_SoundSet","Truck_02_Tires_Brake_Soft_INT_SoundSet"};
		};
	};
	class ACH_Typhoon_U63095_B: ACH_Typhoon_U63095_base
	{
		side = 1;
		scope = 2;
		scopeCurator = 2;
		faction = "rhsgref_faction_cdf_ground_b";
		crew = "rhs_msv_crew";
		typicalCargo[] = {"rhs_msv_crew"};
		hiddenSelectionsTextures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_cdf_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_cdf_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_cdf_co.paa"};
	};
	class ACH_Typhoon_U63095: ACH_Typhoon_U63095_base
	{
		side = 0;
		scope = 2;
		scopeCurator = 2;
		faction = "rhs_faction_vpvo";
		crew = "rhs_msv_crew";
		typicalCargo[] = {"rhs_msv_crew"};
	};
	class ACH_Typhoon_U63095_I: ACH_Typhoon_U63095_base
	{
		side = 2;
		scope = 2;
		scopeCurator = 2;
		faction = "rhsgref_faction_cdf_ground";
		crew = "rhs_msv_crew";
		typicalCargo[] = {"rhs_msv_crew"};
		hiddenSelectionsTextures[] = {"\ACH_Typhoon\data\ACH_Typhoon_U63095_ext1_chdkz_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_ext2_chdkz_co.paa","\ACH_Typhoon\data\ACH_Typhoon_U63095_cabin_chdkz_co.paa"};
	};
};
