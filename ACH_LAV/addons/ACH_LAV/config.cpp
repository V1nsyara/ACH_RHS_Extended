// ACH_LAV: LAV-25 и LAV-25 HQ. Основа — UK3CB Factions LAV (3 Commando Brigade), перенесено с разрешения автора.
// Первичный вариант создан src/tools/import.js, дальше правится руками.
class CfgMovesBasic
{
	class DefaultDie;
	class ManActions
	{
		ACH_LAV_Driver="ACH_LAV_Driver";
		ACH_LAV_Driver_out="ACH_LAV_Driver_out";
		ACH_LAV_Gunner="ACH_LAV_Gunner";
		ACH_LAV_Gunner_out="ACH_LAV_Gunner_out";
		ACH_LAV_Gunner2="ACH_LAV_Gunner2";
		ACH_LAV_Commander="ACH_LAV_Commander";
		ACH_LAV_Commander_out="ACH_LAV_Commander_out";
		ACH_LAV_CommanderIn="ACH_LAV_CommanderIn";
		ACH_LAV_GPMG_CommanderIn="ACH_LAV_GPMG_CommanderIn";
		ACH_LAV_Cargo_Rear="ACH_LAV_Cargo_Rear";
		ACH_LAV_Cargo_FFV_Rear="ACH_LAV_Cargo_FFV_Rear";
		ACH_LAV_HQ_Cargo_Rear="ACH_LAV_HQ_Cargo_Rear";
		ACH_LAV_HQ_BatCom_FFV="ACH_LAV_HQ_BatCom_FFV";
		ACH_LAV_HQ_RadioOp_FFV="ACH_LAV_HQ_RadioOp_FFV";
		ACH_LAV_HQ_Commander="ACH_LAV_HQ_Commander";
	};
};
class CfgMovesMaleSdr: CfgMovesBasic
{
	class States
	{
		class Crew;
		// Неиспользуемое состояние первым новым классом блока: без него позы сдвигаются на одно (wiki 08, Чаборз)
		class ACH_LAV_Anchor: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_driver.rtm";
		};
		class ACH_LAV_KIA_Driver: DefaultDie
		{
			actions="DeadActions";
			file="\ACH_LAV\anim\ACH_LAV_lav25_driver_kia.rtm";
			speed=0.5;
			looped=0;
			terminal=1;
			soundEnabled=0;
			connectTo[]=
			{
				"DeadState",
				0.1
			};
		};
		class ACH_LAV_KIA_Gunner: DefaultDie
		{
			actions="DeadActions";
			file="\ACH_LAV\anim\ACH_LAV_lav25_gunner_kia.rtm";
			speed=0.5;
			looped=0;
			terminal=1;
			soundEnabled=0;
			connectTo[]=
			{
				"DeadState",
				0.1
			};
		};
		class ACH_LAV_KIA_Gunner2: ACH_LAV_KIA_Gunner
		{
			file="\ACH_LAV\anim\ACH_LAV_abrams_commanderout_kia.rtm";
		};
		class ACH_LAV_KIA_Commander: DefaultDie
		{
			actions="DeadActions";
			file="\ACH_LAV\anim\ACH_LAV_lav25_commander_kia.rtm";
			speed=0.5;
			looped=0;
			terminal=1;
			soundEnabled=0;
			connectTo[]=
			{
				"DeadState",
				0.1
			};
		};
		class ACH_LAV_KIA_Cargo_Rear: DefaultDie
		{
			actions="DeadActions";
			file="\ACH_LAV\anim\ACH_LAV_stryker_cargo01_kia.rtm";
			connectTo[]=
			{
				"Unconscious",
				0.1
			};
			speed=0.5;
			looped=0;
			terminal=1;
			soundEnabled=0;
		};
		class ACH_LAV_Driver: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_driver.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Driver",
				1
			};
			leftHandIKCurve[]={1};
			rightHandIKCurve[]={1};
			leftHandIKBeg=1;
			leftHandIKEnd=1;
		};
		class ACH_LAV_Driver_out: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_driver_turnout.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Driver",
				1
			};
		};
		class ACH_LAV_Gunner: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_gunner.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Gunner",
				1
			};
		};
		class ACH_LAV_Gunner_out: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_gunner_turnout.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Gunner",
				1
			};
		};
		class ACH_LAV_Gunner2: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_abrams_commanderout.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Gunner2",
				1
			};
		};
		class ACH_LAV_Commander: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_commander.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Commander",
				1
			};
		};
		class ACH_LAV_Commander_out: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_commander_turnout.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Commander",
				1
			};
		};
		class ACH_LAV_CommanderIn: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_commanderin.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
		class ACH_LAV_GPMG_CommanderIn: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_gpmg_commanderin.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
		class ACH_LAV_Cargo_Rear: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_cargo_rear.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
		class ACH_LAV_Cargo_FFV_Rear: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lav25_cargo_ffv_rear.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
		class ACH_LAV_HQ_Cargo_Rear: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lavhq_cargo_rear.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
		class ACH_LAV_HQ_BatCom_FFV: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lavhq_batcom_ffv.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
		class ACH_LAV_HQ_RadioOp_FFV: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lavhq_radiooperator_ffv.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
		class ACH_LAV_HQ_Commander: Crew
		{
			file="\ACH_LAV\anim\ACH_LAV_lavhq_commander.rtm";
			interpolateTo[]=
			{
				"ACH_LAV_KIA_Cargo_Rear",
				1
			};
			speed=1e+010;
		};
	};
};
class CfgPatches
{
	class ACH_LAV
	{
		name="ACH LAV-25";
		author="3 Commando Brigade";
		units[]=
		{
			"ACH_LAV_25_USMC_D","ACH_LAV_25_USMC_WD","ACH_LAV_25_HIDF","ACH_LAV_25_CW",
			"ACH_LAV_25HQ_USMC_D","ACH_LAV_25HQ_USMC_WD","ACH_LAV_25HQ_HIDF","ACH_LAV_25HQ_CW",
			"ACH_LAV_AD_Stinger_USMC_D","ACH_LAV_AD_Stinger_USMC_WD","ACH_LAV_AD_Stinger_HIDF"
		};
		weapons[]={"ACH_LAV_weap_M242","ACH_LAV_weap_M240C","ACH_LAV_weap_M240veh","ACH_LAV_AD_weap_GAU12","ACH_LAV_AD_weap_Stinger"};
		requiredVersion=0.1;
		requiredAddons[]=
		{
			"A3_Armor_F_Beta","A3_Soft_F","A3_Weapons_F","A3_Sounds_F",
			"rhs_main","rhs_optics","rhs_c_heavyweapons",
			"rhsusf_main","rhsusf_c_heavyweapons","rhsusf_c_weapons","rhsusf_c_airweapons","rhsusf_c_troops",
			"rhsgref_main","rhsgref_c_troops"
		};
	};
};
class CfgFunctions
{
	class ACH_LAV
	{
		class ACH_LAV
		{
			file="\ACH_LAV\functions";
			class initVehicle {};
			class init25 {};
			class init25HQ {};
			class initAD {};
			class adFired {};
			class addCargoHatches {};
			class getInOut {};
			class waterLoop {};
			class animateAntenna {};
			class disableRandomize {};
			class showRandomItems {};
		};
	};
};
class RscControlsGroup
{
	class VScrollbar;
	class HScrollbar;
};
class RscPicture;
class RscText;
class RscOpticsText;
class RscOpticsValue;
class RscInGameUI
{
	class RscUnitInfo;
	class RscOptics_ACH_LAV: RscUnitInfo
	{
		idd=300;
		controls[]=
		{
			"CA_Zeroing",
			"CA_IGUI_elements_group"
		};
		class CA_IGUI_elements_group: RscControlsGroup
		{
			idc=170;
			class VScrollbar: VScrollbar
			{
				width=0;
			};
			class HScrollbar: HScrollbar
			{
				height=0;
			};
			x="0 * (0.01875 * SafezoneH) + (SafezoneX + ((SafezoneW - SafezoneH) / 2))";
			y="0 * (0.025 * SafezoneH) + (SafezoneY)";
			w="53.5 * (0.01875 * SafezoneH)";
			h="40 * (0.025 * SafezoneH)";
			class controls
			{
				class CA_HorizontalCompass: RscPicture
				{
					IDC=207;
					type=105;
					font="EtelkaMonospacePro";
					textSize="0.028*SafezoneH";
					style=1;
					color[]={0.94999999,0.94999999,0.94999999,1};
					x="9.04 * (0.01875 * SafezoneH)";
					y="0.0 * (0.025 * SafezoneH)";
					w="35.18 * (0.01875 * SafezoneH)";
					h="2 * (0.025 * SafezoneH)";
					imageHull="A3\Ui_f\data\IGUI\RscIngameUI\RscOptics\horizontalCompassHull.paa";
					imageTurret="A3\Ui_f\data\IGUI\RscIngameUI\RscOptics\horizontalCompassTurret.paa";
					imageObsTurret="A3\Ui_f\data\IGUI\RscIngameUI\RscOptics\horizontalCompassObsTurret.paa";
					imageGun="#(rgb,8,8,3)color(0,0,0,0)";
				};
				class CA_Heading: RscText
				{
					idc=156;
					style=2;
					sizeEx="0.032*SafezoneH";
					shadow=0;
					font="EtelkaMonospacePro";
					colorText[]={0.94999999,0.94999999,0.94999999,1};
					text="015";
					x="25.15 * (0.01875 * SafezoneH)";
					y="2.25 * (0.025 * SafezoneH)";
					w="3 * (0.01875 * SafezoneH)";
					h="1.2 * (0.025 * SafezoneH)";
				};
			};
		};
	};
	class RscOptics_ACH_LAV_Gun: RscUnitInfo
	{
		idd=300;
		controls[]=
		{
			"CA_Zeroing",
			"CA_DistanceText",
			"CA_Distance",
			"CA_IGUI_elements_group"
		};
		class CA_DistanceText: RscOpticsText
		{
			idc=-1;
			style=2;
			colorText[]={1,0,0,1};
			x=0;
			y="(SafezoneY+SafezoneH) - 0.05";
			w=1;
			h=0.050000001;
		};
		class CA_Distance: RscOpticsValue
		{
			idc=198;
			style=2;
			colorText[]={1,0.15000001,0.15000001,0.64999998};
			shadow=0;
			font="EtelkaMonospacePro";
			x=0;
			y="(SafezoneY+SafezoneH) - 0.195";
			w=1;
			h=0.050000001;
		};
		class CA_IGUI_elements_group: RscControlsGroup
		{
			idc=170;
			class VScrollbar: VScrollbar
			{
				width=0;
			};
			class HScrollbar: HScrollbar
			{
				height=0;
			};
			x="0 * (0.01875 * SafezoneH) + (SafezoneX + ((SafezoneW - SafezoneH) / 2))";
			y="0 * (0.025 * SafezoneH) + (SafezoneY)";
			w="53.5 * (0.01875 * SafezoneH)";
			h="40 * (0.025 * SafezoneH)";
			class controls
			{
				class CA_HorizontalCompass: RscPicture
				{
					IDC=207;
					type=105;
					font="EtelkaMonospacePro";
					textSize="0.028*SafezoneH";
					style=1;
					color[]={0.94999999,0.94999999,0.94999999,1};
					x="9.04 * (0.01875 * SafezoneH)";
					y="0.0 * (0.025 * SafezoneH)";
					w="35.18 * (0.01875 * SafezoneH)";
					h="2 * (0.025 * SafezoneH)";
					imageHull="A3\Ui_f\data\IGUI\RscIngameUI\RscOptics\horizontalCompassHull.paa";
					imageTurret="A3\Ui_f\data\IGUI\RscIngameUI\RscOptics\horizontalCompassTurret.paa";
					imageObsTurret="A3\Ui_f\data\IGUI\RscIngameUI\RscOptics\horizontalCompassObsTurret.paa";
					imageGun="#(rgb,8,8,3)color(0,0,0,0)";
				};
				class CA_Heading: RscText
				{
					idc=156;
					style=2;
					sizeEx="0.032*SafezoneH";
					shadow=0;
					font="EtelkaMonospacePro";
					colorText[]={0.94999999,0.94999999,0.94999999,1};
					text="015";
					x="25.15 * (0.01875 * SafezoneH)";
					y="2.25 * (0.025 * SafezoneH)";
					w="3 * (0.01875 * SafezoneH)";
					h="1.2 * (0.025 * SafezoneH)";
				};
			};
		};
	};
};
class DefaultEventHandlers;
class WeaponFireGun;
class WeaponCloudsGun;
class WeaponFireMGun;
class WeaponCloudsMGun;
class RCWSOptics;
class SensorTemplateIR;
class SensorTemplateVisual;
	// >>> ACH_LAV_AD externals
class DefaultVehicleSystemsDisplayManagerLeft
{
	class components;
};
class DefaultVehicleSystemsDisplayManagerRight
{
	class components;
};
class VehicleSystemsTemplateLeftGunner: DefaultVehicleSystemsDisplayManagerLeft
{
	class components;
};
class VehicleSystemsTemplateRightGunner: DefaultVehicleSystemsDisplayManagerRight
{
	class components;
};
class VehicleSystemsTemplateLeftCommander: DefaultVehicleSystemsDisplayManagerLeft
{
	class components;
};
class VehicleSystemsTemplateRightCommander: DefaultVehicleSystemsDisplayManagerRight
{
	class components;
};
class SensorTemplateActiveRadar;
class SensorTemplateDataLink;
	// <<< ACH_LAV_AD externals
	// >>> ACH_LAV_AD sounds
