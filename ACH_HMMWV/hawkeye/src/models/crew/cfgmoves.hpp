// Перенесено в addons/ACH_HMMWV/config.cpp 2026-12-23, править там. Заготовка этапа 7: позы наводчика и заряжающего Hawkeye. Перенести в addons/ACH_HMMWV/config.cpp, RTM — в addons/ACH_HMMWV/anim.
// В CfgPatches нужны rhsusf_c_hmmwv (сидячая поза и её смерть) и A3_Cargoposes_F (KIA_passenger_flatground).
// Поход: RHS HMWVW_Cargo без случайных вариантов V1…V5 (позы статичные). Бой: свои RTM. Смерть: готовые состояния RHS и ванили.
class CfgMovesBasic
{
	class ManActions
	{
		// и «внутри», и «снаружи» — сразу зацикленные состояния, клипов перехода нет
		ACH_HMMWV_Hawkeye_Seat = "ACH_HMMWV_Hawkeye_Seat";
		ACH_HMMWV_Hawkeye_Gunner = "ACH_HMMWV_Hawkeye_Gunner";
		ACH_HMMWV_Hawkeye_Loader = "ACH_HMMWV_Hawkeye_Loader";
	};
};
class CfgMovesMaleSdr: CfgMovesBasic
{
	class States
	{
		class Crew;
		// первый новый класс — неиспользуемый «якорь»; порядок блока не менять (вики 08)
		class ACH_HMMWV_Hawkeye_Anchor: Crew
		{
			file = "\ACH_HMMWV\anim\ACH_HMMWV_Hawkeye_Loader.rtm";
		};
		class ACH_HMMWV_Hawkeye_Seat: Crew
		{
			file = "\rhsusf\addons\rhsusf_hmmwv\anims\HMWVW_Cargo.rtm";
			looped = 1;
			interpolateTo[] = {"RHS_HMMWV_KIA_Cargo", 1, "ACH_HMMWV_Hawkeye_Gunner", 0.1, "ACH_HMMWV_Hawkeye_Loader", 0.1};
		};
		class ACH_HMMWV_Hawkeye_Gunner: Crew
		{
			file = "\ACH_HMMWV\anim\ACH_HMMWV_Hawkeye_Gunner.rtm";
			looped = 1;
			interpolateTo[] = {"KIA_passenger_flatground", 1, "ACH_HMMWV_Hawkeye_Seat", 0.1};
		};
		class ACH_HMMWV_Hawkeye_Loader: Crew
		{
			file = "\ACH_HMMWV\anim\ACH_HMMWV_Hawkeye_Loader.rtm";
			looped = 1;
			interpolateTo[] = {"KIA_passenger_flatground", 1, "ACH_HMMWV_Hawkeye_Seat", 0.1};
		};
	};
};
