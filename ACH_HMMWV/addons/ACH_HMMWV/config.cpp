// ACH_HMMWV: семейство HMMWV.
//   Avenger — зенитный, на корпусе RHS M1097A2: ../../avenger/STAGE7.md
//   Hawkeye — 105-мм гаубица на RHS M1152: ../../hawkeye/STAGE7.md
// Решения: ../../README.md

class CfgPatches
{
    class ACH_HMMWV
    {
        name = "ACH HMMWV";
        author = "ACH";
        units[] =
        {
            "ACH_HMMWV_Avenger_USArmy_WD",
            "ACH_HMMWV_Avenger_USArmy_D",
            "ACH_HMMWV_Avenger_USMC_WD",
            "ACH_HMMWV_Avenger_USMC_D",
            "ACH_HMMWV_Hawkeye_USArmy_WD",
            "ACH_HMMWV_Hawkeye_USArmy_D"
        };
        weapons[] = {"ACH_HMMWV_weap_Stinger", "ACH_HMMWV_weap_M3P", "ACH_HMMWV_Hawkeye_Howitzer"};
        requiredVersion = 2.0;
        requiredAddons[] =
        {
            "rhsusf_c_hmmwv",
            "rhsusf_c_weapons",
            "rhsusf_c_heavyweapons",
            "rhsusf_c_airweapons",
            "rhsusf_c_stryker",     // поза наводчика RHS_Stryker_M1126_Gunner_in
            "rhsusf_c_troops",
            "rhsusf_c_m11xx",       // Hawkeye: M1152
            "A3_Cargoposes_F",      // Hawkeye: поза смерти KIA_passenger_flatground
            "A3_Armor_F_Beta"       // прицел и панель зенитки (Optics_Gunner_AAA_01, RscOptics_APC_Tracked_01_gunner)
        };
    };
};

class CfgFunctions
{
    class ACH_HMMWV
    {
        class avenger
        {
            file = "\ACH_HMMWV\functions";
            class avFired {};
        };
        class hawkeye
        {
            file = "\ACH_HMMWV\functions";
            class hkWatch {};
            class hkFired {};
            class hkSit {};
        };
    };
};

class SensorTemplateIR;
class SensorTemplateVisual;
class SensorTemplateDataLink;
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
class Optics_Armored;
class Optics_Gunner_AAA_01: Optics_Armored
{
    class Wide;
    class Medium;
    class Narrow;
};

// Hawkeye: позы наводчика и заряжающего (этап 5). Поход — сидячая поза RHS, бой — свои RTM, смерть — готовые состояния RHS и ванили
class CfgMovesBasic
{
    class ManActions
    {
        // и «внутри», и «снаружи» ведут сразу в зацикленные позы, клипов перехода нет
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

// Hawkeye: снаряды RHS M119; свои подклассы ради калибра перевооружения ACE
class CfgAmmo
{
    class rhs_ammo_m1_he;
    class rhs_ammo_m60a2_smoke;
    class rhs_ammo_m314_ilum;
    class ACH_HMMWV_Hawkeye_Sh_105mm_HE: rhs_ammo_m1_he
    {
        ace_rearm_caliber = 105;
    };
    class ACH_HMMWV_Hawkeye_Sh_105mm_Smoke: rhs_ammo_m60a2_smoke
    {
        ace_rearm_caliber = 105;
    };
    class ACH_HMMWV_Hawkeye_Sh_105mm_Illum: rhs_ammo_m314_ilum
    {
        ace_rearm_caliber = 105;
        // у RHS не задано, и снаряд наследует -0.0005 из корня CfgAmmo; артиллерийский компьютер считает без воздуха
        airFriction = 0;
    };
};

class CfgWeapons
{
    class HMG_M2;
    class RHS_M2: HMG_M2
    {
        class manual;
        class close;
        class short;
        class medium;
        class far;
        class GunParticles
        {
            class effect2;
            class effect3;
        };
    };
    class rhs_weap_stinger_Launcher;

    // 12,7-мм M3P: M2 с темпом авиационного M3, гильзы — по точкам нашей модели
    class ACH_HMMWV_weap_M3P: RHS_M2
    {
        author = "ACH";
        displayName = "M3P 12.7mm";
        ballisticsComputer = "2 + 4 + 16";
        FCSMaxLeadSpeed = 300;
        reloadTime = 0.0545;
        class manual: manual { reloadTime = 0.0545; };
        class close: close { reloadTime = 0.0545; };
        class short: short { reloadTime = 0.0545; };
        class medium: medium { reloadTime = 0.0545; };
        class far: far { reloadTime = 0.0545; };
        class GunParticles: GunParticles
        {
            class effect2: effect2
            {
                positionname = "shell_eject_pos";
                directionname = "shell_eject_dir";
            };
            class effect3: effect3
            {
                positionname = "shell_eject_pos";
                directionname = "shell_eject_dir";
            };
        };
    };

    // Stinger техники RHS; свой только магазин на 8 ракет. Боеприпас — rhs_ammo_fim92_missile без своего подкласса
    class ACH_HMMWV_weap_Stinger: rhs_weap_stinger_Launcher
    {
        author = "ACH";
        magazines[] = {"ACH_HMMWV_mag_8Rnd_stinger"};
    };

