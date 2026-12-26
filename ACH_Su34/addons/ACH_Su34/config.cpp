// ACH_Su34: фронтовой бомбардировщик Су-34.
// Решения и источники чисел: ../../su34/STAGE3.md. ИЛС (cfgHUD.hpp) и model.cfg собирают скрипты su34/src/tools/stage3_*.js.

class CfgPatches
{
    class ACH_Su34
    {
        name = "ACH Su-34";
        author = "ACH";
        units[] = {"ACH_Su34_VVS"};
        weapons[] = {};
        requiredVersion = 2.0;
        requiredAddons[] =
        {
            "A3_Air_F_Jets",
            "A3_Data_F_Jets",        // частицы кресла FX_EjectorSeatSmoke
            "A3_Sounds_F_Jets",
            "rhs_main",
            "rhs_c_troops",
            "rhs_c_heavyweapons",
            "rhs_airweapons",
            "rhs_c_airweapons",
            "rhs_c_air",             // поза rhs_PAKFA_Pilot, кресло rhs_k36d5_seat
            "rhs_optics",
            "rhs_decals"
        };
    };
};

// панель лётчика: как RHS_RscUnitInfoAirPlane плюс форсаж (скрипту нужен контрол с idc 8656)
class RscPicture;
class RscInGameUI
{
    class RHS_RscUnitInfoAirPlane;
    class ACH_RscUnitInfo_Su34: RHS_RscUnitInfoAirPlane
    {
        onLoad = "['onLoad',_this,'RscUnitInfo','IGUI'] call (uinamespace getvariable 'BIS_fnc_initDisplay'); _this spawn RHS_fnc_randomRadio; _this call rhs_fnc_afterburner";
        controls[] = {"RHS_Afterburner_handler", "CA_BackgroundVehicle", "CA_BackgroundVehicleTitle", "CA_BackgroundVehicleTitleDark", "CA_BackgroundFuel",
            "CA_Vehicle", "CA_VehicleRole", "CA_HitZones", "CA_VehicleTogglesBackground", "CA_VehicleToggles", "CA_SpeedBackground", "CA_SpeedUnits",
            "CA_Speed", "CA_ValueFuel", "CA_AltBackground", "CA_AltUnits", "CA_Alt", "WeaponInfoControlsGroupRight", "CA_Throttle"};
        class RHS_Afterburner_handler: RscPicture { idc = 8656; };
    };
};

class CfgFunctions
{
    class ACH_Su34
    {
        class eject
        {
            file = "\ACH_Su34\functions";
            class eject {};
            class ejectUnit {};
            class ejectFX {};
            class ejectAI {};
            class hearing { postInit = 1; };     // ACE: ГШ-30-1 не глушит свой экипаж
        };
    };
};

class SensorTemplatePassiveRadar;
class SensorTemplateAntiRadiation;
class SensorTemplateActiveRadar;
class SensorTemplateIR;
class SensorTemplateVisual;
class SensorTemplateLaser;
class SensorTemplateNV;
class SensorTemplateDataLink;
class DefaultVehicleSystemsDisplayManagerLeft
{
    class components;
};
class DefaultVehicleSystemsDisplayManagerRight
{
    class components;
};

// экраны обоих членов экипажа одинаковы (набор Plane_Fighter_02)
#define ACH_SU34_DISPLAYS \
    class Components \
    { \
        class EmptyDisplay { componentType = "EmptyDisplayComponent"; }; \
        class MinimapDisplay { componentType = "MinimapDisplayComponent"; resource = "RscCustomInfoAirborneMiniMap"; }; \
        class UAVDisplay { componentType = "UAVFeedDisplayComponent"; }; \
        class VehicleDriverDisplay { componentType = "TransportFeedDisplayComponent"; source = "Driver"; }; \
        class VehicleGunnerDisplay { componentType = "TransportFeedDisplayComponent"; source = "PrimaryGunner"; }; \
        class VehicleMissileDisplay { componentType = "TransportFeedDisplayComponent"; source = "Missile"; }; \
        class SensorDisplay { componentType = "SensorsDisplayComponent"; range[] = {16000, 8000, 4000, 2000, 32000}; resource = "RscCustomInfoSensors"; }; \
    }

class CfgVehicles
{
    class Air;
    class Plane: Air
    {
        class HitPoints;
        class NewTurret;
    };
    class Plane_Base_F: Plane
    {
        class Turrets
        {
            class CopilotTurret;
        };
        class ViewPilot;
        class HitPoints: HitPoints
        {
            class HitHull;
        };
        class Components;
        class Eventhandlers;
    };
    class PlaneWreck;

    class ACH_Su34_Base: Plane_Base_F
    {
        scope = 0;
        scopeCurator = 0;
        scopeArsenal = 0;
        author = "ACH";
        displayName = "Су-34";
        model = "\ACH_Su34\ACH_Su34.p3d";
        picture = "\ACH_Su34\data\ui\picture_su34_ca.paa";
        icon = "\ACH_Su34\data\ui\icon_su34_ca.paa";
        mapSize = 23;
        vehicleClass = "rhs_vehclass_aircraft";
        editorSubcategory = "EdSubcat_Planes";
        destrType = "DestructWreck";
        cost = 20000000;
        threat[] = {1, 1, 1};
        availableForSupportTypes[] = {"CAS_Bombing"};
        memoryPointTaskMarker = "TaskMarker_1_pos";
        extCameraPosition[] = {0, 4, -25};
        formationX = 30;
        formationZ = 30;
        canFloat = 0;
        waterLeakiness = 25;
        class Library
        {
            libEnable = 0;
            libTextDesc = "";
        };

