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
		// Навесная броня как броневые компоненты: 25 секций, у каждой своя зона (2026-12-09, решение пользователя «секциями, как ДЗ на Bradley RHS»).
		// armorComponent, name и кость — одно выделение ach_sl_<id> в Fire Geometry и HitPoints (src/tools/stage9_slat_sections.js):
		// l1–l7 / r1–r7 — борта от носа к корме, lf / rf — клинья у носа, nl / nc / nr — нос, tl_ / tr_ — башня (a полка спереди, b скула, c бок).
		// Числа — как у решёток RHS Т-72 (SLAT_*_hitpoint): прочность 60 абсолютная, minimalHit −0,5, explosionShielding 0,07, radius 0,16.
		// Выбитая секция (урон ≥ 0,9): целая прячется вместе с плитой Fire Geometry, появляется разорванная (AnimationSources ниже).
		// С ACE Vehicle Damage кумулятивная граната выбивает секцию с одного попадания (ace_vehicle_damage_slatHitpoints).
		// Имена hitslat_* ACE при ремонте пропускает — выбитую секцию возвращает только полное восстановление машины
		class HitPoints: HitPoints
		{
			class HitSlat_L1
			{
				simulation = "ACH_Sprut_Slat";
				armor = -60;
				material = -1;
				name = "ach_sl_l1";
				armorComponent = "ach_sl_l1";
				passThrough = 0;
				minimalHit = -0.5;
				explosionShielding = 0.07;
				radius = 0.16;
				visual = "-";
			};
			class HitSlat_L2: HitSlat_L1 { name = "ach_sl_l2"; armorComponent = "ach_sl_l2"; };
			class HitSlat_L3: HitSlat_L1 { name = "ach_sl_l3"; armorComponent = "ach_sl_l3"; };
			class HitSlat_L4: HitSlat_L1 { name = "ach_sl_l4"; armorComponent = "ach_sl_l4"; };
			class HitSlat_L5: HitSlat_L1 { name = "ach_sl_l5"; armorComponent = "ach_sl_l5"; };
			class HitSlat_L6: HitSlat_L1 { name = "ach_sl_l6"; armorComponent = "ach_sl_l6"; };
			class HitSlat_L7: HitSlat_L1 { name = "ach_sl_l7"; armorComponent = "ach_sl_l7"; };
			class HitSlat_LF: HitSlat_L1 { name = "ach_sl_lf"; armorComponent = "ach_sl_lf"; };
			class HitSlat_R1: HitSlat_L1 { name = "ach_sl_r1"; armorComponent = "ach_sl_r1"; };
			class HitSlat_R2: HitSlat_L1 { name = "ach_sl_r2"; armorComponent = "ach_sl_r2"; };
			class HitSlat_R3: HitSlat_L1 { name = "ach_sl_r3"; armorComponent = "ach_sl_r3"; };
			class HitSlat_R4: HitSlat_L1 { name = "ach_sl_r4"; armorComponent = "ach_sl_r4"; };
			class HitSlat_R5: HitSlat_L1 { name = "ach_sl_r5"; armorComponent = "ach_sl_r5"; };
			class HitSlat_R6: HitSlat_L1 { name = "ach_sl_r6"; armorComponent = "ach_sl_r6"; };
			class HitSlat_R7: HitSlat_L1 { name = "ach_sl_r7"; armorComponent = "ach_sl_r7"; };
			class HitSlat_RF: HitSlat_L1 { name = "ach_sl_rf"; armorComponent = "ach_sl_rf"; };
			class HitSlat_NL: HitSlat_L1 { name = "ach_sl_nl"; armorComponent = "ach_sl_nl"; };
			class HitSlat_NC: HitSlat_L1 { name = "ach_sl_nc"; armorComponent = "ach_sl_nc"; };
			class HitSlat_NR: HitSlat_L1 { name = "ach_sl_nr"; armorComponent = "ach_sl_nr"; };
			class HitSlat_TLA: HitSlat_L1 { name = "ach_sl_tla"; armorComponent = "ach_sl_tla"; };
			class HitSlat_TLB: HitSlat_L1 { name = "ach_sl_tlb"; armorComponent = "ach_sl_tlb"; };
			class HitSlat_TLC: HitSlat_L1 { name = "ach_sl_tlc"; armorComponent = "ach_sl_tlc"; };
			class HitSlat_TRA: HitSlat_L1 { name = "ach_sl_tra"; armorComponent = "ach_sl_tra"; };
			class HitSlat_TRB: HitSlat_L1 { name = "ach_sl_trb"; armorComponent = "ach_sl_trb"; };
			class HitSlat_TRC: HitSlat_L1 { name = "ach_sl_trc"; armorComponent = "ach_sl_trc"; };
		};
		// ACE Vehicle Damage: эти зоны — решётки (простой массив, без ACE его никто не читает)
		ace_vehicle_damage_slatHitpoints[] =
		{
			"HitSlat_L1", "HitSlat_L2", "HitSlat_L3", "HitSlat_L4", "HitSlat_L5", "HitSlat_L6", "HitSlat_L7", "HitSlat_LF",
			"HitSlat_R1", "HitSlat_R2", "HitSlat_R3", "HitSlat_R4", "HitSlat_R5", "HitSlat_R6", "HitSlat_R7", "HitSlat_RF",
			"HitSlat_NL", "HitSlat_NC", "HitSlat_NR", "HitSlat_TLA", "HitSlat_TLB", "HitSlat_TLC", "HitSlat_TRA", "HitSlat_TRB", "HitSlat_TRC"
		};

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
			// секции решёток: источник = урон своей зоны; на него ссылаются анимации ach_sl_<id>_hide / _wreck в model.cfg
			class ach_sl_l1_source { source = "Hit"; hitpoint = "HitSlat_L1"; };
			class ach_sl_l2_source { source = "Hit"; hitpoint = "HitSlat_L2"; };
			class ach_sl_l3_source { source = "Hit"; hitpoint = "HitSlat_L3"; };
			class ach_sl_l4_source { source = "Hit"; hitpoint = "HitSlat_L4"; };
			class ach_sl_l5_source { source = "Hit"; hitpoint = "HitSlat_L5"; };
			class ach_sl_l6_source { source = "Hit"; hitpoint = "HitSlat_L6"; };
			class ach_sl_l7_source { source = "Hit"; hitpoint = "HitSlat_L7"; };
			class ach_sl_lf_source { source = "Hit"; hitpoint = "HitSlat_LF"; };
			class ach_sl_r1_source { source = "Hit"; hitpoint = "HitSlat_R1"; };
			class ach_sl_r2_source { source = "Hit"; hitpoint = "HitSlat_R2"; };
			class ach_sl_r3_source { source = "Hit"; hitpoint = "HitSlat_R3"; };
			class ach_sl_r4_source { source = "Hit"; hitpoint = "HitSlat_R4"; };
			class ach_sl_r5_source { source = "Hit"; hitpoint = "HitSlat_R5"; };
			class ach_sl_r6_source { source = "Hit"; hitpoint = "HitSlat_R6"; };
			class ach_sl_r7_source { source = "Hit"; hitpoint = "HitSlat_R7"; };
			class ach_sl_rf_source { source = "Hit"; hitpoint = "HitSlat_RF"; };
			class ach_sl_nl_source { source = "Hit"; hitpoint = "HitSlat_NL"; };
			class ach_sl_nc_source { source = "Hit"; hitpoint = "HitSlat_NC"; };
			class ach_sl_nr_source { source = "Hit"; hitpoint = "HitSlat_NR"; };
			class ach_sl_tla_source { source = "Hit"; hitpoint = "HitSlat_TLA"; };
			class ach_sl_tlb_source { source = "Hit"; hitpoint = "HitSlat_TLB"; };
			class ach_sl_tlc_source { source = "Hit"; hitpoint = "HitSlat_TLC"; };
			class ach_sl_tra_source { source = "Hit"; hitpoint = "HitSlat_TRA"; };
			class ach_sl_trb_source { source = "Hit"; hitpoint = "HitSlat_TRB"; };
			class ach_sl_trc_source { source = "Hit"; hitpoint = "HitSlat_TRC"; };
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
