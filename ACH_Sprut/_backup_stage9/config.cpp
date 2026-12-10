// ACH_Sprut: «Спрут-СДМ» на RHS 2С25 «Спрут-СД» (rhs_sprut_vdv). Этап 7 (2026-12-06), в игре не проверено.
// Модель — своя копия модели RHS (скелет донора + кости ach_*), текстуры и rvmat'ы — data\. Ничего из Broken Arrow в аддон не идёт.
// Наследование: от rhs_sprut_vdv, чтобы RHS_fnc_sprut_init (проверка isKindOf "rhs_sprut_vdv": досылка первого выстрела) работала.
class CfgPatches
{
	class ACH_Sprut
	{
		name = "ACH Sprut";
		author = "ACH";
		units[] = {"ACH_Sprut_SDM_VDV", "ACH_Sprut_SDM_Armored_VDV"};
		weapons[] = {"ACH_Sprut_weap_PKTM"};
		requiredVersion = 0.1;
		requiredAddons[] =
		{
			"rhs_c_sprut",
			"rhs_sprut",
			"rhs_bmd_34",
			"rhs_optics",
			"rhs_heavyweapons",
			"rhs_c_heavyweapons",
			"rhs_weapons",
			"rhs_c_weapons"
		};
	};
};

class CfgWeapons
{
	class rhs_weap_pktm;
	// ПКТМ дистанционного модуля командира. Свой класс со своими GunParticles (wiki: у каждого пулемёта на машине — свои точки):
	// дым у дула — usti / konec hlavne3 (кость ach_mod_gun), гильзы и звенья — ach_mod_eject_pos / _dir (влево, +X)
	class ACH_Sprut_weap_PKTM: rhs_weap_pktm
	{
		scope = 1;
		// 2026-12-07, первый тест: пули шли по оси главного орудия (на ~10° вверх), а не по модулю.
		// Точки выстрела оружия заданы явно, как у ванильных пулемётов с отдельной позицией (muzzlePos / muzzleEnd)
		muzzlePos = "usti hlavne3";
		muzzleEnd = "konec hlavne3";
		class GunParticles
		{
			class effect1
			{
				effectName = "MachineGunCloud";
				positionName = "usti hlavne3";
				directionName = "konec hlavne3";
			};
			class effect2
			{
				effectName = "MachineGunCartridge2";
				positionName = "ach_mod_eject_pos";
				directionName = "ach_mod_eject_dir";
			};
		};
	};
};

// Решётки и экраны: свой тип брони для HitPoints с armorComponent (механизм RHS: CfgArmorSimulations, так сделаны решётки и ДЗ у Т-72).
// Устроен как RHS_Composite_*: у целой и разбитой зоны одинаково (зоны — HitSlat_* в CfgVehicles), ослабляет кумулятивную струю. Числа: HEAT — как у RHS_SLAT (×0,3),
// тандем — слабее, остальное без изменений. В игре не проверено
class CfgArmorSimulations
{
	class ACH_Sprut_Slat
	{
		class Default
		{
			hit[] = {1};
			speed[] = {1};
		};
		class AP: Default {};
		class HE: Default {};
		class HEAT
		{
			hit[] = {1};
			speed[] = {0.3, 0.3};
		};
		class TandemHEAT
		{
			hit[] = {1};
			speed[] = {0.6, 0.6};
		};
	};
};