    // Hawkeye: орудие RHS M119. У RHS три заряда (0.19 / 0.30 / 0.48) при возвышении до 80°; здесь предел 72°, и между ними
    // остались бы дыры 2,4-3,5 и 6,0-9,1 км, поэтому добавлены промежуточные 0.24 и 0.38 и ближний 0.15.
    // Навесной огонь без дыр 0,89-15,4 км. Режимы AI* — для ИИ, дальности по навесной траектории 45-72°
    class CannonCore;
    class mortar_155mm_AMOS: CannonCore
    {
        class Single1;
        class Burst1;
    };
    class RHS_weap_M119: mortar_155mm_AMOS {};
    class ACH_HMMWV_Hawkeye_Howitzer: RHS_weap_M119
    {
        author = "ACH";
        displayName = "M20 105 мм";
        magazines[] =
        {
            "ACH_HMMWV_Hawkeye_10Rnd_105mm_HE",
            "ACH_HMMWV_Hawkeye_2Rnd_105mm_Smoke",
            "ACH_HMMWV_Hawkeye_2Rnd_105mm_Illum"
        };
        reloadTime = 8;
        magazineReloadTime = 8;
        minRange = 890;
        midRange = 6000;
        maxRange = 15000;
        modes[] =
        {
            "Charge1", "Charge2", "Charge3", "Charge4", "Charge5", "Charge6",
            "AI1", "AI2", "AI3", "AI4", "AI5", "AI6"
        };
        class Charge1: Single1
        {
            displayName = "Заряд 1";
            reloadTime = 8;
            artilleryCharge = 0.15;
        };
        class Charge2: Charge1
        {
            displayName = "Заряд 2";
            artilleryCharge = 0.19;
        };
        class Charge3: Charge1
        {
            displayName = "Заряд 3";
            artilleryCharge = 0.24;
        };
        class Charge4: Charge1
        {
            displayName = "Заряд 4";
            artilleryCharge = 0.3;
        };
        class Charge5: Charge1
        {
            displayName = "Заряд 5";
            artilleryCharge = 0.38;
        };
        class Charge6: Charge1
        {
            displayName = "Заряд 6";
            artilleryCharge = 0.48;
        };
        class AI1: Burst1
        {
            displayName = "Заряд 1";
            reloadTime = 8;
            minRangeProbab = 0.5;
            midRangeProbab = 0.7;
            maxRangeProbab = 0.5;
            artilleryCharge = 0.15;
            minRange = 910;
            midRange = 1190;
            maxRange = 1480;
        };
        class AI2: AI1
        {
            displayName = "Заряд 2";
            artilleryCharge = 0.19;
            minRange = 1450;
            midRange = 1910;
            maxRange = 2370;
        };
        class AI3: AI1
        {
            displayName = "Заряд 3";
            artilleryCharge = 0.24;
            minRange = 2320;
            midRange = 3050;
            maxRange = 3790;
        };
        class AI4: AI1
        {
            displayName = "Заряд 4";
            artilleryCharge = 0.3;
            minRange = 3620;
            midRange = 4770;
            maxRange = 5930;
        };
        class AI5: AI1
        {
            displayName = "Заряд 5";
            artilleryCharge = 0.38;
            minRange = 5800;
            midRange = 7650;
            maxRange = 9510;
        };
        class AI6: AI1
        {
            displayName = "Заряд 6";
            artilleryCharge = 0.48;
            minRange = 9250;
            midRange = 12210;
            maxRange = 15180;
        };
    };
};

class CfgMagazines
{
    class rhs_mag_4Rnd_stinger;
    class ACH_HMMWV_mag_8Rnd_stinger: rhs_mag_4Rnd_stinger
    {
        author = "ACH";
        count = 8;
    };

    // Hawkeye: 14 выстрелов — столько стоит на стойках модели. initSpeed 810 наследуется, скорость даёт заряд.
    // ace_artillerytables_airFriction = 0: таблицы ACE совпадают с артиллерийским компьютером при любых настройках
    class RHS_mag_m1_he_12;
    class ACH_HMMWV_Hawkeye_10Rnd_105mm_HE: RHS_mag_m1_he_12
    {
        author = "ACH";
        displayName = "105 мм M1 ОФ";
        displayNameShort = "ОФ";
        displayNameMFDFormat = "HE";
        descriptionShort = "105-мм осколочно-фугасный снаряд M1";
        ammo = "ACH_HMMWV_Hawkeye_Sh_105mm_HE";
        count = 10;
        muzzleImpulseFactor[] = {0, 0};     // машина стоит на опорах
        ace_artillerytables_airFriction = 0;
    };
    class ACH_HMMWV_Hawkeye_2Rnd_105mm_Smoke: ACH_HMMWV_Hawkeye_10Rnd_105mm_HE
    {
        displayName = "105 мм M60A2 дымовой";
        displayNameShort = "Дым";
        displayNameMFDFormat = "SMOKE";
        descriptionShort = "105-мм дымовой снаряд M60A2";
        ammo = "ACH_HMMWV_Hawkeye_Sh_105mm_Smoke";
        count = 2;
    };
    class ACH_HMMWV_Hawkeye_2Rnd_105mm_Illum: ACH_HMMWV_Hawkeye_10Rnd_105mm_HE
    {
        displayName = "105 мм M314 осветительный";
        displayNameShort = "Свет";
        displayNameMFDFormat = "ILLUM";
        descriptionShort = "105-мм осветительный снаряд M314";
        ammo = "ACH_HMMWV_Hawkeye_Sh_105mm_Illum";
        count = 2;
    };
};

class CfgVehicles
{
    class LandVehicle;
    class Car: LandVehicle
    {
        class NewTurret;
        class CargoTurret;
    };
    class Car_F: Car {};
    class MRAP_01_base_F: Car_F
    {
        class Components;
        class EventHandlers;
    };
    class rhsusf_hmmwe_base: MRAP_01_base_F
    {
        class Components: Components {};
        class EventHandlers: EventHandlers {};
    };
    class rhsusf_m998_w_2dr: rhsusf_hmmwe_base
    {
        class AnimationSources;
    };

