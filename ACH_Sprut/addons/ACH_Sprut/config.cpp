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

// Навесная броня Спрута-СДМ — ДЗ-секции (2026-12-18, решение пользователя: решётки «плохо работали», заменить на ДЗ как у Bradley RHS и kgn25).
// Свой тип брони, числа как у RHS_ERA_Arat1 (kgn25), кроме HEAT (×0,03 вместо ×0,1, см. ниже): наследник Armor_ERA_Heavy — движок ведёт его как ДЗ.
// До этого был ACH_Sprut_Slat без базового класса (копия устройства RHS_Composite_*) — возможная причина «плохой работы» (в игре не проверено).
// Свой класс, а не RHS_ERA_Arat1: Arat1 объявлен в rhsusf_main (USAF), а Спрут требует только AFRF.
// Выбитая секция прячет свои плиты Fire Geometry (model.cfg), второй выстрел в то же место идёт в борт.
// 2026-12-18, тест: РПГ в кормовые секции поджигал машину. HEAT ×0,1 (Arat1) оставлял струе PG-7VL (570 мм) ≈ 57 мм — она доходила
// до борта корпуса (x ≈ 1,47), а сферы точек motor донора (x 1,31, radius 0,17) торчат за наружную плоскость борта слева: каждый удар
// в борт за секциями l6 / l7 бил двигатель, ACE поджигал машину (engine → handleCookoff). HEAT ×0,03 (как RHS_ERA_MALACHIT):
// у PG-7VL остаётся ≈ 17 мм, струя гаснет в плите навесной брони (ach_armor, 20 мм) и до борта не доходит
class CfgArmorSimulations
{
	class Armor_ERA_Heavy;
	class ACH_Sprut_ERA: Armor_ERA_Heavy
	{
		class AP
		{
			hit[] = {2};
			speed[] = {0.9, 1};
		};
		class HE
		{
			hit[] = {0.1, 1};
			speed[] = {1};
		};
		class HEAT
		{
			hit[] = {2};
			speed[] = {0.03, 0.03};
		};
		class TandemHEAT
		{
			hit[] = {3};
			speed[] = {0.85, 1};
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
			"ACH_Sprut\data\ach_sprut_wheel_co.paa",	// катки БМД-4М без ржавчины (src/tools/stage10_wheel_texture.py)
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
					"ACH_Sprut\data\ach_sprut_wheel_co.paa"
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
		// Навесная броня — ДЗ-секции, как era_N_hitpoint у Bradley RHS и kgn25: 28 штук, у каждой свой хитпоинт.
		// name = armorComponent = выделение ach_sl_<id> в Fire Geometry и HitPoints (src/tools/stage9_slat_sections.js), кость — то же имя.
		// l1–l7 / r1–r7 — борта от носа к корме, lf / rf — клинья у носа, nl / nc / nr — нос, tl_ / tr_ — башня (a полка спереди, b скула, c бок).
		// gl / gc / gr — верхний лобовой лист (2026-12-26, src/tools/stage12_glacis_era.js).
		// Числа — как у ДЗ kgn25 (RHS_ERA_Arat1): armor −100, minimalHit −0,5, explosionShielding 0,007, radius 0,2. Эффекты взрыва (вспышка, звук, дым,
		// осколки) — в точке Memory fx_<id> (src/tools/stage11_era_fx.js); классы эффектов — rhs_c_heavyweapons.
		// Выбитая секция (урон ≥ 0,9): целая прячется вместе с плитой Fire Geometry, появляется разорванная (AnimationSources ниже).
		// ACE Vehicle Damage (код 3.21.4): HEAT, тандем и бронебойный ломают секцию одним попаданием, HEAT при целой секции дальше не идёт;
		// фугас и пули — с шансом 5 %. Имена «era_*» ACE при ремонте пропускает — выбитую секцию возвращает только полное восстановление
		class HitPoints: HitPoints
		{
			class era_l1_hitpoint
			{
				simulation = "ACH_Sprut_ERA";
				armor = -100;
				material = -1;
				name = "ach_sl_l1";
				armorComponent = "ach_sl_l1";
				passThrough = 0;
				minimalHit = -0.5;
				explosionShielding = 0.007;
				radius = 0.2;
				visual = "-";
				class DestructionEffects
				{
					ammoExplosionEffect = "";
					effectRadius = 1;
					ignoreFuel = 1;
					class RHS_ERA_Flash {
						simulation = "particles"; type = "RHS_ERA_Flash"; position = "fx_l1"; intensity = 0.5; interval = 1; lifeTime = 0.006;
					};
					class RHS_ERA_Sound
					{
						simulation = "sound"; type = "RHS_ERA_Explosion_Sound"; position = "fx_l1"; intensity = 1; interval = 1; lifeTime = 1;
					};
					class RHS_ERA_Smoke {
						simulation = "particles"; type = "RHS_ERA_Smoke"; position = "fx_l1"; intensity = 0.1; interval = 1; lifeTime = 0.04;
					};
					class RHS_ERA_Shard {
						simulation = "particles"; type = "RHS_ERA_Shard"; position = "fx_l1"; intensity = 1; interval = 1; lifeTime = 0.03;
					};
				};
			};
			class era_l2_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_l2";
				armorComponent = "ach_sl_l2";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_l2"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_l2"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_l2"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_l2"; };
				};
			};
			class era_l3_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_l3";
				armorComponent = "ach_sl_l3";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_l3"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_l3"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_l3"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_l3"; };
				};
			};
			class era_l4_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_l4";
				armorComponent = "ach_sl_l4";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_l4"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_l4"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_l4"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_l4"; };
				};
			};
			class era_l5_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_l5";
				armorComponent = "ach_sl_l5";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_l5"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_l5"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_l5"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_l5"; };
				};
			};
			class era_l6_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_l6";
				armorComponent = "ach_sl_l6";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_l6"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_l6"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_l6"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_l6"; };
				};
			};
			class era_l7_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_l7";
				armorComponent = "ach_sl_l7";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_l7"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_l7"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_l7"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_l7"; };
				};
			};
			class era_lf_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_lf";
				armorComponent = "ach_sl_lf";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_lf"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_lf"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_lf"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_lf"; };
				};
			};
			class era_r1_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_r1";
				armorComponent = "ach_sl_r1";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_r1"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_r1"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_r1"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_r1"; };
				};
			};
			class era_r2_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_r2";
				armorComponent = "ach_sl_r2";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_r2"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_r2"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_r2"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_r2"; };
				};
			};
			class era_r3_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_r3";
				armorComponent = "ach_sl_r3";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_r3"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_r3"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_r3"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_r3"; };
				};
			};
			class era_r4_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_r4";
				armorComponent = "ach_sl_r4";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_r4"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_r4"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_r4"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_r4"; };
				};
			};
			class era_r5_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_r5";
				armorComponent = "ach_sl_r5";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_r5"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_r5"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_r5"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_r5"; };
				};
			};
			class era_r6_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_r6";
				armorComponent = "ach_sl_r6";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_r6"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_r6"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_r6"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_r6"; };
				};
			};
			class era_r7_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_r7";
				armorComponent = "ach_sl_r7";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_r7"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_r7"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_r7"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_r7"; };
				};
			};
			class era_rf_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_rf";
				armorComponent = "ach_sl_rf";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_rf"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_rf"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_rf"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_rf"; };
				};
			};
			class era_nl_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_nl";
				armorComponent = "ach_sl_nl";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_nl"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_nl"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_nl"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_nl"; };
				};
			};
			class era_nc_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_nc";
				armorComponent = "ach_sl_nc";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_nc"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_nc"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_nc"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_nc"; };
				};
			};
			class era_nr_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_nr";
				armorComponent = "ach_sl_nr";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_nr"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_nr"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_nr"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_nr"; };
				};
			};
			class era_tla_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_tla";
				armorComponent = "ach_sl_tla";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_tla"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_tla"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_tla"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_tla"; };
				};
			};
			class era_tlb_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_tlb";
				armorComponent = "ach_sl_tlb";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_tlb"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_tlb"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_tlb"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_tlb"; };
				};
			};
			class era_tlc_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_tlc";
				armorComponent = "ach_sl_tlc";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_tlc"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_tlc"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_tlc"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_tlc"; };
				};
			};
			class era_tra_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_tra";
				armorComponent = "ach_sl_tra";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_tra"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_tra"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_tra"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_tra"; };
				};
			};
			class era_trb_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_trb";
				armorComponent = "ach_sl_trb";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_trb"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_trb"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_trb"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_trb"; };
				};
			};
			class era_trc_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_trc";
				armorComponent = "ach_sl_trc";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_trc"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_trc"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_trc"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_trc"; };
				};
			};
			class era_gl_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_gl";
				armorComponent = "ach_sl_gl";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_gl"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_gl"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_gl"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_gl"; };
				};
			};
			class era_gc_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_gc";
				armorComponent = "ach_sl_gc";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_gc"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_gc"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_gc"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_gc"; };
				};
			};
			class era_gr_hitpoint: era_l1_hitpoint
			{
				name = "ach_sl_gr";
				armorComponent = "ach_sl_gr";
				class DestructionEffects: DestructionEffects
				{
					class RHS_ERA_Flash: RHS_ERA_Flash { position = "fx_gr"; };
					class RHS_ERA_Sound: RHS_ERA_Sound { position = "fx_gr"; };
					class RHS_ERA_Smoke: RHS_ERA_Smoke { position = "fx_gr"; };
					class RHS_ERA_Shard: RHS_ERA_Shard { position = "fx_gr"; };
				};
			};
		};
		// ACE Vehicle Damage: эти зоны — ДЗ (простой массив, без ACE его никто не читает)
		ace_vehicle_damage_eraHitpoints[] =
		{
			"era_l1_hitpoint", "era_l2_hitpoint", "era_l3_hitpoint", "era_l4_hitpoint",
			"era_l5_hitpoint", "era_l6_hitpoint", "era_l7_hitpoint", "era_lf_hitpoint",
			"era_r1_hitpoint", "era_r2_hitpoint", "era_r3_hitpoint", "era_r4_hitpoint",
			"era_r5_hitpoint", "era_r6_hitpoint", "era_r7_hitpoint", "era_rf_hitpoint",
			"era_nl_hitpoint", "era_nc_hitpoint", "era_nr_hitpoint", "era_tla_hitpoint",
			"era_tlb_hitpoint", "era_tlc_hitpoint", "era_tra_hitpoint", "era_trb_hitpoint",
			"era_trc_hitpoint", "era_gl_hitpoint", "era_gc_hitpoint", "era_gr_hitpoint"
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
			class ach_sl_l1_source { source = "Hit"; hitpoint = "era_l1_hitpoint"; };
			class ach_sl_l2_source { source = "Hit"; hitpoint = "era_l2_hitpoint"; };
			class ach_sl_l3_source { source = "Hit"; hitpoint = "era_l3_hitpoint"; };
			class ach_sl_l4_source { source = "Hit"; hitpoint = "era_l4_hitpoint"; };
			class ach_sl_l5_source { source = "Hit"; hitpoint = "era_l5_hitpoint"; };
			class ach_sl_l6_source { source = "Hit"; hitpoint = "era_l6_hitpoint"; };
			class ach_sl_l7_source { source = "Hit"; hitpoint = "era_l7_hitpoint"; };
			class ach_sl_lf_source { source = "Hit"; hitpoint = "era_lf_hitpoint"; };
			class ach_sl_r1_source { source = "Hit"; hitpoint = "era_r1_hitpoint"; };
			class ach_sl_r2_source { source = "Hit"; hitpoint = "era_r2_hitpoint"; };
			class ach_sl_r3_source { source = "Hit"; hitpoint = "era_r3_hitpoint"; };
			class ach_sl_r4_source { source = "Hit"; hitpoint = "era_r4_hitpoint"; };
			class ach_sl_r5_source { source = "Hit"; hitpoint = "era_r5_hitpoint"; };
			class ach_sl_r6_source { source = "Hit"; hitpoint = "era_r6_hitpoint"; };
			class ach_sl_r7_source { source = "Hit"; hitpoint = "era_r7_hitpoint"; };
			class ach_sl_rf_source { source = "Hit"; hitpoint = "era_rf_hitpoint"; };
			class ach_sl_nl_source { source = "Hit"; hitpoint = "era_nl_hitpoint"; };
			class ach_sl_nc_source { source = "Hit"; hitpoint = "era_nc_hitpoint"; };
			class ach_sl_nr_source { source = "Hit"; hitpoint = "era_nr_hitpoint"; };
			class ach_sl_tla_source { source = "Hit"; hitpoint = "era_tla_hitpoint"; };
			class ach_sl_tlb_source { source = "Hit"; hitpoint = "era_tlb_hitpoint"; };
			class ach_sl_tlc_source { source = "Hit"; hitpoint = "era_tlc_hitpoint"; };
			class ach_sl_tra_source { source = "Hit"; hitpoint = "era_tra_hitpoint"; };
			class ach_sl_trb_source { source = "Hit"; hitpoint = "era_trb_hitpoint"; };
			class ach_sl_trc_source { source = "Hit"; hitpoint = "era_trc_hitpoint"; };
			class ach_sl_gl_source { source = "Hit"; hitpoint = "era_gl_hitpoint"; };
			class ach_sl_gc_source { source = "Hit"; hitpoint = "era_gc_hitpoint"; };
			class ach_sl_gr_source { source = "Hit"; hitpoint = "era_gr_hitpoint"; };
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
						// Камера оптики одна на башню. До 2026-12-17 — головка панорамы (ach_pano_view): она на 1,37 м правее оси ПКТМ,
						// очереди уходили левее перекрестия (тест в игре). Решение пользователя 2026-12-17: камера точно на оси ПКТМ —
						// дульный срез usti hlavne3 (кость ach_mod_gun, поворот obsturret, наклон obsgun). Вспышки у ПКТМ нет (selectionFireAnim пуст).
						// Точки ach_pano_view / ach_mod_view в конфиге не используются
						memoryPointGunnerOptics = "usti hlavne3";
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
