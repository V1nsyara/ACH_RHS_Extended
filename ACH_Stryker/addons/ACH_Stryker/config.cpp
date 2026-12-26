// ACH_Stryker - семейство Stryker одним аддоном: изменённые RHS Stryker M1126.
//   M1128 MGS - своя башня 105 мм и M2 командира; исходники: ACH_Stryker/src, README.md.
//   M1129     - 120-мм миномёт в открытом кормовом отсеке; исходники: ACH_Stryker/m1129.
// Физика, живучесть, звуки и водитель - RHS.
class CfgPatches
{
	class ACH_Stryker
	{
		name="ACH Stryker";
		author="ACH";
		units[]=
		{
			"ACH_Stryker_M1128_M2_wd","ACH_Stryker_M1128_M2_d","ACH_Stryker_M1128_M2_od",
			"ACH_Stryker_M1129_wd","ACH_Stryker_M1129_od","ACH_Stryker_M1129_d"
		};
		weapons[]=
		{
			"ACH_Stryker_M68A2","ACH_Stryker_M2","ACH_Stryker_M240C",
			"ACH_Stryker_M1129_Mortar","ACH_Stryker_M1129_M240B","ACH_Stryker_M1129_weap_M6"
		};
		requiredVersion=2.18;
		requiredAddons[]=
		{
			"A3_Weapons_F",
			"A3_Cargoposes_F_Heli",
			"rhsusf_c_stryker",
			"rhsusf_c_weapons",
			"rhsusf_c_heavyweapons",
			"rhsusf_c_m1a1"
		};
	};
};

class CfgFunctions
{
	class ACH_Stryker_M1129
	{
		class M1129
		{
			file="\ACH_Stryker\functions";
			class watch {};
		};
	};
};

// ---------------------------------------------------------------- боеприпасы
class CfgAmmo
{
	class Sh_82mm_AMOS;
	class Sh_82mm_AMOS_LG;
	class Smoke_120mm_AMOS_White;
	class Flare_82mm_AMOS_White_Illumination;
	class M_Mo_120mm_AT_LG;

	// 120 мм M934: между ванильными 82 мм (165 / 52 / 18) и 155 мм (340 / 125 / 30)
	class ACH_Stryker_M1129_Sh_120mm_HE: Sh_82mm_AMOS
	{
		// калибр для перевооружения ACE (иначе наследуется 82 или 155 мм)
		ace_rearm_caliber=120;
		hit=250;
		indirectHit=90;
		indirectHitRange=24;
		cost=300;
	};
	class ACH_Stryker_M1129_Sh_120mm_Smoke: Smoke_120mm_AMOS_White
	{
		ace_rearm_caliber=120;
	};
	class ACH_Stryker_M1129_Flare_120mm: Flare_82mm_AMOS_White_Illumination
	{
		ace_rearm_caliber=120;
		intensity=90000;
		timeToLive=75;
	};
	// лазерная: ванильная головка (как лазерная мина 82-мм миномёта ACE) - любой лазерный целеуказатель, без кодов
	class ACH_Stryker_M1129_M_120mm_LG: M_Mo_120mm_AT_LG
	{
		hit=500;
		indirectHit=80;
		indirectHitRange=12;
	};
	class ACH_Stryker_M1129_Sh_120mm_LG: Sh_82mm_AMOS_LG
	{
		ace_rearm_caliber=120;
		submunitionAmmo="ACH_Stryker_M1129_M_120mm_LG";
		hit=250;
		triggerDistance=400;
		cost=500;
	};
};

class CfgMagazines
{
	// ---- M1128
	class 40Rnd_105mm_APFSDS_T_Red;
	class 20Rnd_105mm_HEAT_MP_T_Red;
	class ACH_Stryker_12Rnd_105mm_APFSDS: 40Rnd_105mm_APFSDS_T_Red
	{
		author="ACH";
		count=12;
	};
	class ACH_Stryker_6Rnd_105mm_HEAT: 20Rnd_105mm_HEAT_MP_T_Red
	{
		author="ACH";
		count=6;
	};
	// ОФ: фугасный M393A3 из RHS (в игре и в RHS нет готового магазина под него)
	class ACH_Stryker_6Rnd_105mm_HE: 20Rnd_105mm_HEAT_MP_T_Red
	{
		author="ACH";
		displayName="105 мм M393A3 ОФ";
		displayNameShort="ОФ";
		displayNameMFDFormat="HE";
		descriptionShort="105-мм осколочно-фугасный выстрел M393A3";
		ammo="rhs_ammo_M393A3";
		initSpeed=750;
		count=6;
	};
	// ---- M1129
	class 8Rnd_82mm_Mo_shells;
	class 8Rnd_82mm_Mo_Smoke_white;
	class 8Rnd_82mm_Mo_Flare_white_illumination;
	class 8Rnd_82mm_Mo_LG;
	class rhsusf_mag_L8A3_16;

	// 60 мин: ОФ 36, дым 10, свет 6, лазер 8. initSpeed - заряд 4: 7,2 км при 47 градусах без сопротивления воздуха.
	// ace_artillerytables_airFriction=0: таблицы ACE совпадают с артиллерийским компьютером при любых настройках ACE
	class ACH_Stryker_M1129_36Rnd_120mm_HE: 8Rnd_82mm_Mo_shells
	{
		author="ACH";
		displayName="120 мм M934 ОФ";
		displayNameShort="ОФ";
		displayNameMFDFormat="HE";
		descriptionShort="120-мм осколочно-фугасная мина M934";
		ammo="ACH_Stryker_M1129_Sh_120mm_HE";
		count=36;
		initSpeed=266;
		ace_artillerytables_airFriction=0;
	};
	class ACH_Stryker_M1129_10Rnd_120mm_Smoke: 8Rnd_82mm_Mo_Smoke_white
	{
		author="ACH";
		displayName="120 мм M929 дымовая";
		displayNameShort="Дым";
		displayNameMFDFormat="SMOKE";
		descriptionShort="120-мм дымовая мина M929";
		ammo="ACH_Stryker_M1129_Sh_120mm_Smoke";
		count=10;
		initSpeed=266;
		ace_artillerytables_airFriction=0;
	};
	class ACH_Stryker_M1129_6Rnd_120mm_Illum: 8Rnd_82mm_Mo_Flare_white_illumination
	{
		author="ACH";
		displayName="120 мм M930 осветительная";
		displayNameShort="Свет";
		displayNameMFDFormat="ILLUM";
		descriptionShort="120-мм осветительная мина M930";
		ammo="ACH_Stryker_M1129_Flare_120mm";
		count=6;
		initSpeed=266;
		ace_artillerytables_airFriction=0;
	};
	class ACH_Stryker_M1129_8Rnd_120mm_LG: 8Rnd_82mm_Mo_LG
	{
		author="ACH";
		displayName="120 мм XM395 лазерная";
		displayNameShort="Лазер";
		displayNameMFDFormat="LASER";
		descriptionShort="120-мм управляемая мина XM395, наведение по лазерному пятну";
		ammo="ACH_Stryker_M1129_Sh_120mm_LG";
		count=8;
		initSpeed=266;
		ace_artillerytables_airFriction=0;
	};
	// 8 труб на крыше: магазин на один залп (скрипт RHS берёт точки smoke1..smoke8 по номеру выпущенной гранаты)
	class ACH_Stryker_M1129_mag_L8A3_8: rhsusf_mag_L8A3_16
	{
		author="ACH";
		count=8;
	};
};

// ---------------------------------------------------------------- оружие
class CfgWeapons
{
	// ---- M1128
	class cannon_105mm;
	class RHS_M2;
	class rhs_weap_m240_bradley_coax;
	// 2026-11-30, тест в игре: дым от выстрелов M2 шёл из ствола 105 мм. Эффекты оружия RHS берут точки
	// "usti hlavne" / "konec hlavne", а в нашей модели это дульный срез пушки. Свои классы — со своими точками
	class ACH_Stryker_M2: RHS_M2
	{
		author="ACH";
		class GunParticles
		{
			class effect1
			{
				positionName="usti_cmdr";
				directionName="konec_cmdr";
				effectName="MachineGunCloud";
			};
			class effect2
			{
				positionName="nabojnicestart_cmdr";
				directionName="nabojniceend_cmdr";
				effectName="MachineGunEject";
			};
			class effect3
			{
				positionName="nabojnicestart_cmdr";
				directionName="nabojniceend_cmdr";
				effectName="MachineGunCartridge2";
			};
			class RHSUSF_BarrelRefract
			{
				positionName="usti_cmdr";
				directionName="usti_cmdr";
				effectName="RHSUSF_BarrelRefractHeavy";
			};
		};
	};
	class ACH_Stryker_M240C: rhs_weap_m240_bradley_coax
	{
		author="ACH";
		class GunParticles
		{
			class FirstEffect
			{
				positionName="usti hlavne2";
				directionName="konec hlavne2";
				effectName="MachineGun1";
			};
			class effect1
			{
				positionName="nabojnicestart2";
				directionName="nabojniceend2";
				effectName="RHSUSF_762Cartridge";
			};
			class RHSUSF_BarrelRefract
			{
				positionName="usti hlavne2";
				directionName="usti hlavne2";
				effectName="RHSUSF_BarrelRefractHeavy";
			};
		};
	};
	class ACH_Stryker_M68A2: cannon_105mm
	{
		displayName="M68A2 105 мм";
		author="ACH";
		magazines[]={"ACH_Stryker_12Rnd_105mm_APFSDS","ACH_Stryker_6Rnd_105mm_HEAT","ACH_Stryker_6Rnd_105mm_HE"};
		reloadTime=6;
		magazineReloadTime=8;
	};
	// ---- M1129
	class CannonCore;
	class mortar_82mm: CannonCore
	{
		class Single1;
		class Burst1;
	};
	class rhs_weap_m240_m113;
	class rhsusf_weap_M257;
	class rhsusf_weap_M6: rhsusf_weap_M257
	{
		class Volley;
	};

