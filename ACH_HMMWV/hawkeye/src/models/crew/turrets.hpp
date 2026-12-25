// Перенесено в addons/ACH_HMMWV/config.cpp 2026-12-23, править там. Заготовка этапа 7: места расчёта в class Turrets машины Hawkeye. Только то, что относится к людям; оружие, прицел, сектор — этап 7.
// Командир в кабине — прежняя турель RHS CoDriverTurret (proxyIndex 1), водитель без изменений.
// У rhsusf_m1151_base список Turrets начат заново, MainTurret в нём нет: наводчик наследуется от NewTurret. Обёртка:
//   hideProxyInCombat = 0;                       // у самой машины: иначе ИИ в бою садится «внутрь»
//   class NewTurret; class CargoTurret;
//   class Turrets: Turrets { class CoDriverTurret: CoDriverTurret {}; <этот файл> };
// Пути турелей тогда: командир [0], наводчик [1], заряжающий [2] — для скрипта раскладывания.
class MainTurret: NewTurret
{
	gunnerName = "Наводчик";
	body = "MainTurret";
	gun = "MainGun";
	animationSourceBody = "MainTurret";
	animationSourceGun = "MainGun";
	animationSourceCamElev = "camElev";
	memoryPointGunnerOptics = "gunnerview";
	proxyType = "CPGunner";
	proxyIndex = 1;                                   // прокси gunner.001, кость crew_gunner
	primaryGunner = 1;
	isPersonTurret = 0;
	gunnerAction = "ACH_HMMWV_Hawkeye_Gunner";        // «снаружи»: стоит у прицела
	gunnerInAction = "ACH_HMMWV_Hawkeye_Seat";        // «внутри»: сидит на скамье
	animationSourceHatch = "hatchGunner";             // в model.cfg — пустая анимация hatch_stub_hatchgunner
	canHideGunner = 1;
	forceHideGunner = 0;                              // позу ведёт скрипт раскладывания: action ["TurnOut"/"TurnIn"]
	viewGunnerInExternal = 1;
	// ноги — на своей кости: прокси ездит от скамьи к площадке, точка на otocvez осталась бы у скамьи
	gunnerLeftLegAnimName = "crew_gunner";
	gunnerRightLegAnimName = "crew_gunner";
	// руки не ведутся: штурвалы неподвижны относительно наводчика, кисти уже на ободьях
	gunnerLeftHandAnimName = "";
	gunnerRightHandAnimName = "";
	memoryPointsGetInGunner = "pos_gunner";
	memoryPointsGetInGunnerDir = "pos_gunner_dir";
	gunnerCompartments = "Compartment2";
};
class LoaderTurret: CargoTurret
{
	gunnerName = "Заряжающий";
	proxyType = "CPCargo";
	proxyIndex = 2;                                   // прокси cargo01.002, кость crew_loader
	primaryGunner = 0;
	commanding = -1;
	isPersonTurret = 0;                               // личное оружие не достаётся
	personTurretAction = "";
	showAsCargo = 0;
	dontCreateAI = 0;
	gunnerAction = "ACH_HMMWV_Hawkeye_Loader";
	gunnerInAction = "ACH_HMMWV_Hawkeye_Seat";
	animationSourceHatch = "hatchLoader";
	canHideGunner = 1;
	forceHideGunner = 0;
	inGunnerMayFire = 0;
	outGunnerMayFire = 0;
	viewGunnerInExternal = 1;
	gunnerLeftLegAnimName = "crew_loader";
	gunnerRightLegAnimName = "crew_loader";
	memoryPointsGetInGunner = "pos_loader";
	memoryPointsGetInGunnerDir = "pos_loader_dir";
	gunnerCompartments = "Compartment2";
};