class CfgVehicles
{
	// Цепочка наследования RHS, как в начале config.cpp rhs_c_sprut: объявляются только классы, которые нужны ниже
	class LandVehicle;
	class Tank: LandVehicle
	{
		class NewTurret;
	};
	class Tank_F: Tank
	{
		class Turrets
		{
			class MainTurret: NewTurret
			{
				class Turrets
				{
					class CommanderOptics;
				};
			};
		};
		class AnimationSources;
	};
	class rhs_a3spruttank_base: Tank_F
	{
		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
				class Turrets: Turrets
				{
					class CommanderOptics: CommanderOptics
					{
						class ViewOptics;
						class HitPoints;
					};
				};
			};
		};
		class AnimationSources;
		class HitPoints;
	};
	class rhs_sprut_vdv: rhs_a3spruttank_base {};

	class ACH_Sprut_SDM_Base: rhs_sprut_vdv
	{
		_generalMacro = "ACH_Sprut_SDM_Base";
		author = "ACH (base: RHS)";
		scope = 0;
		scopeCurator = 0;
		displayName = "Спрут-СДМ";
		model = "\ACH_Sprut\ACH_Sprut_SDM.p3d";
		// picture, Icon, editorPreview — временно от RHS «Спрут-СД» (наследуются)

		// порядок как у донора (скрипты RHS ставят номера на n1–n3, значок на i1 по индексам 3–6); своё выделение — последним
		hiddenSelections[] =
		{
			"camo1", "camo2", "camo3", "n1", "n2", "n3", "i1", "camo_ach"
		};
		hiddenSelectionsTextures[] =
		{
			"rhsafrf\addons\rhs_sprut\data\sprut_hull_co.paa",
			"ACH_Sprut\data\ach_sprut_turret_co.paa",
			"rhsafrf\addons\rhs_bmd_34\data\rhs_bmd4m_w_co.paa",
			"rhsafrf\addons\rhs_decals\Data\Labels\Misc\no_ca.paa",
			"",
			"",
			"",
			"ACH_Sprut\data\ach_sprut_co.paa"
		};
		// только стандартная окраска (#1–#5 донора — сплошные заливки, не камуфляжи)
		class textureSources
		{
			class standard
			{
				displayName = "Standard";
				author = "ACH";
				textures[] =
				{
					"rhsafrf\addons\rhs_sprut\data\sprut_hull_co.paa",
					"ACH_Sprut\data\ach_sprut_turret_co.paa",
					"rhsafrf\addons\rhs_bmd_34\data\rhs_bmd4m_w_co.paa"
				};
				factions[] = {};
			};
		};
		// материалы по тройкам «целый / повреждённый / уничтоженный»; катки — БМД-4М, как у модели
		class Damage
		{
			tex[] = {};
			mat[] =
			{
				"rhsafrf\addons\rhs_sprut\data\rhs_sprut_hull.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_dam_sprut_hull.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_destr_sprut_hull.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_sprut_turret.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_dam_sprut_turret.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_destr_sprut_turret.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_bmd34track.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_dam_bmd34track.rvmat",
				"rhsafrf\addons\rhs_sprut\data\rhs_destr_bmd34track.rvmat",
				"rhsafrf\addons\rhs_bmd_34\data\rhs_bmd4m_w.rvmat",
				"rhsafrf\addons\rhs_bmd_34\data\rhs_dam_bmd4m_w.rvmat",
				"rhsafrf\addons\rhs_bmd_34\data\rhs_destr_bmd4m_w.rvmat",
				"ACH_Sprut\data\ach_sprut.rvmat",
				"ACH_Sprut\data\ach_sprut_damage.rvmat",
				"ACH_Sprut\data\ach_sprut_destruct.rvmat",
				"ACH_Sprut\data\ach_sprut_glass.rvmat",
				"ACH_Sprut\data\ach_sprut_glass_damage.rvmat",
				"ACH_Sprut\data\ach_sprut_glass_destruct.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default_destruct.rvmat"
			};
		};

		// Живучесть (armor 200, armorStructural 500, HitHull minimalHit 0,54), crewVulnerable = 0 — как у донора, не менялись
		// Навесная броня как броневой компонент, 5 зон (2026-12-09, решения пользователя): нос, левый борт, правый борт, башня слева, башня справа.
		// armorComponent и name — выделения ach_slat_* в Fire Geometry и HitPoints (src/tools/stage8_slat_zones.js).
		// Числа — как у решёток RHS Т-72 (SLAT_*_hitpoint): прочность 60 абсолютная, minimalHit −0,5, explosionShielding 0,07, radius 0,16.
		// Без ACE: ACH_Sprut_Slat ослабляет струю и у целой, и у разбитой зоны (speed 0,3 / 0,3), машине урон не передаётся (passThrough 0).
		// С ACE Vehicle Damage: зона держит один кумулятивный выстрел, потом пропускает (ace_vehicle_damage_slatHitpoints ниже).
		// Имена hitslat_* ACE при ремонте пропускает
		class HitPoints: HitPoints
		{
			class HitSlat_Front
			{
				simulation = "ACH_Sprut_Slat";
				armor = -60;
				material = -1;
				name = "ach_slat_front";
				armorComponent = "ach_slat_front";
				passThrough = 0;
				minimalHit = -0.5;
				explosionShielding = 0.07;
				radius = 0.16;
				visual = "-";
			};
			class HitSlat_Left: HitSlat_Front
			{
				name = "ach_slat_left";
				armorComponent = "ach_slat_left";
			};
			class HitSlat_Right: HitSlat_Front
			{
				name = "ach_slat_right";
				armorComponent = "ach_slat_right";
			};
			class HitSlat_TurretLeft: HitSlat_Front
			{
				name = "ach_slat_turret_left";
				armorComponent = "ach_slat_turret_left";
			};
			class HitSlat_TurretRight: HitSlat_Front
			{
				name = "ach_slat_turret_right";
				armorComponent = "ach_slat_turret_right";
			};
		};
		// ACE Vehicle Damage: эти зоны — решётки (простой массив, без ACE его никто не читает)
		ace_vehicle_damage_slatHitpoints[] = {"HitSlat_Front", "HitSlat_Left", "HitSlat_Right", "HitSlat_TurretLeft", "HitSlat_TurretRight"};

		// ACE: фары — дочерние к HitHull (у танка корпус — HitHull, а не HitBody), чтобы не удлинять полный ремонт;
		// зоны панорамы и модуля — дочерние к зоне командира. Имена «#…» — записи отражателей Light_L, Light_FG125
		ace_repair_hitpointGroups[] =
		{
			{"HitHull", {"#light_l", "#light_fg125"}},
			{"HitTurretCom", {"HitPano", "HitModule"}}
		};

		// Навесная броня: model.cfg hide, source = "user", фаза 1 = спрятано (hideValue 0.5). В Virtual Garage галка ставит фазу 1,
		// поэтому подписи «Скрыть …». У класса «СДМ» initPhase 1 у обоих, у класса «с бронёй» — 0
		class AnimationSources: AnimationSources
		{
			class ach_armor_hide
			{
				source = "user";
				animPeriod = 0.001;
				initPhase = 0;
				displayName = "Скрыть навесную броню (корпус)";
			};
			class ach_armor_turret_hide: ach_armor_hide
			{
				displayName = "Скрыть навесную броню (башня)";
			};
		};

		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
				class Turrets: Turrets
				{
					class CommanderOptics: CommanderOptics
					{
						// Командир: дистанционный модуль с ПКТМ (кость ach_mod_gun, вращение obsturret / obsgun) и панорамный прицел.
						// Камера оптики одна на башню: головка панорамы (кость ach_pano_turret, вращается по obsturret).
						// Точка модуля ach_mod_view в конфиге не используется
						memoryPointGunnerOptics = "ach_pano_view";
						memoryPointGun = "usti hlavne3";
						gunBeg = "usti hlavne3";
						gunEnd = "konec hlavne3";
						weapons[] = {"ACH_Sprut_weap_PKTM"};
						// короб 250 в оружии и одна запасная лента
						magazines[] = {"rhs_mag_762x54mm_250", "rhs_mag_762x54mm_250"};
						// у модели нет выделения вспышки у ПКТМ
						selectionFireAnim = "";
						// 2026-12-06 (решение пользователя): −75 вместо донорского −90, чтобы бедро высунувшегося не касалось основания антенны
						minOutTurn = -75;
						// 2026-12-09: установка дальности ПКТМ (PgUp / PgDn). У донора командир без оружия: discreteDistance[] = {}.
						// Значения и панель — как у пулемёта командира в образце BI Test_Tank_01
						turretInfoType = "RscWeaponRangeZeroing";
						discreteDistance[] = {100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500};
						discreteDistanceInitIndex = 2;
						// Режимы: день (1× и 5×, прицелы RHS 1К13 донора) и тепловизор (как у RHS БМД-2М: Normal + TI, белый / чёрный)
						class OpticsIn
						{
							class DayWide: ViewOptics
							{
								opticsDisplayName = "DAY";
								initAngleX = 0;
								minAngleX = -30;
								maxAngleX = 30;
								initAngleY = 0;
								minAngleY = -100;
								maxAngleY = 100;
								initFov = 0.7;
								minFov = 0.7;
								maxFov = 0.7;
								visionMode[] = {"Normal"};
								gunnerOpticsModel = "\rhsafrf\addons\rhs_optics\vehicles\rhs_1k13_3s_1x.p3d";
								gunnerOpticsEffect[] = {};
							};
							class DayNarrow: DayWide
							{
								opticsDisplayName = "DAY5";
								initFov = 0.14;
								minFov = 0.14;
								maxFov = 0.14;
								gunnerOpticsModel = "\rhsafrf\addons\rhs_optics\vehicles\rhs_1k13_3s_5x.p3d";
							};
							class TIWide: DayWide
							{
								opticsDisplayName = "TI";
								initFov = 0.23333301;
								minFov = 0.23333301;
								maxFov = 0.23333301;
								visionMode[] = {"Normal", "TI"};
								thermalMode[] = {0, 1};
								gunnerOpticsModel = "\rhsafrf\addons\rhs_optics\vehicles\rhs_thermalscreen_empty.p3d";
							};
							class TINarrow: TIWide
							{
								opticsDisplayName = "TI12";
								initFov = 0.0583333;
								minFov = 0.0583333;
								maxFov = 0.0583333;
							};
						};
						// Зоны HitPoints LOD: ach_pano (головка панорамы), ach_module (модуль с ПКТМ). Селектор visual не задан:
						// своё повреждение по zbytek у граней и так есть, а второй visual на одних гранях движок мог бы смешать
						class HitPoints: HitPoints
						{
							class HitPano
							{
								armor = 0.5;
								material = -1;
								name = "ach_pano";
								visual = "-";
								passThrough = 0;
								minimalHit = 0.1;
								explosionShielding = 0.001;
								radius = 0.12;
							};
							class HitModule
							{
								isGun = 1;
								armor = 0.5;
								material = -1;
								name = "ach_module";
								visual = "-";
								passThrough = 0;
								minimalHit = 0.1;
								explosionShielding = 0.001;
								radius = 0.12;
							};
						};
					};
				};
			};
		};
	};

	class ACH_Sprut_SDM_VDV: ACH_Sprut_SDM_Base
	{
		_generalMacro = "ACH_Sprut_SDM_VDV";
		scope = 2;
		scopeCurator = 2;
		displayName = "Спрут-СДМ";
		class AnimationSources: AnimationSources
		{
			class ach_armor_hide: ach_armor_hide
			{
				initPhase = 1;
			};
			class ach_armor_turret_hide: ach_armor_turret_hide
			{
				initPhase = 1;
			};
		};
	};

	class ACH_Sprut_SDM_Armored_VDV: ACH_Sprut_SDM_Base
	{
		_generalMacro = "ACH_Sprut_SDM_Armored_VDV";
		scope = 2;
		scopeCurator = 2;
		displayName = "Спрут-СДМ (навесная броня)";
	};
};