	// M120: заряды 0-4 (режимы огня), 145 м .. 7,2 км. Режимы Burst - для ИИ
	class ACH_Stryker_M1129_Mortar: mortar_82mm
	{
		author="ACH";
		displayName="M120 120 мм";
		magazines[]=
		{
			"ACH_Stryker_M1129_36Rnd_120mm_HE",
			"ACH_Stryker_M1129_10Rnd_120mm_Smoke",
			"ACH_Stryker_M1129_6Rnd_120mm_Illum",
			"ACH_Stryker_M1129_8Rnd_120mm_LG"
		};
		reloadTime=4;
		magazineReloadTime=5;
		minRange=150;
		midRange=3000;
		maxRange=7200;
		modes[]={"Charge0","Charge1","Charge2","Charge3","Charge4","AI0","AI1","AI2","AI3","AI4"};
		class Charge0: Single1
		{
			displayName="Заряд 0";
			reloadTime=4;
			artilleryCharge=0.34;
		};
		class Charge1: Charge0
		{
			displayName="Заряд 1";
			artilleryCharge=0.5;
		};
		class Charge2: Charge0
		{
			displayName="Заряд 2";
			artilleryCharge=0.66;
		};
		class Charge3: Charge0
		{
			displayName="Заряд 3";
			artilleryCharge=0.83;
		};
		class Charge4: Charge0
		{
			displayName="Заряд 4";
			artilleryCharge=1;
		};
		class AI0: Burst1
		{
			showToPlayer=0;
			displayName="Заряд 0";
			reloadTime=4;
			artilleryCharge=0.34;
			minRange=150;
			minRangeProbab=0.5;
			midRange=450;
			midRangeProbab=0.7;
			maxRange=830;
			maxRangeProbab=0.5;
		};
		class AI1: AI0
		{
			displayName="Заряд 1";
			artilleryCharge=0.5;
			minRange=320;
			midRange=1000;
			maxRange=1790;
		};
		class AI2: AI0
		{
			displayName="Заряд 2";
			artilleryCharge=0.66;
			minRange=550;
			midRange=1800;
			maxRange=3130;
		};
		class AI3: AI0
		{
			displayName="Заряд 3";
			artilleryCharge=0.83;
			minRange=870;
			midRange=2900;
			maxRange=4950;
		};
		class AI4: AI0
		{
			displayName="Заряд 4";
			artilleryCharge=1;
			minRange=1260;
			midRange=4500;
			maxRange=7190;
		};
	};

	// пулемёт командира: эффекты в точках своей установки
	class ACH_Stryker_M1129_M240B: rhs_weap_m240_m113
	{
		author="ACH";
		class GunParticles
		{
			class M240_AmmoBeltLinkEject
			{
				positionName="nabojnicestart_mg";
				directionName="nabojniceend_mg";
				effectName="MachineGunEject2";
			};
			class M240_AmmoBeltCaseEject
			{
				positionName="nabojnicestart_mg";
				directionName="nabojniceend_mg";
				effectName="RHSUSF_762Cartridge";
			};
			class M240_WhiteGas
			{
				positionName="usti_mg";
				directionName="konec_mg";
				effectName="RifleAssaultCloud";
			};
			class M240_RHSUSF_BarrelRefract
			{
				positionName="usti_mg";
				directionName="usti_mg";
				effectName="RHSUSF_BarrelRefractHeavy";
			};
		};
	};

	// дымовые мортирки: залп из всех 8 труб
	class ACH_Stryker_M1129_weap_M6: rhsusf_weap_M6
	{
		author="ACH";
		magazines[]={"ACH_Stryker_M1129_mag_L8A3_8"};
		modes[]={"Volley"};
		class Volley: Volley
		{
			burst=8;
			displayName="Дымовая завеса (8)";
		};
	};
};

// ---------------------------------------------------------------- позы экипажа
// M1128. 2026-12-02: командир забирается внутрь. Свои RTM (anim\, src/tools/rtm_cmdr.js): сидит на площадке под люком, переходы
// в обе стороны (21 кадр, как у RHS), поза снаружи — стоящий пулемётчик M2 RHS. Переходы идут по схеме водителя RHS:
// «действие снаружи → переход → состояние». 2026-12-04: наводчик — своя поза под корзину (src/tools/rtm_gunner.js).
// M1129. Свои RTM (m1129/src/tools/crew). Схема водителя RHS: в ManActions "..._Out" / "..._In" ведут в зацикленные позы
// (стоя / сидя), переходы "..._TurnOut" / "..._TurnIn" - только из действий самих поз (..._In_actions / ..._actions).
// ACH 2026-12-18: "..._Out" вёл в ManActions прямо в переход "..._TurnOut". Высовывая ИИ, движок ставит позу gunnerAction
// напрямую: бот застревал в переходе (RPT: anim=..._gunner_turnout, isTurnedOut=false, "Unknown action TurnOut"),
// и миномёт не стрелял по огневой задаче Zeus. Пятый номер высовывается штатной vehicle_turnout_2 (скрипт RHS), его
// "забраться" - через FFV_BaseActions
class CfgMovesBasic
{
	class ManActions
	{
		ACH_Stryker_Gunner_In="ACH_Stryker_Gunner_In";
		ACH_Stryker_Gunner_Out="ACH_Stryker_Gunner_TurnOut";
		ACH_Stryker_Cmdr_In="ACH_Stryker_Cmdr_In";
		ACH_Stryker_Cmdr_Out="ACH_Stryker_Cmdr_Out";
		ACH_Stryker_M1129_Gunner="ACH_Stryker_M1129_Gunner";
		ACH_Stryker_M1129_Gunner_In="ACH_Stryker_M1129_Gunner_In";
		ACH_Stryker_M1129_Gunner_Out="ACH_Stryker_M1129_Gunner";
		ACH_Stryker_M1129_Loader="ACH_Stryker_M1129_Loader";
		ACH_Stryker_M1129_Loader_In="ACH_Stryker_M1129_Loader_In";
		ACH_Stryker_M1129_Loader_Out="ACH_Stryker_M1129_Loader";
		ACH_Stryker_M1129_Cmdr="ACH_Stryker_M1129_Cmdr";
		ACH_Stryker_M1129_Cmdr_In="ACH_Stryker_M1129_Cmdr_In";
		ACH_Stryker_M1129_Cmdr_Out="ACH_Stryker_M1129_Cmdr";
		ACH_Stryker_M1129_Cargo5_In="ACH_Stryker_M1129_Cargo5_In";
	};
	class Actions
	{
		class CargoActions;
		class RifleStandActions;
		class FFV_BaseActions: RifleStandActions
		{
			ACH_Stryker_Gunner_In="ACH_Stryker_Gunner_TurnIn";
			ACH_Stryker_M1129_Cargo5_In="ACH_Stryker_M1129_Cargo5_TurnIn";
		};
		class ACH_Stryker_Cmdr_In_actions: CargoActions
		{
			ACH_Stryker_Cmdr_Out="ACH_Stryker_Cmdr_TurnOut";
		};
		class ACH_Stryker_Cmdr_Out_actions: CargoActions
		{
			ACH_Stryker_Cmdr_In="ACH_Stryker_Cmdr_TurnIn";
		};
		class ACH_Stryker_M1129_Gunner_In_actions: CargoActions
		{
			ACH_Stryker_M1129_Gunner_Out="ACH_Stryker_M1129_Gunner_TurnOut";
		};
		class ACH_Stryker_M1129_Gunner_actions: CargoActions
		{
			ACH_Stryker_M1129_Gunner_In="ACH_Stryker_M1129_Gunner_TurnIn";
		};
		class ACH_Stryker_M1129_Loader_In_actions: CargoActions
		{
			ACH_Stryker_M1129_Loader_Out="ACH_Stryker_M1129_Loader_TurnOut";
		};
		class ACH_Stryker_M1129_Loader_actions: CargoActions
		{
			ACH_Stryker_M1129_Loader_In="ACH_Stryker_M1129_Loader_TurnIn";
		};
		class ACH_Stryker_M1129_Cmdr_In_actions: CargoActions
		{
			ACH_Stryker_M1129_Cmdr_Out="ACH_Stryker_M1129_Cmdr_TurnOut";
		};
		class ACH_Stryker_M1129_Cmdr_actions: CargoActions
		{
			ACH_Stryker_M1129_Cmdr_In="ACH_Stryker_M1129_Cmdr_TurnIn";
		};
		class ACH_Stryker_M1129_Cargo5_In_actions: CargoActions
		{
			RHS_Stryker_M1126_TC_out="ACH_Stryker_M1129_Cargo5_TurnOut";
		};
	};
};

class CfgMovesMaleSdr: CfgMovesBasic
{
	class States
	{
		// внешние объявления - только классы, которые в States уже есть (ваниль и RHS)
		class Crew;
		class RHS_CrewIn_Base;
		class RHS_Stryker_M1127_M2_Gunner;
		class RHS_Stryker_M1127_M2_Gunner_Dead;
		class RHS_Stryker_M1126_Gunner_in;
		class RHS_Stryker_M1126_gunner_turnout;
		class RHS_Stryker_M1126_gunner_turnin;
		class RHS_Stryker_M1126_TC_in_Dead;
		class RHS_Stryker_M1126_TC_in;
		class RHS_Stryker_M1126_TC_turnout;
		class RHS_Stryker_M1126_TC_turnin;

		// свой блок семейства фиксирован и начинается с неиспользуемого "якоря" (см. вики 08, ACH_Chaborz): не менять порядок
		class ACH_Stryker_Anchor: RHS_CrewIn_Base
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Gunner_In.rtm";
		};