    // Hawkeye: база RHS M1152
    class rhsusf_m1151_base: MRAP_01_base_F
    {
        class HitPoints;
        class EventHandlers: EventHandlers {};
        class Turrets
        {
            class CoDriverTurret;
        };
        class AnimationSources
        {
            class Antennas_Hide;
            class hide_spare;
            class dwf_kit_Hide;
        };
        class UserActions
        {
            class trunk_open;
            class trunk_close;
        };
    };
    class rhsusf_m1152_base: rhsusf_m1151_base
    {
        class AnimationSources: AnimationSources
        {
            class m1152_Hide;
            class m1152_tent_Hide;
        };
    };

    class ACH_HMMWV_Avenger_Base: rhsusf_m998_w_2dr
    {
        scope = 0;
        scopeCurator = 0;
        author = "ACH";
        displayName = "M1097A2 Avenger";
        model = "\ACH_HMMWV\ACH_HMMWV_Avenger.p3d";
        editorSubcategory = "rhs_EdSubcat_aa";
        // картинки временно от RHS M1097A2 (picture и icon наследуются)
        editorPreview = "rhsusf\addons\rhsusf_editorPreviews\data\rhsusf_m998_w_2dr.paa";

        hiddenSelections[] =
        {
            "exterior", "interior", "A2", "wheels", "mainbody", "hood gratting", "interior_wood", "2drcargocomplete",
            "camo1",
            "camo_av",          // башня; перед номерами частей: скрипт номеров RHS ищет выделение по имени
            "unitdecals_1", "unitdecals_2", "ind_wait", "ind_brake", "ind_highbeam"
        };

        // экипаж: водитель, командир (стрелок из окна, как правое место M1097A2) и наводчик в башне
        transportSoldier = 0;
        cargoProxyIndexes[] = {};
        getInProxyOrder[] = {1};
        typicalCargo[] = {};

        // сенсоры: ИК и визуальный по стволу, приём целей по Data Link; своей РЛС нет
        radarType = 2;          // иначе ИИ не пользуется сенсорами
        reportRemoteTargets = 1;
        receiveRemoteTargets = 1;
        gunnerCanSee = 31;
        threat[] = {0.4, 0.2, 1};

        // ACE: при пуске вверх струя двигателя уходит в землю и «отражается» в наводчика (ace_overpressure,
        // до 0,4 урона за пуск) — отражение для машины выключено; пехоту позади пуска струя по-прежнему задевает
        ace_overpressure_noReflection = 1;