        // ---------------------------------------------------------------- окраски и номер (STAGE2.md)
        hiddenSelections[] = {"camo1", "camo2", "number_l1", "number_l2", "number_r1", "number_r2"};
        hiddenSelectionsTextures[] = {"ACH_Su34\data\body1_co.paa", "ACH_Su34\data\body2_co.paa", "", "", "", ""};
        hiddenSelectionsMaterials[] = {"ACH_Su34\data\su34_01.rvmat", "ACH_Su34\data\su34_02.rvmat"};
        class textureSources
        {
            class Standard
            {
                displayName = "Голубая (штатная)";
                author = "ACH";
                textures[] = {"ACH_Su34\data\body1_co.paa", "ACH_Su34\data\body2_co.paa"};
                materials[] = {"ACH_Su34\data\su34_01.rvmat", "ACH_Su34\data\su34_02.rvmat"};
                factions[] = {"rhs_faction_vvs"};
            };
            class Grey
            {
                displayName = "Тёмно-серая";
                author = "ACH";
                textures[] = {"ACH_Su34\data\body1_grey_co.paa", "ACH_Su34\data\body2_grey_co.paa"};
                materials[] = {"ACH_Su34\data\su34_01_grey.rvmat", "ACH_Su34\data\su34_02_grey.rvmat"};
                factions[] = {"rhs_faction_vvs"};
            };
        };
        textureList[] = {"Standard", 1};
        animationList[] = {};
        rhs_decalParameters[] = {"['Number',[[2,3],[4,5]],'AviaRed']"};     // числа — индексы в hiddenSelections
        class Attributes
        {
            class ObjectTexture
            {
                control = "ObjectTexture";
                data = "ObjectTexture";
                displayName = "Окраска";
                tooltip = "Набор текстур и материалов";
            };
            class rhs_decalNumber
            {
                displayName = "Бортовой номер";
                tooltip = "Две цифры; 0 — без номера, -1 — случайный";
                property = "rhs_decalNumber";
                control = "Edit";
                validate = "Number";
                typeName = "Number";
                defaultValue = "-1";
                expression = "if (_value >= 0) then {if (_value == 0) then {{_this setObjectTextureGlobal [_x,'a3\data_f\clear_empty.paa']} forEach [2,3,4,5]} else {[_this,[['Number',[[2,3],[4,5]],'AviaRed',_value]]] call rhs_fnc_decalsInit}};";
            };
        };

        // ---------------------------------------------------------------- экипаж
        crew = "rhs_pilot";
        typicalCargo[] = {"rhs_pilot"};
        crewVulnerable = 1;
        driverAction = "rhs_PAKFA_Pilot";
        driverCompartments = "Compartment1";
        getInAction = "GetInLow";
        getOutAction = "GetOutLow";
        precisegetinout = 0;
        getInRadius = 3;
        cabinOpening = 0;
        memoryPointsGetInDriver = "pos driver";
        memoryPointsGetInDriverDir = "pos driver dir";
        viewDriverShadowDiff = 0.5;
        viewDriverShadowAmb = 0.5;
        HeadAimDown = 6;
        camShakeCoef = 0.7;
        headGforceLeaningFactor[] = {0.005, 0.001, 0.015};
        disableInventory = 1;
        transportSoldier = 0;
        class TransportItems {};
        class ViewPilot: ViewPilot
        {
            initFov = 1;
            minFov = 0.3;
            maxFov = 1.2;
            initAngleX = 0;
            minAngleX = -65;
            maxAngleX = 85;
            initAngleY = 0;
            minAngleY = -125;
            maxAngleY = 125;
        };

        // штатная катапульта движка и BIS_fnc_planeEjection — для одного лётчика, поэтому выключены: ACH_Su34_fnc_eject
        driverCanEject = 0;
        gunnerCanEject = 0;
        cargoCanEject = 0;
        ejectDeadDriver = 0;
        ejectDeadGunner = 0;
        ejectDeadCargo = 0;
        class EjectionSystem
        {
            EjectionSeatEnabled = 0;
        };

        class UserActions
        {
            class ACH_Eject
            {
                priority = 0.05;
                shortcut = "Eject";
                displayName = "$STR_A3_action_eject";
                condition = "player in this && {speed this > 1}";
                statement = "[this] call ACH_Su34_fnc_eject";
                position = "pilotcontrol";
                radius = 10;
                onlyforplayer = 1;
                showWindow = 0;
                hideOnUse = 1;
            };
            class SAFEMODE
            {
                displayName = "<t color='#00FF7F'>MASTERSAFE</t>";
                condition = "(call rhs_fnc_findPlayer) == driver this";
                statement = "(call rhs_fnc_findPlayer) action ['SwitchWeapon', this, (call rhs_fnc_findPlayer), (weapons this) find 'rhs_weap_MASTERSAFE'];";
                position = "";
                radius = 10;
                priority = 10.5;
                onlyforplayer = 1;
                showWindow = 0;
                shortcut = "user13";
                hideOnUse = 1;
            };
        };