		// ================ M1128
		class ACH_Stryker_Gunner_In: RHS_Stryker_M1126_Gunner_in
		{
			file="\ACH_Stryker\anim\ACH_Stryker_Gunner_In.rtm";
			interpolateTo[]=
			{
				"RHS_Stryker_M1126_Gunner_in_Dead",
				1,
				"ACH_Stryker_Gunner_TurnOut",
				0.1
			};
			interpolateFrom[]=
			{
				"ACH_Stryker_Gunner_TurnIn",
				0.1
			};
		};
		class ACH_Stryker_Gunner_TurnOut: RHS_Stryker_M1126_gunner_turnout
		{
			file="\ACH_Stryker\anim\ACH_Stryker_Gunner_TurnOut.rtm";
		};
		class ACH_Stryker_Gunner_TurnIn: RHS_Stryker_M1126_gunner_turnin
		{
			file="\ACH_Stryker\anim\ACH_Stryker_Gunner_TurnIn.rtm";
			connectTo[]=
			{
				"ACH_Stryker_Gunner_In",
				1
			};
			interpolateTo[]=
			{
				"RHS_Stryker_M1126_Gunner_in_Dead",
				1
			};
			variantsAI[]=
			{
				"ACH_Stryker_Gunner_In",
				1
			};
			variantsPlayer[]=
			{
				"ACH_Stryker_Gunner_In",
				1
			};
		};
		class ACH_Stryker_Cmdr_In_Dead: RHS_Stryker_M1127_M2_Gunner_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_Cmdr_In_kia.rtm";
		};
		class ACH_Stryker_Cmdr_In: RHS_CrewIn_Base
		{
			actions="ACH_Stryker_Cmdr_In_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_Cmdr_In.rtm";
			interpolateTo[]=
			{
				"ACH_Stryker_Cmdr_In_Dead",
				1,
				"ACH_Stryker_Cmdr_TurnOut",
				0.1
			};
			interpolateFrom[]=
			{
				"ACH_Stryker_Cmdr_TurnIn",
				0.1
			};
			looped=1;
		};
		class ACH_Stryker_Cmdr_Out: RHS_Stryker_M1127_M2_Gunner
		{
			actions="ACH_Stryker_Cmdr_Out_actions";
			interpolateTo[]=
			{
				"RHS_Stryker_M1127_M2_Gunner_Dead",
				1,
				"ACH_Stryker_Cmdr_TurnIn",
				0.1
			};
			interpolateFrom[]=
			{
				"ACH_Stryker_Cmdr_TurnOut",
				0.1
			};
		};
		class ACH_Stryker_Cmdr_TurnOut: Crew
		{
			file="\ACH_Stryker\anim\ACH_Stryker_Cmdr_TurnOut.rtm";
			speed=0.7;
			looped=0;
			minplaytime=0.4;
			interpolateTo[]=
			{
				"ACH_Stryker_Cmdr_In_Dead",
				1
			};
			connectTo[]=
			{
				"ACH_Stryker_Cmdr_Out",
				1
			};
			boundingSphere=3;
			interpolationspeed=3.2;
		};
		class ACH_Stryker_Cmdr_TurnIn: ACH_Stryker_Cmdr_TurnOut
		{
			file="\ACH_Stryker\anim\ACH_Stryker_Cmdr_TurnIn.rtm";
			interpolateTo[]=
			{
				"ACH_Stryker_Cmdr_In_Dead",
				1
			};
			connectTo[]=
			{
				"ACH_Stryker_Cmdr_In",
				1
			};
		};

		// ================ M1129
		// ---- наводчик
		class ACH_Stryker_M1129_Gunner: RHS_CrewIn_Base
		{
			actions="ACH_Stryker_M1129_Gunner_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Gunner.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Gunner_Dead",1,"ACH_Stryker_M1129_Gunner_TurnIn",0.1};
			interpolateFrom[]={"ACH_Stryker_M1129_Gunner_TurnOut",0.1};
			looped=1;
		};
		class ACH_Stryker_M1129_Gunner_In: RHS_CrewIn_Base
		{
			actions="ACH_Stryker_M1129_Gunner_In_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Gunner_In.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Gunner_In_Dead",1,"ACH_Stryker_M1129_Gunner_TurnOut",0.1};
			interpolateFrom[]={"ACH_Stryker_M1129_Gunner_TurnIn",0.1};
			looped=1;
		};
		class ACH_Stryker_M1129_Gunner_Dead: RHS_Stryker_M1127_M2_Gunner_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Gunner_Dead.rtm";
		};
		class ACH_Stryker_M1129_Gunner_In_Dead: RHS_Stryker_M1126_TC_in_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Gunner_In_Dead.rtm";
		};
		class ACH_Stryker_M1129_Gunner_TurnOut: Crew
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Gunner_TurnOut.rtm";
			speed=0.7;
			looped=0;
			minplaytime=0.4;
			interpolateTo[]={"ACH_Stryker_M1129_Gunner_Dead",1};
			connectTo[]={"ACH_Stryker_M1129_Gunner",1};
			boundingSphere=3;
			interpolationspeed=3.2;
		};
		class ACH_Stryker_M1129_Gunner_TurnIn: ACH_Stryker_M1129_Gunner_TurnOut
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Gunner_TurnIn.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Gunner_In_Dead",1};
			connectTo[]={"ACH_Stryker_M1129_Gunner_In",1};
			variantsAI[]={"ACH_Stryker_M1129_Gunner_In",1};
			variantsPlayer[]={"ACH_Stryker_M1129_Gunner_In",1};
		};

		// ---- заряжающий
		class ACH_Stryker_M1129_Loader: RHS_CrewIn_Base
		{
			actions="ACH_Stryker_M1129_Loader_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Loader.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Loader_Dead",1,"ACH_Stryker_M1129_Loader_TurnIn",0.1};
			interpolateFrom[]={"ACH_Stryker_M1129_Loader_TurnOut",0.1};
			looped=1;
		};
		class ACH_Stryker_M1129_Loader_In: RHS_CrewIn_Base
		{
			actions="ACH_Stryker_M1129_Loader_In_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Loader_In.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Loader_In_Dead",1,"ACH_Stryker_M1129_Loader_TurnOut",0.1};
			interpolateFrom[]={"ACH_Stryker_M1129_Loader_TurnIn",0.1};
			looped=1;
		};
		class ACH_Stryker_M1129_Loader_Dead: RHS_Stryker_M1127_M2_Gunner_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Loader_Dead.rtm";
		};
		class ACH_Stryker_M1129_Loader_In_Dead: RHS_Stryker_M1126_TC_in_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Loader_In_Dead.rtm";
		};
		class ACH_Stryker_M1129_Loader_TurnOut: Crew
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Loader_TurnOut.rtm";
			speed=0.7;
			looped=0;
			minplaytime=0.4;
			interpolateTo[]={"ACH_Stryker_M1129_Loader_Dead",1};
			connectTo[]={"ACH_Stryker_M1129_Loader",1};
			boundingSphere=3;
			interpolationspeed=3.2;
		};
		class ACH_Stryker_M1129_Loader_TurnIn: ACH_Stryker_M1129_Loader_TurnOut
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Loader_TurnIn.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Loader_In_Dead",1};
			connectTo[]={"ACH_Stryker_M1129_Loader_In",1};
			variantsAI[]={"ACH_Stryker_M1129_Loader_In",1};
			variantsPlayer[]={"ACH_Stryker_M1129_Loader_In",1};
		};

		// ---- командир
		class ACH_Stryker_M1129_Cmdr: RHS_CrewIn_Base
		{
			actions="ACH_Stryker_M1129_Cmdr_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cmdr.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Cmdr_Dead",1,"ACH_Stryker_M1129_Cmdr_TurnIn",0.1};
			interpolateFrom[]={"ACH_Stryker_M1129_Cmdr_TurnOut",0.1};
			looped=1;
		};
		class ACH_Stryker_M1129_Cmdr_In: RHS_CrewIn_Base
		{
			actions="ACH_Stryker_M1129_Cmdr_In_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cmdr_In.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Cmdr_In_Dead",1,"ACH_Stryker_M1129_Cmdr_TurnOut",0.1};
			interpolateFrom[]={"ACH_Stryker_M1129_Cmdr_TurnIn",0.1};
			looped=1;
		};
		class ACH_Stryker_M1129_Cmdr_Dead: RHS_Stryker_M1127_M2_Gunner_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cmdr_Dead.rtm";
		};
		class ACH_Stryker_M1129_Cmdr_In_Dead: RHS_Stryker_M1126_TC_in_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cmdr_In_Dead.rtm";
		};
		class ACH_Stryker_M1129_Cmdr_TurnOut: Crew
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cmdr_TurnOut.rtm";
			speed=0.7;
			looped=0;
			minplaytime=0.4;
			interpolateTo[]={"ACH_Stryker_M1129_Cmdr_Dead",1};
			connectTo[]={"ACH_Stryker_M1129_Cmdr",1};
			boundingSphere=3;
			interpolationspeed=3.2;
		};
		class ACH_Stryker_M1129_Cmdr_TurnIn: ACH_Stryker_M1129_Cmdr_TurnOut
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cmdr_TurnIn.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Cmdr_In_Dead",1};
			connectTo[]={"ACH_Stryker_M1129_Cmdr_In",1};
			variantsAI[]={"ACH_Stryker_M1129_Cmdr_In",1};
			variantsPlayer[]={"ACH_Stryker_M1129_Cmdr_In",1};
		};

		// ---- пятый номер (левый передний люк RHS)
		class ACH_Stryker_M1129_Cargo5_In: RHS_Stryker_M1126_TC_in
		{
			actions="ACH_Stryker_M1129_Cargo5_In_actions";
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cargo5_In.rtm";
			interpolateTo[]={"ACH_Stryker_M1129_Cargo5_In_Dead",1,"ACH_Stryker_M1129_Cargo5_TurnOut",0.1};
			interpolateFrom[]={"ACH_Stryker_M1129_Cargo5_TurnIn",0.1};
		};
		class ACH_Stryker_M1129_Cargo5_In_Dead: RHS_Stryker_M1126_TC_in_Dead
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cargo5_In_Dead.rtm";
		};
		class ACH_Stryker_M1129_Cargo5_TurnOut: RHS_Stryker_M1126_TC_turnout
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cargo5_TurnOut.rtm";
			interpolateTo[]={"vehicle_turnout_2_Idle",1.1,"ACH_Stryker_M1129_Cargo5_In_Dead",1};
			connectTo[]={"vehicle_turnout_2_Idle",1};
		};
		class ACH_Stryker_M1129_Cargo5_TurnIn: RHS_Stryker_M1126_TC_turnin
		{
			file="\ACH_Stryker\anim\ACH_Stryker_M1129_Cargo5_TurnIn.rtm";
			interpolateFrom[]={"vehicle_turnout_2_Idle",1};
			connectTo[]={"ACH_Stryker_M1129_Cargo5_In",1};
			interpolateTo[]={"ACH_Stryker_M1129_Cargo5_In_Dead",1};
			variantsAI[]={"ACH_Stryker_M1129_Cargo5_In",1};
			variantsPlayer[]={"ACH_Stryker_M1129_Cargo5_In",1};
		};
	};
};