class CfgSoundShaders
{
	class ACH_LAV_AD_GAU12_closeShot_SoundShader
	{
		samples[]=
		{
			{
				"\ACH_LAV\sounds\ad_gau12_close_1.ogg",
				1
			},
			{
				"\ACH_LAV\sounds\ad_gau12_close_2.ogg",
				1
			},
			{
				"\ACH_LAV\sounds\ad_gau12_close_3.ogg",
				1
			}
		};
		volume=1;
		range=200;
		rangeCurve[]=
		{
			{0,0},
			{3.5,0},
			{6,1},
			{100,1},
			{200,0}
		};
	};
	class ACH_LAV_AD_GAU12_midShot_SoundShader
	{
		samples[]=
		{
			{
				"\ACH_LAV\sounds\ad_gau12_mid_1.ogg",
				1
			},
			{
				"\ACH_LAV\sounds\ad_gau12_mid_2.ogg",
				1
			},
			{
				"\ACH_LAV\sounds\ad_gau12_mid_3.ogg",
				1
			}
		};
		volume=1;
		range=650;
		rangeCurve[]=
		{
			{0,0},
			{3.5,0},
			{6,0.2},
			{160,1},
			{450,1},
			{650,0}
		};
	};
	class ACH_LAV_AD_GAU12_tailDistant_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\weapons_vehicles\cannon_30mm\Autocannon30mmTurret_taildistant",
				1
			}
		};
		volume=1.4125376;
		range=700;
		rangeCurve[]=
		{
			{0,0},
			{300,0.5},
			{450,1},
			{700,0}
		};
		limitable=1;
	};
	class ACH_LAV_AD_GAU12_tailForest_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\weapons_vehicles\cannon_30mm\Autocannon30mmTurret_tailforest",
				1
			}
		};
		volume="(1-interior/1.4)*forest/3";
		range=700;
		rangeCurve[]=
		{
			{0,0},
			{12,0},
			{30,1},
			{450,0.69999999},
			{700,0}
		};
		limitable=1;
	};
	class ACH_LAV_AD_GAU12_tailHouses_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\weapons_vehicles\cannon_30mm\Autocannon30mmTurret_tailhouses",
				1
			}
		};
		volume="(1-interior/1.4)*houses/3";
		range=700;
		rangeCurve[]=
		{
			{0,0},
			{12,0},
			{30,1},
			{200,0.5},
			{450,0.34999999},
			{700,0}
		};
		limitable=1;
	};
	class ACH_LAV_AD_GAU12_tailMeadows_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\weapons_vehicles\cannon_30mm\Autocannon30mmTurret_tailmeadows",
				1
			}
		};
		volume="(1-interior/1.4)*(meadows/2 max sea/2)/3";
		range=700;
		rangeCurve[]=
		{
			{0,0},
			{12,0},
			{30,1},
			{450,0.69999999},
			{700,0}
		};
		limitable=1;
	};
	class ACH_LAV_AD_GAU12_tailTrees_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\weapons_vehicles\cannon_30mm\Autocannon30mmTurret_tailtrees",
				1
			}
		};
		volume="(1-interior/1.4)*trees/3";
		range=700;
		rangeCurve[]=
		{
			{0,0},
			{12,0},
			{30,1},
			{450,0.69999999},
			{700,0}
		};
		limitable=1;
	};
	class ACH_LAV_AD_Stinger_tailForest_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailForest_01",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailForest_02",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailForest_03",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailForest_04",
				1
			}
		};
		volume="forest";
		range=2500;
		limitation=1;
		rangeCurve[]=
		{
			{0,0},
			{12,0},
			{30,1},
			{250,1},
			{2500,0}
		};
	};
	class ACH_LAV_AD_Stinger_tailMeadows_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailMeadows_01",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailMeadows_02",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailMeadows_03",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailMeadows_04",
				1
			}
		};
		volume="meadows max sea/2";
		range=2500;
		limitation=1;
		rangeCurve[]=
		{
			{0,0},
			{12,0},
			{30,1},
			{250,1},
			{2500,0}
		};
	};
	class ACH_LAV_AD_Stinger_tailHouses_SoundShader
	{
		samples[]=
		{
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailHouses_01",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailHouses_02",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailHouses_03",
				1
			},
			{
				"A3\Sounds_F\arsenal\explosives\shells\ShellLightA_tailHouses_04",
				1
			}
		};
		volume="houses";
		range=2500;
		limitation=1;
		rangeCurve[]=
		{
			{0,0},
			{12,0},
			{30,1},
			{250,1},
			{2500,0}
		};
	};
};
class CfgSoundSets
{
	class ACH_LAV_AD_GAU12_Shot_SoundSet
	{
		soundShaders[]=
		{
			"ACH_LAV_AD_GAU12_closeShot_SoundShader",
			"ACH_LAV_AD_GAU12_midShot_SoundShader"
		};
		volumeFactor=1.6;
		volumeCurve="InverseSquare2Curve";
		spatial=1;
		doppler=0;
		loop=0;
		sound3DProcessingType="WeaponMediumShot3DProcessingType";
		distanceFilter="weaponShotDistanceFreqAttenuationFilter";
		occlusionFactor=0.5;
		obstructionFactor=0.30000001;
	};
	class ACH_LAV_AD_GAU12_Tail_SoundSet
	{
		soundShaders[]=
		{
			"ACH_LAV_AD_GAU12_tailDistant_SoundShader",
			"ACH_LAV_AD_GAU12_tailForest_SoundShader",
			"ACH_LAV_AD_GAU12_tailHouses_SoundShader",
			"ACH_LAV_AD_GAU12_tailMeadows_SoundShader",
			"ACH_LAV_AD_GAU12_tailTrees_SoundShader"
		};
		volumeFactor=1;
		volumeCurve="InverseSquare2Curve";
		spatial=1;
		doppler=0;
		loop=0;
		soundShadersLimit=3;
		sound3DProcessingType="WeaponMediumShotTail3DProcessingType";
		distanceFilter="weaponShotTailDistanceFreqAttenuationFilter";
		occlusionFactor=0.30000001;
		obstructionFactor=0;
	};
	class ACH_LAV_AD_Stinger_Tail_SoundSet
	{
		soundShaders[]=
		{
			"ACH_LAV_AD_Stinger_tailForest_SoundShader",
			"ACH_LAV_AD_Stinger_tailMeadows_SoundShader",
			"ACH_LAV_AD_Stinger_tailHouses_SoundShader"
		};
		volumeFactor=0.80000001;
		volumeCurve="InverseSquare2Curve";
		spatial=1;
		doppler=0;
		loop=0;
		soundShadersLimit=2;
		frequencyRandomizer=0.050000001;
		sound3DProcessingType="ExplosionMediumTail3DProcessingType";
		distanceFilter="explosionTailDistanceFreqAttenuationFilter";
		occlusionFactor=0.30000001;
		obstructionFactor=0;
	};
};
	// <<< ACH_LAV_AD sounds