        // ---------------------------------------------------------------- полёт: блок МиГ-29С RHS, elevatorSensitivity — расчёт (STAGE4.md)
        maxSpeed = 1300;
        landingAoa = "5*3.1415/180";
        landingSpeed = 190;
        stallSpeed = 170;
        stallWarningTreshold = 0.5;
        wheelSteeringSensitivity = 2;
        airBrake = 1;
        airBrakeFrictionCoef = 3.3;
        flaps = 1;
        flapsFrictionCoef = 0.32;
        gearsUpFrictionCoef = 0.5;
        airFrictionCoefs0[] = {0, 0, 0};
        airFrictionCoefs1[] = {0.1, 0.5, 0.0082};
        airFrictionCoefs2[] = {0.001, 0.005, 7.5e-005};
        angleOfIndicence = "1*3.1415/180";
        envelope[] = {0, 0.02, 0.6, 1.19, 1.45, 2.2, 2.7, 3.1, 4.2, 4.9, 5.1, 5, 5.6, 5.75, 5.82, 5.9, 5.95, 6, 6.03, 6.05, 6.07, 6.08, 6.09, 4, 1.5};
        altNoForce = 14000;
        altFullForce = 6000;
        thrustCoef[] = {1.54, 1.46, 1.37, 1.35, 1.21, 1.17, 1.02, 0.97, 0.92, 0.85, 0.7, 0.3, 0, 0, 0, 0};
        aileronSensitivity = 1.1;
        aileronCoef[] = {0, 0.15, 0.4, 0.85, 1.2, 1.3, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.1, 0.6};
        elevatorSensitivity = 2.3;        // запас на отрыв носа как у МиГ-29С (1.6) при плече стоек 1.33 м против 0.92; расчёт — STAGE4.md
        elevatorCoef[] = {0, 0.2, 0.55, 0.8, 1.02, 1.04, 1.05, 1.06, 1.07, 1.07, 1.06, 1.04, 1.02, 1, 0.9, 0.6};
        rudderInfluence = 0.866;
        rudderCoef[] = {0, 0.6, 1, 1.5, 2, 2.2, 2.3, 2.3, 2, 1.6, 1};
        aileronControlsSensitivityCoef = 4;
        elevatorControlsSensitivityCoef = 3.5;
        rudderControlsSensitivityCoef = 4;
        draconicForceXCoef = 9;
        draconicForceYCoef = 1.9;
        draconicForceZCoef = 1;
        draconicTorqueXCoef[] = {4.8, 5, 5.5, 6.2, 7, 7.7, 8.4, 10.1, 11, 12, 13};
        draconicTorqueYCoef[] = {12, 10, 6, 2, 0.2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
        fuelCapacity = 2540;

        // форсаж, как у МиГ-29СМ RHS (rhs_fnc_afterburner): Shift при полном газе; запускает панель ACH_RscUnitInfo_Su34.
        // Без форсажа 818 км/ч, с форсажем 1100 (замер 2026-12-26). Сила скрипта плавно гаснет от MaxSpeed до 1.1 MaxSpeed
        // и начисляется каждый кадр, поэтому взята с запасом (Boost): иначе при низком FPS до 1100 не добирает.
        RHS_AfterBurner_Boost = 150;
        RHS_AfterBurner_MaxSpeed = 1030;
        RHS_AfterBurner_FuelDrag = 0.3;
        gearRetracting = 1;
        gearUpTime = 4.5;
        gearDownTime = 3;
        lightOnGear = 1;

        // ---------------------------------------------------------------- шасси PhysX: масса 28428 кг, расчёт — STAGE3.md
        driveOnComponent[] = {};
        engineMOI = 16;
        maxOmega = 2000;
        dampingRateFullThrottle = 0.4;
        class Wheels
        {
            disableWheelsWhenDestroyed = 1;
            class Wheel_1_1
            {
                boneName = "gear_1_1_damper";
                steering = 1;
                side = "left";
                center = "wheel_1_1_center";
                boundary = "wheel_1_1_rim";
                width = 0.22;
                mass = 150;
                MOI = 4.4355602;
                dampingRate = 0.1;
                dampingRateDamaged = 1;
                dampingRateDestroyed = 1000;
                maxBrakeTorque = 0;                 // стойки: тормоз и сцепление ванильного Plane_CAS_02 (блок МиГ-29С RHS не разгоняется)
                maxHandBrakeTorque = 0;
                suspTravelDirection[] = {0, -1, 0};
                suspForceAppPointOffset = "wheel_1_1_center";
                tireForceAppPointOffset = "wheel_1_1_center";
                maxDroop = 0.05;
                maxCompression = 0.15;
                sprungMass = 5424.4;
                springStrength = 542440;
                springDamperRate = 108488;
                longitudinalStiffnessPerUnitGravity = 1500;
                latStiffX = 2;
                latStiffY = 18;
                frictionVsSlipGraph[] = {{0, 0.5}, {0.2, 0.9}, {0.6, 0.7}};
            };
            class Wheel_2_1: Wheel_1_1
            {
                boneName = "gear_2_1_damper";
                steering = 0;
                center = "wheel_2_1_center";
                boundary = "wheel_2_1_rim";
                suspForceAppPointOffset = "wheel_2_1_center";
                tireForceAppPointOffset = "wheel_2_1_center";
                width = 0.35;
                maxDroop = 0.4;
                maxCompression = 0.2;
                sprungMass = 5750.9;
                springStrength = 143773;
                springDamperRate = 57509;
                maxBrakeTorque = 100;
            };
            class Wheel_3_1: Wheel_2_1
            {
                center = "wheel_3_1_center";
                boundary = "wheel_3_1_rim";
                suspForceAppPointOffset = "wheel_3_1_center";
                tireForceAppPointOffset = "wheel_3_1_center";
            };
            class Wheel_2_2: Wheel_2_1
            {
                boneName = "gear_2_2_damper";
                side = "right";
                center = "wheel_2_2_center";
                boundary = "wheel_2_2_rim";
                suspForceAppPointOffset = "wheel_2_2_center";
                tireForceAppPointOffset = "wheel_2_2_center";
            };
            class Wheel_3_2: Wheel_2_2
            {
                center = "wheel_3_2_center";
                boundary = "wheel_3_2_rim";
                suspForceAppPointOffset = "wheel_3_2_center";
                tireForceAppPointOffset = "wheel_3_2_center";
            };
        };

        // ---------------------------------------------------------------- вооружение лётчика
        // ЛТЦ — как у Як-130 (ванильный Plane_CAS_02): CMFlareLauncher, режимы «по одной паре» и «серия», 168 шт.
        weapons[] = {"rhs_weap_MASTERSAFE", "rhs_weap_gsh301", "Laserdesignator_pilotCamera", "CMFlareLauncher"};
        magazines[] = {"rhs_mag_gsh30_mixed_150", "Laserbatteries", "168Rnd_CMFlare_Chaff_Magazine"};
        weaponsGroup1 = 128;
        weaponsGroup4 = 64;
        gunAimDown = 0;
        memoryPointGun = "chamber_1";
        gunBeg[] = {"chamber_1_dir"};
        gunEnd[] = {"chamber_1"};
        selectionFireAnim = "zasleh";
        memoryPointCM[] = {"flare_launcher1", "flare_launcher2"};
        memoryPointCMDir[] = {"flare_launcher1_dir", "flare_launcher2_dir"};
        LockDetectionSystem = 8;
        incomingMissileDetectionSystem = 16;
        allowTabLock = 1;
        showAllTargets = 4;
        laserScanner = 1;
        enableGPS = 1;
        driverCanSee = "1+2+4+8+16";
        irTarget = 1;
        irTargetSize = 1.2;
        visualTarget = 1;
        visualTargetSize = 1.2;
        radarTarget = 1;
        radarTargetSize = 1;
        receiveRemoteTargets = 1;
        reportRemoteTargets = 1;
        reportOwnPosition = 1;
        unitInfoType = "ACH_RscUnitInfo_Su34";
        driverWeaponsInfoType = "RscOptics_CAS_01_TGP";

        // прицельная станция лётчика: узкое поле вперёд (пределы Су-25 RHS), дневной канал, лазер
        memoryPointDriverOptics = "pilotcamera_pos";
        class pilotCamera
        {
            class OpticsIn
            {
                class Wide
                {
                    opticsDisplayName = "WFOV";
                    initAngleX = 0;
                    minAngleX = 0;
                    maxAngleX = 0;
                    initAngleY = 0;
                    minAngleY = 0;
                    maxAngleY = 0;
                    initFov = "(75 / 120)";
                    minFov = "(75 / 120)";
                    maxFov = "(75 / 120)";
                    directionStabilized = 1;
                    visionMode[] = {"Normal"};
                    gunnerOpticsModel = "\A3\Drones_F\Weapons_F_Gamma\Reticle\UAV_Optics_Gunner_wide_F.p3d";
                    opticsPPEffects[] = {"OpticsCHAbera2", "OpticsBlur2"};
                };
                class Medium: Wide
                {
                    opticsDisplayName = "MFOV";
                    initFov = "(14.4 / 120)";
                    minFov = "(14.4 / 120)";
                    maxFov = "(14.4 / 120)";
                    gunnerOpticsModel = "\A3\Drones_F\Weapons_F_Gamma\Reticle\UAV_Optics_Gunner_medium_F.p3d";
                };
            };
            minTurn = -12;
            maxTurn = 12;
            initTurn = 0;
            minElev = -6;
            maxElev = 16;
            initElev = 0;
            maxXRotSpeed = 1;
            maxYRotSpeed = 1;
            maxMouseXRotSpeed = 0.5;
            maxMouseYRotSpeed = 0.5;
            pilotOpticsShowCursor = 1;
            controllable = 1;
        };

        // ---------------------------------------------------------------- штурман: камера с тепловизором и лазером
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret
            {
                isCopilot = 1;
                proxyIndex = 1;
                primaryGunner = 1;
                commanding = -1;
                gunnerNotSpawned = 0;
                gunnerName = "Штурман";
                gunnerAction = "rhs_PAKFA_Pilot";
                gunnerInAction = "rhs_PAKFA_Pilot";
                gunnerGetInAction = "GetInLow";
                gunnerGetOutAction = "GetOutLow";
                gunnerCompartments = "Compartment1";
                memoryPointsGetInGunner = "pos gunner";
                memoryPointsGetInGunnerDir = "pos gunner dir";
                castGunnerShadow = 1;
                canEject = 0;
                body = "ach_wso_turret";
                gun = "ach_wso_gun";
                animationSourceBody = "ach_wso_turret_source";
                animationSourceGun = "ach_wso_gun_source";
                gunBeg = "gunnerview_dir";
                gunEnd = "gunnerview";
                memoryPointGun = "gunnerview";
                memoryPointGunnerOptics = "gunnerview";
                selectionFireAnim = "";
                weapons[] = {"Laserdesignator_mounted"};
                magazines[] = {"Laserbatteries"};
                inGunnerMayFire = 1;
                outGunnerMayFire = 1;
                gunnerForceOptics = 0;
                // камера смотрит на самолёт снаружи: в View Gunner только кабина, поэтому в прицеле — внешняя модель
                LodOpticsIn = 0;
                LodOpticsOut = 0;
                minTurn = -180;
                maxTurn = 180;
                initTurn = 0;
                minElev = -90;
                maxElev = 0;
                initElev = -15;
                maxHorizontalRotSpeed = 3;
                maxVerticalRotSpeed = 3;
                stabilizedInAxes = 3;
                gunnerOpticsModel = "";
                turretInfoType = "RscOptics_Heli_Attack_01_gunner";
                showAllTargets = 4;
                usePiP = 1;
                class OpticsIn
                {
                    class Wide
                    {
                        opticsDisplayName = "W";
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        initFov = "(75 / 120)";
                        minFov = "(75 / 120)";
                        maxFov = "(75 / 120)";
                        directionStabilized = 1;
                        visionMode[] = {"Normal", "NVG", "Ti"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "\A3\Drones_F\Weapons_F_Gamma\Reticle\UAV_Optics_Gunner_wide_F.p3d";
                        opticsPPEffects[] = {"OpticsCHAbera2", "OpticsBlur2"};
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = "(14.4 / 120)";
                        minFov = "(14.4 / 120)";
                        maxFov = "(14.4 / 120)";
                        gunnerOpticsModel = "\A3\Drones_F\Weapons_F_Gamma\Reticle\UAV_Optics_Gunner_medium_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        initFov = "(4.8 / 120)";
                        minFov = "(4.8 / 120)";
                        maxFov = "(4.8 / 120)";
                        gunnerOpticsModel = "\A3\Drones_F\Weapons_F_Gamma\Reticle\UAV_Optics_Gunner_narrow_F.p3d";
                    };
                };
                class Components
                {
                    class VehicleSystemsDisplayManagerComponentLeft: DefaultVehicleSystemsDisplayManagerLeft
                    {
                        ACH_SU34_DISPLAYS;
                    };
                    class VehicleSystemsDisplayManagerComponentRight: DefaultVehicleSystemsDisplayManagerRight
                    {
                        defaultDisplay = "SensorDisplay";
                        ACH_SU34_DISPLAYS;
                    };
                };
            };
        };

        // ---------------------------------------------------------------- сенсоры, экраны, пилоны
        class Components: Components
        {
            class SensorsManagerComponent
            {
                class Components
                {
                    class ActiveRadarSensorComponent: SensorTemplateActiveRadar
                    {
                        class AirTarget
                        {
                            minRange = 23000;
                            maxRange = 23000;
                            objectDistanceLimitCoef = -1;
                            viewDistanceLimitCoef = -1;
                        };
                        class GroundTarget
                        {
                            minRange = 10000;
                            maxRange = 10000;
                            objectDistanceLimitCoef = -1;
                            viewDistanceLimitCoef = -1;
                        };
                        typeRecognitionDistance = 6000;
                        angleRangeHorizontal = 60;
                        angleRangeVertical = 60;
                        groundNoiseDistanceCoef = 0.1;
                    };
                    class VisualSensorComponent: SensorTemplateVisual
                    {
                        class AirTarget
                        {
                            minRange = 500;
                            maxRange = 4000;
                            objectDistanceLimitCoef = -1;
                            viewDistanceLimitCoef = 1;
                        };
                        class GroundTarget
                        {
                            minRange = 500;
                            maxRange = 3000;
                            objectDistanceLimitCoef = 1;
                            viewDistanceLimitCoef = 1;
                        };
                        angleRangeHorizontal = 26;
                        angleRangeVertical = 20;
                        maxTrackableSpeed = 100;
                        aimDown = 1;
                        animDirection = "PilotCamera_H";        // имя анимации из model.cfg, не источник
                    };
                    class PassiveRadarSensorComponent: SensorTemplatePassiveRadar {};
                    class AntiRadiationSensorComponent: SensorTemplateAntiRadiation
                    {
                        class AirTarget
                        {
                            minRange = 16000;
                            maxRange = 16000;
                            objectDistanceLimitCoef = -1;
                            viewDistanceLimitCoef = -1;
                        };
                        class GroundTarget
                        {
                            minRange = 16000;
                            maxRange = 16000;
                            objectDistanceLimitCoef = -1;
                            viewDistanceLimitCoef = -1;
                        };
                        maxTrackableATL = 100;
                        maxTrackableSpeed = 60;
                        angleRangeHorizontal = 60;
                        angleRangeVertical = 180;
                    };
                    class LaserSensorComponent: SensorTemplateLaser {};
                    class NVSensorComponent: SensorTemplateNV {};
                    class DataLinkSensorComponent: SensorTemplateDataLink {};
                };
            };
            class VehicleSystemsDisplayManagerComponentLeft: DefaultVehicleSystemsDisplayManagerLeft
            {
                ACH_SU34_DISPLAYS;
            };
            class VehicleSystemsDisplayManagerComponentRight: DefaultVehicleSystemsDisplayManagerRight
            {
                defaultDisplay = "SensorDisplay";
                ACH_SU34_DISPLAYS;
            };
            class TransportPylonsComponent
            {
                UIPicture = "\ACH_Su34\data\ui\su34_3den_ca.paa";
                class pylons
                {
                    // порядок = номера прокси: 1–2 законцовки, 3–4 внешние, 5–6 средние, 7–8 внутренние,
                    // 9–10 под мотогондолами, 11–12 по оси (передний, задний); нечётные — левые
                    class pylons1
                    {
                        hardpoints[] = {"RHS_HP_R73"};
                        attachment = "rhs_mag_R73M";
                        priority = 12;
                        maxweight = 1200;
                        turret[] = {};
                        UIposition[] = {0.35, 0.55};
                    };
                    class pylons2: pylons1
                    {
                        mirroredMissilePos = 1;
                        UIposition[] = {0.35, 0};
                    };
                    class pylons3: pylons1
                    {
                        hardpoints[] = {"RHS_HP_R73", "RHS_HP_R77_AKU170", "RHS_HP_R77M_AKU170"};
                        attachment = "rhs_mag_R77_AKU170";
                        priority = 11;
                        UIposition[] = {0.345, 0.5};
                    };
                    class pylons4: pylons3
                    {
                        mirroredMissilePos = 3;
                        UIposition[] = {0.345, 0.05};
                    };
                    class pylons5: pylons1
                    {
                        hardpoints[] = {"RHS_HP_R77_AKU170", "RHS_HP_R77M_AKU170", "RHS_HP_R27", "RHS_HP_R27_APU470", "RHS_HP_FAB500", "RHS_HP_FAB250", "RHS_HP_KAB250", "RHS_HP_FAB100", "RHS_HP_KH29", "RHS_HP_KH25", "RHS_HP_Kh38", "RHS_HP_B8M1", "RHS_HP_B13L", "RHS_HP_O25L"};
                        attachment = "rhs_mag_kab500kr";
                        priority = 10;
                        UIposition[] = {0.34, 0.45};
                    };
                    class pylons6: pylons5
                    {
                        mirroredMissilePos = 5;
                        UIposition[] = {0.34, 0.1};
                    };
                    class pylons7: pylons5
                    {
                        hardpoints[] = {"RHS_HP_R77_AKU170", "RHS_HP_R77M_AKU170", "RHS_HP_R27", "RHS_HP_R27_APU470", "RHS_HP_FAB500", "RHS_HP_FAB250", "RHS_HP_KAB250", "RHS_HP_FAB100", "RHS_HP_FAB100_MBD3_U4T", "RHS_HP_FAB100_MBD3_U6", "RHS_HP_KH29", "RHS_HP_KH25", "RHS_HP_Kh38", "RHS_HP_B8M1", "RHS_HP_B13L", "RHS_HP_O25L"};
                        priority = 9;
                        UIposition[] = {0.33, 0.4};
                    };
                    class pylons8: pylons7
                    {
                        mirroredMissilePos = 7;
                        UIposition[] = {0.33, 0.15};
                    };
                    class pylons9: pylons1
                    {
                        hardpoints[] = {"RHS_HP_R77_AKU170", "RHS_HP_R77M_AKU170", "RHS_HP_R27", "RHS_HP_R27_APU470", "RHS_HP_FAB500", "RHS_HP_FAB250", "RHS_HP_KAB250", "RHS_HP_FAB100", "RHS_HP_KH29", "RHS_HP_KH25", "RHS_HP_Kh38"};
                        attachment = "rhs_mag_kab500LK";
                        priority = 8;
                        UIposition[] = {0.33, 0.35};
                    };
                    class pylons10: pylons9
                    {
                        mirroredMissilePos = 9;
                        UIposition[] = {0.33, 0.2};
                    };
                    class pylons11: pylons1
                    {
                        hardpoints[] = {"RHS_HP_R77_AKU170", "RHS_HP_R77M_AKU170", "RHS_HP_FAB500", "RHS_HP_FAB250", "RHS_HP_KAB250", "RHS_HP_FAB100"};
                        attachment = "";
                        priority = 7;
                        UIposition[] = {0.25, 0.25};
                    };
                    class pylons12: pylons11
                    {
                        priority = 6;
                        UIposition[] = {0.4, 0.3};
                    };
                };
                class Presets
                {
                    class Empty
                    {
                        displayName = "$STR_empty";
                        attachment[] = {};
                    };
                    class KAB500
                    {
                        displayName = "КАБ-500 + Р-77";
                        attachment[] =
                        {
                            "rhs_mag_R73M", "rhs_mag_R73M", "rhs_mag_R77_AKU170", "rhs_mag_R77_AKU170",
                            "rhs_mag_kab500kr", "rhs_mag_kab500kr", "rhs_mag_kab500kr", "rhs_mag_kab500kr",
                            "rhs_mag_kab500LK", "rhs_mag_kab500LK", "", ""
                        };
                    };
                    class FAB500
                    {
                        displayName = "ФАБ-500 + Р-77";
                        attachment[] =
                        {
                            "rhs_mag_R73M", "rhs_mag_R73M", "rhs_mag_R77_AKU170", "rhs_mag_R77_AKU170",
                            "rhs_mag_fab500", "rhs_mag_fab500", "rhs_mag_fab500", "rhs_mag_fab500",
                            "rhs_mag_fab500", "rhs_mag_fab500", "rhs_mag_fab500", "rhs_mag_fab500"
                        };
                    };
                    class KH29
                    {
                        displayName = "Х-29, Х-25 + Р-77";
                        attachment[] =
                        {
                            "rhs_mag_R73M", "rhs_mag_R73M", "rhs_mag_R77_AKU170", "rhs_mag_R77_AKU170",
                            "rhs_mag_kh25ML", "rhs_mag_kh25ML", "rhs_mag_kh29T", "rhs_mag_kh29T",
                            "rhs_mag_kh29ML", "rhs_mag_kh29ML", "", ""
                        };
                    };
                    class AA
                    {
                        displayName = "Воздух: Р-77, Р-27, Р-73";
                        attachment[] =
                        {
                            "rhs_mag_R73M", "rhs_mag_R73M", "rhs_mag_R77_AKU170", "rhs_mag_R77_AKU170",
                            "rhs_mag_R77_AKU170", "rhs_mag_R77_AKU170", "rhs_mag_R27ET_APU470", "rhs_mag_R27ET_APU470",
                            "rhs_mag_R27ER_APU470", "rhs_mag_R27ER_APU470", "rhs_mag_R77_AKU170", "rhs_mag_R77_AKU170"
                        };
                    };
                };
            };
        };

        // ---------------------------------------------------------------- броня и повреждения: Plane_Fighter_02, усилено (бронекабина, живучесть Су-34)
        armor = 110;
        armorStructural = 3;
        armorLights = 1;
        damageResistance = 0.004;
        epeImpulseDamageCoef = 120;
        damageEffect = "AirDestructionEffects";
        selectionDamage = "zbytek";
        selectionDashboard = "podsvit pristroju";
        selectionClan = "clan";
        class HitPoints: HitPoints
        {
            class HitHull: HitHull
            {
                name = "hithull";
                visual = "zbytek";
                armor = 4;
                explosionShielding = 1.5;
                passThrough = 0.7;
                radius = 0.5;
                minimalHit = 0.05;
                depends = "0";
                material = -1;
            };
            class HitEngine: HitHull
            {
                name = "hitengine";
                visual = "-";
                armor = 3;
                explosionShielding = 2;
                passThrough = 0.5;
                radius = 0.6;
            };
            class HitEngine2: HitEngine
            {
                name = "hitengine2";
            };
            class HitAvionics: HitHull
            {
                name = "hitavionics";
                visual = "-";
                armor = 2.5;
                explosionShielding = 2;
                passThrough = 0.3;
                radius = 0.3;
            };
            class HitFuel: HitHull
            {
                name = "hitfuel";
                visual = "-";
                armor = 4;
                explosionShielding = 2;
                passThrough = 0.4;
                radius = 0.25;
                minimalHit = 0.1;
            };
            class HitFuel2: HitFuel
            {
                name = "hitfuel2";
            };
            class HitGlass1: HitHull
            {
                name = "hitglass1";
                visual = "canopy";
                armor = 2.5;
                explosionShielding = 1.5;
                passThrough = 0;
                radius = 0.1;
                minimalHit = 0.1;
            };
            class HitGlass2: HitGlass1
            {
                name = "hitglass2";
            };
            class HitGlass3: HitGlass1
            {
                name = "hitglass3";
                armor = 2.7;
                explosionShielding = 1.3;
            };
            class HitLAileron: HitHull
            {
                name = "hitlaileron";
                visual = "-";
                armor = 2.5;
                explosionShielding = 1.8;
                passThrough = 0.2;
                radius = 0.3;
            };
            class HitRAileron: HitLAileron
            {
                name = "hitraileron";
            };
            class HitLCRudder: HitHull
            {
                name = "hitlcrudder";
                visual = "-";
                armor = 2.5;
                explosionShielding = 1.8;
                passThrough = 0.2;
                radius = 0.35;
            };
            class HitRRudder: HitLCRudder
            {
                name = "hitrrudder";
            };
            class HitLCElevator: HitLCRudder
            {
                name = "hitlcelevator";
            };
            class HitRElevator: HitLCRudder
            {
                name = "hitrelevator";
            };
        };
        class Damage
        {
            tex[] = {};
            mat[] =
            {
                "ACH_Su34\data\su34_01.rvmat", "ACH_Su34\data\su34_01_damage.rvmat", "ACH_Su34\data\su34_01_destruct.rvmat",
                "ACH_Su34\data\su34_02.rvmat", "ACH_Su34\data\su34_02_damage.rvmat", "ACH_Su34\data\su34_02_destruct.rvmat",
                "ACH_Su34\data\su34_01_grey.rvmat", "ACH_Su34\data\su34_01_grey_damage.rvmat", "ACH_Su34\data\su34_01_grey_destruct.rvmat",
                "ACH_Su34\data\su34_02_grey.rvmat", "ACH_Su34\data\su34_02_grey_damage.rvmat", "ACH_Su34\data\su34_02_grey_destruct.rvmat",
                "ACH_Su34\data\su34_skla.rvmat", "ACH_Su34\data\su34_skla_damage.rvmat", "ACH_Su34\data\su34_skla_damage.rvmat",
                "ACH_Su34\data\su34_skla_in.rvmat", "ACH_Su34\data\su34_skla_in_damage.rvmat", "ACH_Su34\data\su34_skla_in_damage.rvmat",
                "ACH_Su34\data\su34_interier.rvmat", "ACH_Su34\data\su34_interier_damage.rvmat", "ACH_Su34\data\su34_interier_destruct.rvmat",
                "ACH_Su34\data\su34_int.rvmat", "ACH_Su34\data\su34_int_damage.rvmat", "ACH_Su34\data\su34_int_destruct.rvmat",
                "ACH_Su34\data\int_new.rvmat", "ACH_Su34\data\int_new_damage.rvmat", "ACH_Su34\data\int_new_destruct.rvmat",
                "ACH_Su34\data\su34_wheels.rvmat", "ACH_Su34\data\su34_wheels_damage.rvmat", "ACH_Su34\data\su34_wheels_destruct.rvmat"
            };
        };

        // ---------------------------------------------------------------- источники анимаций
        class AnimationSources
        {
            class afterburner_source      // факел в соплах (model.cfg) и признак форсажа для скрипта RHS
            {
                source = "user";
                initPhase = 0;
                animPeriod = 1.5;
            };
            class damper_1_1_source
            {
                source = "damper";
                wheel = "Wheel_1_1";
            };
            class damper_2_1_source: damper_1_1_source
            {
                wheel = "Wheel_2_1";
            };
            class damper_2_2_source: damper_1_1_source
            {
                wheel = "Wheel_2_2";
            };
            class wheel_1_1_source
            {
                source = "wheel";
                wheel = "Wheel_1_1";
            };
            class wheel_2_1_source: wheel_1_1_source
            {
                wheel = "Wheel_2_1";
            };
            class wheel_2_2_source: wheel_1_1_source
            {
                wheel = "Wheel_2_2";
            };
            class wheel_3_1_source: wheel_1_1_source
            {
                wheel = "Wheel_3_1";
            };
            class wheel_3_2_source: wheel_1_1_source
            {
                wheel = "Wheel_3_2";
            };
            class muzzle_flash_source
            {
                source = "ammorandom";
                weapon = "rhs_weap_gsh301";
            };
            class canopy_hide
            {
                source = "user";
                animPeriod = 0.001;
                initPhase = 0;
            };
            class seat_l_hide: canopy_hide {};
            class seat_r_hide: canopy_hide {};
            class HitHull
            {
                source = "Hit";
                hitpoint = "HitHull";
                raw = 1;
            };
            class HitEngine: HitHull { hitpoint = "HitEngine"; };
            class HitEngine2: HitHull { hitpoint = "HitEngine2"; };
            class HitAvionics: HitHull { hitpoint = "HitAvionics"; };
            class HitFuel: HitHull { hitpoint = "HitFuel"; };
            class HitFuel2: HitHull { hitpoint = "HitFuel2"; };
            class HitLAileron: HitHull { hitpoint = "HitLAileron"; };
            class HitRAileron: HitHull { hitpoint = "HitRAileron"; };
            class HitLCRudder: HitHull { hitpoint = "HitLCRudder"; };
            class HitRRudder: HitHull { hitpoint = "HitRRudder"; };
            class HitLCElevator: HitHull { hitpoint = "HitLCElevator"; };
            class HitRElevator: HitHull { hitpoint = "HitRElevator"; };
        };

        // ---------------------------------------------------------------- свет и эффекты
        class Reflectors
        {
            class Left
            {
                color[] = {7000, 7500, 10000, 1};
                ambient[] = {100, 100, 100};
                position = "light_1_1_source";
                direction = "light_1_1_target";
                hitpoint = "light_l";
                selection = "l svetlo";
                size = 1;
                innerAngle = 20;
                outerAngle = 60;
                coneFadeCoef = 10;
                intensity = 50;
                useFlare = 1;
                dayLight = 0;
                FlareSize = 1;
                class Attenuation
                {
                    start = 1;
                    constant = 0;
                    linear = 0;
                    quadratic = 4;
                    hardLimitStart = 150;
                    hardLimitEnd = 300;
                };
            };
            class Right: Left
            {
                position = "light_1_2_source";
                direction = "light_1_2_target";
                hitpoint = "light_r";
                selection = "p svetlo";
            };
        };
        aggregateReflectors[] = {{"Left"}, {"Right"}};
        class MarkerLights
        {
            class PositionRed
            {
                color[] = {0.8, 0, 0};
                ambient[] = {0.08, 0, 0};
                intensity = 90;
                name = "light_nav_left";
                drawLight = 1;
                drawLightSize = 0.25;
                drawLightCenterSize = 0.05;
                activeLight = 0;
                blinking = 0;
                dayLight = 0;
                useFlare = 0;
                class Attenuation
                {
                    start = 0;
                    constant = 0;
                    linear = 25;
                    quadratic = 50;
                    hardLimitStart = 0.75;
                    hardLimitEnd = 1;
                };
            };
            class PositionGreen: PositionRed
            {
                color[] = {0, 0.8, 0};
                ambient[] = {0, 0.08, 0};
                name = "light_nav_right";
            };
            class CollisionWhite1: PositionRed
            {
                color[] = {1, 1, 1};
                ambient[] = {0.1, 0.1, 0.1};
                name = "light_nav_back";
                drawLightSize = 0.35;
                blinking = 1;
                blinkingPattern[] = {0.1, 0.9};
                blinkingStartsOn = 1;
                blinkingPatternGuarantee = 1;
            };
            class CollisionWhite2: CollisionWhite1
            {
                name = "light_nav_back_2";
            };
        };
        class Exhausts
        {
            class Exhaust1
            {
                position = "exhaust1";
                direction = "exhaust1_dir";
                effect = "ExhaustsEffectPlaneHP";
                engineIndex = 0;
            };
            class Exhaust2: Exhaust1
            {
                position = "exhaust2";
                direction = "exhaust2_dir";
                engineIndex = 1;
            };
        };
        class WingVortices
        {
            class WingTipLeft
            {
                effectName = "WingVortices";
                position = "light_nav_left";
            };
            class WingTipRight: WingTipLeft
            {
                position = "light_nav_right";
            };
            class BodyLeft
            {
                effectName = "BodyVortices";
                position = "body_vapour_l_s";
            };
            class BodyRight: BodyLeft
            {
                position = "body_vapour_r_s";
            };
        };

        // ---------------------------------------------------------------- звуки, ИЛС
        attenuationEffectType = "PlaneAttenuation";
        #include "sounds.hpp"
        #include "cfgHUD.hpp"

        // ---------------------------------------------------------------- события, ACE
        class EventHandlers: EventHandlers
        {
            init = "_this call rhs_fnc_decalsReadParams";
            hit = "_this call ACH_Su34_fnc_ejectAI";
            class BIS_Randomisation
            {
                init = "if (local (_this select 0)) then {[(_this select 0), """", [], false] call bis_fnc_initVehicle;}";
            };
            class RHS_EventHandlers
            {
                postInit = "_this call rhs_fnc_reapplyTextures";
                incomingMissile = "_this call rhs_fnc_rwr_air";
                engine = "[_this select 0,_this select 1,10] call rhs_fnc_engineStartupDelay";
            };
        };
        ace_cargo_space = 0;
        ace_cargo_hasCargo = 0;
    };

    class ACH_Su34_VVS: ACH_Su34_Base
    {
        scope = 2;
        scopeCurator = 2;
        side = 0;
        faction = "rhs_faction_vvs";
    };


    class ACH_Su34_Wreck: PlaneWreck
    {
        scope = 1;
        author = "ACH";
        displayName = "Су-34 (обломки)";
        model = "\ACH_Su34\ACH_Su34_wreck.p3d";
        typicalCargo[] = {};
        irTarget = 0;
        transportAmmo = 0;
        transportRepair = 0;
        transportFuel = 0;
        transportSoldier = 1;
    };
};

class CfgNonAIVehicles
{
    class ProxyRetex;
    class ProxyACH_Su34_wreck: ProxyRetex       // прокси обломков в LOD Wreck: окраска переходит на обломки
    {
        model = "\ACH_Su34\ACH_Su34_wreck.p3d";
        hiddenSelections[] = {"camo1", "camo2"};
    };
};