// ---------------------------------------------------------------- машины
class CfgVehicles
{
	class LandVehicle;
	class Car: LandVehicle
	{
		class NewTurret;
	};
	// только цепочка наследования: объявление несуществующего вложенного класса создаёт пустой и ломает чужие
	class Car_F: Car {};
	class Wheeled_APC_F: Car_F {};
	class rhsusf_stryker_base: Wheeled_APC_F {};
	// 2026-11-30, тест в игре: скрипт карты BFT (rhs_fnc_stryker_m1126_init -> rhs_bft_update) работает у каждого Stryker
	// и ждёт источников BFT_Map_* и MFD от M1126; без них — ошибки «делитель нуля» и «unknown animation source».
	// Поэтому основа — M1126 (её Turrets, UserActions, RenderTargets заменены своими без наследования)
	class rhsusf_stryker_m1126_base: rhsusf_stryker_base
	{
		class AnimationSources;
		class HitPoints;
		class EventHandlers;
		class UserActions;
		class CargoTurret;
	};

	// ================================================================ M1128 MGS
	class ACH_Stryker_M1128_base: rhsusf_stryker_m1126_base
	{
		// ACH 2026-12-09: педалей в модели нет
		driverLeftLegAnimName="";
		driverRightLegAnimName="";
		// ACH 2026-12-09: урон по машине не переходит на экипаж (RHS-wiki 08)
		crewVulnerable=0;
		_generalMacro="ACH_Stryker_M1128_base";
		author="ACH (base: RHS)";
		scope=0;
		scopeCurator=0;
		displayName="M1128 MGS (M2)";
		model="\ACH_Stryker\ACH_Stryker_M1128_M2.p3d";
		picture="\ACH_Stryker\ui\ach_stryker_m1128_ca.paa";
		Icon="\A3\armor_f_gamma\APC_Wheeled_03\Data\UI\map_APC_Wheeled_03_CA.paa";
		transportSoldier=0;
		cargoProxyIndexes[]={};
		getInProxyOrder[]={1,2};
		cargoAction[]={};
		cargoDoors[]={};
		memoryPointsGetInCargo[]={};
		memoryPointsGetInCargoDir[]={};
		driverCompartments="Compartment1";
		threat[]={1,0.9,0.3};
		cost=1500000;
		// порядок: 12 выделений RHS, своя башня, затем позывные, надпись и экран BFT (у них текстуры ставят скрипты RHS)
		hiddenSelections[]=
		{
			"Camo_1","Camo_2","Camo_3","Camo_4","Camo_5","Camo_Acc","Camo_AccA","Camo_DUKE",
			"Camo_fc01","Camo_fc02","Camo_wc01","Camo_wc02","camo_turret",
			"callsign1","callsign2","callsign3","callsign4","dec_hull","BFT_screen"
		};
		hiddenSelectionsTextures[]=
		{
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_ca.paa",
			"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_wd_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
			"ACH_Stryker\data\ach_st_turret_wd_co.paa"
		};
		textureList[]={"Olive",1};
		class TextureSources
		{
			class Olive
			{
				author="ACH";
				displayName="Зелёный (WD)";
				factions[]={};
				textures[]=
				{
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_ca.paa",
					"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_wd_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
					"ACH_Stryker\data\ach_st_turret_wd_co.paa"
				};
			};
			class OliveDirty: Olive
			{
				displayName="Зелёный грязный (OD)";
				textures[]=
				{
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_ca.paa",
					"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
					"ACH_Stryker\data\ach_st_turret_od_co.paa"
				};
			};
			class Tan: Olive
			{
				displayName="Песочный (D)";
				textures[]=
				{
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_ca.paa",
					"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
					"ACH_Stryker\data\ach_st_turret_d_co.paa"
				};
			};
		};
		class AnimationSources: AnimationSources
		{
			// диффузор выхлопа мешает орудию: по умолчанию скрыт, переключатель в гараже оставлен (решение пользователя)
			class Hide_ExDiff
			{
				displayName="Скрыть диффузор выхлопа";
				source="user";
				animPeriod=0.00001;
				initPhase=1;
			};
			// у M1128 этих деталей нет: без displayName переключатели не показываются в гараже
			class Hide_DUKE
			{
				source="user";
				animPeriod=0.00001;
				initPhase=0;
			};
			class Hide_STORM: Hide_DUKE {};
			class Hatch_Commander
			{
				source="user";
				animPeriod=1.1;
				initPhase=0;
			};
			class Hatch_Front: Hatch_Commander {};
			// 2026-12-01, тест в игре: скрипт RHS rhs_bft_update делил на BFT_Map_Scale и сыпал «делитель нуля» (источник читался как 0), а стёкла
			// перископов водителя были «битыми» (модель прячет слой повреждений по источникам Unhide_vis_optic_d_*). Значит, унаследованные
			// от RHS AnimationSources у нас не доходят. Все нужные источники заданы здесь явно, один в один как в rhsusf_c_stryker
			// (stryker_base и M1126_base); наши Hide_ExDiff, Hide_DUKE, Hide_STORM, люки командира и источники орудий — выше и ниже
			class Extend_Mirrors
			{
				displayName="Fold mirrors";
				useSource=1;
				source="user";
				animPeriod=1;
			};
			class Hatch_Driver
			{
				displayName="Open driver hatch";
				source="door";
				animPeriod=2.0999999;
				sound="RHS_HMMWV_Door";
				soundPosition="hatch_driver_axis";
			};
			class Unhide_vis_optic_d_driver1
			{
				source="hit";
				hitpoint="Hit_Optic_Driver1";
			};
			class Unhide_vis_optic_d_driver2
			{
				source="hit";
				hitpoint="Hit_Optic_Driver2";
			};
			class Unhide_vis_optic_d_driver3
			{
				source="hit";
				hitpoint="Hit_Optic_Driver3";
			};
			class Unhide_vis_optic_d_DVEA
			{
				source="hit";
				hitpoint="Hit_Optic_DVEA";
			};
			class Unhide_vis_optic_d_driver_rear
			{
				source="hit";
				hitpoint="Hit_Optic_Driver_Rear";
			};
			class Hatch_Left: Hatch_Driver
			{
				displayName="Open left hatch";
				animPeriod=1.1;
				soundPosition="hatch_left_axis";
			};
			class Hatch_Right: Hatch_Driver
			{
				displayName="Open right hatch";
				animPeriod=1.1;
				soundPosition="hatch_right_axis";
			};
			class Ramp: Hatch_Driver
			{
				displayName="Open ramp";
				animPeriod=3.2850001;
				soundPosition="ramp_axis";
				sound="rhs_ramp";
			};
			class Smoke_Revolving_Source
			{
				weapon="rhsusf_weap_M6";
				source="revolving";
			};
			class Hide_Antenna_1
			{
				displayName="Hide antenna #1";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_Antenna_2
			{
				displayName="Hide antenna #2";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_Antenna_3
			{
				displayName="Hide antenna #3";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_CIP
			{
				displayName="Hide Combat Identification Panel";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_DEK
			{
				displayName="Hide Driver's Enhancement Kit";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_FCans
			{
				displayName="Hide rear fuel cans";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_WCans
			{
				displayName="Hide rear water cans";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_GPS
			{
				displayName="Hide GPS antenna";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_PioKit
			{
				displayName="Hide pioneer tools";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_StgBar
			{
				displayName="Hide storage bars";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_SuspCov
			{
				displayName="Hide suspension coverings";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class Hide_Towbar
			{
				displayName="Hide tow bar";
				source="user";
				animPeriod=9.9999997e-006;
				initPhase=0;
			};
			class cargolights_hide
			{
				source="user";
				animPeriod=0;
				initPhase=0;
			};
			class BFT_Map_Scale
			{
				source="user";
				animPeriod=0;
				initPhase=0.1;
			};
			class BFT_Map_Move_X
			{
				source="user";
				animPeriod=0;
				initPhase=0;
			};
			class BFT_Map_Move_Y
			{
				source="user";
				animPeriod=0;
				initPhase=0;
			};
			class recoil_source
			{
				source="reload";
				weapon="ACH_Stryker_M68A2";
			};
			class reload_coax
			{
				source="ammorandom";
				weapon="ACH_Stryker_M240C";
			};
			class reload_cmdr
			{
				source="ammorandom";
				weapon="ACH_Stryker_M2";
			};
		};
		// действия RHS Stryker без аппарели и крышных люков: внутри боеукладка, десанта нет
		class UserActions
		{
			class ToggleLight
			{
				displayName="Toggle interior light";
				position="pos driver";
				radius=15;
				showwindow=0;
				condition="player in this;";
				statement="[this,'cargolights_hide',[1]] call rhs_fnc_toggleIntLight";
				onlyforplayer=1;
			};
			class AdjustMap
			{
				displayName="Adjust BFT Map Scale";
				position="pos driver";
				radius=20;
				condition="player in [commander this, gunner this]";
				statement="createDialog 'RHS_BFT_Map_Scale_UI';sliderSetRange [1900,0.01,1];sliderSetPosition [1900,cameraon animationSourcePhase 'BFT_Map_Scale']";
				onlyforplayer=1;
			};
		};
		// камеры RHS M1126; экран наводчика (бывший CROWS) показывает прицел 105 мм
		class RenderTargets
		{
			class LeftMirror
			{
				renderTarget="rendertarget0";
				class CameraView1
				{
					pointPosition="PIP_1_Pos";
					pointDirection="PIP_1_Dir";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.7;
				};
				BBoxes[]={"PIP_1_TL","PIP_1_TR","PIP_1_BL","PIP_1_BR"};
			};
			class RightMirror
			{
				renderTarget="rendertarget1";
				class CameraView1
				{
					pointPosition="PIP_2_Pos";
					pointDirection="PIP_2_Dir";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.7;
				};
				BBoxes[]={"PIP_2_TL","PIP_2_TR","PIP_2_BL","PIP_2_BR"};
			};
			class DVE_Front
			{
				renderTarget="rendertarget_dve";
				class CameraView1
				{
					pointPosition="View_DVE_pip";
					pointDirection="View_DVE_pip_dir";
					renderQuality=2;
					renderVisionMode=2;
					fov=0.7;
				};
				BBoxes[]={"DVE_Front_TL","DVE_Front_TR","DVE_Front_BL","DVE_Front_BR"};
			};
			class Gunner_display
			{
				renderTarget="rendertarget2";
				class CameraView1
				{
					pointPosition="gunnerview";
					pointDirection="gunnerview_dir";
					renderVisionMode=2;
					renderQuality=2;
					fov=0.5;
					turret[]={0};
				};
				BBoxes[]={"PIP_3_TL","PIP_3_TR","PIP_3_BL","PIP_3_BR"};
			};
		};
		class HitPoints: HitPoints {};
		// 2026-12-02: командир при посадке по умолчанию выходит наружу и стоит у M2 (как до появления «внутри»); дальше — обычное «забраться/высунуться»
		class EventHandlers: EventHandlers
		{
			class ACH_Stryker_CmdrOut
			{
				getIn="params ['_veh','_role','_unit','_turret']; if (_role == 'turret' && {_turret isEqualTo [0,0]} && {local _unit}) then {[_unit,_veh] spawn {params ['_u','_v']; sleep 0.4; if (alive _u && {vehicle _u isEqualTo _v}) then {_u action ['TurnOut',_v]}}}";
			};
		};
		// тройки RHS M1126 (rhsusf_c_stryker), затем своя башня, свои стёкла и M2
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"rhsusf\addons\rhsusf_stryker\data\periscope.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\periscope_round.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_M1126_acc.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_M1126_acc_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_d.rvmat","rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_d_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc.rvmat","rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc.rvmat","rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"ACH_Stryker\data\ach_st_turret.rvmat","ACH_Stryker\data\ach_st_turret_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"ACH_Stryker\data\ach_st_glass.rvmat","ACH_Stryker\data\ach_st_glass.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"a3\soft_f\offroad_01\data\m2.rvmat","a3\soft_f\offroad_01\data\m2.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_heavyweapons\data\m2_stojan.rvmat","rhsusf\addons\rhsusf_heavyweapons\data\m2_stojan.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat"
			};
		};
		class Turrets
		{
			class MainTurret: NewTurret
			{
				gunnerName="Наводчик";
				proxyType="CPGunner";
				proxyIndex=1;
				body="mainTurret";
				gun="mainGun";
				animationSourceBody="mainTurret";
				animationSourceGun="mainGun";
				// 2026-12-02 (просьба пользователя): пуск дымовых завес — у наводчика (мортирки на его башне), не у командира
				weapons[]={"ACH_Stryker_M68A2","ACH_Stryker_M240C","rhsusf_weap_M6"};
				magazines[]={"ACH_Stryker_12Rnd_105mm_APFSDS","ACH_Stryker_6Rnd_105mm_HEAT","ACH_Stryker_6Rnd_105mm_HE","rhs_mag_762x51_M240_1200","rhs_mag_762x51_M240_1200","rhsusf_mag_L8A3_16"};
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				memoryPointGun="usti hlavne2";
				selectionFireAnim="zasleh_coax";
				memoryPointGunnerOptics="gunnerview";
				memoryPointGunnerOutOptics="";
				memoryPointsGetInGunner="pos gunner l";
				memoryPointsGetInGunnerDir="pos gunner l dir";
				// своя поза на основе оператора CROWS RHS (левая рука на панели): ступни на полу корзины, голова под потолком (rtm_gunner.js)
				gunnerAction="ACH_Stryker_Gunner_Out";
				gunnerInAction="ACH_Stryker_Gunner_In";
				gunnerGetInAction="GetInMRAP_01_cargo";
				gunnerGetOutAction="GetOutMRAP_01";
				gunnerDoor="";
				// крышка наводчика: кость hatch_gunner (model.cfg)
				animationSourceHatch="hatchGunner";
				gunnerCompartments="Compartment1";
				viewGunnerInExternal=1;
				forceHideGunner=0;
				castGunnerShadow=0;
				LODTurnedIn=1000;
				LODTurnedOut=1000;
				LODOpticsIn=0;
				// склонение и возвышение: расчёт по модели (TURRET.md)
				minElev=-5;
				maxElev=7;
				initElev=0;
				minTurn=-360;
				maxTurn=360;
				initTurn=0;
				maxHorizontalRotSpeed=0.9;
				maxVerticalRotSpeed=0.6;
				stabilizedInAxes=3;
				primaryGunner=1;
				commanding=1;
				turretInfoType="RscOptics_MBT_01_gunner";
				// шкала дальности как у ванильного Rhino: без неё и без СУО ACE дальность не выставить
				discreteDistance[]={100,200,300,400,500,600,700,800,900,1000,1100,1200,1300,1400,1500,1600,1700,1800,1900,2000,2100,2200,2300,2400,2500,2600,2700,2800,2900,3000,3100,3200,3300,3400,3500,3600,3700,3800,3900,4000};
				discreteDistanceInitIndex=2;
				gunnerForceOptics=0;
				gunnerOpticsModel="\rhsusf\addons\rhsusf_m1a1\gunnerOptics_M1A2";
				gunnerOutOpticsModel="";
				class ViewOptics
				{
					initAngleX=0;
					minAngleX=-30;
					maxAngleX=30;
					initAngleY=0;
					minAngleY=-100;
					maxAngleY=100;
					initFov=0.233333;
					minFov=0.014;
					maxFov=0.233333;
				};
				class OpticsIn
				{
					class Wide
					{
						initAngleX=0;
						minAngleX=-30;
						maxAngleX=30;
						initAngleY=0;
						minAngleY=-100;
						maxAngleY=100;
						initFov=0.233333;
						minFov=0.233333;
						maxFov=0.233333;
						visionMode[]={"Normal"};
						thermalMode[]={2,3};
						gunnerOpticsModel="\rhsusf\addons\rhsusf_m1a1\gunnerOptics_M1A2";
						gunnerOpticsEffect[]={};
					};
					class Medium: Wide
					{
						initFov=0.07;
						minFov=0.07;
						maxFov=0.07;
						gunnerOpticsModel="\rhsusf\addons\rhsusf_m1a1\gunnerOptics_M1A1_2";
					};
					class Wide_TI: Wide
					{
						visionMode[]={"Ti"};
						gunnerOpticsModel="\rhsusf\addons\rhsusf_m1a1\gunnerOptics_M1A2_ti";
					};
					class Medium_TI: Wide_TI
					{
						initFov=0.053846;
						minFov=0.053846;
						maxFov=0.053846;
						gunnerOpticsModel="\rhsusf\addons\rhsusf_m1a1\gunnerOptics_M1A2_2";
					};
					class Narrow_TI: Wide_TI
					{
						initFov=0.028;
						minFov=0.028;
						maxFov=0.028;
						gunnerOpticsModel="\rhsusf\addons\rhsusf_m1a1\gunnerOptics_M1A2_3";
					};
				};
				class HitPoints
				{
					class HitTurret
					{
						armor=-150;
						minimalHit=-0.15;
						explosionShielding=0.4;
						name="hit_turret";
						armorComponent="hit_turret";
						visual="-";
						passThrough=0;
						radius=0.2;
						isTurret=1;
					};
					class HitGun
					{
						armor=-150;
						minimalHit=-0.15;
						explosionShielding=0.4;
						name="hit_gun";
						armorComponent="hit_gun";
						visual="-";
						passThrough=0;
						radius=0.2;
						isGun=1;
					};
				};
				class Turrets
				{
					// командир стоит в люке и сам стреляет из M2 (решение пользователя; поза — пулемётчик M2 у RHS M1127)
					class CommanderOptics: NewTurret
					{
						gunnerName="Командир";
						proxyType="CPGunner";
						proxyIndex=2;
						body="cmdr_turret";
						gun="cmdr_gun";
						animationSourceBody="cmdr_turret";
						animationSourceGun="cmdr_gun";
						weapons[]={"ACH_Stryker_M2"};
						magazines[]=
						{
							"rhs_mag_100rnd_127x99_mag_Tracer_Red","rhs_mag_100rnd_127x99_mag_Tracer_Red",
							"rhs_mag_100rnd_127x99_mag_Tracer_Red","rhs_mag_100rnd_127x99_mag_Tracer_Red",
							"rhs_mag_100rnd_127x99_mag_Tracer_Red","rhs_mag_100rnd_127x99_mag_Tracer_Red",
							"rhs_mag_100rnd_127x99_mag_Tracer_Red","rhs_mag_100rnd_127x99_mag_Tracer_Red"
						};
						gunBeg="usti_cmdr";
						gunEnd="konec_cmdr";
						memoryPointGun="usti_cmdr";
						selectionFireAnim="zasleh_cmdr";
						// перископ (ПКМ внутри): камера над козырьком башенки, левее щита M2 (Memory cmdr_peri); снаружи ПКМ — прицел M2 (cmdr_view)
						memoryPointGunnerOptics="cmdr_peri";
						memoryPointGunnerOutOptics="cmdr_view";
						memoryPointsGetInGunner="pos gunner";
						memoryPointsGetInGunnerDir="pos gunner dir";
						// 2026-12-02: командир может забраться внутрь. Снаружи — стоящая поза M2 RHS, внутри — сидит на площадке (свои RTM, anim/);
						// по умолчанию при посадке выходит наружу (EventHandlers класса)
						gunnerAction="ACH_Stryker_Cmdr_Out";
						gunnerInAction="ACH_Stryker_Cmdr_In";
						gunnerGetInAction="GetInMRAP_01_cargo";
						gunnerGetOutAction="GetOutMRAP_01";
						gunnerLeftHandAnimName="cmdr_gun";
						gunnerRightHandAnimName="cmdr_gun";
						// без костей ног цели ступней остаются в корпусе (ACH_Typhoon wiki-src)
						gunnerLeftLegAnimName="cmdr_turret";
						gunnerRightLegAnimName="cmdr_turret";
						gunnerDoor="";
						// источник люка: 0 — командир внутри (крышка закрыта), 1 — снаружи; model.cfg: анимация hatch_commander
						animationSourceHatch="hatchCommander";
						gunnerCompartments="Compartment1";
						viewGunnerInExternal=1;
						castGunnerShadow=1;
						forceHideGunner=0;
						canHideGunner=1;
						inGunnerMayFire=0;
						outGunnerMayFire=1;
						LODTurnedIn=1000;
						LODTurnedOut=1000;
						LODOpticsIn=1000;
						LODOpticsOut=1000;
						// пределы: расчёт по модели (INTERIOR.md); выше +18° M2 задевает передний перископ. Поворот: 150° вправо и 9° влево (решение пользователя;
						// знаки проверить в игре). 2026-12-02: пределы minOut*/maxOut* для «снаружи» не сработали (башня вообще не вращалась) — общие, как были.
						// Ограничение: в перископе внутри мышь вертит саму башенку M2 (в A3 вид и ствол турели связаны)
						minElev=-9;
						maxElev=18;
						initElev=0;
						minTurn=-150;
						maxTurn=9;
						initTurn=0;
						maxHorizontalRotSpeed=0.9;
						maxVerticalRotSpeed=0.7;
						stabilizedInAxes=0;
						primaryGunner=0;
						primaryObserver=1;
						commanding=2;
						turretInfoType="RscOptics_Offroad_01";
						gunnerForceOptics=0;
						gunnerOpticsModel="\rhsusf\addons\rhsusf_optics\data\rhsusf_vision_block";
						gunnerOutOpticsModel="\A3\weapons_f\reticle\optics_empty";
						discreteDistance[]={100,200,300,400,500,600,700,800,900,1000,1100,1200,1300,1400,1500};
						discreteDistanceInitIndex=2;
						class ViewOptics
						{
							initAngleX=0;
							minAngleX=-30;
							maxAngleX=30;
							initAngleY=0;
							minAngleY=-150;
							maxAngleY=150;
							initFov=0.7;
							minFov=0.4;
							maxFov=0.9;
							visionMode[]={"Normal","NVG"};
						};
						class ViewGunner
						{
							initAngleX=-5;
							minAngleX=-65;
							maxAngleX=85;
							initAngleY=0;
							minAngleY=-150;
							maxAngleY=150;
							initFov=0.9;
							minFov=0.25;
							maxFov=1.25;
							minMoveX=-0.075;
							maxMoveX=0.075;
							minMoveY=-0.075;
							maxMoveY=0.075;
							minMoveZ=-0.075;
							maxMoveZ=0.1;
						};
						class HitPoints
						{
							class HitTurret_Cmdr
							{
								armor=-100;
								minimalHit=-0.13;
								explosionShielding=0.5;
								name="hit_cmdr_turret";
								armorComponent="hit_cmdr_turret";
								visual="-";
								passThrough=0;
								radius=0.2;
								isTurret=1;
							};
							class HitGun_Cmdr
							{
								armor=-100;
								minimalHit=-0.13;
								explosionShielding=0.5;
								name="hit_cmdr_gun";
								armorComponent="hit_cmdr_gun";
								visual="-";
								passThrough=0;
								radius=0.2;
								isGun=1;
							};
						};
						class Turrets {};
					};
				};
			};
		};
	};
	class ACH_Stryker_M1128_M2_wd: ACH_Stryker_M1128_base
	{
		scope=2;
		scopeCurator=2;
		side=1;
		faction="rhs_faction_usarmy_wd";
		crew="rhsusf_army_ucp_rifleman_m4";
		typicalCargo[]={"rhsusf_army_ucp_rifleman_m4"};
		rhs_decalParameters[]={"['Label', 'dec_hull', 'HullDecals_Stryker_WD']"};
		editorPreview="\ACH_Stryker\ui\ach_stryker_m1128_m2_wd.jpg";
	};
	class ACH_Stryker_M1128_M2_od: ACH_Stryker_M1128_M2_wd
	{
		displayName="M1128 MGS (M2, OD)";
		editorPreview="\ACH_Stryker\ui\ach_stryker_m1128_m2_od.jpg";
		textureList[]={"OliveDirty",1};
		hiddenSelectionsTextures[]=
		{
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_ca.paa",
			"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
			"ACH_Stryker\data\ach_st_turret_od_co.paa"
		};
	};
	class ACH_Stryker_M1128_M2_d: ACH_Stryker_M1128_M2_wd
	{
		faction="rhs_faction_usarmy_d";
		crew="rhsusf_army_ocp_rifleman_m4";
		typicalCargo[]={"rhsusf_army_ocp_rifleman_m4"};
		editorPreview="\ACH_Stryker\ui\ach_stryker_m1128_m2_d.jpg";
		textureList[]={"Tan",1};
		hiddenSelectionsTextures[]=
		{
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_ca.paa",
			"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
			"ACH_Stryker\data\ach_st_turret_d_co.paa"
		};
	};

	// ================================================================ M1129
	class ACH_Stryker_M1129_base: rhsusf_stryker_m1126_base
	{
		// ACH 2026-12-09: педалей в модели нет
		driverLeftLegAnimName="";
		driverRightLegAnimName="";
		// ACH 2026-12-09: урон по машине не переходит на экипаж (RHS-wiki 08)
		crewVulnerable=0;
		// ACH 2026-12-18: у RHS hideProxyInCombat=1 ("ИИ прячется внутрь в бою", образец BI Core/cfgVehicles.hpp). Тогда ИИ в
		// поведении AWARE движок не даёт высунуться: action "TurnOut" -> "Unknown action TurnOut" (RPT 2026-12-18 12:30, у игрока
		// то же действие проходит). Расчёт миномёта стоит при открытых створках при любом поведении - позами управляет fn_watch.
		// canHideDriver / canHideGunner по умолчанию берутся из hideProxyInCombat: заданы явно, чтобы люки остались у всех мест
		hideProxyInCombat=0;
		canHideDriver=1;
		_generalMacro="ACH_Stryker_M1129_base";
		author="ACH (base: RHS)";
		scope=0;
		scopeCurator=0;
		displayName="M1129 (120 мм миномёт)";
		model="\ACH_Stryker\ACH_Stryker_M1129.p3d";
		picture="\ACH_Stryker\ui\ach_m1129_ca.paa";
		Icon="\A3\armor_f_gamma\APC_Wheeled_03\Data\UI\map_APC_Wheeled_03_CA.paa";
		vehicleClass="rhs_vehclass_artillery";
		editorSubcategory="rhs_EdSubcat_artillery";
		class Library
		{
			libTextDesc="M1129: самоходный 120-мм миномёт на шасси Stryker. Миномёт M120 на поворотном круге в открытом кормовом отсеке, 60 мин; у командира пулемёт M240B и дымовые мортирки. Расчёт: водитель, командир, наводчик, заряжающий, пятый номер.";
		};

		// артиллерийский компьютер игры и таблицы ACE (у башни наводчика ровно одно орудие - иначе ACE пропускает машину)
		artilleryScanner=1;
		availableForSupportTypes[]={"Artillery"};
		ace_artillerytables_showRangetable=1;
		ace_artillerytables_showGunLaying=1;
		ace_artillerytables_applyCorrections=1;

		transportSoldier=0;
		cargoProxyIndexes[]={};
		getInProxyOrder[]={1,2};
		cargoAction[]={};
		cargoDoors[]={};
		memoryPointsGetInCargo[]={};
		memoryPointsGetInCargoDir[]={};
		driverCompartments="Compartment1";
		threat[]={1,0.7,0.3};
		cost=1200000;

		// порядок: 12 выделений RHS, свои узлы, затем позывные, надпись и экран BFT (у них текстуры ставят скрипты RHS)
		hiddenSelections[]=
		{
			"Camo_1","Camo_2","Camo_3","Camo_4","Camo_5","Camo_Acc","Camo_AccA","Camo_DUKE",
			"Camo_fc01","Camo_fc02","Camo_wc01","Camo_wc02","camo_m1129",
			"callsign1","callsign2","callsign3","callsign4","dec_hull","BFT_screen"
		};
		hiddenSelectionsTextures[]=
		{
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_ca.paa",
			"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_wd_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
			"ACH_Stryker\data\ach_m1129_wd_co.paa"
		};
		textureList[]={"Olive",1};
		class TextureSources
		{
			class Olive
			{
				author="ACH";
				displayName="Зелёный (WD)";
				factions[]={};
				textures[]=
				{
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_ca.paa",
					"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_wd_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
					"ACH_Stryker\data\ach_m1129_wd_co.paa"
				};
			};
			class OliveDirty: Olive
			{
				displayName="Зелёный грязный (OD)";
				textures[]=
				{
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_ca.paa",
					"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
					"ACH_Stryker\data\ach_m1129_od_co.paa"
				};
			};
			class Tan: Olive
			{
				displayName="Песочный (D)";
				textures[]=
				{
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_co.paa",
					"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_ca.paa",
					"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
					"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
					"ACH_Stryker\data\ach_m1129_d_co.paa"
				};
			};
		};

		// источники RHS M1126 наследуются; свои - створки, орудия; у снятых узлов нет displayName (не видны в гараже)
		class AnimationSources: AnimationSources
		{
			class ACH_Stryker_M1129_Hatches
			{
				displayName="Створки миномёта раскрыты";
				source="user";
				animPeriod=3;
				initPhase=1;
				sound="RHS_HMMWV_Door";
				soundPosition="mortar_hatches";
			};
			// люки наводчика и заряжающего (hatchGunner / hatchLoader) здесь НЕ объявлять: источник люка турели движок берёт из
			// анимации model.cfg (hatch_stub_*), как hatchGunner / hatchCommander у M1128 и в образце BI (Core, NewTurret).
			// Классы с source="door" (2026-12-18) не помогли: ИИ по-прежнему получал "Unknown action TurnOut"
			class Hatch_Left
			{
				source="user";
				animPeriod=1;
				initPhase=0;
			};
			class Hatch_Right: Hatch_Left {};
			class Hide_STORM
			{
				source="user";
				animPeriod=0.00001;
				initPhase=0;
			};
			class Hide_Antenna_1: Hide_STORM {};
			class Smoke_Revolving_Source
			{
				weapon="ACH_Stryker_M1129_weap_M6";
				source="revolving";
			};
			class recoil_source
			{
				source="reload";
				weapon="ACH_Stryker_M1129_Mortar";
			};
			class reload_mg
			{
				source="ammorandom";
				weapon="ACH_Stryker_M1129_M240B";
			};
		};

		// ACH 2026-12-19: "в машине" - игрок или бот под его управлением из Zeus (ZEN и BIS ставят bis_fnc_moduleRemoteControl_unit);
		// с одним player действия у бота под управлением Zeus не показывались
		class UserActions: UserActions
		{
			class ACH_Stryker_M1129_HatchesClose
			{
				displayName="Закрыть створки миномёта";
				position="mortar_hatches";
				radius=12;
				priority=2;
				showWindow=0;
				onlyForplayer=1;
				condition="alive this && {(call {private _u = missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', objNull]; [_u, player] select (isNull _u)}) in this} && {!(this getVariable ['ACH_Stryker_M1129_closed', (this animationSourcePhase 'ACH_Stryker_M1129_Hatches') < 0.5])}";
				statement="this setVariable ['ACH_Stryker_M1129_closed', true, true]; hint 'Створки закроются, когда миномёт повернётся стволом назад и расчёт сядет (до 30 с)'";
			};
			class ACH_Stryker_M1129_HatchesOpen: ACH_Stryker_M1129_HatchesClose
			{
				displayName="Открыть створки миномёта";
				condition="alive this && {(call {private _u = missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', objNull]; [_u, player] select (isNull _u)}) in this} && {this getVariable ['ACH_Stryker_M1129_closed', (this animationSourcePhase 'ACH_Stryker_M1129_Hatches') < 0.5]}";
				statement="this setVariable ['ACH_Stryker_M1129_closed', false, true]";
			};
			class AdjustMap
			{
				displayName="Adjust BFT Map Scale";
				position="pos driver";
				radius=20;
				condition="player in [commander this, gunner this]";
				statement="createDialog 'RHS_BFT_Map_Scale_UI';sliderSetRange [1900,0.01,1];sliderSetPosition [1900,cameraon animationSourcePhase 'BFT_Map_Scale']";
				onlyforplayer=1;
			};
		};

		// камеры RHS M1126; экран бывшего CROWS показывает прицел наводчика миномёта
		class RenderTargets
		{
			class LeftMirror
			{
				renderTarget="rendertarget0";
				class CameraView1
				{
					pointPosition="PIP_1_Pos";
					pointDirection="PIP_1_Dir";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.7;
				};
				BBoxes[]={"PIP_1_TL","PIP_1_TR","PIP_1_BL","PIP_1_BR"};
			};
			class RightMirror
			{
				renderTarget="rendertarget1";
				class CameraView1
				{
					pointPosition="PIP_2_Pos";
					pointDirection="PIP_2_Dir";
					renderQuality=2;
					renderVisionMode=4;
					fov=0.7;
				};
				BBoxes[]={"PIP_2_TL","PIP_2_TR","PIP_2_BL","PIP_2_BR"};
			};
			class DVE_Front
			{
				renderTarget="rendertarget_dve";
				class CameraView1
				{
					pointPosition="View_DVE_pip";
					pointDirection="View_DVE_pip_dir";
					renderQuality=2;
					renderVisionMode=2;
					fov=0.7;
				};
				BBoxes[]={"DVE_Front_TL","DVE_Front_TR","DVE_Front_BL","DVE_Front_BR"};
			};
			class Gunner_display
			{
				renderTarget="rendertarget2";
				class CameraView1
				{
					pointPosition="gunnerview";
					pointDirection="gunnerview_dir";
					renderVisionMode=2;
					renderQuality=2;
					fov=0.5;
					turret[]={0};
				};
				BBoxes[]={"PIP_3_TL","PIP_3_TR","PIP_3_BL","PIP_3_BR"};
			};
		};

		class HitPoints: HitPoints {};

		// fn_watch: створки (круг назад, расчёт садится / встаёт) и пределы пулемёта командира
		class EventHandlers: EventHandlers
		{
			class ACH_Stryker_M1129
			{
				init="_this spawn ACH_Stryker_M1129_fnc_watch";
			};
		};

		// тройки RHS M1126 (rhsusf_c_stryker), затем свои узлы
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"rhsusf\addons\rhsusf_stryker\data\periscope.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\periscope_round.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\periscope_damage.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_stryker\data\rhsusf_M1126_acc.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_M1126_acc_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_d.rvmat","rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_d_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc.rvmat","rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc.rvmat","rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"ACH_Stryker\data\ach_m1129.rvmat","ACH_Stryker\data\ach_m1129_damage.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"ACH_Stryker\data\ach_m1129_glass.rvmat","ACH_Stryker\data\ach_m1129_glass.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"ACH_Stryker\data\ach_m1129_rounds.rvmat","ACH_Stryker\data\ach_m1129_rounds.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_weapons2\M240\data\m240.rvmat","rhsusf\addons\rhsusf_weapons2\M240\data\m240.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat",
				"rhsusf\addons\rhsusf_weapons2\M240\data\m240b_2k.rvmat","rhsusf\addons\rhsusf_weapons2\M240\data\m240b_2k.rvmat","rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_destruction.rvmat"
			};
		};

		// [0] наводчик миномёта, [1] командир, [2] заряжающий, [3] пятый номер (номера турелей использует fn_watch)
		class Turrets
		{
			class MainTurret: NewTurret
			{
				gunnerName="Наводчик миномёта";
				proxyType="CPGunner";
				proxyIndex=1;
				body="mainTurret";
				gun="mainGun";
				animationSourceBody="mainTurret";
				animationSourceGun="mainGun";
				weapons[]={"ACH_Stryker_M1129_Mortar"};
				magazines[]=
				{
					"ACH_Stryker_M1129_36Rnd_120mm_HE",
					"ACH_Stryker_M1129_10Rnd_120mm_Smoke",
					"ACH_Stryker_M1129_6Rnd_120mm_Illum",
					"ACH_Stryker_M1129_8Rnd_120mm_LG"
				};
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				memoryPointGun="usti hlavne";
				selectionFireAnim="";
				memoryPointGunnerOptics="gunnerview";
				memoryPointGunnerOutOptics="gunnerview";
				cameraDir="gunnerview_dir";
				memoryPointsGetInGunner="pos cargo";
				memoryPointsGetInGunnerDir="pos cargo dir";
				// стоит на круге при раскрытых створках, сидит на передней скамье при закрытых (переключает fn_watch)
				gunnerAction="ACH_Stryker_M1129_Gunner_Out";
				gunnerInAction="ACH_Stryker_M1129_Gunner_In";
				gunnerGetInAction="GetInMRAP_01_cargo";
				gunnerGetOutAction="GetOutMRAP_01";
				gunnerLeftLegAnimName="otocvez";
				gunnerRightLegAnimName="otocvez";
				gunnerDoor="Ramp";
				// крышки нет, но имя источника обязательно: с пустым движок отвечает "Unknown action TurnOut" (так же у заряжающего)
				animationSourceHatch="hatchGunner";
				gunnerCompartments="Compartment1";
				viewGunnerInExternal=1;
				forceHideGunner=0;
				canHideGunner=1;
				castGunnerShadow=1;
				// ACH 2026-12-18: бот стоит в позе gunnerAction, а движок считает его внутри (isTurnedOut=false, TurnOut -
				// "Unknown action"), и при 0 огневая задача Zeus не выполнялась. Огонь сидящему и при закрытых створках
				// запрещает fn_watch: круг заперт, компьютер закрывается, Fired снимает мину (правило RHS-wiki 09, п. 7)
				inGunnerMayFire=1;
				outGunnerMayFire=1;
				LODTurnedIn=1000;
				LODTurnedOut=1;
				LODOpticsIn=0;
				LODOpticsOut=0;
				// пределы от позы модели (64 градуса): 47..85. Ноль круга в модели - вперёд (иначе таблица ACE считает
				// возвышение неверно), появляется машина и запирается круг стволом назад - 180 градусов
				minElev=-17;
				maxElev=21;
				initElev=0;
				minTurn=-360;
				maxTurn=360;
				initTurn=180;
				elevationMode=3;
				initCamElev=0;
				minCamElev=-35;
				maxCamElev=35;
				maxHorizontalRotSpeed=0.5;
				maxVerticalRotSpeed=0.35;
				stabilizedInAxes=0;
				primaryGunner=1;
				commanding=1;
				turretInfoType="RscWeaponRangeArtilleryAuto";
				discreteDistance[]={};
				discreteDistanceInitIndex=0;
				gunnerForceOptics=0;
				gunnerOpticsModel="\rhsusf\addons\rhsusf_heavyweapons\M119_Howitzer\optika_M119";
				gunnerOutOpticsModel="\rhsusf\addons\rhsusf_heavyweapons\M119_Howitzer\optika_M119";
				class ViewOptics
				{
					initAngleX=0;
					minAngleX=-30;
					maxAngleX=30;
					initAngleY=0;
					minAngleY=-100;
					maxAngleY=100;
					initFov=0.233;
					minFov=0.047;
					maxFov=0.233;
					visionMode[]={"Normal","NVG"};
				};
				class ViewGunner
				{
					initAngleX=-5;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=0;
					minAngleY=-150;
					maxAngleY=150;
					initFov=0.9;
					minFov=0.25;
					maxFov=1.25;
					minMoveX=-0.075;
					maxMoveX=0.075;
					minMoveY=-0.075;
					maxMoveY=0.075;
					minMoveZ=-0.075;
					maxMoveZ=0.1;
				};
				class HitPoints
				{
					class HitTurret
					{
						armor=-100;
						minimalHit=-0.13;
						explosionShielding=0.4;
						name="hit_turret";
						armorComponent="hit_turret";
						visual="-";
						passThrough=0;
						radius=0.2;
						isTurret=1;
					};
					class HitGun
					{
						armor=-100;
						minimalHit=-0.13;
						explosionShielding=0.4;
						name="hit_gun";
						armorComponent="hit_gun";
						visual="-";
						passThrough=0;
						radius=0.2;
						isGun=1;
					};
				};
				class Turrets {};
			};

			// командир: M240B на кронштейне и дымовые мортирки; внутри - перископ, кронштейн заперт по носу (fn_watch)
			class CommanderTurret: NewTurret
			{
				gunnerName="Командир";
				proxyType="CPGunner";
				proxyIndex=2;
				body="mg_turret";
				gun="mg_gun";
				animationSourceBody="mg_turret";
				animationSourceGun="mg_gun";
				weapons[]={"ACH_Stryker_M1129_M240B","ACH_Stryker_M1129_weap_M6"};
				magazines[]=
				{
					"rhs_mag_762x51_M240_200","rhs_mag_762x51_M240_200","rhs_mag_762x51_M240_200","rhs_mag_762x51_M240_200",
					"rhs_mag_762x51_M240_200","rhs_mag_762x51_M240_200","rhs_mag_762x51_M240_200","rhs_mag_762x51_M240_200",
					"rhs_mag_762x51_M240_200","rhs_mag_762x51_M240_200",
					"ACH_Stryker_M1129_mag_L8A3_8","ACH_Stryker_M1129_mag_L8A3_8"
				};
				gunBeg="usti_mg";
				gunEnd="konec_mg";
				memoryPointGun="usti_mg";
				selectionFireAnim="zasleh_mg";
				memoryPointGunnerOptics="view_comperiscope";
				memoryPointGunnerOutOptics="mg_view";
				memoryPointsGetInGunner="pos gunner";
				memoryPointsGetInGunnerDir="pos gunner dir";
				gunnerAction="ACH_Stryker_M1129_Cmdr_Out";
				gunnerInAction="ACH_Stryker_M1129_Cmdr_In";
				gunnerGetInAction="GetInMRAP_01_cargo";
				gunnerGetOutAction="GetOutMRAP_01";
				gunnerLeftHandAnimName="mg_gun";
				gunnerRightHandAnimName="mg_gun";
				gunnerLeftLegAnimName="mg_turret";
				gunnerRightLegAnimName="mg_turret";
				gunnerDoor="Hatch_Commander";
				animationSourceHatch="Hatch_Commander_A";
				gunnerCompartments="Compartment1";
				viewGunnerInExternal=1;
				forceHideGunner=0;
				canHideGunner=1;
				castGunnerShadow=1;
				// ACH 2026-12-20: бот и бот под Zeus стоят у пулемёта с isTurnedOut = false (движок считает их внутри) - при 0
				// не стреляли. Командира внутри запирает по носу fn_watch
				inGunnerMayFire=1;
				outGunnerMayFire=1;
				LODTurnedIn=1000;
				LODTurnedOut=1;
				LODOpticsIn=1000;
				LODOpticsOut=0;
				// дуга по подкове; влево +63 при высунутом пятом номере - fn_watch (те же числа)
				minElev=-15;
				maxElev=20;
				initElev=0;
				minTurn=-105;
				maxTurn=90;
				initTurn=0;
				maxHorizontalRotSpeed=0.9;
				maxVerticalRotSpeed=0.7;
				stabilizedInAxes=0;
				primaryGunner=0;
				primaryObserver=1;
				commanding=2;
				turretInfoType="RscOptics_Offroad_01";
				gunnerForceOptics=0;
				gunnerOpticsModel="\rhsusf\addons\rhsusf_optics\data\rhsusf_vision_block";
				gunnerOutOpticsModel="\A3\weapons_f\reticle\optics_empty";
				discreteDistance[]={100,200,300,400,500,600,700,800,900,1000};
				discreteDistanceInitIndex=2;
				class ViewOptics
				{
					initAngleX=0;
					minAngleX=-30;
					maxAngleX=30;
					initAngleY=0;
					minAngleY=-100;
					maxAngleY=100;
					initFov=0.7;
					minFov=0.4;
					maxFov=0.9;
					visionMode[]={"Normal","NVG"};
				};
				class ViewGunner
				{
					initAngleX=-5;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=0;
					minAngleY=-150;
					maxAngleY=150;
					initFov=0.9;
					minFov=0.25;
					maxFov=1.25;
					minMoveX=-0.075;
					maxMoveX=0.075;
					minMoveY=-0.075;
					maxMoveY=0.075;
					minMoveZ=-0.075;
					maxMoveZ=0.1;
				};
				class HitPoints
				{
					class HitTurret_Cmdr
					{
						armor=-100;
						minimalHit=-0.13;
						explosionShielding=0.5;
						name="hit_cmdr_turret";
						armorComponent="hit_cmdr_turret";
						visual="-";
						passThrough=0;
						radius=0.2;
						isTurret=1;
					};
					class HitGun_Cmdr
					{
						armor=-100;
						minimalHit=-0.13;
						explosionShielding=0.5;
						name="hit_cmdr_gun";
						armorComponent="hit_cmdr_gun";
						visual="-";
						passThrough=0;
						radius=0.2;
						isGun=1;
					};
				};
				class Turrets {};
			};

			// заряжающий: стоит на ступени своей позой. Личного оружия нет (решение пользователя 2026-12-05): при
			// isPersonTurret=1 движок сразу ставил ванильную стрелковую стойку vehicle_turnout_2 - полуприсед на открытом круге
			class LoaderTurret: CargoTurret
			{
				gunnerName="Заряжающий";
				proxyType="CPCargo";
				proxyIndex=2;
				isPersonTurret=0;
				personTurretAction="";
				gunnerAction="ACH_Stryker_M1129_Loader_Out";
				gunnerInAction="ACH_Stryker_M1129_Loader_In";
				gunnerGetInAction="GetInMRAP_01_cargo";
				gunnerGetOutAction="GetOutMRAP_01";
				gunnerLeftLegAnimName="otocvez";
				gunnerRightLegAnimName="otocvez";
				memoryPointsGetInGunner="pos cargo 1";
				memoryPointsGetInGunnerDir="pos cargo 1 dir";
				gunnerDoor="Ramp";
				animationSourceHatch="hatchLoader";
				gunnerCompartments="Compartment1";
				dontCreateAI=0;
				showAsCargo=0;
				commanding=-1;
				primaryGunner=0;
				viewGunnerInExternal=1;
				forceHideGunner=0;
				canHideGunner=1;
				inGunnerMayFire=0;
				outGunnerMayFire=0;
				LODTurnedIn=1200;
				LODTurnedOut=1;
				class ViewGunner
				{
					initAngleX=-5;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=0;
					minAngleY=-150;
					maxAngleY=150;
					initFov=0.9;
					minFov=0.25;
					maxFov=1.25;
					minMoveX=-0.075;
					maxMoveX=0.075;
					minMoveY=-0.075;
					maxMoveY=0.075;
					minMoveZ=-0.075;
					maxMoveZ=0.1;
				};
			};

			// пятый номер: как "Troop Commander" RHS (люк и посадка - скрипт RHS), поза внутри своя
			class CargoTurret_01: CargoTurret
			{
				gunnerName="Пятый номер";
				proxyType="CPCargo";
				proxyIndex=1;
				gunnerInAction="ACH_Stryker_M1129_Cargo5_In";
				gunnerAction="RHS_Stryker_M1126_TC_out";
				isPersonTurret=2;
				personTurretAction="";
				memoryPointsGetInGunner="pos cargo 2";
				memoryPointsGetInGunnerDir="pos cargo 2 dir";
				gunnerDoor="Ramp";
				animationSourceHatch="";
				// при hideProxyInCombat=0 у машины значение по умолчанию (-1) запретило бы высовываться
				canHideGunner=1;
				rhs_hatch="Hatch_Front";
				rhs_hatch_control=1;
				enabledByAnimationSource="Hatch_Front";
				gunnerCompartments="Compartment1";
				showAsCargo=1;
				commanding=-2;
				viewGunnerInExternal=1;
				gunnerForceOptics=0;
				maxOutTurn=110;
				minOutTurn=-110;
				maxOutElev=75;
				minOutElev=-15;
				LODTurnedOut=1;
				LODTurnedIn=1200;
				class ViewGunner
				{
					initAngleX=0;
					initAngleY=0;
					initFov=0.9;
					minFov=0.25;
					maxFov=1.25;
					minAngleX=-65;
					maxAngleX=85;
					minAngleY=-150;
					maxAngleY=150;
					minMoveX=-0.075;
					maxMoveX=0.075;
					minMoveY=-0.075;
					maxMoveY=0.075;
					minMoveZ=-0.075;
					maxMoveZ=0.1;
				};
				class Reflectors
				{
					class cargo_light_1
					{
						color[]={800,900,650};
						ambient[]={5,5,5};
						position="cargo_light_1";
						direction="cargo_light_1_dir";
						hitpoint="cargo_light_1";
						selection="cargo_light_1";
						size=1;
						intensity=4;
						coneFadeCoef=0.1;
						innerAngle=140;
						outerAngle=175;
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
							quadratic=70;
							hardLimitStart=0.4;
							hardLimitEnd=1.5;
						};
					};
				};
			};
		};
	};

	class ACH_Stryker_M1129_wd: ACH_Stryker_M1129_base
	{
		scope=2;
		scopeCurator=2;
		side=1;
		faction="rhs_faction_usarmy_wd";
		crew="rhsusf_army_ucp_rifleman_m4";
		typicalCargo[]={"rhsusf_army_ucp_rifleman_m4"};
		rhs_decalParameters[]={"['Label', 'dec_hull', 'HullDecals_Stryker_WD']"};
		editorPreview="\ACH_Stryker\ui\ach_stryker_m1129_wd.jpg";
	};
	class ACH_Stryker_M1129_od: ACH_Stryker_M1129_wd
	{
		displayName="M1129 (120 мм миномёт, OD)";
		editorPreview="\ACH_Stryker\ui\ach_stryker_m1129_od.jpg";
		textureList[]={"OliveDirty",1};
		hiddenSelectionsTextures[]=
		{
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_od_ca.paa",
			"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_od_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_od_co.paa",
			"ACH_Stryker\data\ach_m1129_od_co.paa"
		};
	};
	class ACH_Stryker_M1129_d: ACH_Stryker_M1129_wd
	{
		faction="rhs_faction_usarmy_d";
		crew="rhsusf_army_ocp_rifleman_m4";
		typicalCargo[]={"rhsusf_army_ocp_rifleman_m4"};
		editorPreview="\ACH_Stryker\ui\ach_stryker_m1129_d.jpg";
		textureList[]={"Tan",1};
		hiddenSelectionsTextures[]=
		{
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_hull_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_parts_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_slat_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_crows_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_wheels_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_co.paa",
			"rhsusf\addons\rhsusf_stryker\data\rhsusf_m1126_acc_d_ca.paa",
			"rhsusf\addons\rhsusf_m1a1\DUKE\data\duke_antennae_c_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMFC\data\rhsusf_mfc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
			"rhsusf\addons\rhsusf_props\jerrycans\scepterMWC\data\rhsusf_mwc_d_co.paa",
			"ACH_Stryker\data\ach_m1129_d_co.paa"
		};
	};
};