class CfgVehicles
{
	class Car;
	class Car_F: Car
	{
		class Sounds;
		class HitPoints
		{
			class HitBody;
			class HitEngine;
			class HitFuel;
			class HitHull;
			class HitLFWheel;
			class HitLBWheel;
			class HitLMWheel;
			class HitLF2Wheel;
			class HitRFWheel;
			class HitRBWheel;
			class HitRMWheel;
			class HitRF2Wheel;
		};
		class NewTurret;
		class Components;
		class CargoTurret;
		class Turrets
		{
			class MainTurret: NewTurret
			{
				class HitPoints;
				class ViewGunner;
				class ViewOptics;
			};
		};
		class ViewPilot;
	};
	class Wheeled_APC_F: Car_F
	{
		class Sounds: Sounds
		{
			class Engine;
			class Movement;
		};
		class AnimationSources;
		class EventHandlers;
	};
	class ACH_LAV_Base: Wheeled_APC_F
	{
		// ACH 2026-12-09: фары чинятся вместе с корпусом (RHS-wiki 12)
		ace_repair_hitpointGroups[]={{"HitHull",{"#l svetlo","#p svetlo"}}};
		author="www.3commandobrigade.com";
		scope=0;
		class Library
		{
			libTextDesc="LAV-25";
		};
		displayName="LAV-25";
		model="\ACH_LAV\ACH_LAV_25.p3d";
		picture="\ACH_LAV\data\ui\picture_lav25_ca.paa";
		icon="\ACH_LAV\data\ui\icon_lav25_ca.paa";
		mapSize=7;
		antiRollbarForceCoef=25;
		antiRollbarForceLimit=30;
		antiRollbarSpeedMin=10;
		antiRollbarSpeedMax=60;
		brakeIdleSpeed=1.78;
		brakeDistance=25;
		centreBias=1.3;
		clutchStrength=35;
		dampersBumpCoef=5;
		damperDamping=1;
		damperForce=1;
		dampingRateFullThrottle=0.079999998;
		dampingRateZeroThrottleClutchEngaged=2;
		dampingRateZeroThrottleClutchDisengaged=0.050000001;
		damperSize=0.2;
		differentialType="all_limited";
		enginePower=205;
		engineShiftY=1.05;
		frontBias=1.3;
		frontRearSplit=0.5;
		fuelCapacity=300;
		idleRPM=550;
		latency=1.4;
		maxOmega=261.79999;
		maxSpeed=100;
		normalSpeedForwardCoef=0.85000002;
		numberPhysicalWheels=8;
		peakTorque=770;
		rearBias=1.3;
		redRPM=2500;
		slowSpeedForwardCoef=0.30000001;
		simulation="carX";
		steerAheadSimul=0.60000002;
		steerAheadPlan=0.40000001;
		switchTime=0.34999999;
		terrainCoef=0.60000002;
		thrustDelay=0.34999999;
		turnCoef=3;
		unitInfoType="RscUnitInfoTank";
		vehicleClass="Armored";
		wheelCircumference=3.277;
		class complexGearbox
		{
			GearboxRatios[]=
			{
				"R1",
				-4.8400002,
				"N",
				0,
				"D1",
				4.8400002,
				"D2",
				2.01,
				"D3",
				1.42,
				"D4",
				1,
				"D5",
				0.82980001,
				"D6",
				0.58899999
			};
			TransmissionRatios[]=
			{
				"High",
				8
			};
			AmphibiousRatios[]=
			{
				"R1",
				-10,
				"N",
				0,
				"D1",
				30
			};
			gearBoxMode="auto";
			moveOffGear=1;
			driveString="D";
			neutralString="N";
			reverseString="R";
		};
		changeGearMinEffectivity[]={0.5,0.15000001,0.97000003,0.97000003,0.97000003,0.97000003,0.97000003,0.98500001};
		torqueCurve[]=
		{
			
			{
				"(550/2500)",
				"(0/770)"
			},
			
			{
				"(1000/2500)",
				"(498/770)"
			},
			
			{
				"(1250/2500)",
				"(635/770)"
			},
			
			{
				"(1500/2500)",
				"(746/770)"
			},
			
			{
				"(1800/2500)",
				"(770/770)"
			},
			
			{
				"(2000/2500)",
				"(743/770)"
			},
			
			{
				"(2250/2500)",
				"(712/770)"
			},
			
			{
				"(2764/2500)",
				"(0/770)"
			}
		};
		class wheels
		{
			class L1
			{
				boneName="wheel_1_1_damper";
				steering=1;
				side="left";
				center="wheel_1_1_axis";
				boundary="wheel_1_1_bound";
				width="0.2";
				mass=100;
				MOI=60;
				dampingRate=0.1;
				dampingRateDamaged=1;
				dampingRateDestroyed=1000;
				maxBrakeTorque=15000;
				maxHandBrakeTorque=0;
				suspTravelDirection[]={0,-1,0};
				suspForceAppPointOffset="wheel_1_1_axis";
				tireForceAppPointOffset="wheel_1_1_axis";
				maxCompression=0.1;
				MaxDroop=0.1;
				sprungMass=1600;
				springStrength=140000;
				springDamperRate=29933;
				longitudinalStiffnessPerUnitGravity=10000;
				latStiffX=25;
				latStiffY=180;
				frictionVsSlipGraph[]=
				{
					{0,1.75},
					{0.5,1.35},
					{1,1.2}
				};
			};
			class L2: L1
			{
				boneName="wheel_1_2_damper";
				steering=1;
				center="wheel_1_2_axis";
				boundary="wheel_1_2_bound";
				suspForceAppPointOffset="wheel_1_2_axis";
				tireForceAppPointOffset="wheel_1_2_axis";
			};
			class L3: L1
			{
				boneName="wheel_1_3_damper";
				steering=0;
				center="wheel_1_3_axis";
				boundary="wheel_1_3_bound";
				suspForceAppPointOffset="wheel_1_3_axis";
				tireForceAppPointOffset="wheel_1_3_axis";
				maxHandBrakeTorque=300000;
			};
			class L4: L1
			{
				boneName="wheel_1_4_damper";
				steering=0;
				center="wheel_1_4_axis";
				boundary="wheel_1_4_bound";
				suspForceAppPointOffset="wheel_1_4_axis";
				tireForceAppPointOffset="wheel_1_4_axis";
				maxHandBrakeTorque=300000;
			};
			class R1: L1
			{
				boneName="wheel_2_1_damper";
				center="wheel_2_1_axis";
				boundary="wheel_2_1_bound";
				suspForceAppPointOffset="wheel_2_1_axis";
				tireForceAppPointOffset="wheel_2_1_axis";
				steering=1;
				side="right";
			};
			class R2: R1
			{
				boneName="wheel_2_2_damper";
				steering=1;
				center="wheel_2_2_axis";
				boundary="wheel_2_2_bound";
				suspForceAppPointOffset="wheel_2_2_axis";
				tireForceAppPointOffset="wheel_2_2_axis";
			};
			class R3: R1
			{
				boneName="wheel_2_3_damper";
				steering=0;
				center="wheel_2_3_axis";
				boundary="wheel_2_3_bound";
				suspForceAppPointOffset="wheel_2_3_axis";
				tireForceAppPointOffset="wheel_2_3_axis";
				maxHandBrakeTorque=300000;
			};
			class R4: R1
			{
				boneName="wheel_2_4_damper";
				steering=0;
				center="wheel_2_4_axis";
				boundary="wheel_2_4_bound";
				suspForceAppPointOffset="wheel_2_4_axis";
				tireForceAppPointOffset="wheel_2_4_axis";
				maxHandBrakeTorque=300000;
			};
		};
		driverCompartments="Compartment1";
		driverAction="ACH_LAV_Driver_out";
		driverCanSee=31;
		driverInAction="ACH_LAV_Driver_out";
		driverLeftHandAnimName="";
		driverRightHandAnimName="";
		driverLeftLegAnimName="";
		driverRightLegAnimName="";
		driverDoor="HatchDriver";
		forceHideDriver=0;
		enableGPS=1;
		driverForceOptics=1;
		driverOpticsModel="\rhsusf\addons\rhsusf_optics\data\rhsusf_vision_block";
		driverWeaponsInfoType="RscOptics_ACH_LAV";
		viewDriverShadowDiff=0.050000001;
		LODDriverTurnedIn=1200;
		LODDriverTurnedOut=1000;
		getInAction="GetInHigh";
		getOutAction="GetOutHigh";
		commanderCanSee=31;
		gunnerCanSee=30;
		gunnerHasFlares=1;
		memoryPointdriverOptics="driverview";
		class ViewOptics
		{
			initAngleX=0;
			minAngleX=-30;
			maxAngleX=30;
			initAngleY=0;
			minAngleY=-100;
			maxAngleY=100;
			initFov=0.46599999;
			minFov=0.46599999;
			maxFov=0.46599999;
			visionMode[]=
			{
				"Normal",
				"NVG"
			};
		};
		class ViewPilot
		{
			initAngleX=0;
			minAngleX=-65;
			maxAngleX=85;
			initAngleY=0;
			minAngleY=-150;
			maxAngleY=150;
			initFov=0.69999999;
			minFov=0.25;
			maxFov=1.4;
		};
		hideWeaponsCargo=1;
		hideProxyInCombat=1;
		viewCargoShadow=1;
		viewCargoShadowDiff=0.050000001;
		viewGunnerShadowDiff=0.050000001;
		memoryPointsGetInDriver="pos driver";
		memoryPointsGetInDriverDir="pos driver dir";
		memoryPointsGetInDriverPrecise="pos driver";
		memoryPointsGetInCoDriver="";
		memoryPointsGetInCoDriverDir="";
		memoryPointsGetInCargo="pos cargo";
		memoryPointsGetInCargoDir="pos cargo dir";
		memoryPointsGetInCargoPrecise[]=
		{
			"pos cargo"
		};
		memoryPointCirculumReference="circulumReference";
		canFloat=1;
		waterLeakiness=250;
		maxFordingDepth=0.15000001;
		rudderForceCoef=1.5;
		rudderForceCoefAtMaxSpeed=0.30000001;
		waterAngularDampingCoef=10;
		waterLinearDampingCoefY=2;
		waterLinearDampingCoefX=2;
		waterresistance=0.85000002;
		waterResistanceCoef=0.1;
		waterEffectSpeed=5;
		engineEffectSpeed=5;
		waterFastEffectSpeed=28;
		leftEngineEffect="LEngEffectsSmall";
		rightEngineEffect="REngEffectsSmall";
		leftFastWaterEffect="LFastWaterEffects";
		rightFastWaterEffect="RFastWaterEffects";
		memoryPointsLeftWaterEffect="waterEffectL";
		memoryPointsRightWaterEffect="waterEffectR";
		memoryPointsLeftEngineEffect="engineEffectL";
		memoryPointsRightEngineEffect="engineEffectR";
		armor=150;
		armorLights=0.090000004;
		armorStructural=10;
		crewCrashProtection=0.2;
		crewExplosionProtection=0.99000001;
		crewVulnerable=0;
		damageResistance=0.024320001;
		explosionShielding=1;
		threat[]={0.5,0.5,0.5};
		weapons[]={};
		magazines[]={};
		class TransportItems
		{
			class _xx_FirstAidKit
			{
				name="FirstAidKit";
				count=1;
			};
		};
		class TransportMagazines
		{
		};
		class TransportWeapons
		{
		};
		class TransportBackpacks
		{
		};
		supplyRadius=1.7;
		ace_cargo_hasCargo=1;
		ace_cargo_space=12;
		ace_refuel_fuelCapacity=500;
		ace_cookoff_probability=0.1;
		ace_vehicle_damage_hullDetonationProb=0.80000001;
		ace_vehicle_damage_turretDetonationProb=0.2;
		ace_vehicle_damage_engineDetonationProb=0.2;
		ace_vehicle_damage_hullFireProb=0.80000001;
		ace_vehicle_damage_turretFireProb=0.2;
		ace_vehicle_damage_engineFireProb=0.5;
		ace_vehicle_damage_detonationDuringFireProb=0.2;
		ace_vehicle_damage_canHaveFireRing=0;
		class RHS_TowingSystem
		{
			class Carrier
			{
				rhs_maxCargoMass=2500;
				rhs_attachPoint="tow_point";
				rhs_attachPointPos[]={0,0,0};
			};
		};
		slingLoadCargoMemoryPoints[]=
		{
			"slingLoadCargo1",
			"slingLoadCargo2",
			"slingLoadCargo3",
			"slingLoadCargo4"
		};
		smokeLauncherGrenadeCount=4;
		smokeLauncherVelocity=14;
		smokeLauncherOnTurret=1;
		smokeLauncherAngle=90;
		tf_hasLRradio=0;
		tf_isolatedAmount=0.1;
		memoryPointTrackFLL="stopa PLL";
		memoryPointTrackFLR="stopa PLP";
		memoryPointTrackBLL="stopa ZLL";
		memoryPointTrackBLR="stopa ZLP";
		memoryPointTrackFRL="stopa PPL";
		memoryPointTrackFRR="stopa PPP";
		memoryPointTrackBRL="stopa ZPL";
		memoryPointTrackBRR="stopa ZPP";
		dustFrontLeftPos="dustFrontLeft";
		dustFrontRightPos="dustFrontRight";
		dustBackLeftPos="dustBackLeft";
		dustBackRightPos="dustBackRight";
		class VehicleTransport
		{
			class Cargo
			{
				parachuteClass="B_Parachute_02_F";
				parachuteHeightLimit=5;
				canBeTransported=1;
				dimensions[]=
				{
					"bbox_1_1_pos",
					"bbox_1_2_pos"
				};
			};
		};
		class EventHandlers: EventHandlers
		{
			class ACH_LAV_EH
			{
				handleDamage="_this call rhs_fnc_duke_destruction";
				getIn="[_this select 0, _this select 1] call ACH_LAV_fnc_getInOut";
				getOut="[_this select 0, _this select 1] call ACH_LAV_fnc_getInOut";
			};
		};
		class HitPoints: HitPoints
		{
			class HitHull: HitHull
			{
				armor=-400;
				material=-1;
				name="hull";
				visual="zbytek";
				minimalHit=-0.40000001;
				explosionShielding=0.050000001;
				passThrough=0;
			};
			class HitEngine: HitEngine
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=0.5;
				material=-1;
				name="motor";
				visual="";
				passThrough=0;
				class DestructionEffects
				{
					ammoExplosionEffect="";
					class ACH_LAV_Engine_Smoke
					{
						simulation="particles";
						type="SmallWreckSmoke";
						position="engine_fire";
						intensity=0.5;
						interval=1;
						lifeTime=60;
					};
					class ACH_LAV_Engine_Fire: ACH_LAV_Engine_Smoke
					{
						type="SmallFireFPlace";
						damageType="";
						coreIntensity=0;
						coreDistance=0;
						damageTime=0;
					};
					class ACH_LAV_Engine_Sparks: ACH_LAV_Engine_Smoke
					{
						type="FireSparks";
					};
					class ACH_LAV_Engine_Sounds: ACH_LAV_Engine_Smoke
					{
						simulation="sound";
						type="Fire";
					};
					class ACH_LAV_Engine_Smoke_small_1: ACH_LAV_Engine_Smoke
					{
						type="WeaponWreckSmoke";
						position="engine_smoke_1";
					};
					class ACH_LAV_Engine_Smoke_small_2: ACH_LAV_Engine_Smoke_small_1
					{
						position="engine_smoke_2";
					};
					class ACH_LAV_Engine_Smoke_small_3: ACH_LAV_Engine_Smoke_small_1
					{
						position="engine_smoke_3";
					};
				};
			};
			class HitFuel: HitFuel
			{
				armor=1;
				material=-1;
				name="palivo";
				visual="";
				minimalHit=0.1;
				explosionShielding=0.60000002;
			};
			class HitLFWheel: HitLFWheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitLBWheel: HitLBWheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitLMWheel: HitLMWheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitLF2Wheel: HitLF2Wheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitRFWheel: HitRFWheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitRBWheel: HitRBWheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitRMWheel: HitRMWheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitRF2Wheel: HitRF2Wheel
			{
				armor=-180;
				minimalHit=-0.1;
				explosionShielding=1;
				passThrough=0;
				radius=0.25;
			};
			class HitDuke1
			{
				armor=1;
				material=-1;
				name="karoserie";
				visual="";
				passThrough=0;
				MinimalHit=0.15000001;
				explosionShielding=0.0099999998;
				radius=0.15000001;
			};
			class HitDuke2: HitDuke1
			{
				name="karoserie";
				visual="";
			};
		};
		class Reflectors
		{
			class Left
			{
				color[]={0.89999998,0.80000001,0.80000001,1};
				ambient[]={0.1,0.1,0.1,1};
				coneFadeCoef=10;
				dayLight=0;
				flareSize=1;
				innerAngle=100;
				intensity=1000;
				outerAngle=140;
				position="L svetlo";
				direction="konec L svetla";
				hitpoint="L svetlo";
				selection="L svetlo";
				size=1;
				brightness=0.5;
				useFlare=1;
				class Attenuation
				{
					constant=0;
					hardLimitEnd=60;
					hardLimitStart=30;
					linear=0;
					quadratic=0.25;
					start=1;
				};
			};
			class Right: Left
			{
				position="P svetlo";
				direction="konec P svetla";
				hitpoint="P svetlo";
				selection="P svetlo";
			};
		};
		aggregateReflectors[]={};
		selectionBrakeLights="brzdove svetlo";
		selectionBackLights="zadni svetlo";
		attenuationEffectType="TankAttenuation";
		soundGetIn[]=
		{
			"A3\Sounds_F_EPB\Tracked\noises\get_in_out",
			0.56234133,
			1
		};
		soundGetOut[]=
		{
			"A3\Sounds_F_EPB\Tracked\noises\get_in_out",
			0.56234133,
			1,
			20
		};
		soundTurnIn[]=
		{
			"A3\Sounds_F\vehicles\noises\Turn_in_out",
			1.7782794,
			1,
			20
		};
		soundTurnOut[]=
		{
			"A3\Sounds_F\vehicles\noises\Turn_in_out",
			1.7782794,
			1,
			20
		};
		soundTurnInInternal[]=
		{
			"A3\Sounds_F\vehicles\noises\Turn_in_out",
			1.7782794,
			1,
			20
		};
		soundTurnOutInternal[]=
		{
			"A3\Sounds_F\vehicles\noises\Turn_in_out",
			1.7782794,
			1,
			20
		};
		soundDammage[]=
		{
			"",
			0.56234133,
			1
		};
		soundEngineOnInt[]=
		{
			"A3\Sounds_F\vehicles2\armor\APC_Wheeled_01\APC_Wheeled_01_Engine_Int_Start",
			0.79432821,
			1
		};
		soundEngineOffInt[]=
		{
			"A3\Sounds_F\vehicles2\armor\APC_Wheeled_01\APC_Wheeled_01_Engine_Int_Stop",
			0.79432821,
			1
		};
		soundEngineOnExt[]=
		{
			"A3\Sounds_F\vehicles2\armor\APC_Wheeled_01\APC_Wheeled_01_Engine_Ext_Start",
			1,
			1,
			100
		};
		soundEngineOffExt[]=
		{
			"A3\Sounds_F\vehicles2\armor\APC_Wheeled_01\APC_Wheeled_01_Engine_Ext_Stop",
			1,
			1,
			100
		};
		BushCrash1[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_01",
			0.63095737,
			1,
			100
		};
		BushCrash2[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_02",
			0.63095737,
			1,
			100
		};
		BushCrash3[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_03",
			0.63095737,
			1,
			100
		};
		soundBushCrash[]=
		{
			"BushCrash1",
			0.33000001,
			"BushCrash2",
			0.33000001,
			"BushCrash3",
			0.33000001
		};
		buildCrash0[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",
			3.1622777,
			1,
			200
		};
		buildCrash1[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",
			3.1622777,
			1,
			200
		};
		buildCrash2[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",
			3.1622777,
			1,
			200
		};
		buildCrash3[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",
			3.1622777,
			1,
			200
		};
		buildCrash4[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",
			3.1622777,
			1,
			200
		};
		buildCrash5[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",
			3.1622777,
			1,
			200
		};
		soundBuildingCrash[]=
		{
			"buildCrash0",
			0.16599999,
			"buildCrash1",
			0.16599999,
			"buildCrash2",
			0.16599999,
			"buildCrash3",
			0.16599999,
			"buildCrash4",
			0.16599999,
			"buildCrash5",
			0.16599999
		};
		woodCrash0[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",
			3.1622777,
			1,
			200
		};
		woodCrash1[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",
			3.1622777,
			1,
			200
		};
		woodCrash2[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",
			3.1622777,
			1,
			200
		};
		woodCrash3[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",
			3.1622777,
			1,
			200
		};
		woodCrash4[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",
			3.1622777,
			1,
			200
		};
		woodCrash5[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",
			3.1622777,
			1,
			200
		};
		soundWoodCrash[]=
		{
			"woodCrash0",
			0.16599999,
			"woodCrash1",
			0.16599999,
			"woodCrash2",
			0.16599999,
			"woodCrash3",
			0.16599999,
			"woodCrash4",
			0.16599999,
			"woodCrash5",
			0.16599999
		};
		ArmorCrash0[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",
			3.1622777,
			1,
			200
		};
		ArmorCrash1[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",
			3.1622777,
			1,
			200
		};
		ArmorCrash2[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",
			3.1622777,
			1,
			200
		};
		ArmorCrash3[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",
			3.1622777,
			1,
			200
		};
		ArmorCrash4[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",
			3.1622777,
			1,
			200
		};
		ArmorCrash5[]=
		{
			"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",
			3.1622777,
			1,
			200
		};
		soundArmorCrash[]=
		{
			"ArmorCrash0",
			0.16599999,
			"ArmorCrash1",
			0.16599999,
			"ArmorCrash2",
			0.16599999,
			"ArmorCrash3",
			0.16599999,
			"ArmorCrash4",
			0.16599999,
			"ArmorCrash5",
			0.16599999
		};
		class Sounds
		{
			soundSetsExt[]=
			{
				"APC_Wheeled_01_Engine_RPM0_EXT_SoundSet",
				"APC_Wheeled_01_Engine_RPM1_EXT_SoundSet",
				"APC_Wheeled_01_Engine_RPM2_EXT_SoundSet",
				"APC_Wheeled_01_Engine_RPM3_EXT_SoundSet",
				"APC_Wheeled_01_Engine_RPM4_EXT_SoundSet",
				"APC_Wheeled_01_Engine_RPM5_EXT_SoundSet",
				"APC_Wheeled_01_Rattling_EXT_SoundSet",
				"APC_Wheeled_01_Stress_EXT_SoundSet",
				"APC_Wheeled_01_Rain_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Rock_Fast_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Grass_Fast_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Sand_Fast_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Gravel_Fast_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Mud_Fast_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Asphalt_Fast_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Water_Fast_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Rock_Slow_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Grass_Slow_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Sand_Slow_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Gravel_Slow_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Mud_Slow_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Asphalt_Slow_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Water_Slow_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Turn_Hard_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Turn_Soft_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Brake_Hard_EXT_SoundSet",
				"APC_Wheeled_01_Tires_Brake_Soft_EXT_SoundSet"
			};
			soundSetsInt[]=
			{
				"APC_Wheeled_01_Engine_RPM0_INT_SoundSet",
				"APC_Wheeled_01_Engine_RPM1_INT_SoundSet",
				"APC_Wheeled_01_Engine_RPM2_INT_SoundSet",
				"APC_Wheeled_01_Engine_RPM3_INT_SoundSet",
				"APC_Wheeled_01_Engine_RPM4_INT_SoundSet",
				"APC_Wheeled_01_Engine_RPM5_INT_SoundSet",
				"APC_Wheeled_01_Interior_Tone_Engine_Off_SoundSet",
				"APC_Wheeled_01_Interior_Tone_Engine_On_SoundSet",
				"APC_Wheeled_01_Rattling_INT_SoundSet",
				"APC_Wheeled_01_Stress_INT_SoundSet",
				"APC_Wheeled_01_Rain_INT_SoundSet",
				"APC_Wheeled_01_Tires_Rock_Fast_INT_SoundSet",
				"APC_Wheeled_01_Tires_Grass_Fast_INT_SoundSet",
				"APC_Wheeled_01_Tires_Sand_Fast_INT_SoundSet",
				"APC_Wheeled_01_Tires_Gravel_Fast_INT_SoundSet",
				"APC_Wheeled_01_Tires_Mud_Fast_INT_SoundSet",
				"APC_Wheeled_01_Tires_Asphalt_Fast_INT_SoundSet",
				"APC_Wheeled_01_Tires_Water_Fast_INT_SoundSet",
				"APC_Wheeled_01_Tires_Rock_Slow_INT_SoundSet",
				"APC_Wheeled_01_Tires_Grass_Slow_INT_SoundSet",
				"APC_Wheeled_01_Tires_Sand_Slow_INT_SoundSet",
				"APC_Wheeled_01_Tires_Gravel_Slow_INT_SoundSet",
				"APC_Wheeled_01_Tires_Mud_Slow_INT_SoundSet",
				"APC_Wheeled_01_Tires_Asphalt_Slow_INT_SoundSet",
				"APC_Wheeled_01_Tires_Water_Slow_INT_SoundSet",
				"APC_Wheeled_01_Tires_Turn_Hard_INT_SoundSet",
				"APC_Wheeled_01_Tires_Turn_Soft_INT_SoundSet",
				"APC_Wheeled_01_Tires_Brake_Hard_INT_SoundSet",
				"APC_Wheeled_01_Tires_Brake_Soft_INT_SoundSet"
			};
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_LAV\data\lav_glass_green.rvmat",
				"ACH_LAV\data\lav_glass_green_damage.rvmat",
				"ACH_LAV\data\lav_glass_green_destruct.rvmat",
				"ACH_LAV\data\lav_glass_red.rvmat",
				"ACH_LAV\data\lav_glass_red_damage.rvmat",
				"ACH_LAV\data\lav_glass_red_destruct.rvmat",
				"ACH_LAV\data\lav_hq.rvmat",
				"ACH_LAV\data\lav_hq_damage.rvmat",
				"ACH_LAV\data\lav_hq_destruct.rvmat",
				"ACH_LAV\data\lav_int_0.rvmat",
				"ACH_LAV\data\lav_int_0_damage.rvmat",
				"ACH_LAV\data\lav_int_0_destruct.rvmat",
				"ACH_LAV\data\lav_int_1.rvmat",
				"ACH_LAV\data\lav_int_1_damage.rvmat",
				"ACH_LAV\data\lav_int_1_destruct.rvmat",
				"ACH_LAV\data\lav_int_2.rvmat",
				"ACH_LAV\data\lav_int_2_damage.rvmat",
				"ACH_LAV\data\lav_int_2_destruct.rvmat",
				"ACH_LAV\data\lavalfa.rvmat",
				"ACH_LAV\data\lavalfa_damage.rvmat",
				"ACH_LAV\data\lavalfa_destruct.rvmat",
				"ACH_LAV\data\lavbody.rvmat",
				"ACH_LAV\data\lavbody_damage.rvmat",
				"ACH_LAV\data\lavbody_destruct.rvmat",
				"ACH_LAV\data\lavbody2.rvmat",
				"ACH_LAV\data\lavbody2_damage.rvmat",
				"ACH_LAV\data\lavbody2_destruct.rvmat"
			};
		};
		class Exhausts
		{
			class Exhaust1
			{
				position="vyfuk start";
				direction="vyfuk konec";
				effect="ExhaustEffectTankBack";
			};
			class Exhaust2: Exhaust1
			{
				position="vyfuk2 start";
				direction="vyfuk2 konec";
			};
		};
		class AnimationSources: AnimationSources
		{
			class front_panel
			{
				source="user";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="front_panel_axis";
			};
			class DoorsRear_Open
			{
				source="door";
				initPhase=0;
				animPeriod=1;
				sound="MetalOldBigDoorsSound";
				soundPosition="rear_door_left_handle_axis";
			};
			class ClanLogo_Hide
			{
				displayName="Hide Clan Logo";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class ClanSign_Hide
			{
				displayName="Hide Clan Sign";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Backpacks_Front_Left_Hide
			{
				displayName="Hide Front Left Backpacks";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Backpacks_Front_Right_Hide
			{
				displayName="Hide Front Right Backpacks";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Backpacks_Rear_Left_Hide
			{
				displayName="Hide Rear Left Backpacks";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Backpacks_Rear_Right_Hide
			{
				displayName="Hide Rear Right Backpacks";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Camonet_Roll_Hide
			{
				displayName="Hide Camo Net Roll";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Jerrycan_Left_Hide
			{
				displayName="Hide Jerry Can Left";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Jerrycan_Right_Hide
			{
				displayName="Hide Jerry Can Right";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Sparewheel_1_Hide
			{
				displayName="Hide Spare Wheel 1";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Sparewheel_2_Hide
			{
				displayName="Hide Spare Wheel 2";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Shovels_Hide
			{
				displayName="Hide Shovels";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Tools_Hide
			{
				displayName="Hide Tools";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Tow_Rope_Hide
			{
				displayName="Hide Tow Rope";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class HitDuke1
			{
				source="Hit";
				hitpoint="HitDuke1";
			};
			class HitDuke2: HitDuke1
			{
				hitpoint="HitDuke2";
			};
		};
		class UserActions
		{
		};
	};
	class ACH_LAV_25_Base: ACH_LAV_Base
	{
		author="www.3commandobrigade.com";
		scope=0;
		cargoProxyIndexes[]={1,2,3,4};
		cargoIsCoDriver[]={0,0,0,0};
		cargoAction[]=
		{
			"ACH_LAV_Cargo_Rear",
			"ACH_LAV_Cargo_Rear",
			"ACH_LAV_Cargo_Rear",
			"ACH_LAV_Cargo_Rear"
		};
		cargoDoors[]=
		{
			"DoorsRear_Open"
		};
		cargoCompartments[]=
		{
			"Compartment1",
			"Compartment1",
			"Compartment1",
			"Compartment1"
		};
		transportSoldier=4;
		getInProxyOrder[]={5,6,1,2,3,4};
		hiddenSelections[]=
		{
			"camo1",
			"camo2",
			"camo3",
			"camo5",
			"camo6"
		};
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_co.paa",
			"\ACH_LAV\data\lavbody2_co.paa",
			"\ACH_LAV\data\lavalfa_ca.paa",
			"\ACH_LAV\equipment\lav25_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
		};
		class TextureSources
		{
			class DES
			{
				displayName="Desert";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_des_co.paa",
					"\ACH_LAV\data\lavbody2_des_co.paa",
					"\ACH_LAV\data\lavalfa_des_ca.paa",
					"\ACH_LAV\equipment\us_des_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_des_co.paa"
				};
				factions[]={};
			};
			class MDC_S
			{
				displayName="Horizon Island Defence Force - MERDC Summer";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_hidf_co.paa",
					"\ACH_LAV\data\lavbody2_hidf_co.paa",
					"\ACH_LAV\data\lavalfa_hidf_ca.paa",
					"\ACH_LAV\equipment\hidf_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_hidf_g_co.paa"
				};
				factions[]={};
			};
			class OLI
			{
				displayName="Olive";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_oli_co.paa",
					"\ACH_LAV\data\lavbody2_oli_co.paa",
					"\ACH_LAV\data\lavalfa_oli_ca.paa",
					"\ACH_LAV\equipment\us_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
				};
				factions[]={};
			};
			class WDL
			{
				displayName="Woodland";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_wdl_co.paa",
					"\ACH_LAV\data\lavbody2_wdl_co.paa",
					"\ACH_LAV\data\lavalfa_wdl_ca.paa",
					"\ACH_LAV\equipment\us_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
				};
				factions[]={};
			};
		};
		class Turrets: Turrets
		{
			class LAVGunnerTurret: MainTurret
			{
				proxyType="CPGunner";
				proxyIndex=1;
				body="mainTurret";
				gun="mainGun";
				gunBeg="muzzle_1";
				gunEnd="chamber_1";
				animationSourceBody="mainTurret";
				animationSourceGun="mainGun";
				gunnergetInAction="GetInHigh";
				gunnergetOutAction="GetOutHigh";
				gunnerCompartments="Compartment1";
				weapons[]=
				{
					"ACH_LAV_weap_M242",
					"ACH_LAV_weap_M240veh"
				};
				magazines[]=
				{
					"rhs_mag_70Rnd_25mm_M242_APFSDS",
					"rhs_mag_70Rnd_25mm_M242_APFSDS",
					"rhs_mag_70Rnd_25mm_M242_APFSDS",
					"rhs_mag_230Rnd_25mm_M242_HEI",
					"ACH_LAV_1200Rnd_762x51_red"
				};
				soundServo[]=
				{
					"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_gunner",
					0.56234133,
					1,
					30
				};
				soundServoVertical[]=
				{
					"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_gunner_vertical",
					0.56234133,
					1,
					30
				};
				isPersonTurret=1;
				personTurretAction="vehicle_turnout_2";
				minOutElev=-20;
				maxOutElev=20;
				initOutElev=0;
				minOutTurn=-100;
				maxOutTurn=100;
				initOutTurn=0;
				gunnerForceOptics=1;
				gunnerAction="ACH_LAV_Gunner_out";
				gunnerInAction="ACH_LAV_Gunner";
				forceHideGunner=0;
				gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_7.p3d";
				gunnerOutOpticsModel="";
				memoryPointGun="machinegun";
				memoryPointGunnerOptics="gunnerview";
				memoryPointsGetInGunner="pos gunner";
				memoryPointsGetInGunnerDir="pos gunner dir";
				selectionFireAnim="zasleh_1";
				stabilizedInAxes=3;
				ace_fcs_enabled=1;
				ace_fcs_minDistance=100;
				ace_fcs_maxDistance=7000;
				ace_fcs_distanceInterval=5;
				outGunnerMayFire=0;
				lodTurnedOut=1000;
				lodTurnedIn=1200;
				startEngine=1;
				primaryGunner=1;
				turretInfoType="RscOptics_ACH_LAV_Gun";
				gunnerDoor="HatchGunner";
				viewGunnerInExternal=0;
				class OpticsIn
				{
					class Sight1
					{
						initAngleX=0;
						minAngleX=0;
						maxAngleX=0;
						initAngleY=0;
						minAngleY=0;
						maxAngleY=0;
						initFov=0.2;
						minFov=0.2;
						maxFov=0.2;
						directionStabilized=0;
						visionMode[]=
						{
							"Normal",
							"NVG",
							"TI"
						};
						thermalMode[]={2,3};
						gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_7_low.p3d";
						gunnerOpticsEffect[]={};
					};
					class Sight5: Sight1
					{
						initFov=0.050000001;
						minFov=0.050000001;
						maxFov=0.050000001;
						gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_7_high.p3d";
					};
					class Periscope: Sight1
					{
						initFov=0.25;
						minFov=0.25;
						maxFov=0.25;
						gunnerOpticsModel="\rhsusf\addons\rhsusf_optics\data\rhsusf_vision_block";
					};
				};
				class HitPoints
				{
					class HitTurret
					{
						name="vez";
						visual="vez";
						armor=0.5;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.1;
						radius=0.15000001;
					};
					class HitGun
					{
						name="zbran";
						visual="zbran";
						armor=0.40000001;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.2;
						radius=0.1;
					};
				};
				class ViewGunner
				{
					initAngleX=5;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=0;
					minAngleY=-150;
					maxAngleY=150;
					initFov=0.69999999;
					minFov=0.25;
					maxFov=1.1;
				};
				gunnerOpticsEffect[]=
				{
					"TankGunnerOptics2",
					"OpticsBlur1",
					"OpticsCHAbera1"
				};
				class Turrets
				{
					class LAVCommanderOptics: NewTurret
					{
						proxyType="CPCommander";
						proxyIndex=1;
						gunnerName="Commander";
						commanding=2;
						primaryGunner=0;
						primaryObserver=1;
						gunnerOpticsShowCursor=0;
						body="obsTurret";
						gun="obsGun";
						animationSourceBody="obsTurret";
						animationSourceGun="obsGun";
						animationSourceHatch="hatchCommander";
						gunnerCompartments="Compartment1";
						weapons[]=
						{
							"SmokeLauncher"
						};
						magazines[]=
						{
							"SmokeLauncherMag",
							"SmokeLauncherMag"
						};
						soundServo[]=
						{
							"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_comm",
							1,
							1,
							30
						};
						soundServoVertical[]=
						{
							"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_comm",
							1,
							1,
							30
						};
						startEngine=0;
						gunBeg="";
						gunEnd="";
						isPersonTurret=1;
						personTurretAction="vehicle_turnout_2";
						minOutElev=-20;
						maxOutElev=20;
						initOutElev=0;
						minOutTurn=-100;
						maxOutTurn=100;
						initOutTurn=0;
						gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_com.p3d";
						gunnerOutOpticsModel="";
						gunnerOutOpticsColor[]={0,0,0,1};
						gunnerOutForceOptics=0;
						gunnerOutOpticsShowCursor=0;
						lodTurnedOut=1000;
						lodTurnedIn=1200;
						lodOpticsOut=1000;
						lodOpticsIn=1000;
						gunnerAction="ACH_LAV_Commander_out";
						gunnerInAction="ACH_LAV_CommanderIn";
						gunnergetInAction="GetInHigh";
						gunnergetOutAction="GetOutHigh";
						outGunnerMayFire=1;
						stabilizedInAxes=3;
						memoryPointGunnerOutOptics="";
						memoryPointGunnerOptics="commanderview";
						memoryPointsGetInGunner="pos commander";
						memoryPointsGetInGunnerDir="pos commander dir";
						turretInfoType="RscOptics_ACH_LAV";
						forceHideGunner=0;
						viewGunnerInExternal=0;
						gunnerDoor="HatchCommander";
						class ViewOptics: RCWSOptics
						{
							visionMode[]=
							{
								"Normal",
								"NVG"
							};
							thermalMode[]={2,3};
							initAngleX=0;
							minAngleX=-30;
							maxAngleX=30;
							initAngleY=0;
							minAngleY=-100;
							maxAngleY=100;
							initFov=0.2;
							minFov=0.050000001;
							maxFov=0.2;
						};
						class OpticsIn
						{
							class Wide: ViewOptics
							{
								initFov=0.234;
								minFov=0.234;
								maxFov=0.234;
								gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_com.p3d";
							};
							class Narrow: Wide
							{
								initFov=0.07;
								minFov=0.07;
								maxFov=0.07;
								gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_com.p3d";
							};
						};
						class ViewGunner
						{
							initAngleX=5;
							minAngleX=-65;
							maxAngleX=85;
							initAngleY=0;
							minAngleY=-150;
							maxAngleY=150;
							initFov=0.69999999;
							minFov=0.25;
							maxFov=1.1;
						};
						class HitPoints
						{
							class HitComTurret
							{
								name="HitTurretCom";
								visual="HitTurretCom";
								armor=0.5;
								material=-1;
								passThrough=0.1;
								minimalHit=0.0099999998;
								explosionShielding=0.1;
								radius=0.15000001;
							};
							class HitComGun
							{
								name="HitGunCom";
								visual="HitGunCom";
								armor=0.40000001;
								material=-1;
								passThrough=0.1;
								minimalHit=0.0099999998;
								explosionShielding=0.2;
								radius=0.1;
							};
						};
					};
				};
			};
			class TopCoverLeft: CargoTurret
			{
				proxyIndex=5;
				proxyType="CPCargo";
				gunnerName="Passenger (Top Cover Left)";
				animationSourceHatch="top_hatch_left";
				enabledByAnimationSource="top_hatch_left";
				gunnerDoor="DoorsRear_Open";
				gunnerCompartments="Compartment1";
				memoryPointsGetInGunner="pos cargo left";
				memoryPointsGetInGunnerDir="pos cargo left dir";
				gunnerInAction="ACH_LAV_Cargo_FFV_Rear";
				gunnerAction="vehicle_turnout_2";
				personTurretAction="vehicle_turnout_2";
				memoryPointGunnerOptics="";
				selectionFireAnim="";
				minOutElev=-45;
				maxOutElev=45;
				initOutElev=0;
				minOutTurn=-70;
				maxOutTurn=90;
				initOutTurn=0;
				lodTurnedIn=1200;
				lodTurnedOut=1;
				canHideGunner=1;
				allowLauncherOut=1;
				commanding=-2;
				inGunnerMayFire=0;
				outGunnerMayFire=1;
				gunnerForceOptics=0;
				disableSoundAttenuation=0;
				isPersonTurret=1;
			};
			class TopCoverRight: TopCoverLeft
			{
				proxyIndex=6;
				proxyType="CPCargo";
				gunnerName="Passenger (Top Cover Right)";
				animationSourceHatch="top_hatch_right";
				enabledByAnimationSource="top_hatch_right";
				gunnerDoor="DoorsRear_Open";
				memoryPointsGetInGunner="pos cargo right";
				memoryPointsGetInGunnerDir="pos cargo right dir";
				gunnerInAction="ACH_LAV_Cargo_FFV_Rear";
				minOutTurn=-90;
				maxOutTurn=90;
			};
		};
		class AnimationSources: AnimationSources
		{
			class top_hatch_left
			{
				source="user";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="top_hatch_left_axis";
			};
			class top_hatch_right
			{
				source="user";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="top_hatch_right_axis";
			};
			class HatchDriver
			{
				source="door";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="osa_poklop_driver";
			};
			class HatchGunner
			{
				source="door";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="osa_poklop_gunner";
			};
			class recoil_source
			{
				source="reload";
				weapon="ACH_LAV_weap_M242";
			};
			class Cannon_Hide_Flash: recoil_source
			{
			};
			class Cannon_Revolving_Flash
			{
				source="ammorandom";
				weapon="ACH_LAV_weap_M242";
			};
			class Cargo_05_Rotate
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_06_Rotate: Cargo_05_Rotate
			{
			};
			class Cargo_05_Translate
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_06_Translate: Cargo_05_Translate
			{
			};
			class Cargo_05_Horiz_Slide
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_06_Horiz_Slide: Cargo_05_Horiz_Slide
			{
			};
			class Cargo_05_Vert_Slide
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_06_Vert_Slide: Cargo_05_Vert_Slide
			{
			};
			class Basket_Hide
			{
				displayName="Hide Basket";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Sparewheel_3_Hide
			{
				displayName="Hide Spare Wheel 3";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
		};
		class EventHandlers: EventHandlers
		{
			class ACH_LAV_Init
			{
				init="_this call ACH_LAV_fnc_init25";
			};
		};
	};
	class ACH_LAV_25HQ_Base: ACH_LAV_Base
	{
		author="www.3commandobrigade.com";
		scope=0;
		class Library
		{
			libTextDesc="LAV-C2";
		};
		displayName="LAV-C2";
		model="\ACH_LAV\ACH_LAV_25HQ.p3d";
		picture="\ACH_LAV\data\ui\picture_lav25_hq_ca.paa";
		icon="\ACH_LAV\data\ui\icon_lav25_hq_ca.paa";
		hideProxyInCombat=1;
		enableManualFire=0;
		smokeLauncherGrenadeCount=4;
		smokeLauncherVelocity=14;
		smokeLauncherOnTurret=0;
		smokeLauncherAngle=90;
		transportSoldier=1;
		cargoProxyIndexes[]={1};
		cargoIsCoDriver[]={0};
		cargoAction[]=
		{
			"ACH_LAV_HQ_Cargo_Rear"
		};
		cargoDoors[]=
		{
			"DoorsRear_Open"
		};
		hideWeaponsCargo=1;
		cargoCompartments[]=
		{
			"Compartment1"
		};
		getInProxyOrder[]={2,3,1};
		threat[]={0.5,0,0.2};
		class Turrets: Turrets
		{
			class LAVCommanderOptics: NewTurret
			{
				proxyType="CPCommander";
				proxyIndex=1;
				gunnerName="Commander";
				commanding=2;
				primaryGunner=0;
				primaryObserver=2;
				gunnerOpticsShowCursor=0;
				body="obsTurret";
				gun="obsGun";
				animationSourceBody="obsTurret";
				animationSourceGun="obsGun";
				animationSourceHatch="hatchCommander";
				gunnerCompartments="Compartment1";
				weapons[]=
				{
					"SmokeLauncher"
				};
				magazines[]=
				{
					"SmokeLauncherMag",
					"SmokeLauncherMag"
				};
				soundServo[]=
				{
					"",
					"db-50",
					1
				};
				startEngine=0;
				gunBeg="";
				gunEnd="";
				viewGunnerInExternal=1;
				gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_com.p3d";
				gunnerInAction="ACH_LAV_HQ_Commander";
				stabilizedInAxes=3;
				forceHideGunner=1;
				memoryPointGunnerOptics="commanderview";
				memoryPointsGetInGunner="pos commander";
				memoryPointsGetInGunnerDir="pos commander dir";
				turretInfoType="RscOptics_ACH_LAV";
				gunnerForceOptics=0;
				gunnerDoor="";
				dontCreateAI=1;
				gunnergetInAction="GetInHigh";
				gunnergetOutAction="GetOutHigh";
				class ViewOptics
				{
					visionMode[]=
					{
						"Normal",
						"NVG"
					};
					initAngleX=0;
					minAngleX=-30;
					maxAngleX=30;
					initAngleY=0;
					minAngleY=-100;
					maxAngleY=100;
					initFov=0.46599999;
					minFov=0.46599999;
					maxFov=0.46599999;
				};
				class HitPoints
				{
					class HitComTurret
					{
						name="HitTurretCom";
						visual="HitTurretCom";
						armor=0.5;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.1;
						radius=0.15000001;
					};
					class HitComGun
					{
						name="HitGunCom";
						visual="HitGunCom";
						armor=0.40000001;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.2;
						radius=0.1;
					};
				};
			};
			class LAVGunnerTurret: NewTurret
			{
				proxyType="CPGunner";
				proxyIndex=1;
				gunnerName="Gunner";
				body="mainTurret";
				gun="mainGun";
				animationSourceBody="mainTurret";
				animationSourceGun="mainGun";
				commanding=1;
				primaryGunner=1;
				primaryObserver=1;
				gunnerCompartments="Compartment1";
				weapons[]=
				{
					"ACH_LAV_weap_M240C"
				};
				magazines[]=
				{
					"ACH_LAV_200Rnd_762x51_red",
					"ACH_LAV_200Rnd_762x51_red",
					"ACH_LAV_200Rnd_762x51_red",
					"ACH_LAV_200Rnd_762x51_red",
					"ACH_LAV_200Rnd_762x51_red"
				};
				startEngine=0;
				gunnerOpticsModel="\a3\weapons_f\Reticle\optics_empty.p3d";
				gunnerOutOpticsModel="\a3\weapons_f\reticle\optics_empty.p3d";
				gunnerAction="ACH_LAV_Gunner2";
				gunnerInAction="ACH_LAV_Gunner2";
				memoryPointGun="usti hlavne";
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				memoryPointGunnerOptics="gunnerview";
				selectionFireAnim="m240_zasleh";
				viewGunnerInExternal=1;
				gunnerForceOptics=0;
				outGunnerMayFire=1;
				castGunnerShadow=1;
				forceHideGunner=1;
				gunnergetInAction="GetInHigh";
				gunnergetOutAction="GetOutHigh";
				memoryPointsGetInGunner="pos gunner";
				memoryPointsGetInGunnerDir="pos gunner dir";
				class ViewOptics
				{
					initAngleX=0;
					minAngleX=-30;
					maxAngleX=30;
					initAngleY=0;
					minAngleY=-100;
					maxAngleY=100;
					initFov=0.69999999;
					minFov=0.25;
					maxFov=1.1;
				};
				minTurn=-90;
				maxTurn=90;
				minElev=-28.639999;
				maxElev=33.376999;
				discreteDistance[]={100,200,300,400,500,600,700,800,900,1000,1100,1200};
				discreteDistanceInitIndex=2;
				turretInfoType="RscOptics_Offroad_01";
				animationSourceHatch="";
				stabilizedInAxes=0;
				gunnerDoor="HatchGunner";
				class HitPoints
				{
					class HitTurret
					{
						name="vez";
						visual="vez";
						armor=0.5;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.1;
						radius=0.15000001;
					};
					class HitGun
					{
						name="zbran";
						visual="zbran";
						armor=0.40000001;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.2;
						radius=0.1;
					};
				};
			};
			class TopCoverFront: CargoTurret
			{
				proxyIndex=2;
				proxyType="CPCargo";
				gunnerName="Battalion Commander (Front FFV)";
				enabledByAnimationSource="front_hatch";
				animationSourceHatch="front_hatch";
				gunnerDoor="DoorsRear_Open";
				gunnerCompartments="Compartment1";
				memoryPointsGetInGunner="pos cargo left";
				memoryPointsGetInGunnerDir="pos cargo left dir";
				gunnerInAction="ACH_LAV_HQ_BatCom_FFV";
				gunnerAction="vehicle_turnout_2";
				personTurretAction="vehicle_turnout_2";
				memoryPointGunnerOptics="";
				selectionFireAnim="";
				minOutElev=-45;
				maxOutElev=45;
				initOutElev=0;
				minOutTurn=-90;
				maxOutTurn=90;
				initOutTurn=0;
				lodTurnedIn=1200;
				lodTurnedOut=1;
				canHideGunner=1;
				allowLauncherOut=1;
				commanding=-2;
				inGunnerMayFire=0;
				outGunnerMayFire=1;
				gunnerForceOptics=0;
				disableSoundAttenuation=0;
				isPersonTurret=1;
			};
			class TopCoverRear: TopCoverFront
			{
				memoryPointsGetInGunner="pos cargo right";
				memoryPointsGetInGunnerDir="pos cargo right dir";
				gunnerName="Radio Operator (Rear FFV)";
				gunnerInAction="ACH_LAV_HQ_RadioOp_FFV";
				animationSourceHatch="rear_hatch";
				enabledByAnimationSource="rear_hatch";
				proxyIndex=3;
				proxyType="CPCargo";
				gunnerDoor="DoorsRear_Open";
				minTurn=-90;
				maxTurn=90;
			};
		};
		class AnimationSources: AnimationSources
		{
			class front_hatch
			{
				source="user";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="front_hatch_axis";
			};
			class rear_hatch
			{
				source="user";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="rear_hatch_axis";
			};
			class Cargo_03_Rotate
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_02_Rotate: Cargo_03_Rotate
			{
			};
			class Cargo_03_Translate
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_02_Translate: Cargo_03_Translate
			{
			};
			class Cargo_03_Horiz_Slide
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_02_Horiz_Slide: Cargo_03_Horiz_Slide
			{
			};
			class Cargo_03_Vert_Slide
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Cargo_02_Vert_Slide: Cargo_03_Vert_Slide
			{
			};
			class Antena1
			{
				source="user";
				animPeriod=4;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="antena1_axis";
			};
			class HatchDriver
			{
				source="door";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="hatch_driver_axis";
			};
			class HatchGunner_Open
			{
				source="user";
				animPeriod=1;
				initPhase=1;
				sound="MetalOldBigDoorsSound";
				soundPosition="hatch_gunner_axis";
			};
			class M240_ReloadAnim
			{
				source="reload";
				weapon="ACH_LAV_weap_M240C";
			};
			class M240_ReloadMagazine
			{
				source="reloadmagazine";
				weapon="ACH_LAV_weap_M240C";
			};
			class M240_Revolving
			{
				source="revolving";
				weapon="ACH_LAV_weap_M240C";
			};
			class M240_Revolving_Flash
			{
				source="ammorandom";
				weapon="ACH_LAV_weap_M240C";
			};
			class Backpacks_Front_Left_2_Hide
			{
				displayName="Hide Front Left Backpacks 2";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Backpacks_Front_Right_Hide
			{
				displayName="Hide Front Right Backpacks";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Camonet_Roll2_Hide
			{
				displayName="Hide Camo Net Roll 2";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
		};
		class UserActions: UserActions
		{
			class HatchGunner_Open
			{
				displayName="Open Gunner Hatch";
				shortcut="";
				priority=2.8;
				position="hatch_open_pos";
				radius=1;
				showWindow=0;
				onlyForPlayer=1;
				condition="(this animationSourcePhase 'HatchGunner_Open' < 0.5) AND ((missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', player]) == (this turretUnit[0])) AND (alive this)";
				statement="this animateSource ['HatchGunner_Open', 1]; this lockTurret [[1], false];";
			};
			class HatchGunner_Close: HatchGunner_Open
			{
				displayName="Close Gunner Hatch";
				condition="(this animationSourcePhase 'HatchGunner_Open' > 0.5) AND ((missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', player]) == (this turretUnit[0])) AND (isNull (this turretUnit [1])) AND (alive this)";
				statement="this animateSource ['HatchGunner_Open', 0]; this lockTurret [[1], true];";
			};
			class Antenna_Raise
			{
				displayName="Raise Antenna";
				shortcut="";
				priority=2.8;
				position="hatch_open_pos";
				radius=1;
				showWindow=0;
				onlyForPlayer=1;
				condition="(this animationSourcePhase 'Antena1' < 0.5) AND ((missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', player]) == (this turretUnit[0])) AND (alive this) AND (speed this < 1)";
				statement="[this, true] call ACH_LAV_fnc_animateAntenna";
			};
			class Antenna_Retract: Antenna_Raise
			{
				displayName="Lower Antenna";
				condition="(this animationSourcePhase 'Antena1' > 0.5) AND ((missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', player]) == (this turretUnit[0])) AND (alive this) AND (speed this < 1)";
				statement="[this, false] call ACH_LAV_fnc_animateAntenna";
			};
		};
		class RenderTargets
		{
			class LaptopScreenFront
			{
				renderTarget="rendertarget0";
				class CameraView1
				{
					pointPosition="pip3_pos";
					pointDirection="pip3_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip0_topLeft",
					"pip0_topRight",
					"pip0_bottomLeft",
					"pip0_bottomRight"
				};
			};
			class LaptopScreenRear
			{
				renderTarget="rendertarget1";
				class CameraView1
				{
					pointPosition="pip4_pos";
					pointDirection="pip4_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip1_topLeft",
					"pip1_topRight",
					"pip1_bottomLeft",
					"pip1_bottomRight"
				};
			};
			class LaptopScreenLeft
			{
				renderTarget="rendertarget2";
				class CameraView1
				{
					pointPosition="pip5_pos";
					pointDirection="pip5_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip2_topLeft",
					"pip2_topRight",
					"pip2_bottomLeft",
					"pip2_bottomRight"
				};
			};
			class LaptopScreenRight
			{
				renderTarget="rendertarget3";
				class CameraView1
				{
					pointPosition="pip6_pos";
					pointDirection="pip6_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip3_topLeft",
					"pip3_topRight",
					"pip3_bottomLeft",
					"pip3_bottomRight"
				};
			};
			class LaptopScreenFront1
			{
				renderTarget="rendertarget4";
				class CameraView1
				{
					pointPosition="pip3_pos";
					pointDirection="pip3_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip4_topLeft",
					"pip4_topRight",
					"pip4_bottomLeft",
					"pip4_bottomRight"
				};
			};
			class LaptopScreenRear1
			{
				renderTarget="rendertarget5";
				class CameraView1
				{
					pointPosition="pip4_pos";
					pointDirection="pip4_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip5_topLeft",
					"pip5_topRight",
					"pip5_bottomLeft",
					"pip5_bottomRight"
				};
			};
			class LaptopScreenLeft1
			{
				renderTarget="rendertarget6";
				class CameraView1
				{
					pointPosition="pip5_pos";
					pointDirection="pip5_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip6_topLeft",
					"pip6_topRight",
					"pip6_bottomLeft",
					"pip6_bottomRight"
				};
			};
			class LaptopScreenRight1
			{
				renderTarget="rendertarget7";
				class CameraView1
				{
					pointPosition="pip6_pos";
					pointDirection="pip6_dir";
					renderQuality=2;
					renderVisionMode=0;
					fov=0.28;
				};
				bBoxes[]=
				{
					"pip7_topLeft",
					"pip7_topRight",
					"pip7_bottomLeft",
					"pip7_bottomRight"
				};
			};
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_LAV\data\lav_glass_green.rvmat",
				"ACH_LAV\data\lav_glass_green_damage.rvmat",
				"ACH_LAV\data\lav_glass_green_destruct.rvmat",
				"ACH_LAV\data\lav_glass_red.rvmat",
				"ACH_LAV\data\lav_glass_red_damage.rvmat",
				"ACH_LAV\data\lav_glass_red_destruct.rvmat",
				"ACH_LAV\data\lav_hq.rvmat",
				"ACH_LAV\data\lav_hq_damage.rvmat",
				"ACH_LAV\data\lav_hq_destruct.rvmat",
				"ACH_LAV\data\lav_hq_int_0.rvmat",
				"ACH_LAV\data\lav_hq_int_0_damage.rvmat",
				"ACH_LAV\data\lav_hq_int_0_destruct.rvmat",
				"ACH_LAV\data\lav_int_1.rvmat",
				"ACH_LAV\data\lav_int_1_damage.rvmat",
				"ACH_LAV\data\lav_int_1_destruct.rvmat",
				"ACH_LAV\data\lav_int_2.rvmat",
				"ACH_LAV\data\lav_int_2_damage.rvmat",
				"ACH_LAV\data\lav_int_2_destruct.rvmat",
				"ACH_LAV\data\lavalfa.rvmat",
				"ACH_LAV\data\lavalfa_damage.rvmat",
				"ACH_LAV\data\lavalfa_destruct.rvmat",
				"ACH_LAV\data\lavbody.rvmat",
				"ACH_LAV\data\lavbody_damage.rvmat",
				"ACH_LAV\data\lavbody_destruct.rvmat",
				"ACH_LAV\data\lavbody2.rvmat",
				"ACH_LAV\data\lavbody2_damage.rvmat",
				"ACH_LAV\data\lavbody2_destruct.rvmat"
			};
		};
		hiddenSelections[]=
		{
			"camo1",
			"camo2",
			"camo3",
			"camo4",
			"camo5",
			"camo6"
		};
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_co.paa",
			"\ACH_LAV\data\lavbody2_co.paa",
			"\ACH_LAV\data\lavalfa_ca.paa",
			"\ACH_LAV\data\lav_hq_co.paa",
			"\ACH_LAV\equipment\lav25_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
		};
		class TextureSources
		{
			class DES
			{
				displayName="Desert";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_des_co.paa",
					"\ACH_LAV\data\lavbody2_des_co.paa",
					"\ACH_LAV\data\lavalfa_des_ca.paa",
					"\ACH_LAV\data\lav_hq_des_co.paa",
					"\ACH_LAV\equipment\us_des_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_des_co.paa"
				};
				factions[]={};
			};
			class MDC_S
			{
				displayName="Horizon Island Defence Force - MERDC Summer";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_hidf_co.paa",
					"\ACH_LAV\data\lavbody2_hidf_co.paa",
					"\ACH_LAV\data\lavalfa_hidf_ca.paa",
					"\ACH_LAV\data\lav_hq_hidf_co.paa",
					"\ACH_LAV\equipment\hidf_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_hidf_g_co.paa"
				};
				factions[]={};
			};
			class OLI
			{
				displayName="Olive";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_oli_co.paa",
					"\ACH_LAV\data\lavbody2_oli_co.paa",
					"\ACH_LAV\data\lavalfa_oli_ca.paa",
					"\ACH_LAV\data\lav_hq_oli_co.paa",
					"\ACH_LAV\equipment\us_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
				};
				factions[]={};
			};
			class WDL
			{
				displayName="Woodland";
				author="www.3commandobrigade.com";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_wdl_co.paa",
					"\ACH_LAV\data\lavbody2_wdl_co.paa",
					"\ACH_LAV\data\lavalfa_wdl_ca.paa",
					"\ACH_LAV\data\lav_hq_wdl_co.paa",
					"\ACH_LAV\equipment\us_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
				};
				factions[]={};
			};
		};
		class EventHandlers: EventHandlers
		{
			class ACH_LAV_Init
			{
				init="_this call ACH_LAV_fnc_init25HQ";
			};
		};
	};
	class ACH_LAV_25_CW: ACH_LAV_25_Base
	{
		side=1;
		scope=1;
		author="www.3commandobrigade.com";
		crew="B_soldier_F";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25_CW.jpg";
		faction="BLU_F";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_wdl_co.paa",
			"\ACH_LAV\data\lavbody2_wdl_co.paa",
			"\ACH_LAV\data\lavalfa_wdl_ca.paa",
			"\ACH_LAV\equipment\us_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
		};
		textureList[]=
		{
			"WDL",
			1
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=1;
				onPhaseChanged="_this + ([[0,0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_25HQ_CW: ACH_LAV_25HQ_Base
	{
		side=1;
		scope=1;
		author="www.3commandobrigade.com";
		crew="B_soldier_F";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25HQ_CW.jpg";
		faction="BLU_F";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_wdl_co.paa",
			"\ACH_LAV\data\lavbody2_wdl_co.paa",
			"\ACH_LAV\data\lavalfa_wdl_ca.paa",
			"\ACH_LAV\data\lav_hq_wdl_co.paa",
			"\ACH_LAV\equipment\us_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
		};
		textureList[]=
		{
			"WDL",
			1
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=1;
				onPhaseChanged="_this + ([[0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_25_USMC_D: ACH_LAV_25_Base
	{
		side=1;
		scope=2;
		author="www.3commandobrigade.com";
		editorSubcategory="rhs_EdSubcat_apc";
		crew="rhsusf_usmc_marpat_d_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25_USMC_D.jpg";
		faction="rhs_faction_usmc_d";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_des_co.paa",
			"\ACH_LAV\data\lavbody2_des_co.paa",
			"\ACH_LAV\data\lavalfa_des_ca.paa",
			"\ACH_LAV\equipment\us_des_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_des_co.paa"
		};
		textureList[]=
		{
			"DES",
			1
		};
		weapons[]=
		{
			"rhsusf_weap_duke"
		};
		magazines[]=
		{
			"rhsusf_mag_duke"
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=0;
				onPhaseChanged="_this + ([[0,0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_25HQ_USMC_D: ACH_LAV_25HQ_Base
	{
		side=1;
		scope=2;
		author="www.3commandobrigade.com";
		editorSubcategory="rhs_EdSubcat_apc";
		crew="rhsusf_usmc_marpat_d_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25HQ_USMC_D.jpg";
		faction="rhs_faction_usmc_d";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_des_co.paa",
			"\ACH_LAV\data\lavbody2_des_co.paa",
			"\ACH_LAV\data\lavalfa_des_ca.paa",
			"\ACH_LAV\data\lav_hq_des_co.paa",
			"\ACH_LAV\equipment\us_des_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_des_co.paa"
		};
		textureList[]=
		{
			"DES",
			1
		};
		weapons[]=
		{
			"rhsusf_weap_duke"
		};
		magazines[]=
		{
			"rhsusf_mag_duke"
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=0;
				onPhaseChanged="_this + ([[0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_25_HIDF: ACH_LAV_25_Base
	{
		side=1;
		scope=2;
		author="www.3commandobrigade.com";
		editorSubcategory="EdSubcat_APCs";
		crew="rhsgref_hidf_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25_HIDF.jpg";
		faction="rhsgref_faction_hidf";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_hidf_co.paa",
			"\ACH_LAV\data\lavbody2_hidf_co.paa",
			"\ACH_LAV\data\lavalfa_hidf_ca.paa",
			"\ACH_LAV\equipment\hidf_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_hidf_g_co.paa"
		};
		textureList[]=
		{
			"MDC_S",
			1
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=1;
				onPhaseChanged="_this + ([[0,0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_25HQ_HIDF: ACH_LAV_25HQ_Base
	{
		side=1;
		scope=2;
		author="www.3commandobrigade.com";
		editorSubcategory="EdSubcat_APCs";
		crew="rhsgref_hidf_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25HQ_HIDF.jpg";
		faction="rhsgref_faction_hidf";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_hidf_co.paa",
			"\ACH_LAV\data\lavbody2_hidf_co.paa",
			"\ACH_LAV\data\lavalfa_hidf_ca.paa",
			"\ACH_LAV\data\lav_hq_hidf_co.paa",
			"\ACH_LAV\equipment\hidf_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_hidf_g_co.paa"
		};
		textureList[]=
		{
			"MDC_S",
			1
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=1;
				onPhaseChanged="_this + ([[0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_25_USMC_WD: ACH_LAV_25_Base
	{
		side=1;
		scope=2;
		author="www.3commandobrigade.com";
		editorSubcategory="rhs_EdSubcat_apc";
		crew="rhsusf_usmc_marpat_wd_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25_USMC_WD.jpg";
		faction="rhs_faction_usmc_wd";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_wdl_co.paa",
			"\ACH_LAV\data\lavbody2_wdl_co.paa",
			"\ACH_LAV\data\lavalfa_wdl_ca.paa",
			"\ACH_LAV\equipment\us_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
		};
		textureList[]=
		{
			"WDL",
			0.89999998,
			"OLI",
			0.1
		};
		weapons[]=
		{
			"rhsusf_weap_duke"
		};
		magazines[]=
		{
			"rhsusf_mag_duke"
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=0;
				onPhaseChanged="_this + ([[0,0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_25HQ_USMC_WD: ACH_LAV_25HQ_Base
	{
		side=1;
		scope=2;
		author="www.3commandobrigade.com";
		editorSubcategory="rhs_EdSubcat_apc";
		crew="rhsusf_usmc_marpat_wd_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25HQ_USMC_WD.jpg";
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		faction="rhs_faction_usmc_wd";
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_wdl_co.paa",
			"\ACH_LAV\data\lavbody2_wdl_co.paa",
			"\ACH_LAV\data\lavalfa_wdl_ca.paa",
			"\ACH_LAV\data\lav_hq_wdl_co.paa",
			"\ACH_LAV\equipment\us_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa"
		};
		textureList[]=
		{
			"WDL",
			0.89999998,
			"OLI",
			0.1
		};
		weapons[]=
		{
			"rhsusf_weap_duke"
		};
		magazines[]=
		{
			"rhsusf_mag_duke"
		};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=0;
				onPhaseChanged="_this + ([[0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	// >>> ACH_LAV_AD vehicles
	class ACH_LAV_AD_Base: ACH_LAV_Base
	{
		author="ACH";
		scope=0;
		class Library
		{
			libTextDesc="LAV-AD: air-defence variant of the LAV-25 with a 25 mm GAU-12 gun and FIM-92 Stinger launchers.";
		};
		displayName="LAV-AD";
		gunnerCanSee=31;
		radarType=2;
		reportRemoteTargets=1;
		receiveRemoteTargets=1;
		// 2026-12-20: направление ракет у TankOrCar движок берёт отсюда (Samples Core cfgVehicles.hpp: «1st value is name of point in memory LOD,
		// if this point doesn't exist use 2nd one»). По умолчанию spice rakety / usti hlavne и konec rakety / konec hlavne — в нашей модели
		// их нет, weaponDirection Stinger был нулевым (0° при стволе 15,7°), захват шёл только у горизонта. Точки на otochlaven
		memoryPointMissile[]={"stinger_1_dir","muzzle_1"};
		memoryPointMissileDir[]={"stinger_1","chamber_1"};
		class Components: Components
		{
			class SensorsManagerComponent
			{
				class Components
				{
					class IRSensorComponent: SensorTemplateIR
					{
						class AirTarget
						{
							minRange=500;
							maxRange=7000;
							objectDistanceLimitCoef=-1;
							viewDistanceLimitCoef=1;
						};
						class GroundTarget
						{
							minRange=500;
							maxRange=4000;
							objectDistanceLimitCoef=1;
							viewDistanceLimitCoef=1;
						};
						angleRangeHorizontal=50;
						angleRangeVertical=35;
						maxTrackableSpeed=420;
						animDirection="mainGun";
						aimDown=0;
					};
					class VisualSensorComponent: SensorTemplateVisual
					{
						class AirTarget
						{
							minRange=500;
							maxRange=5000;
							objectDistanceLimitCoef=-1;
							viewDistanceLimitCoef=1;
						};
						class GroundTarget
						{
							minRange=500;
							maxRange=3500;
							objectDistanceLimitCoef=1;
							viewDistanceLimitCoef=1;
						};
						angleRangeHorizontal=50;
						angleRangeVertical=35;
						maxTrackableSpeed=420;
						animDirection="mainGun";
						aimDown=0;
					};

					class ActiveRadarSensorComponent: SensorTemplateActiveRadar
					{
						class AirTarget
						{
							minRange=8000;
							maxRange=8000;
							objectDistanceLimitCoef=-1;
							viewDistanceLimitCoef=-1;
						};
						class GroundTarget
						{
							minRange=6000;
							maxRange=6000;
							objectDistanceLimitCoef=-1;
							viewDistanceLimitCoef=-1;
						};
						typeRecognitionDistance=6000;
						angleRangeHorizontal=360;
						angleRangeVertical=100;
						aimDown=-45;
						maxTrackableSpeed=694.44397;
					};
					class DataLinkSensorComponent: SensorTemplateDataLink
					{
					};
				};
			};
		};
		transportSoldier=0;
		cargoProxyIndexes[]={};
		cargoIsCoDriver[]={};
		cargoAction[]={};
		cargoDoors[]={};
		cargoCompartments[]={};
		getInProxyOrder[]={};
		smokeLauncherGrenadeCount=8;
		memoryPointCM[]=
		{
			"smoke1",
			"smoke2",
			"smoke3",
			"smoke4",
			"smoke5",
			"smoke6",
			"smoke7",
			"smoke8"
		};
		memoryPointCMDir[]=
		{
			"smoke1_dir",
			"smoke2_dir",
			"smoke3_dir",
			"smoke4_dir",
			"smoke5_dir",
			"smoke6_dir",
			"smoke7_dir",
			"smoke8_dir"
		};
		hiddenSelections[]={"camo1","camo2","camo3","camo5","camo6","camo_ad"};
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_wdl_co.paa",
			"\ACH_LAV\data\lavbody2_wdl_co.paa",
			"\ACH_LAV\data\lavalfa_wdl_ca.paa",
			"\ACH_LAV\equipment\us_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa",
			"\ACH_LAV\data\ach_lav_ad_wdl_co.paa"
		};
		class TextureSources
		{
			class DES
			{
				displayName="Desert";
				author="ACH";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_des_co.paa",
					"\ACH_LAV\data\lavbody2_des_co.paa",
					"\ACH_LAV\data\lavalfa_des_ca.paa",
					"\ACH_LAV\equipment\us_des_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_des_co.paa",
					"\ACH_LAV\data\ach_lav_ad_des_co.paa"
				};
				factions[]={};
			};
			class MDC_S
			{
				displayName="Horizon Island Defence Force - MERDC Summer";
				author="ACH";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_hidf_co.paa",
					"\ACH_LAV\data\lavbody2_hidf_co.paa",
					"\ACH_LAV\data\lavalfa_hidf_ca.paa",
					"\ACH_LAV\equipment\hidf_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_hidf_g_co.paa",
					"\ACH_LAV\data\ach_lav_ad_mdc_co.paa"
				};
				factions[]={};
			};
			class OLI
			{
				displayName="Olive";
				author="ACH";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_oli_co.paa",
					"\ACH_LAV\data\lavbody2_oli_co.paa",
					"\ACH_LAV\data\lavalfa_oli_ca.paa",
					"\ACH_LAV\equipment\us_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_wdl_co.paa",
					"\ACH_LAV\data\ach_lav_ad_oli_co.paa"
				};
				factions[]={};
			};
			class WDL
			{
				displayName="Woodland";
				author="ACH";
				textures[]=
				{
					"\ACH_LAV\data\lavbody_wdl_co.paa",
					"\ACH_LAV\data\lavbody2_wdl_co.paa",
					"\ACH_LAV\data\lavalfa_wdl_ca.paa",
					"\ACH_LAV\equipment\us_backpacks_co.paa",
					"\ACH_LAV\equipment\cied_dome_wdl_co.paa",
					"\ACH_LAV\data\ach_lav_ad_wdl_co.paa"
				};
				factions[]={};
			};
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_LAV\data\lav_glass_green.rvmat",
				"ACH_LAV\data\lav_glass_green_damage.rvmat",
				"ACH_LAV\data\lav_glass_green_destruct.rvmat",
				"ACH_LAV\data\lav_glass_red.rvmat",
				"ACH_LAV\data\lav_glass_red_damage.rvmat",
				"ACH_LAV\data\lav_glass_red_destruct.rvmat",
				"ACH_LAV\data\lav_hq.rvmat",
				"ACH_LAV\data\lav_hq_damage.rvmat",
				"ACH_LAV\data\lav_hq_destruct.rvmat",
				"ACH_LAV\data\lav_int_0.rvmat",
				"ACH_LAV\data\lav_int_0_damage.rvmat",
				"ACH_LAV\data\lav_int_0_destruct.rvmat",
				"ACH_LAV\data\lav_int_1.rvmat",
				"ACH_LAV\data\lav_int_1_damage.rvmat",
				"ACH_LAV\data\lav_int_1_destruct.rvmat",
				"ACH_LAV\data\lav_int_2.rvmat",
				"ACH_LAV\data\lav_int_2_damage.rvmat",
				"ACH_LAV\data\lav_int_2_destruct.rvmat",
				"ACH_LAV\data\lavalfa.rvmat",
				"ACH_LAV\data\lavalfa_damage.rvmat",
				"ACH_LAV\data\lavalfa_destruct.rvmat",
				"ACH_LAV\data\lavbody.rvmat",
				"ACH_LAV\data\lavbody_damage.rvmat",
				"ACH_LAV\data\lavbody_destruct.rvmat",
				"ACH_LAV\data\lavbody2.rvmat",
				"ACH_LAV\data\lavbody2_damage.rvmat",
				"ACH_LAV\data\lavbody2_destruct.rvmat",
				"ACH_LAV\data\ach_lav_ad.rvmat",
				"ACH_LAV\data\ach_lav_ad_damage.rvmat",
				"ACH_LAV\data\ach_lav_ad_destruct.rvmat",
				"ACH_LAV\data\ach_lav_ad_glass.rvmat",
				"ACH_LAV\data\ach_lav_ad_glass_damage.rvmat",
				"ACH_LAV\data\ach_lav_ad_glass_destruct.rvmat"
			};
		};
		class AnimationSources: AnimationSources
		{
			class HatchDriver
			{
				source="door";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="hatch_driver_axis";
			};
			class HatchGunner
			{
				source="door";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="hatch_gunner_axis";
			};
			class HatchCommander
			{
				source="door";
				animPeriod=1;
				initPhase=0;
				sound="MetalOldBigDoorsSound";
				soundPosition="hatch_commander_axis";
			};
			class Sparewheel_3_Hide
			{
				displayName="Hide Spare Wheel 3";
				author="www.3commandobrigade.com";
				source="user";
				animPeriod=1e-006;
				initPhase=1;
			};
			class Cannon_Hide_Flash
			{
				source="reload";
				weapon="ACH_LAV_AD_weap_GAU12";
			};
			class Cannon_Revolving_Flash
			{
				source="ammorandom";
				weapon="ACH_LAV_AD_weap_GAU12";
			};
			class ad_barrels_spin
			{
				source="revolving";
				weapon="ACH_LAV_AD_weap_GAU12";
			};
			class ad_stinger_ammo
			{
				source="ammo";
				weapon="ACH_LAV_AD_weap_Stinger";
			};
		};
		class EventHandlers: EventHandlers
		{
			class ACH_LAV_Init
			{
				init="_this call ACH_LAV_fnc_initAD";
				fired="_this call ACH_LAV_fnc_adFired";
			};
		};
		class Attributes
		{
			class ACH_LAV_enableRandomisation
			{
				property="ACH_LAV_enableRandomisation";
				control="Checkbox";
				displayName="Enable randomisation";
				tooltip="Enable randomisation. This overrides any Eden assigned skins";
				expression="if !(_value) then { _this call ACH_LAV_fnc_disableRandomize; };";
				typeName="BOOL";
				condition="objectControllable";
				defaultValue="(true)";
			};
			class ACH_LAV_enableTI
			{
				property="ACH_LAV_enableTI";
				control="Checkbox";
				displayName="Enable Thermal Imaging";
				tooltip="Enable Thermal Imaging in the turret";
				expression="if (!is3DEN) then { _this spawn { sleep 10; _this disableTIEquipment false; }; };";
				typeName="BOOL";
				condition="objectVehicle";
				defaultValue="(false)";
			};
		};
		class Turrets
		{
			class LAVGunnerTurret: NewTurret
			{
				proxyType="CPGunner";
				proxyIndex=1;
				gunnerName="Gunner";
				body="mainTurret";
				gun="mainGun";
				gunBeg="muzzle_1";
				gunEnd="chamber_1";
				animationSourceBody="mainTurret";
				animationSourceGun="mainGun";
				animationSourceHatch="hatchGunner";
				gunnergetInAction="GetInHigh";
				gunnergetOutAction="GetOutHigh";
				gunnerCompartments="Compartment1";
				weapons[]={"ACH_LAV_AD_weap_GAU12","ACH_LAV_AD_weap_Stinger"};
				magazines[]=
				{
					"ACH_LAV_AD_495Rnd_25mm_HEIT",
					"ACH_LAV_AD_495Rnd_25mm_HEIT",
					"ACH_LAV_AD_8Rnd_stinger",
					"ACH_LAV_AD_8Rnd_stinger"
				};
				minTurn=-360;
				maxTurn=360;
				initTurn=0;
				minElev=-8;
				maxElev=65;
				initElev=0;
				maxHorizontalRotSpeed=0.9;
				maxVerticalRotSpeed=0.8;
				soundServo[]=
				{
					"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_gunner",
					0.56234133,
					1,
					30
				};
				soundServoVertical[]=
				{
					"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_gunner_vertical",
					0.56234133,
					1,
					30
				};
				isPersonTurret=1;
				personTurretAction="vehicle_turnout_2";
				minOutElev=-20;
				maxOutElev=20;
				initOutElev=0;
				minOutTurn=-12;
				maxOutTurn=110;
				initOutTurn=0;
				gunnerForceOptics=0;
				gunnerAction="vehicle_turnout_2";
				gunnerInAction="ACH_LAV_CommanderIn";
				forceHideGunner=0;
				gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_7.p3d";
				gunnerOutOpticsModel="";
				memoryPointGun="machinegun";
				memoryPointGunnerOptics="gunnerview";
				memoryPointsGetInGunner="pos gunner";
				memoryPointsGetInGunnerDir="pos gunner dir";
				selectionFireAnim="zasleh_cannon";
				stabilizedInAxes=3;
				outGunnerMayFire=0;
				lodTurnedOut=1000;
				lodTurnedIn=1000;
				lodOpticsIn=1000;
				startEngine=1;
				primaryGunner=1;
				turretInfoType="RscOptics_ACH_LAV_Gun";
				class Components
				{
					class VehicleSystemsDisplayManagerComponentLeft: VehicleSystemsTemplateLeftGunner
					{
						class Components: components
						{
							class SensorDisplay
							{
								componentType="SensorsDisplayComponent";
								range[]={16000,8000,4000,2000};
								resource="RscCustomInfoSensors";
							};
						};
					};
					class VehicleSystemsDisplayManagerComponentRight: VehicleSystemsTemplateRightGunner
					{
						defaultDisplay="SensorDisplay";
						class Components: components
						{
							class SensorDisplay
							{
								componentType="SensorsDisplayComponent";
								range[]={16000,8000,4000,2000};
								resource="RscCustomInfoSensors";
							};
						};
					};
				};
				gunnerDoor="HatchGunner";
				viewGunnerInExternal=0;
				class OpticsIn
				{
					class Sight1
					{
						initAngleX=0;
						minAngleX=0;
						maxAngleX=0;
						initAngleY=0;
						minAngleY=0;
						maxAngleY=0;
						initFov=0.2;
						minFov=0.2;
						maxFov=0.2;
						directionStabilized=0;
						visionMode[]={"Normal","NVG","TI"};
						thermalMode[]={2,3};
						gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_7_low.p3d";
						gunnerOpticsEffect[]={};
					};
					class Sight5: Sight1
					{
						initFov=0.050000001;
						minFov=0.050000001;
						maxFov=0.050000001;
						gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_7_high.p3d";
					};
					class Periscope: Sight1
					{
						initFov=0.25;
						minFov=0.25;
						maxFov=0.25;
						gunnerOpticsModel="\rhsusf\addons\rhsusf_optics\data\rhsusf_vision_block";
					};
				};
				class HitPoints
				{
					class HitTurret
					{
						name="vez";
						visual="vez";
						armor=0.5;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.1;
						radius=0.15000001;
					};
					class HitGun
					{
						name="zbran";
						visual="zbran";
						armor=0.40000001;
						material=-1;
						passThrough=0.1;
						minimalHit=0.0099999998;
						explosionShielding=0.2;
						radius=0.1;
					};
				};
				class ViewGunner
				{
					initAngleX=5;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=0;
					minAngleY=-150;
					maxAngleY=150;
					initFov=0.69999999;
					minFov=0.25;
					maxFov=1.1;
				};
				gunnerOpticsEffect[]=
				{
					"TankGunnerOptics2",
					"OpticsBlur1",
					"OpticsCHAbera1"
				};
				class Turrets
				{
					class LAVCommanderOptics: NewTurret
					{
						proxyType="CPCommander";
						proxyIndex=1;
						gunnerName="Commander";
						commanding=2;
						primaryGunner=0;
						primaryObserver=1;
						gunnerOpticsShowCursor=0;
						body="obsTurret";
						gun="obsGun";
						animationSourceBody="obsTurret";
						animationSourceGun="obsGun";
						animationSourceHatch="hatchCommander";
						gunnerCompartments="Compartment1";
						weapons[]={"SmokeLauncher"};
						magazines[]={"SmokeLauncherMag","SmokeLauncherMag"};
						soundServo[]={"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_comm",1,1,30};
						soundServoVertical[]={"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_comm",1,1,30};
						startEngine=0;
						gunBeg="";
						gunEnd="";
						isPersonTurret=1;
						personTurretAction="vehicle_turnout_2";
						minOutElev=-20;
						maxOutElev=20;
						initOutElev=0;
						minOutTurn=-16;
						maxOutTurn=32;
						initOutTurn=0;
						gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_com.p3d";
						gunnerOutOpticsModel="";
						gunnerOutOpticsColor[]={0,0,0,1};
						gunnerOutForceOptics=0;
						gunnerOutOpticsShowCursor=0;
						lodTurnedOut=1000;
						lodTurnedIn=1000;
						lodOpticsOut=1000;
						lodOpticsIn=1000;
						gunnerAction="vehicle_turnout_2";
						gunnerInAction="ACH_LAV_CommanderIn";
						gunnergetInAction="GetInHigh";
						gunnergetOutAction="GetOutHigh";
						outGunnerMayFire=1;
						stabilizedInAxes=3;
						memoryPointGunnerOptics="commanderview";
						memoryPointsGetInGunner="pos commander";
						memoryPointsGetInGunnerDir="pos commander dir";
						turretInfoType="RscOptics_ACH_LAV";
						class Components
						{
							class VehicleSystemsDisplayManagerComponentLeft: VehicleSystemsTemplateLeftCommander
							{
								class Components: components
								{
									class SensorDisplay
									{
										componentType="SensorsDisplayComponent";
										range[]={16000,8000,4000,2000};
										resource="RscCustomInfoSensors";
									};
								};
							};
							class VehicleSystemsDisplayManagerComponentRight: VehicleSystemsTemplateRightCommander
							{
								defaultDisplay="SensorDisplay";
								class Components: components
								{
									class SensorDisplay
									{
										componentType="SensorsDisplayComponent";
										range[]={16000,8000,4000,2000};
										resource="RscCustomInfoSensors";
									};
								};
							};
						};
						forceHideGunner=0;
						viewGunnerInExternal=0;
						gunnerDoor="HatchCommander";
						class ViewOptics: RCWSOptics
						{
							visionMode[]={"Normal","NVG"};
							thermalMode[]={2,3};
							initAngleX=0;
							minAngleX=-30;
							maxAngleX=30;
							initAngleY=0;
							minAngleY=-100;
							maxAngleY=100;
							initFov=0.2;
							minFov=0.050000001;
							maxFov=0.2;
						};
						class OpticsIn
						{
							class Wide: ViewOptics
							{
								initFov=0.234;
								minFov=0.234;
								maxFov=0.234;
								gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_com.p3d";
							};
							class Narrow: Wide
							{
								initFov=0.07;
								minFov=0.07;
								maxFov=0.07;
								gunnerOpticsModel="\ACH_LAV\ACH_LAV_scope_com.p3d";
							};
						};
						class ViewGunner
						{
							initAngleX=5;
							minAngleX=-65;
							maxAngleX=85;
							initAngleY=0;
							minAngleY=-150;
							maxAngleY=150;
							initFov=0.69999999;
							minFov=0.25;
							maxFov=1.1;
						};
						class HitPoints
						{
							class HitComTurret
							{
								name="HitTurretCom";
								visual="HitTurretCom";
								armor=0.5;
								material=-1;
								passThrough=0.1;
								minimalHit=0.0099999998;
								explosionShielding=0.1;
								radius=0.15000001;
							};
							class HitComGun
							{
								name="HitGunCom";
								visual="HitGunCom";
								armor=0.40000001;
								material=-1;
								passThrough=0.1;
								minimalHit=0.0099999998;
								explosionShielding=0.2;
								radius=0.1;
							};
						};
					};
				};
			};
		};
	};
	class ACH_LAV_AD_Stinger_Base: ACH_LAV_AD_Base
	{
		scope=0;
		displayName="LAV-AD (2x4 Stinger)";
		model="\ACH_LAV\ACH_LAV_AD_Stinger.p3d";
		class Turrets: Turrets
		{
			class LAVGunnerTurret: LAVGunnerTurret
			{
				weapons[]={"ACH_LAV_AD_weap_GAU12","ACH_LAV_AD_weap_Stinger"};
				// 2026-12-20: направление ракеты (и головки при захвате) — по точкам ствола, а не труб: с stinger_1_dir / stinger_1 головка не поднималась
				// с пушкой (захват только до ~7,5° над горизонтом). Трубы параллельны стволу; в трубу снаряд переносит fn_adFired.sqf
				missileBeg="muzzle_1";
				missileEnd="chamber_1";
				magazines[]=
				{
					"ACH_LAV_AD_495Rnd_25mm_HEIT",
					"ACH_LAV_AD_495Rnd_25mm_HEIT",
					"ACH_LAV_AD_8Rnd_stinger",
					"ACH_LAV_AD_8Rnd_stinger"
				};
			};
		};
	};
	class ACH_LAV_AD_Stinger_USMC_D: ACH_LAV_AD_Stinger_Base
	{
		side=1;
		scope=2;
		author="ACH";
		editorSubcategory="rhs_EdSubcat_aa";
		crew="rhsusf_usmc_marpat_d_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25_USMC_D.jpg";
		faction="rhs_faction_usmc_d";
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_des_co.paa",
			"\ACH_LAV\data\lavbody2_des_co.paa",
			"\ACH_LAV\data\lavalfa_des_ca.paa",
			"\ACH_LAV\equipment\us_des_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_des_co.paa",
			"\ACH_LAV\data\ach_lav_ad_des_co.paa"
		};
		textureList[]={"DES",1};
		weapons[]={"rhsusf_weap_duke"};
		magazines[]={"rhsusf_mag_duke"};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=0;
				onPhaseChanged="_this + ([[0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_AD_Stinger_USMC_WD: ACH_LAV_AD_Stinger_Base
	{
		side=1;
		scope=2;
		author="ACH";
		editorSubcategory="rhs_EdSubcat_aa";
		crew="rhsusf_usmc_marpat_wd_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25_USMC_WD.jpg";
		faction="rhs_faction_usmc_wd";
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_wdl_co.paa",
			"\ACH_LAV\data\lavbody2_wdl_co.paa",
			"\ACH_LAV\data\lavalfa_wdl_ca.paa",
			"\ACH_LAV\equipment\us_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_wdl_co.paa",
			"\ACH_LAV\data\ach_lav_ad_wdl_co.paa"
		};
		textureList[]={"WDL",0.89999998,"OLI",0.1};
		weapons[]={"rhsusf_weap_duke"};
		magazines[]={"rhsusf_mag_duke"};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=0;
				onPhaseChanged="_this + ([[0,0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	class ACH_LAV_AD_Stinger_HIDF: ACH_LAV_AD_Stinger_Base
	{
		side=1;
		scope=2;
		author="ACH";
		editorSubcategory="EdSubcat_AAs";
		crew="rhsgref_hidf_crewman";
		editorpreview="\ACH_LAV\data\ui\ACH_LAV_25_HIDF.jpg";
		faction="rhsgref_faction_hidf";
		tf_RadioType="TFAR_rt1523g";
		tf_hasLRradio=1;
		tf_isolatedAmount=0.30000001;
		tf_range=30000;
		hiddenSelectionsTextures[]=
		{
			"\ACH_LAV\data\lavbody_hidf_co.paa",
			"\ACH_LAV\data\lavbody2_hidf_co.paa",
			"\ACH_LAV\data\lavalfa_hidf_ca.paa",
			"\ACH_LAV\equipment\hidf_backpacks_co.paa",
			"\ACH_LAV\equipment\cied_dome_hidf_g_co.paa",
			"\ACH_LAV\data\ach_lav_ad_mdc_co.paa"
		};
		textureList[]={"MDC_S",1};
		class AnimationSources: AnimationSources
		{
			class Duke_Hide
			{
				displayName="Hide Counter IED";
				author="www.3commandobrigade.com";
				source="user";
				mass=-20;
				animPeriod=9.9999997e-006;
				initPhase=1;
				onPhaseChanged="_this + ([[0,0]]) call rhs_fnc_duke_vg;";
			};
		};
	};
	// <<< ACH_LAV_AD vehicles
};
class CfgWeapons
{
	class autocannon_30mm_CTWS;
	class RHS_weap_M242BC: autocannon_30mm_CTWS
	{
		class HE;
		class AP;
	};
	class ACH_LAV_weap_M242: RHS_weap_M242BC
	{
		// ACH 2026-12-09: настройки класса пушки до стволов не доходят, повторены в стволах (RHS-wiki 05, правило 4)
		class HE: HE
		{
			ballisticsComputer="1 + 2 + 16";
			FCSMaxLeadSpeed=25;
		};
		class AP: AP
		{
			ballisticsComputer="1 + 2 + 16";
			FCSMaxLeadSpeed=25;
		};
		scope=2;
		displayName="25mm M242";
		ballisticsComputer="1 + 16";
		FCSMaxLeadSpeed=25;
		FCSZeroingDelay=1;
		magazines[]=
		{
			"rhs_mag_70Rnd_25mm_M242_APFSDS",
			"rhs_mag_230Rnd_25mm_M242_HEI"
		};
		selectionFireAnim="zasleh_cannon";
		muzzles[]=
		{
			"HE",
			"AP"
		};
		class GunParticles
		{
			class Effect
			{
				effectName="AutoCannonFired";
				positionName="muzzle_1";
				directionName="barrel_smoke";
			};
			class Shell
			{
				effectName="RHS_HeavyGunCartridge1";
				positionName="shell_eject_pos";
				directionName="shell_eject_dir";
			};
		};
	};
	class rhs_weap_m240_m113;
	class ACH_LAV_weap_M240C: rhs_weap_m240_m113
	{
		scope=2;
		displayName="M240C";
		magazines[]=
		{
			"ACH_LAV_200Rnd_762x51_green",
			"ACH_LAV_200Rnd_762x51_red",
			"ACH_LAV_200Rnd_762x51_yellow",
			"rhs_mag_762x51_M240_200"
		};
		class GunParticles
		{
			class M240_AmmoBeltLinkEject
			{
				positionName="ammobeltlinks_start";
				directionName="ammobeltlinks_end";
				effectName="MachineGunEject2";
			};
			class M240_AmmoBeltCaseEject
			{
				positionName="shelleject_start";
				directionName="shelleject_end";
				effectName="RHSUSF_762Cartridge";
			};
			class M240_WhiteGas
			{
				positionName="usti hlavne";
				directionName="konec hlavne";
				effectName="MachineGunCloud";
			};
			class M240_RHSUSF_BarrelRefract
			{
				positionName="usti hlavne";
				directionName="usti hlavne up";
				effectName="RHSUSF_BarrelRefractHeavy";
			};
		};
	};
	class rhs_weap_m240veh;
	class ACH_LAV_weap_M240veh: rhs_weap_m240veh
	{
		ballisticsComputer="2";
		magazines[]=
		{
			"ACH_LAV_1100Rnd_762x51_green",
			"ACH_LAV_1100Rnd_762x51_red",
			"ACH_LAV_1100Rnd_762x51_yellow",
			"ACH_LAV_1200Rnd_762x51_green",
			"ACH_LAV_1200Rnd_762x51_red",
			"ACH_LAV_1200Rnd_762x51_yellow",
			"ACH_LAV_200Rnd_762x51_green",
			"ACH_LAV_200Rnd_762x51_red",
			"ACH_LAV_200Rnd_762x51_yellow",
			"rhs_mag_1100Rnd_762x51_M240",
			"rhs_mag_762x51_M240_1200",
			"rhs_mag_762x51_M240_200"
		};
	};
	// >>> ACH_LAV_AD weapons
	// ---- LAV-AD (пушка и Stinger по MDE LAV-AD, 2026-12-17) ----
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
		class manual: manual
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
		class close: close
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
		class short: short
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
		class medium: medium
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
		class far: far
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
	};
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
		lockingTargetSound[]={"\ACH_LAV\sounds\ad_stinger_seek.ogg",2,1};
		lockedTargetSound[]={"\ACH_LAV\sounds\ad_stinger_track.ogg",2,1};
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
	// <<< ACH_LAV_AD weapons
};

class CfgMagazines
{
	class rhs_mag_762x51_M240_200;
	class rhs_mag_762x51_M240_1200;
	class rhs_mag_1100Rnd_762x51_M240;
	class ACH_LAV_200Rnd_762x51_green: rhs_mag_762x51_M240_200
	{
		ammo="ACH_LAV_762x51_Ball_Green";
	};
	class ACH_LAV_200Rnd_762x51_red: rhs_mag_762x51_M240_200
	{
		ammo="ACH_LAV_762x51_Ball_Red";
	};
	class ACH_LAV_200Rnd_762x51_yellow: rhs_mag_762x51_M240_200
	{
		ammo="ACH_LAV_762x51_Ball_Yellow";
	};
	class ACH_LAV_1100Rnd_762x51_green: rhs_mag_1100Rnd_762x51_M240
	{
		ammo="ACH_LAV_762x51_Ball_Green";
	};
	class ACH_LAV_1100Rnd_762x51_red: rhs_mag_1100Rnd_762x51_M240
	{
		ammo="ACH_LAV_762x51_Ball_Red";
	};
	class ACH_LAV_1100Rnd_762x51_yellow: rhs_mag_1100Rnd_762x51_M240
	{
		ammo="ACH_LAV_762x51_Ball_Yellow";
	};
	class ACH_LAV_1200Rnd_762x51_green: rhs_mag_762x51_M240_1200
	{
		ammo="ACH_LAV_762x51_Ball_Green";
	};
	class ACH_LAV_1200Rnd_762x51_red: rhs_mag_762x51_M240_1200
	{
		ammo="ACH_LAV_762x51_Ball_Red";
	};
	class ACH_LAV_1200Rnd_762x51_yellow: rhs_mag_762x51_M240_1200
	{
		ammo="ACH_LAV_762x51_Ball_Yellow";
	};
	// >>> ACH_LAV_AD magazines
	// ---- LAV-AD ----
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
	// <<< ACH_LAV_AD magazines
};
class CfgAmmo
{
	class rhs_ammo_762x51_M80A1EPR_Ball;
	class ACH_LAV_762x51_Ball_Green: rhs_ammo_762x51_M80A1EPR_Ball
	{
		model="\a3\Weapons_f\Data\bullettracer\tracer_green";
	};
	class ACH_LAV_762x51_Ball_Red: rhs_ammo_762x51_M80A1EPR_Ball
	{
		model="\a3\Weapons_f\Data\bullettracer\tracer_red";
	};
	class ACH_LAV_762x51_Ball_Yellow: rhs_ammo_762x51_M80A1EPR_Ball
	{
		model="\a3\Weapons_f\Data\bullettracer\tracer_yellow";
	};
	// >>> ACH_LAV_AD ammo
	// ---- LAV-AD ----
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
		model="\A3\Weapons_f\Data\bullettracer\tracer_red";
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
	// <<< ACH_LAV_AD ammo
};