        // направление ракет и захвата у колёсной техники берётся отсюда (без этих точек захват только у горизонта)
        memoryPointMissile[] = {"stinger_1_dir", "usti hlavne"};
        memoryPointMissileDir[] = {"stinger_1", "konec hlavne"};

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
                            minRange = 500;
                            maxRange = 6500;
                            objectDistanceLimitCoef = -1;
                            viewDistanceLimitCoef = 1;
                        };
                        class GroundTarget
                        {
                            minRange = 500;
                            maxRange = 4000;
                            objectDistanceLimitCoef = 1;
                            viewDistanceLimitCoef = 1;
                        };
                        angleRangeHorizontal = 50;
                        angleRangeVertical = 35;
                        animDirection = "mainGun";
                    };
                    class VisualSensorComponent: SensorTemplateVisual
                    {
                        class AirTarget
                        {
                            minRange = 500;
                            maxRange = 5000;
                            objectDistanceLimitCoef = -1;
                            viewDistanceLimitCoef = 1;
                        };
                        class GroundTarget
                        {
                            minRange = 500;
                            maxRange = 3500;
                            objectDistanceLimitCoef = 1;
                            viewDistanceLimitCoef = 1;
                        };
                        angleRangeHorizontal = 50;
                        angleRangeVertical = 35;
                        animDirection = "mainGun";
                    };
                    class DataLinkSensorComponent: SensorTemplateDataLink {};
                };
            };
        };

        class EventHandlers: EventHandlers
        {
            class ACH_HMMWV_Avenger
            {
                fired = "_this call ACH_HMMWV_fnc_avFired";
            };
        };

        class Turrets
        {
            class MainTurret: NewTurret
            {
                gunnerName = "Gunner";
                proxyType = "CPGunner";
                proxyIndex = 1;
                primaryGunner = 1;
                body = "mainTurret";
                gun = "mainGun";
                animationSourceBody = "mainTurret";
                animationSourceGun = "mainGun";

                minElev = -10;
                maxElev = 70;
                initElev = 0;
                minTurn = -360;
                maxTurn = 360;
                initTurn = 0;
                maxHorizontalRotSpeed = 0.9;
                maxVerticalRotSpeed = 0.8;
                stabilizedInAxes = 3;
                startEngine = 0;                        // приводы башни от аккумуляторов: крутится и с заглушенным двигателем
                soundServo[] = {"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_gunner", 0.31622776, 1, 30};
                soundServoVertical[] = {"A3\Sounds_F\vehicles\armor\APC\noises\servo_APC_gunner_vertical", 0.31622776, 1, 30};

                weapons[] = {"ACH_HMMWV_weap_Stinger", "ACH_HMMWV_weap_M3P"};
                magazines[] =
                {
                    "ACH_HMMWV_mag_8Rnd_stinger",
                    "ACH_HMMWV_mag_8Rnd_stinger",
                    "rhs_mag_200rnd_127x99_mag_Tracer_Red",
                    "rhs_mag_200rnd_127x99_mag_Tracer_Red",
                    "rhs_mag_200rnd_127x99_mag_Tracer_Red"
                };

                // точки модели
                memoryPointGun = "machinegun";
                gunBeg = "usti hlavne";
                gunEnd = "konec hlavne";
                selectionFireAnim = "zasleh";
                missileBeg = "stinger_1_dir";
                missileEnd = "stinger_1";
                memoryPointGunnerOptics = "gunnerview";
                memoryPointGunnerOutOptics = "gunnerview";
                memoryPointsGetInGunner = "pos_gunner";
                memoryPointsGetInGunnerDir = "pos_gunner_dir";

                // наводчик сидит в закрытой кабине башни
                gunnerAction = "RHS_Stryker_M1126_Gunner_in";
                gunnerInAction = "RHS_Stryker_M1126_Gunner_in";
                gunnerGetInAction = "GetInHigh";
                gunnerGetOutAction = "GetOutHigh";
                gunnerLeftHandAnimName = "";
                gunnerRightHandAnimName = "";
                gunnerLeftLegAnimName = "otocvez";
                gunnerRightLegAnimName = "otocvez";
                gunnerCompartments = "Compartment3";
                gunnerDoor = "";
                canHideGunner = 0;
                forceHideGunner = 0;
                viewGunnerInExternal = 1;
                inGunnerMayFire = 1;
                outGunnerMayFire = 1;                   // без люка стрелок для движка всегда «снаружи»: при 0 башня не поворачивается
                ejectDeadGunner = 0;
                castGunnerShadow = 1;
                gunnerForceOptics = 0;
                LODTurnedIn = 1000;
                LODTurnedOut = 1000;
                LODOpticsIn = 0;
                turretInfoType = "RscOptics_APC_Tracked_01_gunner";
                discreteDistance[] = {100, 200, 300, 400, 600, 800, 1000, 1200, 1500};
                discreteDistanceInitIndex = 2;

                class OpticsIn: Optics_Gunner_AAA_01
                {
                    class Wide: Wide {};
                    class Medium: Medium {};
                    class Narrow: Narrow {};
                };
                class HitPoints
                {
                    class HitTurret
                    {
                        armor = 0.8;
                        material = -1;
                        armorComponent = "vez";
                        name = "vez";
                        visual = "-";
                        passThrough = 0;
                        minimalHit = 0.1;
                        explosionShielding = 0.2;
                        radius = 0.25;
                        isTurret = 1;
                    };
                    class HitGun
                    {
                        armor = 0.6;
                        material = -1;
                        armorComponent = "zbran";
                        name = "zbran";
                        visual = "-";
                        passThrough = 0;
                        minimalHit = 0.1;
                        explosionShielding = 0.4;
                        radius = 0.2;
                        isGun = 1;
                    };
                };
                class Components
                {
                    class VehicleSystemsDisplayManagerComponentLeft: VehicleSystemsTemplateLeftGunner
                    {
                        class Components: components
                        {
                            class SensorDisplay
                            {
                                componentType = "SensorsDisplayComponent";
                                range[] = {16000, 8000, 4000, 2000};
                                resource = "RscCustomInfoSensors";
                            };
                        };
                    };
                    class VehicleSystemsDisplayManagerComponentRight: VehicleSystemsTemplateRightGunner
                    {
                        defaultDisplay = "SensorDisplay";
                        class Components: components
                        {
                            class SensorDisplay
                            {
                                componentType = "SensorsDisplayComponent";
                                range[] = {16000, 8000, 4000, 2000};
                                resource = "RscCustomInfoSensors";
                            };
                        };
                    };
                };
            };

            // числа — как у правого переднего места RHS M1097A2 (CargoTurret_03)
            class CargoTurret_03: CargoTurret
            {
                gunnerName = "Commander";
                proxyIndex = 1;
                dontCreateAI = 0;
                isPersonTurret = 1;
                gunnerAction = "passenger_inside_2";
                gunnerGetInAction = "GetInLow";
                gunnerGetOutAction = "GetOutLow";
                memoryPointsGetInGunner = "pos_cargo_RF";
                memoryPointsGetInGunnerDir = "pos_cargo_RF_dir";
                gunnerCompartments = "Compartment1";
                maxElev = 55;
                minElev = -45;
                maxTurn = -34;
                minTurn = -95;
                selectionFireAnim = "";
                class Hitpoints {};
            };
        };

        class AnimationSources: AnimationSources
        {
            class muzzle_rot_mg
            {
                source = "ammorandom";
                weapon = "ACH_HMMWV_weap_M3P";
            };
            // число ракет в магазине: по нему model.cfg скрывает пустые трубы
            class av_stinger_ammo
            {
                source = "ammo";
                weapon = "ACH_HMMWV_weap_Stinger";
            };
        };

        // список RHS M1097A2 и свои тройки башни
        class Damage
        {
            tex[] = {};
            mat[] =
            {
                "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_4drcargo.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m1025.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m1025_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_chassis.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_chassis.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_full_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_tire.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_tire_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_tire_full_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_windows.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_windows_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_windows_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_tarpwindows.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_tarpwindows_half_d.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\m998_tarpwindows_half_d.rvmat",
                "a3\data_f\default.rvmat",
                "a3\data_f\default.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\rhs_destr_hmmwv.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_damage.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_destruct.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_glass.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_glass_damage.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_glass_destruct.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_window.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_window_damage.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_av_window_damage.rvmat"
            };
        };

        // в окрасках только корпус и башня: номера частей (выделения 10 и 11) переключение не стирает
        class textureSources
        {
            class standard
            {
                displayName = "Woodland";
                author = "ACH";
                textures[] =
                {
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_w_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_w_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_WD_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_b_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\gratting_w_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_wood_w_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_w_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_av_wdl_co.paa"
                };
                factions[] = {"rhs_faction_usarmy_wd", "rhs_faction_usmc_wd"};
            };
            class Desert
            {
                displayName = "Desert";
                author = "ACH";
                textures[] =
                {
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_D_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\gratting_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_wood_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_d_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_av_des_co.paa"
                };
                factions[] = {"rhs_faction_usarmy_d", "rhs_faction_usmc_d"};
            };
        };
    };

    class ACH_HMMWV_Avenger_USArmy_WD: ACH_HMMWV_Avenger_Base
    {
        scope = 2;
        scopeCurator = 2;
        faction = "rhs_faction_usarmy_wd";
        crew = "rhsusf_army_ucp_crewman";
        typicalCargo[] = {"rhsusf_army_ucp_crewman"};
        hiddenSelectionsTextures[] =
        {
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_WD_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_b_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\gratting_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_wood_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_av_wdl_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\unitdecals\101stab_502reg_2ndbn_a12_w_co.paa",
            ""
        };
    };

    class ACH_HMMWV_Avenger_USArmy_D: ACH_HMMWV_Avenger_USArmy_WD
    {
        faction = "rhs_faction_usarmy_d";
        crew = "rhsusf_army_ocp_crewman";
        typicalCargo[] = {"rhsusf_army_ocp_crewman"};
        editorPreview = "rhsusf\addons\rhsusf_editorPreviews\data\rhsusf_m998_d_2dr.paa";
        hiddenSelectionsTextures[] =
        {
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_D_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\gratting_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_wood_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_d_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_av_des_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\unitdecals\101stab_502reg_2ndbn_a12_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\unitdecals\a12^_co.paa"
        };
    };

    class ACH_HMMWV_Avenger_USMC_WD: ACH_HMMWV_Avenger_USArmy_WD
    {
        faction = "rhs_faction_usmc_wd";
        crew = "rhsusf_usmc_marpat_wd_crewman";
        typicalCargo[] = {"rhsusf_usmc_marpat_wd_crewman"};
        hiddenSelectionsTextures[] =
        {
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_WD_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_b_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\gratting_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_wood_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_av_wdl_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\unitdecals\usmc_210321_ca.paa",
            ""
        };
    };

    class ACH_HMMWV_Avenger_USMC_D: ACH_HMMWV_Avenger_USArmy_D
    {
        faction = "rhs_faction_usmc_d";
        crew = "rhsusf_usmc_marpat_d_crewman";
        typicalCargo[] = {"rhsusf_usmc_marpat_d_crewman"};
        hiddenSelectionsTextures[] =
        {
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_D_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\wheel_wranglermt_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_mainbody_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\gratting_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_interior_wood_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_d_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_av_des_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\unitdecals\usmc_210321_ca.paa",
            ""
        };
    };

    // Hawkeye: M20 (RHS M119) на M1152. Источник ach_deploy: 0 — поход, 1 — орудие на опорах, расчёт стоит у прицела.
    // Замки, позы и пределы наведения ведёт functions/fn_hkWatch.sqf; числа пределов там повторяют эти
    class ACH_HMMWV_Hawkeye_Base: rhsusf_m1152_base
    {
        scope = 0;
        scopeCurator = 0;
        author = "ACH";
        displayName = "M1152 Hawkeye (105 мм)";
        model = "\ACH_HMMWV\ACH_HMMWV_Hawkeye.p3d";
        vehicleClass = "rhs_vehclass_artillery";
        editorSubcategory = "rhs_EdSubcat_artillery";
        cost = 600000;
        threat[] = {1, 0.7, 0.3};

        class Library
        {
            libTextDesc = "Hawkeye: 105-мм гаубица M20 с мягкой отдачей на шасси M1152. Стреляет с опор: домкраты, сошники и площадка расчёта раскладываются за 12 секунд. Расчёт 4 человека, 14 выстрелов.";
        };

        // артиллерийский компьютер игры и таблицы ACE (у наводчика ровно одно орудие, иначе ACE пропускает машину)
        artilleryScanner = 1;
        availableForSupportTypes[] = {"Artillery"};
        ace_artillerytables_showRangetable = 1;
        ace_artillerytables_showGunLaying = 1;
        ace_artillerytables_applyCorrections = 1;

        // позы расчёта ведёт скрипт: при 1 ИИ в бою садился бы «внутрь» (вики 07)
        hideProxyInCombat = 0;
        canHideDriver = 1;

        // десанта нет: кузов занят орудием; справа в кабине — командир (турель RHS)
        transportSoldier = 0;
        cargoAction[] = {};
        cargoDoors[] = {};
        cargoProxyIndexes[] = {};
        getInProxyOrder[] = {1, 2};
        memoryPointsGetInCargo[] = {};
        memoryPointsGetInCargoDir[] = {};

        // 8 выделений RHS M1152, свои окраски, последним — экран BFT (его текстуру ставит скрипт RHS по имени выделения)
        hiddenSelections[] =
        {
            "camo", "camo1", "camo2", "camo3", "camo4", "camo5", "camo6", "camo11",
            "camo_hk", "camo_hk_gun", "camo_hk_ammo",
            "BFT_screen"
        };
        class textureSources
        {
            class rhs_woodland
            {
                displayName = "Woodland";
                author = "ACH";
                textures[] =
                {
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Ext_wd_CO.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Tire_wd_CO.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Int_wd_CO.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Acc_wd_CO.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_w_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_co.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1152M1165_wd_CO.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_w_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_hk_wdl_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_hk_m119_wdl_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_hk_ammo_wdl_co.paa"
                };
                factions[] = {};
                decals[] = {11};
            };
            class rhs_desert
            {
                displayName = "Desert";
                author = "ACH";
                textures[] =
                {
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Ext_d_CO.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Tire_d_CO.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Int_CO.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Acc_d_CO.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_d_co.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_d_co.paa",
                    "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1152M1165_d_CO.paa",
                    "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_d_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_hk_des_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_hk_m119_des_co.paa",
                    "ACH_HMMWV\data\ach_hmmwv_hk_ammo_des_co.paa"
                };
                factions[] = {};
                decals[] = {11};
            };
        };

        class AnimationSources: AnimationSources
        {
            class ach_deploy
            {
                author = "ACH";
                displayName = "Орудие на опорах";
                source = "user";
                animPeriod = 12;
                initPhase = 0;
            };
            // где наводчик и заряжающий: 0 — на скамье, 1 — на площадке; ставит fn_hkWatch
            class ach_crew_gunner
            {
                source = "user";
                animPeriod = 0.001;
                initPhase = 0;
            };
            class ach_crew_loader: ach_crew_gunner {};
            class recoil_source
            {
                source = "reload";
                weapon = "ACH_HMMWV_Hawkeye_Howitzer";
            };
            class muzzle_hide_arty: recoil_source {};
            // hatchGunner / hatchLoader здесь не объявлять: источник люка турели движок берёт из model.cfg (вики 07)

            // узлов нет в модели: пустое имя убирает их из гаража
            class Antennas_Hide: Antennas_Hide { displayName = ""; };
            class hide_spare: hide_spare { displayName = ""; };
            class dwf_kit_Hide: dwf_kit_Hide { displayName = ""; };
            class m1152_Hide: m1152_Hide { displayName = ""; };
            class m1152_tent_Hide: m1152_tent_Hide { displayName = ""; };
        };

        // «в машине» — игрок или бот под его управлением из Zeus (как у M1129)
        class UserActions: UserActions
        {
            class ACH_HMMWV_Hawkeye_Deploy
            {
                displayName = "Разложить орудие";
                position = "pos driver";
                radius = 12;
                priority = 2;
                showWindow = 0;
                onlyForplayer = 1;
                condition = "alive this && {(call {private _u = missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', objNull]; [_u, player] select (isNull _u)}) in this} && {!(this getVariable ['ACH_HMMWV_Hawkeye_deployed', (this animationSourcePhase 'ach_deploy') > 0.5])} && {abs (speed this) < 1} && {isTouchingGround this} && {isNull (isVehicleCargo this)}";
                statement = "this setVariable ['ACH_HMMWV_Hawkeye_deployed', true, true]";
            };
            class ACH_HMMWV_Hawkeye_Stow: ACH_HMMWV_Hawkeye_Deploy
            {
                displayName = "Сложить орудие";
                // водителю складывать нельзя; остальным — только если орудию есть кому вернуться (пустую турель движок
                // не поворачивает) или оно уже по носу
                condition = "alive this && {private _u = missionNamespace getVariable ['bis_fnc_moduleRemoteControl_unit', objNull]; if (isNull _u) then {_u = player}; _u in this && {_u != driver this}} && {this getVariable ['ACH_HMMWV_Hawkeye_deployed', (this animationSourcePhase 'ach_deploy') > 0.5]}";
                statement = "private _g = this turretUnit [1]; if ((alive _g && {lifeState _g != 'INCAPACITATED'}) || {abs deg (this animationSourcePhase 'mainTurret') < 0.6 && {abs deg (this animationSourcePhase 'mainGun') < 0.6}}) then {this setVariable ['ACH_HMMWV_Hawkeye_deployed', false, true]; hint 'Орудие возвращается по носу, затем уйдут опоры'} else {hint 'Орудие не по носу, а наводчика нет: сложите его с места наводчика'}";
            };
            // вместо штатных «забраться внутрь / высунуться»: у этой машины «высунуться» движок не выполняет
            class ACH_HMMWV_Hawkeye_Sit: ACH_HMMWV_Hawkeye_Deploy
            {
                displayName = "Сесть в кузов";
                priority = 1.5;
                condition = "[this, true] call ACH_HMMWV_fnc_hkSit";
                statement = "[this, true, true] call ACH_HMMWV_fnc_hkSit";
            };
            class ACH_HMMWV_Hawkeye_Stand: ACH_HMMWV_Hawkeye_Sit
            {
                displayName = "Встать к орудию";
                condition = "[this, false] call ACH_HMMWV_fnc_hkSit";
                statement = "[this, false, true] call ACH_HMMWV_fnc_hkSit";
            };
            // багажника M1151 у машины нет
            class trunk_open: trunk_open { condition = "false"; };
            class trunk_close: trunk_close { condition = "false"; };
        };

        class EventHandlers: EventHandlers
        {
            class ACH_HMMWV_Hawkeye
            {
                init = "_this spawn ACH_HMMWV_fnc_hkWatch";
                fired = "_this call ACH_HMMWV_fnc_hkFired";
            };
        };

        // грузов и прицепа нет: в кузове орудие, на корме опоры
        class VehicleTransport
        {
            class Cargo
            {
                parachuteClass = "B_Parachute_02_F";
                parachuteHeightLimit = 5;
                canBeTransported = 1;
                dimensions[] = {"BBox_1_1_pos", "BBox_1_2_pos"};
            };
        };
        class RHS_TowingSystem {};

        class HitPoints: HitPoints
        {
            // стойки с выстрелами: урон целиком идёт машине
            class HitAmmo
            {
                armor = -60;
                material = -1;
                name = "munice";
                armorComponent = "munice";
                visual = "-";
                passThrough = 1;
                minimalHit = -0.2;
                explosionShielding = 0.5;
                radius = 0.2;
            };
        };

        // тройки RHS M1152 для материалов нашей модели и свои
        class Damage
        {
            tex[] = {};
            mat[] =
            {
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Ext.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Ext_dam.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_m11xx_destruction.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Int.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Int.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_m11xx_destruction.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Tire.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Tire_dam.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_m11xx_destruction.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Acc.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Acc_dam.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_m11xx_destruction.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1152M1165.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1152M1165_dam.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_m11xx_destruction.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts.rvmat",
                "rhsusf\addons\rhsusf_hmmwv\textures\A2_parts_half_d.rvmat",
                "rhsusf\addons\rhsusf_m11xx\data\rhsusf_m11xx_destruction.rvmat",
                "rhsusf\addons\rhsusf_matv\data\rhsusf_matv_kamaz_glass.rvmat",
                "a3\data_f\glass_veh_armored_damage.rvmat",
                "a3\data_f\glass_veh_armored_damage.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_damage.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_destruct.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_m119.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_m119_damage.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_m119_destruct.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_ammo.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_ammo_damage.rvmat",
                "ACH_HMMWV\data\ach_hmmwv_hk_ammo_destruct.rvmat"
            };
        };

        // [0] командир в кабине, [1] наводчик, [2] заряжающий: эти номера использует fn_hkWatch
        class Turrets: Turrets
        {
            class CoDriverTurret: CoDriverTurret
            {
                gunnerName = "Командир";
                dontCreateAI = 0;
                primaryGunner = 0;
            };
            class MainTurret: NewTurret
            {
                gunnerName = "Наводчик";
                body = "MainTurret";
                gun = "MainGun";
                animationSourceBody = "MainTurret";
                animationSourceGun = "MainGun";
                animationSourceCamElev = "camElev";
                proxyType = "CPGunner";
                proxyIndex = 1;                                 // прокси gunner.001, кость crew_gunner
                primaryGunner = 1;
                commanding = 1;
                isPersonTurret = 0;
                hideWeaponsGunner = 1;

                weapons[] = {"ACH_HMMWV_Hawkeye_Howitzer"};     // второе оружие не добавлять: ACE не покажет таблицу
                magazines[] =
                {
                    "ACH_HMMWV_Hawkeye_10Rnd_105mm_HE",
                    "ACH_HMMWV_Hawkeye_2Rnd_105mm_Smoke",
                    "ACH_HMMWV_Hawkeye_2Rnd_105mm_Illum"
                };
                gunBeg = "usti hlavne";
                gunEnd = "konec hlavne";
                memoryPointGun = "usti hlavne";
                selectionFireAnim = "";

                // пределы модели; над кабиной fn_hkWatch держит не ниже +1° (ствол и голова командира)
                minElev = -5;
                maxElev = 72;
                initElev = 0;
                minTurn = -45;
                maxTurn = 45;
                initTurn = 0;
                maxHorizontalRotSpeed = 0.5;
                maxVerticalRotSpeed = 0.35;
                elevationMode = 1;                              // ствол - PgUp / PgDn из любого вида, как у ванильного миномёта; при 3 вне прицела не поднимался
                initCamElev = 0;
                minCamElev = -35;
                maxCamElev = 35;
                stabilizedInAxes = 0;
                startEngine = 0;                                // наводка ручная; на опорах двигатель заглушен

                // прицел RHS M119
                memoryPointGunnerOptics = "gunnerview";
                memoryPointGunnerOutOptics = "gunnerview";
                gunnerOpticsModel = "\rhsusf\addons\rhsusf_heavyweapons\M119_Howitzer\optika_M119";
                gunnerOutOpticsModel = "\rhsusf\addons\rhsusf_heavyweapons\M119_Howitzer\optika_M119";
                gunnerForceOptics = 0;
                turretInfoType = "RscWeaponRangeArtilleryAuto";
                discreteDistance[] = {};
                discreteDistanceInitIndex = 0;

                // «снаружи» — стоит у прицела, «внутри» — сидит на скамье; какая нужна, решает fn_hkWatch
                gunnerAction = "ACH_HMMWV_Hawkeye_Gunner";
                gunnerInAction = "ACH_HMMWV_Hawkeye_Seat";
                animationSourceHatch = "hatchGunner";           // пустая анимация hatch_stub_hatchgunner в model.cfg
                canHideGunner = 0;                              // люка нет: сесть и встать — действия fn_hkSit
                forceHideGunner = 0;
                // огонь разрешён в обеих позах (у ИИ движок не ставит «высунут»); запрет в походе — fn_hkWatch и fn_hkFired
                inGunnerMayFire = 1;
                outGunnerMayFire = 1;
                viewGunnerInExternal = 1;
                castGunnerShadow = 1;
                ejectDeadGunner = 0;
                LODTurnedIn = 1000;
                LODTurnedOut = 1000;
                LODOpticsIn = 0;
                LODOpticsOut = 0;
                // ноги — на своей кости: прокси ездит от скамьи к площадке. Руки не ведутся: кисти уже на штурвалах
                gunnerLeftLegAnimName = "crew_gunner";
                gunnerRightLegAnimName = "crew_gunner";
                gunnerLeftHandAnimName = "";
                gunnerRightHandAnimName = "";
                memoryPointsGetInGunner = "pos_gunner";
                memoryPointsGetInGunnerDir = "pos_gunner_dir";
                gunnerGetInAction = "GetInHigh";
                gunnerGetOutAction = "GetOutHigh";
                gunnerDoor = "";
                gunnerCompartments = "Compartment2";

                class ViewOptics
                {
                    initAngleX = 0;
                    minAngleX = -30;
                    maxAngleX = 30;
                    initAngleY = 0;
                    minAngleY = -100;
                    maxAngleY = 100;
                    initFov = 0.233;
                    minFov = 0.047;
                    maxFov = 0.233;
                    visionMode[] = {"Normal", "NVG"};
                };
                class ViewGunner
                {
                    initAngleX = -5;
                    minAngleX = -65;
                    maxAngleX = 85;
                    initAngleY = 0;
                    minAngleY = -150;
                    maxAngleY = 150;
                    initFov = 0.9;
                    minFov = 0.25;
                    maxFov = 1.25;
                    minMoveX = -0.075;
                    maxMoveX = 0.075;
                    minMoveY = -0.075;
                    maxMoveY = 0.075;
                    minMoveZ = -0.075;
                    maxMoveZ = 0.1;
                };
                class HitPoints
                {
                    class HitTurret
                    {
                        armor = -100;
                        material = -1;
                        name = "vez";
                        armorComponent = "vez";
                        visual = "-";
                        passThrough = 0;
                        minimalHit = -0.13;
                        explosionShielding = 0.4;
                        radius = 0.2;
                        isTurret = 1;
                    };
                    class HitGun
                    {
                        armor = -100;
                        material = -1;
                        name = "zbran";
                        armorComponent = "zbran";
                        visual = "-";
                        passThrough = 0;
                        minimalHit = -0.13;
                        explosionShielding = 0.4;
                        radius = 0.2;
                        isGun = 1;
                    };
                };
                class Turrets {};
            };
            class LoaderTurret: CargoTurret
            {
                gunnerName = "Заряжающий";
                proxyType = "CPCargo";
                proxyIndex = 2;                                 // прокси cargo01.002, кость crew_loader
                primaryGunner = 0;
                commanding = -1;
                dontCreateAI = 0;
                showAsCargo = 0;
                isPersonTurret = 0;                             // личное оружие не достаётся
                hideWeaponsGunner = 1;                          // у CargoTurret 0: винтовка висела бы в воздухе рядом с машиной
                personTurretAction = "";
                gunnerAction = "ACH_HMMWV_Hawkeye_Loader";
                gunnerInAction = "ACH_HMMWV_Hawkeye_Seat";
                animationSourceHatch = "hatchLoader";
                canHideGunner = 0;
                forceHideGunner = 0;
                inGunnerMayFire = 0;
                outGunnerMayFire = 0;
                startEngine = 0;
                viewGunnerInExternal = 1;
                castGunnerShadow = 1;
                LODTurnedIn = 1000;
                LODTurnedOut = 1000;
                gunnerLeftLegAnimName = "crew_loader";
                gunnerRightLegAnimName = "crew_loader";
                memoryPointsGetInGunner = "pos_loader";
                memoryPointsGetInGunnerDir = "pos_loader_dir";
                gunnerGetInAction = "GetInHigh";
                gunnerGetOutAction = "GetOutHigh";
                gunnerDoor = "";
                gunnerCompartments = "Compartment2";
                selectionFireAnim = "";
                class ViewGunner
                {
                    initAngleX = -5;
                    minAngleX = -65;
                    maxAngleX = 85;
                    initAngleY = 0;
                    minAngleY = -150;
                    maxAngleY = 150;
                    initFov = 0.9;
                    minFov = 0.25;
                    maxFov = 1.25;
                    minMoveX = -0.075;
                    maxMoveX = 0.075;
                    minMoveY = -0.075;
                    maxMoveY = 0.075;
                    minMoveZ = -0.075;
                    maxMoveZ = 0.1;
                };
                class Hitpoints {};
            };
        };
    };

    class ACH_HMMWV_Hawkeye_USArmy_WD: ACH_HMMWV_Hawkeye_Base
    {
        scope = 2;
        scopeCurator = 2;
        faction = "rhs_faction_usarmy_wd";
        crew = "rhsusf_army_ucp_driver_armored";
        typicalCargo[] = {"rhsusf_army_ucp_driver_armored"};
        // картинки временно от RHS M1152 (picture и icon наследуются)
        editorPreview = "rhsusf\addons\rhsusf_editorPreviews\data\rhsusf_m1152_usarmy_wd.paa";
        hiddenSelectionsTextures[] =
        {
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Ext_wd_CO.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Tire_wd_CO.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Int_wd_CO.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Acc_wd_CO.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_w_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_co.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1152M1165_wd_CO.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_w_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_hk_wdl_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_hk_m119_wdl_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_hk_ammo_wdl_co.paa"
        };
        textureList[] = {"rhs_woodland", 1};
    };

    class ACH_HMMWV_Hawkeye_USArmy_D: ACH_HMMWV_Hawkeye_USArmy_WD
    {
        faction = "rhs_faction_usarmy_d";
        crew = "rhsusf_army_ocp_driver_armored";
        typicalCargo[] = {"rhsusf_army_ocp_driver_armored"};
        editorPreview = "rhsusf\addons\rhsusf_editorPreviews\data\rhsusf_m1152_usarmy_d.paa";
        hiddenSelectionsTextures[] =
        {
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Ext_d_CO.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Tire_d_CO.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Int_CO.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1151_Acc_d_CO.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_exterior_d_co.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\tile_exmetal_d_co.paa",
            "rhsusf\addons\rhsusf_m11xx\data\rhsusf_M1152M1165_d_CO.paa",
            "rhsusf\addons\rhsusf_hmmwv\textures\m998_2drcargo_d_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_hk_des_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_hk_m119_des_co.paa",
            "ACH_HMMWV\data\ach_hmmwv_hk_ammo_des_co.paa"
        };
        textureList[] = {"rhs_desert", 1};
    };
};
