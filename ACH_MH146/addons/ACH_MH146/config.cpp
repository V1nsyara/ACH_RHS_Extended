// ACH_MH146: сгенерирован src/tools/port.js из "JK TOH Medium Helicopters" (joker006). Руками не править.

class CfgPatches
{
    class ACH_MH146
    {
        name = "ACH MH-146 Griffin";
        author = "ACH";
        units[] = {"ACH_MH146_B_Gunship", "ACH_MH146_B_Utility", "ACH_MH146_B_FFV", "ACH_MH146_B_Medevac", "ACH_MH146_B_Wolves_Gunship", "ACH_MH146_B_Wolves_Utility", "ACH_MH146_B_Wolves_FFV", "ACH_MH146_B_Wolves_Medevac", "ACH_MH146_I_Gunship", "ACH_MH146_I_Utility", "ACH_MH146_I_FFV", "ACH_MH146_I_Medevac", "ACH_MH146_I_E_Gunship", "ACH_MH146_I_E_Utility", "ACH_MH146_I_E_FFV", "ACH_MH146_I_E_Medevac", "ACH_MH146_O_Gunship", "ACH_MH146_O_Utility", "ACH_MH146_O_FFV", "ACH_MH146_O_Medevac", "ACH_MH146_O_T_Gunship", "ACH_MH146_O_T_Utility", "ACH_MH146_O_T_FFV", "ACH_MH146_O_T_Medevac", "ACH_MH146_O_TKA_Gunship", "ACH_MH146_O_TKA_Utility", "ACH_MH146_O_TKA_FFV", "ACH_MH146_O_TKA_Medevac"};
        weapons[] = {"ACH_MH146_M134_L", "ACH_MH146_M134_R", "ACH_MH146_weap_TOW"};
        requiredVersion = 2.0;
        requiredAddons[] = {"A3_Air_F_Beta", "rhsusf_c_heavyweapons", "rhsusf_c_airweapons"};
    };
};

// Вооружение на боеприпасах RHS. Вставляется в config.cpp скриптом port.js.

class CfgAmmo
{
    class rhs_ammo_TOW2_AT;
    class rhs_ammo_TOW2A_AT: rhs_ammo_TOW2_AT
    {
        class EventHandlers;
    };
    // TOW-2A RHS (урон, пенетратор, модель, эффекты) с движковым ручным наведением.
    // Скрипт проводного наведения RHS отключён: вне прицела он берёт направление из турели MainTurret,
    // которой у этой машины нет, а пилот стреляет без прицела.
    class ACH_MH146_ammo_TOW2A: rhs_ammo_TOW2A_AT
    {
        class EventHandlers: EventHandlers
        {
            class RHS_Guidance
            {
                fired = "";
            };
        };
    };
};

class CfgMagazines
{
    class rhs_mag_2Rnd_TOW2A;
    class ACH_MH146_PylonRack_2Rnd_TOW2A: rhs_mag_2Rnd_TOW2A
    {
        scope = 2;
        author = "ACH";
        displayName = "BGM-71E TOW-2A";
        ammo = "ACH_MH146_ammo_TOW2A";
        count = 2;
        mass = 100;
        model = "\ACH_MH146\weapons\PylonPod_ACH_MH146_TOW.p3d";
        muzzlePos = "muzzlePos";
        muzzleEnd = "muzzleEnd";
        hardpoints[] = {"ACH_MH146_TOW_PYLON"};
        pylonWeapon = "ACH_MH146_weap_TOW";
    };
};

class CfgWeapons
{
    class rhs_weap_m134_minigun_1;
    // у каждого бортового пулемёта свой класс: свои точки вспышки и гильз
    class ACH_MH146_M134_L: rhs_weap_m134_minigun_1
    {
        class GunParticles
        {
            class FirstEffect
            {
                effectName = "MachineGun1";
                positionName = "z_gunL_muzzle";
                directionName = "z_gunL_chamber";
            };
            class effect1
            {
                effectName = "MachineGunCartridge";
                positionName = "machinegun_eject_pos";
                directionName = "machinegun_eject_dir";
            };
            class RHSUSF_BarrelRefract
            {
                effectName = "RHSUSF_BarrelRefractHeavy";
                positionName = "z_gunL_muzzle";
                directionName = "z_gunL_muzzle";
            };
        };
    };
    class ACH_MH146_M134_R: rhs_weap_m134_minigun_1
    {
        class GunParticles
        {
            class FirstEffect
            {
                effectName = "MachineGun1";
                positionName = "z_gunR_muzzle";
                directionName = "z_gunR_chamber";
            };
            class effect1
            {
                effectName = "MachineGunCartridge";
                positionName = "machinegun_eject_2_pos";
                directionName = "machinegun_eject_2_dir";
            };
            class RHSUSF_BarrelRefract
            {
                effectName = "RHSUSF_BarrelRefractHeavy";
                positionName = "z_gunR_muzzle";
                directionName = "z_gunR_muzzle";
            };
        };
    };
    class rhs_weap_TOW_Launcher;
    class ACH_MH146_weap_TOW: rhs_weap_TOW_Launcher
    {
        scope = 1;
        displayName = "BGM-71 TOW";
        magazines[] = {"ACH_MH146_PylonRack_2Rnd_TOW2A"};
        canLock = 0;
        autoReload = 1;
        magazineReloadTime = 1;
        cursor = "EmptyCursor";
        cursorAim = "missile";
        showAimCursorInternal = 1;
    };
};

class CfgMovesBasic
{
    class DefaultDie;
    class ManActions
    {
        ACH_MH146_GetInLeft = "ACH_MH146_GetInLeft";
        ACH_MH146_GetInRight = "ACH_MH146_GetInRight";
        ACH_MH146_GetOutLeft = "ACH_MH146_GetOutLeft";
        ACH_MH146_GetOutRight = "ACH_MH146_GetOutRight";
        ACH_MH146_Passenger_Right = "ACH_MH146_Passenger_Right";
        ACH_MH146_Pilot = "ACH_MH146_Pilot";
        ACH_MH146_Stretcher = "ACH_MH146_Stretcher";
        ACH_MH146_Passenger_01 = "ACH_MH146_Passenger_01";
        ACH_MH146_Passenger_02 = "ACH_MH146_Passenger_02";
        ACH_MH146_Passenger_03 = "ACH_MH146_Passenger_03";
        ACH_MH146_Gunner_Flir = "ACH_MH146_Gunner_Flir";
        ACH_MH146_Gunner_Hands = "ACH_MH146_Gunner_Hands";
        ACH_MH146_Gunner_Left = "ACH_MH146_Gunner_Left";
        ACH_MH146_Gunner_Right = "ACH_MH146_Gunner_Right";
        ACH_MH146_Passenger_Center = "ACH_MH146_Passenger_Center";
        ACH_MH146_Passenger_Left_01 = "ACH_MH146_Passenger_Left_01";
        ACH_MH146_Passenger_Right_01 = "ACH_MH146_Passenger_Right_01";
        ACH_MH146_Passenger_Left_02 = "ACH_MH146_Passenger_Left_02";
        ACH_MH146_Passenger_Right_02 = "ACH_MH146_Passenger_Right_02";
        ACH_MH146_Side_Passenger_Left_02 = "ACH_MH146_Side_Passenger_Left_02";
        ACH_MH146_Side_Passenger_Right_02 = "ACH_MH146_Side_Passenger_Right_02";
        ACH_MH146_VIP_Passenger_01 = "ACH_MH146_VIP_Passenger_01";
        ACH_MH146_VIP_Passenger_02 = "ACH_MH146_VIP_Passenger_02";
        ACH_MH146_VIP_Passenger_03 = "ACH_MH146_VIP_Passenger_03";
        ACH_MH146_VIP_Passenger_04 = "ACH_MH146_VIP_Passenger_04";
    };
};
class CfgMovesMaleSdr: CfgMovesBasic
{
    class States
    {
        class Crew;
        class ACH_MH146_Anchor: Crew {};
        class ACH_MH146_GetInLeft: Crew
        {
            file = "ACH_MH146\anim\jk_mh_getinleft.rtm";
            speed = 0.49180299;
            looped = 0;
            head = "headNo";
            headBobMode = 1;
            headBobStrength = -0.5;
            soundEnabled = 0;
            disableWeapons = 1;
            enableOptics = 0;
            canPullTrigger = 0;
            connectTo[] = {};
            interpolateTo[] = {};
            collisionShape = "A3\anims_f\data\geom\sdr\geom_empty.p3d";
        };
        class ACH_MH146_GetOutLeft: ACH_MH146_GetInLeft
        {
            file = "ACH_MH146\anim\jk_mh_getoutleft.rtm";
            speed = 0.5;
        };
        class ACH_MH146_GetInRight: ACH_MH146_GetInLeft
        {
            file = "ACH_MH146\anim\jk_mh_getinright.rtm";
            speed = 0.49180299;
        };
        class ACH_MH146_GetOutRight: ACH_MH146_GetInLeft
        {
            file = "ACH_MH146\anim\jk_mh_getoutright.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Pilot_01_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_pilot_01_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Pilot_02_KIA: ACH_MH146_Pilot_01_KIA
        {
            file = "ACH_MH146\anim\jk_mh_pilot_02_kia.rtm";
            speed = 0.625;
        };
        class ACH_MH146_Pilot_03_KIA: ACH_MH146_Pilot_01_KIA
        {
            file = "ACH_MH146\anim\jk_mh_pilot_03_kia.rtm";
            speed = 0.652174;
        };
        class ACH_MH146_Pilot: Crew
        {
            leftHandIKCurve[] = {1};
            rightHandIKCurve[] = {1};
            leftLegIKCurve[] = {1};
            rightLegIKCurve[] = {1};
            file = "ACH_MH146\anim\jk_mh_pilot.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Pilot_01_KIA", 1, "ACH_MH146_Pilot_02_KIA", 1, "ACH_MH146_Pilot_03_KIA", 1};
        };
        class ACH_MH146_Stretcher_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_stretcher_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Stretcher: Crew
        {
            file = "ACH_MH146\anim\jk_mh_stretcher.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Stretcher_KIA", 1};
        };
        class ACH_MH146_Passenger_Right_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_passenger_right_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Passenger_01_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_passenger_01_kia.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Passenger_02_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_passenger_02_kia.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Passenger_03_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_passenger_03_kia.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Passenger_Right: Crew
        {
            file = "ACH_MH146\anim\jk_mh_passenger_right.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Passenger_Right_KIA", 1};
        };
        class ACH_MH146_Passenger_01: ACH_MH146_Passenger_Right
        {
            file = "ACH_MH146\anim\jk_mh_passenger_01.rtm";
            interpolateTo[] = {"ACH_MH146_Passenger_01_KIA", 1};
        };
        class ACH_MH146_Passenger_02: ACH_MH146_Passenger_01
        {
            file = "ACH_MH146\anim\jk_mh_passenger_02.rtm";
            interpolateTo[] = {"ACH_MH146_Passenger_02_KIA", 1};
        };
        class ACH_MH146_Passenger_03: ACH_MH146_Passenger_01
        {
            file = "ACH_MH146\anim\jk_mh_passenger_03.rtm";
            interpolateTo[] = {"ACH_MH146_Passenger_03_KIA", 1};
        };
        class ACH_MH146_Gunner_Flir_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_gunner_flir_kia.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Gunner_Hands_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_gunner_hands_kia.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Gunner_Left_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_gunner_left_kia.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Gunner_Right_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_gunner_right_kia.rtm";
            speed = 0.5;
        };
        class ACH_MH146_Gunner_Flir: Crew
        {
            file = "ACH_MH146\anim\jk_mh_gunner_flir.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Gunner_Flir_KIA", 1};
        };
        class ACH_MH146_Gunner_Hands: ACH_MH146_Gunner_Flir
        {
            file = "ACH_MH146\anim\jk_mh_gunner_hands.rtm";
            interpolateTo[] = {"ACH_MH146_Gunner_Hands_KIA", 1};
        };
        class ACH_MH146_Gunner_Left: ACH_MH146_Gunner_Flir
        {
            file = "ACH_MH146\anim\jk_mh_gunner_left.rtm";
            interpolateTo[] = {"ACH_MH146_Gunner_Left_KIA", 1};
        };
        class ACH_MH146_Gunner_Right: ACH_MH146_Gunner_Flir
        {
            file = "ACH_MH146\anim\jk_mh_gunner_right.rtm";
            interpolateTo[] = {"ACH_MH146_Gunner_Right_KIA", 1};
        };
        class ACH_MH146_VIP_Passenger_01_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_vip_passenger_01_kia.rtm";
            speed = 0.441176;
        };
        class ACH_MH146_VIP_Passenger_02_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_vip_passenger_02_kia.rtm";
            speed = 0.652174;
        };
        class ACH_MH146_VIP_Passenger_03_KIA: ACH_MH146_Passenger_Right_KIA
        {
            file = "ACH_MH146\anim\jk_mh_vip_passenger_03_kia.rtm";
            speed = 0.76923102;
        };
        class ACH_MH146_VIP_Passenger_01: Crew
        {
            file = "ACH_MH146\anim\jk_mh_vip_passenger_01.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_VIP_Passenger_01_KIA", 1, "ACH_MH146_VIP_Passenger_02_KIA", 1, "ACH_MH146_VIP_Passenger_03_KIA", 1};
        };
        class ACH_MH146_VIP_Passenger_02: ACH_MH146_VIP_Passenger_01
        {
            file = "ACH_MH146\anim\jk_mh_vip_passenger_02.rtm";
            speed = 0.160428;
        };
        class ACH_MH146_VIP_Passenger_03: ACH_MH146_VIP_Passenger_01
        {
            file = "ACH_MH146\anim\jk_mh_vip_passenger_03.rtm";
            speed = 0.31914899;
        };
        class ACH_MH146_VIP_Passenger_04: ACH_MH146_VIP_Passenger_01
        {
            file = "ACH_MH146\anim\jk_mh_vip_passenger_04.rtm";
            speed = 0.234375;
        };
        class ACH_MH146_Passenger_Center_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_passenger_center_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Passenger_Center: Crew
        {
            file = "ACH_MH146\anim\jk_mh_passenger_center.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Passenger_Center_KIA", 1};
        };
        class ACH_MH146_Passenger_Left_01_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_passenger_left_01_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Passenger_Left_01: Crew
        {
            file = "ACH_MH146\anim\jk_mh_passenger_left_01.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Passenger_Left_01_KIA", 1};
        };
        class ACH_MH146_Passenger_Left_02_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_passenger_left_02_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Passenger_Left_02: Crew
        {
            file = "ACH_MH146\anim\jk_mh_passenger_left_02.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Passenger_Left_02_KIA", 1};
        };
        class ACH_MH146_Passenger_Right_01_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_passenger_right_01_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Passenger_Right_01: Crew
        {
            file = "ACH_MH146\anim\jk_mh_passenger_right_01.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Passenger_Right_01_KIA", 1};
        };
        class ACH_MH146_Passenger_Right_02_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_passenger_right_02_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Passenger_Right_02: Crew
        {
            file = "ACH_MH146\anim\jk_mh_passenger_right_02.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Passenger_Right_02_KIA", 1};
        };
        class ACH_MH146_Side_Passenger_Left_02_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_side_passenger_left_02_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Side_Passenger_Left_02: Crew
        {
            file = "ACH_MH146\anim\jk_mh_side_passenger_left_02.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Side_Passenger_Left_02_KIA", 1};
        };
        class ACH_MH146_Side_Passenger_Right_02_KIA: DefaultDie
        {
            actions = "DeadActions";
            file = "ACH_MH146\anim\jk_mh_side_passenger_right_02_kia.rtm";
            speed = 0.76923102;
            terminal = 1;
            soundEnabled = 0;
            looped = 0;
            connectTo[] = {"Unconscious", 0.1};
        };
        class ACH_MH146_Side_Passenger_Right_02: Crew
        {
            file = "ACH_MH146\anim\jk_mh_side_passenger_right_02.rtm";
            speed = 1e+010;
            looped = 0;
            interpolateTo[] = {"ACH_MH146_Side_Passenger_Right_02_KIA", 1};
        };
    };
};
class CfgMovesWomen: CfgMovesBasic
{
    class ManActions
    {
        ACH_MH146_GetInLeft = "ACH_MH146_GetInLeft";
        ACH_MH146_GetInRight = "ACH_MH146_GetInRight";
        ACH_MH146_GetOutLeft = "ACH_MH146_GetOutLeft";
        ACH_MH146_GetOutRight = "ACH_MH146_GetOutRight";
        ACH_MH146_Passenger_Right = "ACH_MH146_Passenger_Right";
        ACH_MH146_Pilot = "ACH_MH146_Pilot";
        ACH_MH146_Stretcher = "ACH_MH146_Stretcher";
        ACH_MH146_Passenger_01 = "ACH_MH146_Passenger_01";
        ACH_MH146_Passenger_02 = "ACH_MH146_Passenger_02";
        ACH_MH146_Passenger_03 = "ACH_MH146_Passenger_03";
        ACH_MH146_Gunner_Flir = "ACH_MH146_Gunner_Flir";
        ACH_MH146_Gunner_Hands = "ACH_MH146_Gunner_Hands";
        ACH_MH146_Gunner_Left = "ACH_MH146_Gunner_Left";
        ACH_MH146_Gunner_Right = "ACH_MH146_Gunner_Right";
        ACH_MH146_Passenger_Center = "ACH_MH146_Passenger_Center";
        ACH_MH146_Passenger_Left_01 = "ACH_MH146_Passenger_Left_01";
        ACH_MH146_Passenger_Right_01 = "ACH_MH146_Passenger_Right_01";
        ACH_MH146_Passenger_Left_02 = "ACH_MH146_Passenger_Left_02";
        ACH_MH146_Passenger_Right_02 = "ACH_MH146_Passenger_Right_02";
        ACH_MH146_Side_Passenger_Left_02 = "ACH_MH146_Side_Passenger_Left_02";
        ACH_MH146_Side_Passenger_Right_02 = "ACH_MH146_Side_Passenger_Right_02";
        ACH_MH146_VIP_Passenger_01 = "ACH_MH146_VIP_Passenger_01";
        ACH_MH146_VIP_Passenger_02 = "ACH_MH146_VIP_Passenger_02";
        ACH_MH146_VIP_Passenger_03 = "ACH_MH146_VIP_Passenger_03";
        ACH_MH146_VIP_Passenger_04 = "ACH_MH146_VIP_Passenger_04";
    };
};
class cfgFactionClasses
{
    class ACH_MH146_TKA
    {
        displayName = "Takistan Army";
        priority = 1;
        side = 0;
    };
    class ACH_MH146_Wolves
    {
        displayName = "Wolves PMC";
        priority = 1;
        side = 1;
    };
};
class SensorTemplatePassiveRadar;
class SensorTemplateAntiRadiation;
class SensorTemplateActiveRadar;
class SensorTemplateIR;
class SensorTemplateVisual;
class SensorTemplateMan;
class SensorTemplateLaser;
class SensorTemplateNV;
class DefaultVehicleSystemsDisplayManagerLeft
{
    class components;
};
class DefaultVehicleSystemsDisplayManagerRight
{
    class components;
};
class VehicleSystemsTemplateLeftPilot: DefaultVehicleSystemsDisplayManagerLeft
{
    class components;
};
class VehicleSystemsTemplateRightPilot: DefaultVehicleSystemsDisplayManagerRight
{
    class components;
};
class cfgVehicles
{
    class Air;
    class Helicopter: Air
    {
        class ViewPilot;
        class Turrets;
        class HitPoints
        {
            class HitGlass1;
            class HitGlass2;
            class HitGlass3;
            class HitGlass4;
            class HitGlass5;
            class HitGlass6;
            class HitHull;
            class HitEngine;
            class HitAvionics;
        };
    };
    class Helicopter_Base_F: Helicopter
    {
        class Turrets: Turrets
        {
            class MainTurret;
        };
        class HitPoints: HitPoints
        {
            class HitGlass1;
            class HitGlass2;
            class HitGlass3;
            class HitGlass4;
            class HitGlass5;
            class HitGlass6;
            class HitMissiles;
            class HitHull;
            class HitFuel;
            class HitEngine;
            class HitAvionics;
            class HitVRotor;
            class HitHRotor;
        };
        class AnimationSources;
        class Eventhandlers;
        class ViewOptics;
        class RotorLibHelicopterProperties;
    };
    class Helicopter_Base_H: Helicopter_Base_F
    {
        class ViewOptics;
        class Turrets: Turrets
        {
            class CopilotTurret;
            class MainTurret;
        };
        class AnimationSources;
        class HitPoints: HitPoints
        {
            class HitHull;
            class HitFuel;
            class HitAvionics;
            class HitMissiles;
            class HitEngine;
            class HitHRotor;
            class HitVRotor;
            class HitGlass1;
            class HitGlass2;
            class HitGlass3;
            class HitGlass4;
            class HitGlass5;
            class HitGlass6;
        };
        class CargoTurret;
        class RotorLibHelicopterProperties;
        class Eventhandlers;
        class UserActions;
        class Components;
        class Reflectors
        {
            class Right;
        };
    };
    class ACH_MH146_Base: Helicopter_Base_H
    {
        author = "joker006, ACH";
        scope = 0;
        editorSubcategory = "EdSubcat_Helicopters";
        mapSize = 14;
        icon = "ACH_MH146\data\ui\icon_heli_medium01_ca.paa";
        picture = "ACH_MH146\data\ui\picture_heli_medium01_ca.paa";
        forceInGarage = 0;
        bodyFrictionCoef = 0.60000002;
        backrotorforcecoef = 0.60000002;
        backRotorSpeed = 6.0999999;
        cyclicAsideForceCoef = 0.55000001;
        cyclicForwardForceCoef = 0.5;
        driveOnComponent[] = {"Skids"};
        fuelCapacity = 781;
        fuelConsumptionRate = 0.090000004;
        gForceShakeAttenuation = 0.30000001;
        liftForceCoef = 1.3;
        mainBladeRadius = 8.1999998;
        mainRotorSpeed = 1.2;
        minGForce = 0.050000001;
        maxGForce = 0.1;
        maxFordingDepth = 1;
        maxSpeed = 223;
        selectionhrotormove = "main rotor blur";
        selectionhrotorstill = "main rotor static";
        selectionvrotormove = "tail rotor blur";
        selectionvrotorstill = "tail rotor static";
        sensitivity = 0.5;
        tailBladeRadius = 1.5;
        washDownStrength = "0.9f";
        driverAction = "ACH_MH146_Pilot";
        driverCompartments = "Compartment1";
        driverDoor = "DoorR1_Open";
        driverInAction = "ACH_MH146_Pilot";
        driverOpticsModel = "";
        GetInAction = "pilot_Heli_Light_02_Enter";
        GetOutAction = "pilot_Heli_Light_02_Exit";
        hideWeaponsDriver = 1;
        showCrewAim = 0;
        memoryPointsGetInDriver = "pos driver";
        memoryPointsGetInDriverDir = "pos driver dir";
        memoryPointsGetInDriverPrecise = "pos driver";
        preciseGetInOut = 1;
        driverLeftHandAnimName = "lever_pilot";
        driverRightHandAnimName = "stick_pilot";
        driverLeftLegAnimName = "pedal_left_pilot";
        driverRightLegAnimName = "pedal_right_pilot";
        threat[] = {0.40000001, 0, 0};
        armor = 50;
        armorStructural = 50;
        crewCrashProtection = 0.2;
        damageResistance = 0.01039;
        destrType = "DestructWreck";
        epeImpulseDamageCoef = 20;
        hullDamageCauseExplosion = 1;
        hullExplosionDelay[] = {10, 20};
        maximumLoad = 4309.1279;
        slingLoadMemoryPoint = "slingLoad0";
        slingLoadMaxCargoMass = 1900;
        memoryPointSupply = "doplnovani";
        supplyRadius = 2;
        slingLoadCargoMemoryPoints[] = {"slingLoadCargo1", "slingLoadCargo2", "slingLoadCargo3", "slingLoadCargo4"};
        irScanRangeMin = 100;
        irScanRangeMax = 1000;
        irScanToEyeFactor = 2;
        radarType = 8;
        driverCanSee = "2 + 4 + 8 + 16";
        extCameraPosition[] = {0, 2, -17};
        tf_hasLRradio = 0;
        tf_isolatedAmount = 0.30000001;
        class VehicleTransport
        {
            class Cargo
            {
                parachuteClass = "B_Parachute_02_F";
                parachuteHeightLimit = 5;
                canBeTransported = 1;
                dimensions[] = {"bbox_1_1_pos", "bbox_1_2_pos"};
            };
        };
        class TransportItems
        {
            class _xx_FirstAidKit
            {
                name = "FirstAidKit";
                count = 1;
            };
        };
        class TransportWeapons {};
        class TransportMagazines {};
        class TransportBackpacks {};
        class RotorLibHelicopterProperties: RotorLibHelicopterProperties
        {
            RTDconfig = "ACH_MH146\rtd_heli_medium_01.xml";
            defaultCollective = 0.68000001;
            autoHoverCorrection[] = {4, -3.3, 0};
            maxTorque = 2700;
            stressDamagePerSec = 0.0033333332;
            retreatBladeStallWarningSpeed = 87.5;
            maxHorizontalStabilizerLeftStress = 10000;
            maxHorizontalStabilizerRightStress = 10000;
            maxVerticalStabilizerStress = 10000;
            horizontalWingsAngleCollMin = 0;
            horizontalWingsAngleCollMax = 0;
            maxMainRotorStress = 110000;
            maxTailRotorStress = 25000;
        };
        startDuration = 10;
        unitInfoTypeRTD = "RscUnitInfoAirRTDFullDigital";
        class MFD {};
        class HitPoints: HitPoints
        {
            class HitGlass1
            {
                armor = -52;
                explosionShielding = 2;
                name = "HitGlass1";
                material = -1;
                passThrough = 0;
                visual = "glass1";
                radius = 0.2;
            };
            class HitGlass2: HitGlass1
            {
                name = "HitGlass2";
                visual = "glass2";
            };
            class HitGlass3: HitGlass1
            {
                name = "HitGlass3";
                visual = "glass3";
            };
            class HitGlass4: HitGlass1
            {
                name = "HitGlass4";
                visual = "glass4";
            };
            class HitGlass5: HitGlass1
            {
                name = "HitGlass5";
                visual = "glass5";
            };
            class HitGlass6: HitGlass1
            {
                name = "HitGlass6";
                visual = "glass6";
            };
            class HitGlass7: HitGlass1
            {
                name = "HitGlass7";
                visual = "glass7";
            };
            class HitGlass8: HitGlass1
            {
                name = "HitGlass8";
                visual = "glass8";
            };
            class HitGlass9: HitGlass1
            {
                name = "HitGlass9";
                visual = "glass9";
            };
            class HitGlass10: HitGlass1
            {
                name = "HitGlass10";
                visual = "glass10";
            };
            class HitGlass11: HitGlass1
            {
                name = "HitGlass11";
                visual = "glass11";
            };
            class HitGlass12: HitGlass1
            {
                name = "HitGlass12";
                visual = "glass12";
            };
            class HitGlass13: HitGlass1
            {
                name = "HitGlass13";
                visual = "glass13";
            };
            class HitGlass14: HitGlass1
            {
                name = "HitGlass14";
                visual = "glass14";
            };
            class HitHull: HitHull
            {
                name = "hit_hull";
                visual = "zbytek";
                armor = -120;
                minimalHit = -0.1;
                passThrough = 1;
                explosionShielding = 1;
            };
            class HitFuel: HitFuel
            {
                name = "hit_fuel";
                visual = "";
                armor = -90;
                minimalHit = 0.05;
                passThrough = 0.5;
                explosionShielding = 1;
            };
            class HitVRotor: HitVRotor
            {
                visual = "mala vrtule staticka";
                armor = 3;
                radius = 0.050000001;
                explosionShielding = 0.5;
            };
            class HitHRotor: HitHRotor
            {
                visual = "velka vrtule staticka";
                armor = 3;
                radius = 0.2;
                explosionShielding = 0.5;
                class DestructionEffects
                {
                    ammoExplosionEffect = "";
                    class ACH_MH146_LaptopSparksMR
                    {
                        simulation = "particles";
                        type = "LaptopSparks";
                        position = "mrSparks";
                        intensity = 0.5;
                        interval = 1;
                        lifeTime = 2;
                    };
                };
            };
            class HitAvionics: HitAvionics
            {
                armor = 2;
                visual = "";
                name = "elektronika";
                radius = 0.050000001;
                explosionShielding = 0.5;
                class DestructionEffects
                {
                    ammoExplosionEffect = "";
                    class ACH_MH146_LaptopSparks
                    {
                        simulation = "particles";
                        type = "LaptopSparks";
                        position = "sparks";
                        intensity = 0.5;
                        interval = 1;
                        lifeTime = 60;
                    };
                };
            };
            class HitEngine: HitEngine
            {
                armor = -80;
                name = "hit_engine";
                passThrough = 0;
                minimalHit = -0.05;
                explosionShielding = 0.7;
                radius = 0.27000001;
                class DestructionEffects
                {
                    ammoExplosionEffect = "";
                    class ACH_MH146_Engine_Smoke
                    {
                        simulation = "particles";
                        type = "SmallWreckSmoke";
                        position = "mrSparks";
                        intensity = 0.5;
                        interval = 1;
                        lifeTime = 60;
                    };
                    class ACH_MH146_Engine_Smoke_small_1: ACH_MH146_Engine_Smoke
                    {
                        type = "WeaponWreckSmoke";
                        position = "engine_smoke_1";
                    };
                    class ACH_MH146_Engine_Smoke_small_2: ACH_MH146_Engine_Smoke_small_1
                    {
                        position = "engine_smoke_2";
                    };
                    class ACH_MH146_Engine_Smoke_small_3: ACH_MH146_Engine_Smoke_small_1
                    {
                        position = "engine_smoke_3";
                    };
                };
            };
        };
        class AnimationSources: AnimationSources
        {
            class AddCargohook
            {
                displayName = "Hide Cargo Hook";
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
            class AddCargoHook_cover
            {
                displayName = "Hide Cargo Hook Cover";
                source = "user";
                animPeriod = 1;
                initPhase = 0;
                isComponent = 1;
            };
            class AddWinch
            {
                displayName = "Hide Winch";
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
            class DoorL1_Open
            {
                source = "door";
                sound = "MetalDoorsSound";
                animPeriod = 0.60000002;
            };
            class DoorL2_Open
            {
                source = "user";
                sound = "MetalDoorsSound";
                animPeriod = 0.60000002;
                initPhase = 0;
            };
            class DoorL3_Open
            {
                source = "door";
                sound = "RollDoorsSound";
                animPeriod = 1;
                initPhase = 0;
            };
            class DoorR1_Open: DoorL1_Open {};
            class DoorR2_Open: DoorL2_Open {};
            class DoorR3_Open: DoorL3_Open {};
            class DoorL2_Hide
            {
                source = "user";
                animPeriod = 1;
                initPhase = 0;
                displayName = "Remove Left Auxiliary Door";
            };
            class DoorR2_Hide: DoorL2_Hide
            {
                displayName = "Remove Right Auxiliary Door";
            };
            class DoorL3_Hide: DoorL2_Hide
            {
                displayName = "Remove Left Rear Door";
            };
            class DoorR3_Hide: DoorL2_Hide
            {
                displayName = "Remove Right Rear Door";
            };
            class DoorL1_Hide: DoorL2_Hide
            {
                displayName = "Remove Co-pilot Door";
            };
            class DoorR1_Hide: DoorL2_Hide
            {
                displayName = "Remove Pilot Door";
            };
            class Inspect_Panel1_1
            {
                source = "door";
                sound = "ServoDoorsSound";
                animPeriod = 1;
                initPhase = 0;
            };
            class Inspect_Panel2_1: Inspect_Panel1_1 {};
            class RotorCover_Hide
            {
                displayName = "Remove Main Rotor Cover";
                source = "user";
                animPeriod = 1;
                initphase = 0;
            };
            class HitGlass1
            {
                source = "Hit";
                hitpoint = "HitGlass1";
                raw = 1;
            };
            class HitGlass2
            {
                source = "Hit";
                hitpoint = "HitGlass2";
                raw = 1;
            };
            class HitGlass3
            {
                source = "Hit";
                hitpoint = "HitGlass3";
                raw = 1;
            };
            class HitGlass4
            {
                source = "Hit";
                hitpoint = "HitGlass4";
                raw = 1;
            };
            class HitGlass5
            {
                source = "Hit";
                hitpoint = "HitGlass5";
                raw = 1;
            };
            class HitGlass6
            {
                source = "Hit";
                hitpoint = "HitGlass6";
                raw = 1;
            };
            class HitGlass7
            {
                source = "Hit";
                hitpoint = "HitGlass7";
                raw = 1;
            };
            class HitGlass8
            {
                source = "Hit";
                hitpoint = "HitGlass8";
                raw = 1;
            };
            class HitGlass9
            {
                source = "Hit";
                hitpoint = "HitGlass9";
                raw = 1;
            };
            class HitGlass10
            {
                source = "Hit";
                hitpoint = "HitGlass10";
                raw = 1;
            };
            class HitGlass11
            {
                source = "Hit";
                hitpoint = "HitGlass11";
                raw = 1;
            };
            class HitGlass12
            {
                source = "Hit";
                hitpoint = "HitGlass12";
                raw = 1;
            };
            class HitGlass13
            {
                source = "Hit";
                hitpoint = "HitGlass13";
                raw = 1;
            };
            class HitGlass14
            {
                source = "Hit";
                hitpoint = "HitGlass14";
                raw = 1;
            };
        };
        class UserActions: UserActions
        {
            class DoorL1_Open
            {
                displayName = "Open Co-pilot door";
                displayNameDefault = "<img image='\A3\Ui_f\data\IGUI\Cfg\Actions\open_door_ca.paa' size='2.5' />";
                position = "pos driver";
                radius = 15;
                showwindow = 0;
                condition = "this doorPhase 'DoorL1_Open' == 0 and (alive this) and player in this;";
                statement = "this animateDoor ['DoorL1_Open', 1];";
                onlyforplayer = 1;
            };
            class DoorL2_Open: DoorL1_Open
            {
                displayName = "Open left auxiliary door";
                position = "action_doorL2";
                condition = "((this animationPhase 'DoorL2_Open') == 0) && (alive this)";
                statement = "this animate ['DoorL2_Open', 1]";
            };
            class DoorR1_Open: DoorL1_Open
            {
                displayName = "Open Pilot door";
                position = "action_doorR1";
                condition = "((this DoorPhase 'DoorR1_Open') == 0) && (alive this)";
                statement = "this animatedoor ['DoorR1_Open', 1]";
            };
            class DoorR2_Open: DoorL1_Open
            {
                displayName = "Open right auxiliary door";
                position = "action_doorR2";
                condition = "((this animationPhase 'DoorR2_Open') == 0) && (alive this)";
                statement = "this animate ['DoorR2_Open', 1]";
            };
            class DoorL1_Close: DoorL1_Open
            {
                displayName = "Close Co-pilot door";
                condition = "this doorPhase 'DoorL1_Open' > 0 and (alive this) and player in this;";
                statement = "this animateDoor ['DoorL1_Open', 0];";
            };
            class DoorL2_Close: DoorL1_Close
            {
                displayName = "Close left auxiliary door";
                position = "action_doorL2_front";
                condition = "((this animationPhase 'DoorL2_Open') > 0) && (alive this)";
                statement = "this animate ['DoorL2_Open', 0]";
            };
            class DoorR1_Close: DoorL1_Close
            {
                displayName = "Close Pilot door";
                position = "action_doorR1";
                condition = "((this DoorPhase 'DoorR1_Open') > 0) && (alive this)";
                statement = "this animatedoor ['DoorR1_Open', 0]";
            };
            class DoorR2_Close: DoorL1_Close
            {
                displayName = "Close right auxiliary door";
                position = "action_doorR2";
                condition = "((this animationPhase 'DoorR2_Open') > 0) && (alive this)";
                statement = "this animate ['DoorR2_Open', 0]";
            };
            class Inspect_Panel1_1_Open
            {
                displayName = "Open Inspection Panel Left";
                position = "pos driver";
                radius = 15;
                showwindow = 0;
                condition = "this doorPhase 'Inspect_Panel1_1' == 0 and (alive this) and player in this;";
                statement = "this animateDoor ['Inspect_Panel1_1', 1];";
                onlyforplayer = 1;
            };
            class Inspect_Panel3_1_Close: Inspect_Panel1_1_Open
            {
                displayName = "Close Inspection Panel Left";
                condition = "this doorPhase 'Inspect_Panel1_1' > 0 and (alive this) and player in this;";
                statement = "this animateDoor ['Inspect_Panel1_1', 0];";
            };
            class Inspect_Panel2_1_Open: Inspect_Panel1_1_Open
            {
                displayName = "Open Inspection Panel Right";
                condition = "this doorPhase 'Inspect_Panel2_1' == 0 and (alive this) and player in this;";
                statement = "this animateDoor ['Inspect_Panel2_1', 1];";
            };
            class Inspect_Panel2_1_Close: Inspect_Panel1_1_Open
            {
                displayName = "Close Inspection Panel Right";
                condition = "this doorPhase 'Inspect_Panel2_1' > 0 and (alive this) and player in this;";
                statement = "this animateDoor ['Inspect_Panel2_1', 0];";
            };
        };
        class Damage
        {
            tex[] = {};
            mat[] = {"ACH_MH146\data\heli_medium01_ext.rvmat", "ACH_MH146\data\heli_medium01_ext_damage.rvmat", "ACH_MH146\data\heli_medium01_ext_destruct.rvmat", "ACH_MH146\data\heli_medium01_ext1.rvmat", "ACH_MH146\data\heli_medium01_ext1_damage.rvmat", "ACH_MH146\data\heli_medium01_ext1_destruct.rvmat", "ACH_MH146\data\heli_medium01_main.rvmat", "ACH_MH146\data\heli_medium01_main_damage.rvmat", "ACH_MH146\data\heli_medium01_main_destruct.rvmat", "ACH_MH146\data\heli_medium01_cockpit1.rvmat", "ACH_MH146\data\heli_medium01_cockpit1_damage.rvmat", "ACH_MH146\data\heli_medium01_cockpit1_damage.rvmat", "ACH_MH146\data\heli_medium01_cockpit2.rvmat", "ACH_MH146\data\heli_medium01_cockpit2_damage.rvmat", "ACH_MH146\data\heli_medium01_cockpit2_damage.rvmat", "ACH_MH146\data\heli_medium01_cockpit3.rvmat", "ACH_MH146\data\heli_medium01_cockpit3_damage.rvmat", "ACH_MH146\data\heli_medium01_cockpit3_damage.rvmat", "ACH_MH146\data\heli_medium01_glass.rvmat", "ACH_MH146\data\heli_medium01_glass_damage.rvmat", "ACH_MH146\data\heli_medium01_glass_damage.rvmat", "ACH_MH146\data\heli_medium01_in.rvmat", "ACH_MH146\data\heli_medium01_in_damage.rvmat", "ACH_MH146\data\heli_medium01_in_destruct.rvmat", "a3\data_f\default.rvmat", "a3\data_f\default.rvmat", "a3\data_f\default_destruct.rvmat"};
        };
        class Reflectors
        {
            class Right
            {
                color[] = {7000, 7500, 10000};
                ambient[] = {70, 75, 100};
                intensity = 50;
                size = 1;
                innerAngle = 20;
                outerAngle = 135;
                coneFadeCoef = 10;
                position = "landingLight01_pos";
                direction = "landingLight01_dir";
                hitpoint = "landingLight01_pos";
                selection = "landingLight01_pos";
                useFlare = 1;
                flareSize = 15;
                flareMaxDistance = 300;
                dayLight = 0;
                class Attenuation
                {
                    start = 0;
                    constant = 0;
                    linear = 1;
                    quadratic = 1;
                    hardLimitStart = 100;
                    hardLimitEnd = 200;
                };
            };
        };
        class MarkerLights
        {
            class GreenStill
            {
                activeLight = 0;
                color[] = {0, 0.80000001, 0};
                ambient[] = {0, 0.079999998, 0};
                intensity = 55;
                blinking = 0;
                brightness = 0.0099999998;
                flareSize = 0.5;
                name = "zeleny pozicni";
                useFlare = 1;
                drawLight = 1;
                drawLightSize = 0.25;
                drawLightCenterSize = 0.079999998;
            };
            class RedStill: GreenStill
            {
                color[] = {0.80000001, 0, 0};
                ambient[] = {0.079999998, 0, 0};
                name = "cerveny pozicni";
            };
            class Red_Interior
            {
                name = "Interior_Red";
                color[] = {0.89999998, 0.15000001, 0.1};
                ambient[] = {0.090000004, 0.015, 0.0099999998};
                intensity = 800;
                blinking = 0;
                blinkingPattern[] = {0.1, 0.89999998};
                blinkingPatternGuarantee = 0;
                drawLightSize = 0;
                drawLightCenterSize = 0;
                class Attenuation
                {
                    start = 0;
                    constant = 0;
                    linear = 25;
                    quadratic = 50;
                    hardLimitStart = 0;
                    hardLimitEnd = 25;
                };
            };
            class WhiteStill: GreenStill
            {
                color[] = {1, 1, 1};
                ambient[] = {0.1, 0.1, 0.1};
                name = "bily pozicni";
            };
            class RedBlinking: GreenStill
            {
                name = "cerveny pozicni blik";
                blinking = 1;
                color[] = {0.89999998, 0.15000001, 0.1};
                ambient[] = {0.090000004, 0.015, 0.0099999998};
            };
        };
        class pilotCamera
        {
            class OpticsIn
            {
                class Wide
                {
                    opticsDisplayName = "W";
                    initAngleX = 0;
                    minAngleX = 0;
                    maxAngleX = 0;
                    initAngleY = 0;
                    minAngleY = 0;
                    maxAngleY = 0;
                    initFov = 0.5;
                    minFov = 0.5;
                    maxFov = 0.5;
                    visionMode[] = {"Normal", "NVG", "TI"};
                    thermalMode[] = {0, 1};
                    gunnerOpticsModel = "A3\drones_f\Weapons_F_Gamma\Reticle\UAV_Optics_Gunner_wide_F.p3d";
                };
                showMiniMapInOptics = 1;
                showUAVViewpInOptics = 1;
                showSlingLoadManagerInOptics = 1;
            };
            minTurn = 0;
            maxTurn = 0;
            initTurn = 0;
            minElev = 80;
            maxElev = 80;
            initElev = 80;
            maxXRotSpeed = 0.5;
            maxYRotSpeed = 0.5;
            pilotOpticsShowCursor = 1;
            controllable = 0;
        };
        class Exhausts
        {
            class Exhaust1
            {
                direction = "exhaust1_dir";
                effect = "ExhaustsEffectHeliBig";
                position = "exhaust1";
            };
            class Exhaust2
            {
                direction = "exhaust2_dir";
                effect = "ExhaustsEffectHeliBig";
                position = "exhaust2";
            };
        };
        class Turrets: Turrets
        {
            class CopilotTurret: MainTurret
            {
                CanEject = 0;
                memoryPointsGetInGunner = "pos codriver";
                memoryPointsGetInGunnerDir = "pos codriver dir";
                gunnerAction = "ACH_MH146_Pilot";
                gunnerInAction = "ACH_MH146_Pilot";
                gunnerGetInAction = "copilot_Heli_Light_02_Enter";
                gunnerGetOutAction = "copilot_Heli_Light_02_Exit";
                GunnerDoor = "DoorL1_Open";
                gunnerName = "Co-Pilot";
                gunnerLeftHandAnimName = "lever_copilot";
                gunnerRightHandAnimName = "stick_copilot";
                gunnerLeftLegAnimName = "pedal_left_copilot";
                gunnerRightLegAnimName = "pedal_right_copilot";
                proxyIndex = 1;
                LODTurnedIn = 1100;
                LODTurnedOut = 1100;
                gunnerCompartments = "Compartment1";
                proxyType = "CPGunner";
                minElev = -40;
                maxElev = 20;
                initElev = 0;
                minTurn = -120;
                maxTurn = 120;
                initTurn = 0;
                isCopilot = 1;
                body = "";
                gun = "";
                soundServo[] = {"db-40", 1};
                weapons[] = {};
                magazines[] = {};
                gunBeg = "";
                gunEnd = "";
                gunnerOpticsModel = "";
                memoryPointGunnerOptics = "";
                gunnerOutOpticsShowCursor = 1;
                gunnerOpticsShowCursor = 0;
                primaryGunner = 0;
                preciseGetInOut = 1;
                memoryPointsGetInGunnerPrecise = "pos codriver";
                class ViewOptics
                {
                    initAngleX = 0;
                    minAngleX = -30;
                    maxAngleX = 30;
                    initAngleY = 0;
                    minAngleY = -100;
                    maxAngleY = 100;
                    initFov = 0.69999999;
                    minFov = 0.25;
                    maxFov = 1.1;
                };
                class Components
                {
                    class VehicleSystemsDisplayManagerComponentLeft: DefaultVehicleSystemsDisplayManagerLeft
                    {
                        class VehicleDriverDisplay
                        {
                            componentType = "TransportFeedDisplayComponent";
                            source = "Driver";
                        };
                    };
                    class VehicleSystemsDisplayManagerComponentRight: DefaultVehicleSystemsDisplayManagerRight
                    {
                        class VehicleDriverDisplay
                        {
                            componentType = "TransportFeedDisplayComponent";
                            source = "Driver";
                        };
                    };
                };
            };
        };
        class Components: Components
        {
            class VehicleSystemsDisplayManagerComponentLeft: DefaultVehicleSystemsDisplayManagerLeft
            {
                class VehicleDriverDisplay
                {
                    componentType = "TransportFeedDisplayComponent";
                    source = "Driver";
                };
            };
            class VehicleSystemsDisplayManagerComponentRight: DefaultVehicleSystemsDisplayManagerRight
            {
                class VehicleDriverDisplay
                {
                    componentType = "TransportFeedDisplayComponent";
                    source = "Driver";
                };
            };
        };
        availableForSupportTypes[] = {"Drop", "Transport"};
        attenuationEffectType = "OpenHeliAttenuation";
        emptySound[] = {"", 0, 1};
        soundGeneralCollision1[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_default_int_1", 1, 1, 100};
        soundGeneralCollision2[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_default_int_2", 1, 1, 100};
        soundGeneralCollision3[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_default_int_3", 1, 1, 100};
        soundCrashes[] = {"soundGeneralCollision1", 0.33000001, "soundGeneralCollision2", 0.33000001, "soundGeneralCollision3", 0.33000001};
        soundLandCrashes[] = {"emptySound", 0};
        soundBuildingCrash[] = {"soundGeneralCollision1", 1, "soundGeneralCollision2", 1, "soundGeneralCollision3", 1};
        soundArmorCrash[] = {"soundGeneralCollision1", 1, "soundGeneralCollision2", 1, "soundGeneralCollision3", 1};
        soundWoodCrash[] = {"soundGeneralCollision1", 1, "soundGeneralCollision2", 1, "soundGeneralCollision3", 1};
        soundBushCollision1[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_bush_int_1", 1, 1, 100};
        soundBushCollision2[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_bush_int_2", 1, 1, 100};
        soundBushCollision3[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_bush_int_3", 1, 1, 100};
        soundBushCrash[] = {"soundBushCollision1", 0.33000001, "soundBushCollision2", 0.33000001, "soundBushCollision3", 0.33000001};
        soundWaterCollision1[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_water_ext_1", 1, 1, 100};
        soundWaterCollision2[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_coll_water_ext_2", 1, 1, 100};
        soundWaterCrashes[] = {"soundWaterCollision1", 0.5, "soundWaterCollision2", 0.5};
        soundDammage[] = {"A3\Sounds_F\vehicles\crashes\helis\Heli_crash_default_int_1", 10, 1};
        soundGetIn[] = {"A3\Sounds_F\vehicles\air\Heli_Light_03\open", 1, 1};
        soundGetOut[] = {"A3\Sounds_F\vehicles\air\Heli_Light_03\close", 1, 1, 50};
        soundEngineOnInt[] = {"ACH_MH146\data\sounds\medium_int_starter_start", 0.39810717, 1};
        soundEngineOnExt[] = {"ACH_MH146\data\sounds\medium_ext_starter_start", 2.5118864, 1, 600};
        soundEngineOffInt[] = {"ACH_MH146\data\sounds\medium_int_starter_stop", 0.39810717, 1};
        soundEngineOffExt[] = {"ACH_MH146\data\sounds\medium_ext_starter_stop", 2.5118864, 1, 600};
        soundLocked[] = {"\A3\Sounds_F\weapons\Rockets\locked_1", 1, 1};
        soundIncommingMissile[] = {"\A3\Sounds_F\vehicles\air\noises\alarm_locked_by_missile_2", 0.31622776, 1};
        rotorDamageInt[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_rotor_int_open_1", 1, 1};
        rotorDamageOut[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_rotor_ext_1", 2.5118811, 150};
        rotorDamage[] = {"rotorDamageInt", "rotorDamageOut"};
        tailDamageInt[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_tail", 1, 1};
        tailDamageOut[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_tail", 1, 1, 300};
        tailDamage[] = {"tailDamageInt", "tailDamageOut"};
        landingSoundInt0[] = {"A3\Sounds_F\vehicles\air\noises\landing_wheels_small_int1", 1, 1, 100};
        landingSoundInt1[] = {"A3\Sounds_F\vehicles\air\noises\landing_wheels_small_int2", 1, 1, 100};
        landingSoundInt[] = {"landingSoundInt0", 0.5, "landingSoundInt1", 0.5};
        landingSoundOut0[] = {"A3\Sounds_F\vehicles\air\noises\landing_wheels_ext1", 1.7782794, 1, 100};
        landingSoundOut1[] = {"A3\Sounds_F\vehicles\air\noises\landing_wheels_ext2", 1.7782794, 1, 100};
        landingSoundOut[] = {"landingSoundOut0", 0.5, "landingSoundOut1", 0.5};
        slingCargoAttach0[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineDownEndINT", 1, 1};
        slingCargoAttach1[] = {"A3\Sounds_F\vehicles\air\noises\SL_1hookLock", 1.7782794, 1, 200};
        slingCargoAttach[] = {"slingCargoAttach0", "slingCargoAttach1"};
        slingCargoDetach0[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineUpEndINT", 1, 1};
        slingCargoDetach1[] = {"A3\Sounds_F\vehicles\air\noises\SL_1hookUnlock", 1.7782794, 1, 200};
        slingCargoDetach[] = {"slingCargoDetach0", "slingCargoDetach1"};
        slingCargoDetachAir0[] = {"A3\Sounds_F\vehicles\air\noises\SL_unhook_air_int", 1, 1};
        slingCargoDetachAir1[] = {"A3\Sounds_F\vehicles\air\noises\SL_unhook_air_ext", 1, 1, 300};
        slingCargoDetachAir[] = {"slingCargoDetach0", "slingCargoDetach1"};
        slingCargoRopeBreak0[] = {"A3\Sounds_F\vehicles\air\noises\SL_rope_break_int", 1, 1};
        slingCargoRopeBreak1[] = {"A3\Sounds_F\vehicles\air\noises\SL_rope_break_ext", 1, 1, 200};
        slingCargoRopeBreak[] = {"slingCargoDetach0", "slingCargoDetach1"};
        gearUpExt[] = {"A3\Sounds_F\vehicles\air\Heli_Transport_01\gear_up_OUT", 1, 1, 1000};
        gearUpInt[] = {"A3\Sounds_F\vehicles\air\Heli_Transport_01\gear_up_IN", 1, 1, 100};
        gearUp[] = {"gearUpInt", "gearUpExt"};
        gearDownInt[] = {"A3\Sounds_F\vehicles\air\Heli_Transport_01\gear_down_IN", 1, 1, 100};
        gearDownExt[] = {"A3\Sounds_F\vehicles\air\Heli_Transport_01\gear_down_OUT", 1, 1, 1000};
        gearDown[] = {"gearDownInt", "gearDownExt"};
        class Sounds
        {
            class EngineExt
            {
                sound[] = {"ACH_MH146\data\sounds\medium_ext_engine_1a_full", 1.7782794, 1, 700};
                frequency = "rotorSpeed";
                volume = "camPos*((rotorSpeed-0.72)*4)";
            };
            class RotorExt
            {
                sound[] = {"ACH_MH146\data\sounds\medium-rotor-ext-full2", 1.4125376, 1, 1100};
                frequency = "rotorSpeed * (1-rotorThrust/5)";
                volume = "camPos*(0 max (rotorSpeed-0.1))*(1 + rotorThrust)";
            };
            class RotorNoiseExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\Heli_Light_03\rotor_swist", 1, 1, 300};
                frequency = 1;
                volume = "camPos * (rotorThrust factor [0.7, 0.9])";
                cone[] = {0.69999999, 1.3, 1, 0};
            };
            class EngineInt
            {
                sound[] = {"ACH_MH146\data\sounds\medium_int_engine_1a_full", 1, 1};
                frequency = "rotorSpeed";
                volume = "(1-camPos)*((rotorSpeed-0.75)*4)";
            };
            class RotorInt
            {
                sound[] = {"ACH_MH146\data\sounds\medium-rotor-int-full2", 1.7782794, 1};
                frequency = "rotorSpeed * (1-rotorThrust/5)";
                volume = "(1-camPos)*(0 max (rotorSpeed*rotorSpeed-0.1))*(1 + rotorThrust)";
            };
            class TransmissionDamageExt_phase1
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_ext_1", 1, 1, 150};
                frequency = "0.66 + rotorSpeed / 3";
                volume = "camPos * (transmissionDamage factor [0.3, 0.35]) * (transmissionDamage factor [0.5, 0.45]) * (rotorSpeed factor [0.2, 0.5])";
            };
            class TransmissionDamageExt_phase2
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_ext_2", 1, 1, 150};
                frequency = "0.66 + rotorSpeed / 3";
                volume = "camPos * (transmissionDamage factor [0.45, 0.5]) * (rotorSpeed factor [0.2, 0.5])";
            };
            class TransmissionDamageInt_phase1
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_int_1", 1, 1, 150};
                frequency = "0.66 + rotorSpeed / 3";
                volume = "(1 - camPos) * (transmissionDamage factor [0.3, 0.35]) * (transmissionDamage factor [0.5, 0.45]) * (rotorSpeed factor [0.2, 0.5])";
            };
            class TransmissionDamageInt_phase2
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_int_2", 1, 1, 150};
                frequency = "0.66 + rotorSpeed / 3";
                volume = "(1 - camPos) * (transmissionDamage factor [0.45, 0.5]) * (rotorSpeed factor [0.2, 0.5])";
            };
            class damageAlarmInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_opfor", 0.31622776, 1};
                frequency = 1;
                volume = "engineOn * (1 - camPos) * ( 1 - ((transmissionDamage factor [0.61, 0.60]) * (motorDamage factor [0.61, 0.60]) * (rotorDamage factor [0.51, 0.50]))) * (rotorSpeed factor [0.0, 0.001])";
            };
            class damageAlarmExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_opfor", 0.22387211, 1, 20};
                frequency = 1;
                volume = "engineOn * camPos * ( 1 - ((transmissionDamage factor [0.61, 0.60]) * (motorDamage factor [0.61, 0.60]) * (rotorDamage factor [0.51, 0.50]))) * (rotorSpeed factor [0, 0.001])";
            };
            class rotorLowAlarmInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_rotor_low", 0.31622776, 1};
                frequency = 1;
                volume = "engineOn * (1 - camPos) * (rotorSpeed factor [0.9, 0.8999]) * (rotorSpeed factor [-0.5, 1]) * (speed factor [3, 3.01])";
            };
            class rotorLowAlarmExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_rotor_low", 0.22387211, 1, 20};
                frequency = 1;
                volume = "engineOn * camPos * (rotorSpeed factor [0.9, 0.8999]) * (rotorSpeed factor [-0.5, 1]) * (speed factor [3, 3.01])";
            };
            class scrubLandInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubLandInt_open", 1, 1, 100};
                frequency = 1;
                volume = "2 * (1-camPos) * (scrubLand factor[0.02, 0.05])";
            };
            class scrubLandExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubLandExt", 1, 1, 100};
                frequency = 1;
                volume = "camPos * (scrubLand factor[0.02, 0.05])";
            };
            class scrubBuildingInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubBuildingInt", 1, 1, 100};
                frequency = 1;
                volume = "2 * (1 - camPos) * (scrubBuilding factor[0.02, 0.05])";
            };
            class scrubBuildingExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubBuildingExt", 1, 1, 100};
                frequency = 1;
                volume = "camPos * (scrubBuilding factor[0.02, 0.05])";
            };
            class scrubTreeInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubTreeExt", 1, 1, 100};
                frequency = 1;
                volume = "(1 - camPos) * ((scrubTree) factor [0, 0.01])";
            };
            class scrubTreeExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubTreeExt", 1, 1, 100};
                frequency = 1;
                volume = "camPos * ((scrubTree) factor [0, 0.01])";
            };
            class RainExt
            {
                sound[] = {"A3\Sounds_F\vehicles\noises\rain1_ext", 1, 1, 100};
                frequency = 1;
                volume = "camPos * (rain - rotorSpeed/2) * 2";
            };
            class RainInt
            {
                sound[] = {"A3\Sounds_F\vehicles\noises\rain1_int", 1, 1, 100};
                frequency = 1;
                volume = "(1-camPos)*(rain - rotorSpeed/2)*2";
            };
            class SlingLoadDownExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineDownEXT", 1.2589254, 1, 500};
                frequency = 1;
                volume = "camPos*(slingLoadActive factor [0,-1])";
            };
            class SlingLoadUpExt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineUpEXT", 1.2589254, 1, 500};
                frequency = 1;
                volume = "camPos*(slingLoadActive factor [0,1])";
            };
            class SlingLoadDownInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineDownINT", 1, 1, 500};
                frequency = 1;
                volume = "(1-camPos)*(slingLoadActive factor [0,-1])";
            };
            class SlingLoadUpInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineUpINT", 1, 1, 500};
                frequency = 1;
                volume = "(1-camPos)*(slingLoadActive factor [0,1])";
            };
            class WindInt
            {
                sound[] = {"A3\Sounds_F\vehicles\air\noises\wind_open_int", 0.56234133, 1, 50};
                frequency = 1;
                volume = "(1-camPos)*(speed factor[5, 50])*(speed factor[5, 50])";
            };
            class GStress
            {
                sound[] = {"A3\Sounds_F\vehicles\noises\vehicle_stress2b", 0.3548134, 1, 50};
                frequency = 1;
                volume = "engineOn * (1-camPos) * ((gmeterZ factor[1.5, 2.5]) + (gmeterZ factor[0.5, -0.5]))";
            };
        };
        class SoundsExt
        {
            class SoundEvents {};
            class Sounds
            {
                class EngineExt
                {
                    sound[] = {"ACH_MH146\data\sounds\medium_ext_engine_1a_full", 1.7782794, 1, 700};
                    frequency = "rotorSpeed";
                    volume = "camPos*((rotorSpeed-0.72)*4)";
                };
                class RotorExt
                {
                    sound[] = {"ACH_MH146\data\sounds\medium-rotor-ext-full2", 1.4125376, 1, 1100};
                    frequency = "rotorSpeed * (1-rotorThrust/5)";
                    volume = "camPos*(0 max (rotorSpeed-0.1))*(1 + rotorThrust)";
                };
                class RotorNoiseExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\Heli_Light_03\rotor_swist", 1, 1, 300};
                    frequency = 1;
                    volume = "camPos * (rotorThrust factor [0.7, 0.9])";
                    cone[] = {0.69999999, 1.3, 1, 0};
                };
                class EngineInt
                {
                    sound[] = {"ACH_MH146\data\sounds\medium_int_engine_1a_full", 1, 1};
                    frequency = "rotorSpeed";
                    volume = "(1-camPos)*((rotorSpeed-0.75)*4)";
                };
                class RotorInt
                {
                    sound[] = {"ACH_MH146\data\sounds\medium-rotor-int-full2", 1.7782794, 1};
                    frequency = "rotorSpeed * (1-rotorThrust/5)";
                    volume = "(1-camPos)*(0 max (rotorSpeed*rotorSpeed-0.1))*(1 + rotorThrust)";
                };
                class TransmissionDamageExt_phase1
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_ext_1", 1, 1, 150};
                    frequency = "0.66 + rotorSpeed / 3";
                    volume = "camPos * (transmissionDamage factor [0.3, 0.35]) * (transmissionDamage factor [0.5, 0.45]) * (rotorSpeed factor [0.2, 0.5])";
                };
                class TransmissionDamageExt_phase2
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_ext_2", 1, 1, 150};
                    frequency = "0.66 + rotorSpeed / 3";
                    volume = "camPos * (transmissionDamage factor [0.45, 0.5]) * (rotorSpeed factor [0.2, 0.5])";
                };
                class TransmissionDamageInt_phase1
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_int_1", 1, 1, 150};
                    frequency = "0.66 + rotorSpeed / 3";
                    volume = "(1 - camPos) * (transmissionDamage factor [0.3, 0.35]) * (transmissionDamage factor [0.5, 0.45]) * (rotorSpeed factor [0.2, 0.5])";
                };
                class TransmissionDamageInt_phase2
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_damage_transmission_int_2", 1, 1, 150};
                    frequency = "0.66 + rotorSpeed / 3";
                    volume = "(1 - camPos) * (transmissionDamage factor [0.45, 0.5]) * (rotorSpeed factor [0.2, 0.5])";
                };
                class damageAlarmInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_opfor", 0.31622776, 1};
                    frequency = 1;
                    volume = "engineOn * (1 - camPos) * ( 1 - ((transmissionDamage factor [0.61, 0.60]) * (motorDamage factor [0.61, 0.60]) * (rotorDamage factor [0.51, 0.50]))) * (rotorSpeed factor [0.0, 0.001])";
                };
                class damageAlarmExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_opfor", 0.22387211, 1, 20};
                    frequency = 1;
                    volume = "engineOn * camPos * ( 1 - ((transmissionDamage factor [0.61, 0.60]) * (motorDamage factor [0.61, 0.60]) * (rotorDamage factor [0.51, 0.50]))) * (rotorSpeed factor [0, 0.001])";
                };
                class rotorLowAlarmInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_rotor_low", 0.31622776, 1};
                    frequency = 1;
                    volume = "engineOn * (1 - camPos) * (rotorSpeed factor [0.9, 0.8999]) * (rotorSpeed factor [-0.5, 1]) * (speed factor [3, 3.01])";
                };
                class rotorLowAlarmExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\heli_alarm_rotor_low", 0.22387211, 1, 20};
                    frequency = 1;
                    volume = "engineOn * camPos * (rotorSpeed factor [0.9, 0.8999]) * (rotorSpeed factor [-0.5, 1]) * (speed factor [3, 3.01])";
                };
                class scrubLandInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubLandInt_open", 1, 1, 100};
                    frequency = 1;
                    volume = "2 * (1-camPos) * (scrubLand factor[0.02, 0.05])";
                };
                class scrubLandExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubLandExt", 1, 1, 100};
                    frequency = 1;
                    volume = "camPos * (scrubLand factor[0.02, 0.05])";
                };
                class scrubBuildingInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubBuildingInt", 1, 1, 100};
                    frequency = 1;
                    volume = "2 * (1 - camPos) * (scrubBuilding factor[0.02, 0.05])";
                };
                class scrubBuildingExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubBuildingExt", 1, 1, 100};
                    frequency = 1;
                    volume = "camPos * (scrubBuilding factor[0.02, 0.05])";
                };
                class scrubTreeInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubTreeExt", 1, 1, 100};
                    frequency = 1;
                    volume = "(1 - camPos) * ((scrubTree) factor [0, 0.01])";
                };
                class scrubTreeExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\scrubTreeExt", 1, 1, 100};
                    frequency = 1;
                    volume = "camPos * ((scrubTree) factor [0, 0.01])";
                };
                class RainExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\noises\rain1_ext", 1, 1, 100};
                    frequency = 1;
                    volume = "camPos * (rain - rotorSpeed/2) * 2";
                };
                class RainInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\noises\rain1_int", 1, 1, 100};
                    frequency = 1;
                    volume = "(1-camPos)*(rain - rotorSpeed/2)*2";
                };
                class SlingLoadDownExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineDownEXT", 1, 1, 500};
                    frequency = 1;
                    volume = "camPos*(slingLoadActive factor [0,-1])";
                };
                class SlingLoadUpExt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineUpEXT", 1, 1, 500};
                    frequency = 1;
                    volume = "camPos*(slingLoadActive factor [0,1])";
                };
                class SlingLoadDownInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineDownINT", 1, 1, 500};
                    frequency = 1;
                    volume = "(1-camPos)*(slingLoadActive factor [0,-1])";
                };
                class SlingLoadUpInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\SL_engineUpINT", 1, 1, 500};
                    frequency = 1;
                    volume = "(1-camPos)*(slingLoadActive factor [0,1])";
                };
                class WindInt
                {
                    sound[] = {"A3\Sounds_F\vehicles\air\noises\wind_open_int", 0.56234133, 1, 50};
                    frequency = 1;
                    volume = "(1-camPos)*(speed factor[5, 50])*(speed factor[5, 50])";
                };
                class GStress
                {
                    sound[] = {"A3\Sounds_F\vehicles\noises\vehicle_stress2b", 0.3548134, 1, 50};
                    frequency = 1;
                    volume = "engineOn * (1-camPos) * ((gmeterZ factor[1.5, 2.5]) + (gmeterZ factor[0.5, -0.5]))";
                };
            };
        };
    };
    class ACH_MH146_Gunship_Base: ACH_MH146_Base
    {
        author = "joker006, ACH";
        scope = 0;
        displayName = "MH-146 Griffin (dynamic Loadout)";
        model = "ACH_MH146\ACH_MH146_armed.p3d";
        icon = "ACH_MH146\data\ui\icon_heli_medium02_ca.paa";
        picture = "ACH_MH146\data\ui\picture_heli_medium02_ca.paa";
        cargoCanEject = 1;
        transportSoldier = 7;
        cargoProxyIndexes[] = {1, 2, 3, 4, 5, 6, 7};
        getInProxyOrder[] = {1, 2, 3, 4, 5, 6, 7};
        cargoIsCoDriver[] = {0, 0, 0, 0, 0, 0, 0};
        hideWeaponsCargo = 1;
        cargopreciseGetInOut[] = {2};
        cargoGetInAction[] = {"ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft"};
        cargoGetOutAction[] = {"ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft"};
        cargoDoors[] = {};
        cargoCompartments[] = {"Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2"};
        memoryPointsGetInCargo[] = {"pos Cargo R", "pos Cargo L", "pos Cargo L", "pos Cargo R", "pos Cargo L", "pos Cargo R", "pos Cargo L"};
        memoryPointsGetInCargoDir[] = {"pos Cargo R dir", "pos Cargo L dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir"};
        memoryPointsGetInCargoPrecise[] = {"pos Cargo R dir", "pos Cargo L dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir"};
        cargoAction[] = {"passenger_apc_narrow_generic01", "passenger_apc_narrow_generic01", "passenger_apc_narrow_generic01", "ACH_MH146_Passenger_01", "ACH_MH146_Passenger_01", "passenger_flatground_generic02", "passenger_flatground_generic02"};
        weapons[] = {"CMFlareLauncher"};
        magazines[] = {"240Rnd_CMFlare_Chaff_Magazine"};
        memoryPointCM[] = {"flare_launcher1", "flare_launcher2"};
        memoryPointCMDir[] = {"flare_launcher1_dir", "flare_launcher2_dir"};
        maximumLoad = 4309.1279;
        slingLoadMemoryPoint = "slingLoad0";
        slingLoadMaxCargoMass = 1900;
        memoryPointSupply = "doplnovani";
        supplyRadius = 2;
        slingLoadCargoMemoryPoints[] = {"slingLoadCargo1", "slingLoadCargo2", "slingLoadCargo3", "slingLoadCargo4"};
        armor = 50;
        editorPreview = "\ACH_MH146\preview\gunship.jpg";
        ace_cargo_space = 2;
        ace_cargo_hasCargo = 1;
        ace_fastroping_enabled = 1;
        ace_fastroping_ropeOrigins[] = {"fastrope0", "fastrope1"};
        class AnimationSources: AnimationSources
        {
            class DoorL3_Open
            {
                source = "user";
                sound = "RollDoorsSound";
                animPeriod = 1;
                initPhase = 1;
            };
            class DoorR3_Open: DoorL3_Open {};
            class AddCargohook: AddCargohook
            {
                initPhase = 0;
            };
            class AddCargoHook_cover: AddCargoHook_cover
            {
                initPhase = 1;
            };
            class AddFlareLauncher
            {
                displayName = "Hide Flare Launchers";
                source = "user";
                animPeriod = 1;
                initPhase = 0;
                isComponent = 1;
            };
            class AddNoseradar
            {
                displayName = "Hide Nose Radar";
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
            class AddWinch: AddWinch
            {
                initPhase = 0;
            };
            class AddRocketLaunchers
            {
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
            class AddGuns
            {
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
            class GunL_Revolving
            {
                source = "revolving";
                weapon = "ACH_MH146_M134_L";
            };
            class GunR_Revolving
            {
                source = "revolving";
                weapon = "ACH_MH146_M134_R";
            };
            class Z_Weapons
            {
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
            class Z_Weapons2
            {
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
            class Z_Weapons3
            {
                source = "user";
                animPeriod = 1;
                initPhase = 0;
                isComponent = 1;
            };
        };
        defaultUserMFDvalues[] = {0.15000001, 1, 0.15000001, 0.69999999};
        class MFD
        {
            class AirplaneHUD
            {
                topLeft = "HUD_top_left";
                topRight = "HUD_top_right";
                bottomLeft = "HUD_bottom_left";
                borderLeft = 0;
                borderRight = 0;
                borderTop = 0;
                borderBottom = 0;
                color[] = {0.15000001, 1, 0.15000001, 1};
                helmetMountedDisplay = 1;
                helmetPosition[] = {-0.045000002, 0.045000002, 0.1};
                helmetRight[] = {0.090000004, 0, 0};
                helmetDown[] = {0, -0.090000004, 0};
                font = "RobotoCondensedLight";
                class Bones
                {
                    class PlaneOrientation
                    {
                        type = "fixed";
                        pos[] = {0.5, 0.5};
                    };
                    class WeaponAim
                    {
                        type = "vector";
                        source = "weapon";
                        pos0[] = {0.5, 0.5};
                        pos10[] = {0.69700003, 0.69499999};
                    };
                    class Velocity
                    {
                        type = "vector";
                        source = "velocityToView";
                        pos0[] = {0.5, 0.5};
                        pos10[] = {0.69700003, 0.69499999};
                    };
                    class ForwardVec
                    {
                        type = "vector";
                        source = "forward";
                        pos0[] = {0, 0};
                        pos10[] = {0.197, 0.19499999};
                    };
                    class HorizonBank2
                    {
                        type = "rotational";
                        source = "HorizonBank";
                        center[] = {0.5, 0.5};
                        min = -6.2831898;
                        max = 6.2831898;
                        minAngle = -360;
                        maxAngle = 360;
                        aspectRatio = 0.98984802;
                    };
                    class HorizonDive
                    {
                        source = "horizonDive";
                        type = "linear";
                        min = -1;
                        max = 1;
                        minPos[] = {0.5, 1.75};
                        maxPos[] = {0.5, -0.75};
                    };
                    class SliderAltitudeSource
                    {
                        type = "linear";
                        source = "altitudeAGL";
                        min = 0;
                        max = 50;
                        sourceOffset = -2;
                        minPos[] = {0.84500003, "0.2 + 0 * 0.065"};
                        maxPos[] = {0.84500003, "0.2 + 5 * 0.065"};
                    };
                    class SliderSpeedSource
                    {
                        type = "linear";
                        source = "speed";
                        min = 0;
                        max = 138.88901;
                        minPos[] = {0.255, 0.2};
                        maxPos[] = {0.255, 0.52499998};
                    };
                    class SliderVSpeedSource
                    {
                        type = "linear";
                        source = "vspeed";
                        min = -30;
                        max = 30;
                        minPos[] = {0.89499998, "0.6 + 0 * 0.04"};
                        maxPos[] = {0.89499998, "0.6 + 6 * 0.04"};
                    };
                    class ImpactPoint
                    {
                        type = "vector";
                        source = "ImpactPointToView";
                        pos0[] = {0.5, 0.5};
                        pos10[] = {0.69700003, 0.69499999};
                    };
                    class Limit0109
                    {
                        type = "limit";
                        limits[] = {0.1, 0.1, 0.89999998, 0.89999998};
                    };
                    class Target
                    {
                        source = "targettoview";
                        type = "vector";
                        pos0[] = {0.5, 0.5};
                        pos10[] = {0.69700003, 0.69499999};
                    };
                    class MissileFlightTimeRot1
                    {
                        type = "rotational";
                        source = "MissileFlightTime";
                        sourceScale = 0.46000001;
                        center[] = {0, 0};
                        min = 0;
                        max = 0.5;
                        minAngle = 0;
                        maxAngle = 18;
                        aspectRatio = 0.98984802;
                    };
                    class MissileFlightTimeRot2: MissileFlightTimeRot1
                    {
                        maxAngle = 36;
                        max = 1;
                    };
                    class MissileFlightTimeRot3: MissileFlightTimeRot1
                    {
                        maxAngle = 54;
                        max = 1.5;
                    };
                    class MissileFlightTimeRot4: MissileFlightTimeRot1
                    {
                        maxAngle = 72;
                        max = 2;
                    };
                    class MissileFlightTimeRot5: MissileFlightTimeRot1
                    {
                        maxAngle = 90;
                        max = 2.5;
                    };
                    class MissileFlightTimeRot6: MissileFlightTimeRot1
                    {
                        maxAngle = 108;
                        max = 3;
                    };
                    class MissileFlightTimeRot7: MissileFlightTimeRot1
                    {
                        maxAngle = 126;
                        max = 3.5;
                    };
                    class MissileFlightTimeRot8: MissileFlightTimeRot1
                    {
                        maxAngle = 144;
                        max = 4;
                    };
                    class MissileFlightTimeRot9: MissileFlightTimeRot1
                    {
                        maxAngle = 162;
                        max = 4.5;
                    };
                    class MissileFlightTimeRot10: MissileFlightTimeRot1
                    {
                        maxAngle = 180;
                        max = 5;
                    };
                    class MissileFlightTimeRot11: MissileFlightTimeRot1
                    {
                        maxAngle = 198;
                        max = 5.5;
                    };
                    class MissileFlightTimeRot12: MissileFlightTimeRot1
                    {
                        maxAngle = 216;
                        max = 6;
                    };
                    class MissileFlightTimeRot13: MissileFlightTimeRot1
                    {
                        maxAngle = 234;
                        max = 6.5;
                    };
                    class MissileFlightTimeRot14: MissileFlightTimeRot1
                    {
                        maxAngle = 252;
                        max = 7;
                    };
                    class MissileFlightTimeRot15: MissileFlightTimeRot1
                    {
                        maxAngle = 270;
                        max = 7.5;
                    };
                    class MissileFlightTimeRot16: MissileFlightTimeRot1
                    {
                        maxAngle = 288;
                        max = 8;
                    };
                    class MissileFlightTimeRot17: MissileFlightTimeRot1
                    {
                        maxAngle = 306;
                        max = 8.5;
                    };
                    class MissileFlightTimeRot18: MissileFlightTimeRot1
                    {
                        maxAngle = 324;
                        max = 9;
                    };
                    class MissileFlightTimeRot19: MissileFlightTimeRot1
                    {
                        maxAngle = 342;
                        max = 9.5;
                    };
                    class MissileFlightTimeRot20: MissileFlightTimeRot1
                    {
                        maxAngle = 360;
                        max = 10;
                    };
                };
                class Draw
                {
                    alpha = "user3";
                    color[] = {"user0", "user1", "user2"};
                    condition = "on";
                    clipTL[] = {0, 0};
                    clipBR[] = {1, 1};
                    class PlaneHeading
                    {
                        width = 4;
                        class Vector
                        {
                            type = "line";
                            width = 2;
                            points[] = {{"PlaneOrientation", {0, 0}, 1}, {"Velocity", {0, 0}, 1}, {}};
                        };
                    };
                    class Horizont
                    {
                        clipTL[] = {0.25, 0.25};
                        clipBR[] = {0.75, 0.75};
                        width = 4;
                        class Dimmed
                        {
                            width = 4;
                            class Level00
                            {
                                type = "line";
                                width = 4;
                                points[] = {{"HorizonDive", {-0.17, 0}, 1}, {"HorizonDive", {-0.079999998, 0}, 1}, {}, {"HorizonDive", {-0.0049999999, 0}, 1}, {"HorizonDive", {0.0049999999, 0}, 1}, {}, {"HorizonDive", {0.079999998, 0}, 1}, {"HorizonDive", {0.17, 0}, 1}};
                            };
                            class Level2M10: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "-0.195 / 10 * 10 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "-0.195 / 10 * 10 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "-0.195 / 10 * 10 * 3/3"}, 1}, {"HorizonDive", {0.17, "-0.195 / 10 * 10 * 3/3"}, 1}};
                            };
                            class VALM2_1_10
                            {
                                type = "text";
                                source = "static";
                                text = 10;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 10 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 10 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 10 * 3/3"}, 1};
                            };
                            class VALM2_2_10: VALM2_1_10
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 10 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 10 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 10 * 3/3"}, 1};
                            };
                            class Level2P10: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "+0.195 / 10 * 10 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "+0.195 / 10 * 10 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "+0.195 / 10 * 10 * 3/3"}, 1}, {"HorizonDive", {0.17, "+0.195 / 10 * 10 * 3/3"}, 1}};
                            };
                            class VALP2_1_10
                            {
                                type = "text";
                                source = "static";
                                text = -10;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 10 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 10 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 10 * 3/3"}, 1};
                            };
                            class VALP2_2_10: VALP2_1_10
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 10 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 10 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 10 * 3/3"}, 1};
                            };
                            class Level2M20: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "-0.195 / 10 * 20 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "-0.195 / 10 * 20 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "-0.195 / 10 * 20 * 3/3"}, 1}, {"HorizonDive", {0.17, "-0.195 / 10 * 20 * 3/3"}, 1}};
                            };
                            class VALM2_1_20
                            {
                                type = "text";
                                source = "static";
                                text = 20;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 20 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 20 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 20 * 3/3"}, 1};
                            };
                            class VALM2_2_20: VALM2_1_20
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 20 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 20 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 20 * 3/3"}, 1};
                            };
                            class Level2P20: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "+0.195 / 10 * 20 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "+0.195 / 10 * 20 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "+0.195 / 10 * 20 * 3/3"}, 1}, {"HorizonDive", {0.17, "+0.195 / 10 * 20 * 3/3"}, 1}};
                            };
                            class VALP2_1_20
                            {
                                type = "text";
                                source = "static";
                                text = -20;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 20 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 20 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 20 * 3/3"}, 1};
                            };
                            class VALP2_2_20: VALP2_1_20
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 20 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 20 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 20 * 3/3"}, 1};
                            };
                            class Level2M30: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "-0.195 / 10 * 30 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "-0.195 / 10 * 30 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "-0.195 / 10 * 30 * 3/3"}, 1}, {"HorizonDive", {0.17, "-0.195 / 10 * 30 * 3/3"}, 1}};
                            };
                            class VALM2_1_30
                            {
                                type = "text";
                                source = "static";
                                text = 30;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 30 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 30 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 30 * 3/3"}, 1};
                            };
                            class VALM2_2_30: VALM2_1_30
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 30 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 30 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 30 * 3/3"}, 1};
                            };
                            class Level2P30: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "+0.195 / 10 * 30 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "+0.195 / 10 * 30 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "+0.195 / 10 * 30 * 3/3"}, 1}, {"HorizonDive", {0.17, "+0.195 / 10 * 30 * 3/3"}, 1}};
                            };
                            class VALP2_1_30
                            {
                                type = "text";
                                source = "static";
                                text = -30;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 30 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 30 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 30 * 3/3"}, 1};
                            };
                            class VALP2_2_30: VALP2_1_30
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 30 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 30 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 30 * 3/3"}, 1};
                            };
                            class Level2M40: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "-0.195 / 10 * 40 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "-0.195 / 10 * 40 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "-0.195 / 10 * 40 * 3/3"}, 1}, {"HorizonDive", {0.17, "-0.195 / 10 * 40 * 3/3"}, 1}};
                            };
                            class VALM2_1_40
                            {
                                type = "text";
                                source = "static";
                                text = 40;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 40 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 40 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 40 * 3/3"}, 1};
                            };
                            class VALM2_2_40: VALM2_1_40
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 40 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 40 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 40 * 3/3"}, 1};
                            };
                            class Level2P40: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "+0.195 / 10 * 40 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "+0.195 / 10 * 40 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "+0.195 / 10 * 40 * 3/3"}, 1}, {"HorizonDive", {0.17, "+0.195 / 10 * 40 * 3/3"}, 1}};
                            };
                            class VALP2_1_40
                            {
                                type = "text";
                                source = "static";
                                text = -40;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 40 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 40 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 40 * 3/3"}, 1};
                            };
                            class VALP2_2_40: VALP2_1_40
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 40 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 40 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 40 * 3/3"}, 1};
                            };
                            class Level2M50: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "-0.195 / 10 * 50 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "-0.195 / 10 * 50 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "-0.195 / 10 * 50 * 3/3"}, 1}, {"HorizonDive", {0.17, "-0.195 / 10 * 50 * 3/3"}, 1}};
                            };
                            class VALM2_1_50
                            {
                                type = "text";
                                source = "static";
                                text = 50;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 50 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 50 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 50 * 3/3"}, 1};
                            };
                            class VALM2_2_50: VALM2_1_50
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 - 0.195 / 10 * 50 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 - 0.195 / 10 * 50 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 - 0.195 / 10 * 50 * 3/3"}, 1};
                            };
                            class Level2P50: Level00
                            {
                                type = "line";
                                points[] = {{"HorizonDive", {-0.17, "+0.195 / 10 * 50 * 3/3"}, 1}, {"HorizonDive", {-0.079999998, "+0.195 / 10 * 50 * 3/3"}, 1}, {}, {"HorizonDive", {0.079999998, "+0.195 / 10 * 50 * 3/3"}, 1}, {"HorizonDive", {0.17, "+0.195 / 10 * 50 * 3/3"}, 1}};
                            };
                            class VALP2_1_50
                            {
                                type = "text";
                                source = "static";
                                text = -50;
                                align = "center";
                                scale = 1;
                                sourceScale = 1;
                                pos[] = {"HorizonDive", {0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 50 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 50 * 3/3"}, 1};
                                down[] = {"HorizonDive", {0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 50 * 3/3"}, 1};
                            };
                            class VALP2_2_50: VALP2_1_50
                            {
                                pos[] = {"HorizonDive", {-0.090000004, "0.013-0.015 * 3/3 + 0.195 / 10 * 50 * 3/3"}, 1};
                                right[] = {"HorizonDive", {"-0.09 + 0.05 * 3/3", "0.013-0.015 * 3/3 + 0.195 / 10 * 50 * 3/3"}, 1};
                                down[] = {"HorizonDive", {-0.090000004, "0.013+0.015 * 3/3 + 0.195 / 10 * 50 * 3/3"}, 1};
                            };
                        };
                    };
                    class MGun
                    {
                        condition = "-2+(mgun+rocket)*ImpactDistance";
                        width = 4;
                        class Circle
                        {
                            type = "line";
                            width = 4;
                            points[] = {{"ImpactPoint", {0, -0.0277157}, 1}, {"ImpactPoint", {0, -0.034644701}, 1}, {"MissileFlightTimeRot1", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot2", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot3", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot4", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot5", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot6", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot7", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot8", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot9", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot10", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot11", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot12", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot13", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot14", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot15", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot16", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot17", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot18", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot19", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot20", {0, 0.035}, 1, "ImpactPoint", 1}, {"MissileFlightTimeRot20", {0, 0.028000001}, 1, "ImpactPoint", 1}};
                        };
                        class Cross
                        {
                            type = "line";
                            width = 3;
                            points[] = {{"ImpactPoint", {0, -0.029695399}, 1}, {"ImpactPoint", {0, -0.039593901}, 1}, {}, {"ImpactPoint", {0.02, -0.024}, 1}, {"ImpactPoint", {0.025, -0.030999999}, 1}, {}, {"ImpactPoint", {0, -0.0020000001}, 1}, {"ImpactPoint", {0, 0.0020000001}, 1}, {}, {"ImpactPoint", {-0.0020000001, 0}, 1}, {"ImpactPoint", {0.0020000001, 0}, 1}, {}};
                        };
                        class Circle2
                        {
                            type = "line";
                            width = 3;
                            points[] = {};
                        };
                        class Circle_Min_Range
                        {
                            type = "line";
                            width = 3;
                            points[] = {{"ImpactPoint", {0, -0.029695399}, 1}, {"ImpactPoint", {0.0052080001, -0.029244101}, 1}, {"ImpactPoint", {0.01026, -0.027904799}, 1}, {"ImpactPoint", {0.015, -0.0257162}, 1}, {"ImpactPoint", {0.019284001, -0.022746701}, 1}, {"ImpactPoint", {0.022980001, -0.019088199}, 1}, {"ImpactPoint", {0.025979999, -0.0148477}, 1}, {"ImpactPoint", {0.028191, -0.0101558}, 1}, {"ImpactPoint", {0.029544, -0.0051551298}, 1}, {"ImpactPoint", {0.029999999, 0}, 1}, {"ImpactPoint", {0.029544, 0.0051551298}, 1}, {"ImpactPoint", {0.028191, 0.0101558}, 1}, {"ImpactPoint", {0.025979999, 0.0148477}, 1}, {"ImpactPoint", {0.022980001, 0.019088199}, 1}, {"ImpactPoint", {0.019284001, 0.022746701}, 1}, {"ImpactPoint", {0.015, 0.0257162}, 1}, {"ImpactPoint", {0.01026, 0.027904799}, 1}, {"ImpactPoint", {0.0052080001, 0.029244101}, 1}, {"ImpactPoint", {0, 0.029695399}, 1}, {"ImpactPoint", {-0.0052080001, 0.029244101}, 1}, {"ImpactPoint", {-0.01026, 0.027904799}, 1}, {"ImpactPoint", {-0.015, 0.0257162}, 1}, {"ImpactPoint", {-0.019284001, 0.022746701}, 1}, {"ImpactPoint", {-0.022980001, 0.019088199}, 1}, {"ImpactPoint", {-0.025979999, 0.0148477}, 1}, {"ImpactPoint", {-0.028191, 0.0101558}, 1}, {"ImpactPoint", {-0.029544, 0.0051551298}, 1}, {"ImpactPoint", {-0.029999999, 0}, 1}, {"ImpactPoint", {-0.029544, -0.0051551298}, 1}, {"ImpactPoint", {-0.028191, -0.0101558}, 1}, {"ImpactPoint", {-0.025979999, -0.0148477}, 1}, {"ImpactPoint", {-0.022980001, -0.019088199}, 1}, {"ImpactPoint", {-0.019284001, -0.022746701}, 1}, {"ImpactPoint", {-0.015, -0.0257162}, 1}, {"ImpactPoint", {-0.01026, -0.027904799}, 1}, {"ImpactPoint", {-0.0052080001, -0.029244101}, 1}, {"ImpactPoint", {0, -0.029695399}, 1}};
                        };
                        class Distance
                        {
                            type = "text";
                            source = "ImpactDistance";
                            sourceScale = 0.001;
                            sourcePrecision = 1;
                            max = 15;
                            align = "center";
                            scale = 1;
                            pos[] = {"ImpactPoint", {-0.0020000001, -0.079999998}, 1};
                            right[] = {"ImpactPoint", {0.045000002, -0.079999998}, 1};
                            down[] = {"ImpactPoint", {-0.0020000001, -0.039999999}, 1};
                        };
                    };
                    class Missile
                    {
                        condition = "missile";
                        width = 0.050000001;
                        class Circle
                        {
                            type = "line";
                            width = 4;
                            points[] = {{"ForwardVec", 1, "WeaponAim", {0, -0.069289297}, 1}, {"ForwardVec", 1, "WeaponAim", {0.012152, -0.068236098}, 1}, {"ForwardVec", 1, "WeaponAim", {0.023940001, -0.065111198}, 1}, {"ForwardVec", 1, "WeaponAim", {0.035, -0.060004599}, 1}, {"ForwardVec", 1, "WeaponAim", {0.044996001, -0.0530756}, 1}, {"ForwardVec", 1, "WeaponAim", {0.053619999, -0.044539198}, 1}, {"ForwardVec", 1, "WeaponAim", {0.060619999, -0.034644701}, 1}, {"ForwardVec", 1, "WeaponAim", {0.065779001, -0.023697}, 1}, {"ForwardVec", 1, "WeaponAim", {0.068935998, -0.0120286}, 1}, {"ForwardVec", 1, "WeaponAim", {0.07, 0}, 1}, {"ForwardVec", 1, "WeaponAim", {0.068935998, 0.0120286}, 1}, {"ForwardVec", 1, "WeaponAim", {0.065779001, 0.023697}, 1}, {"ForwardVec", 1, "WeaponAim", {0.060619999, 0.034644701}, 1}, {"ForwardVec", 1, "WeaponAim", {0.053619999, 0.044539198}, 1}, {"ForwardVec", 1, "WeaponAim", {0.044996001, 0.0530756}, 1}, {"ForwardVec", 1, "WeaponAim", {0.035, 0.060004599}, 1}, {"ForwardVec", 1, "WeaponAim", {0.023940001, 0.065111198}, 1}, {"ForwardVec", 1, "WeaponAim", {0.012152, 0.068236098}, 1}, {"ForwardVec", 1, "WeaponAim", {0, 0.069289297}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.012152, 0.068236098}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.023940001, 0.065111198}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.035, 0.060004599}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.044996001, 0.0530756}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.053619999, 0.044539198}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.060619999, 0.034644701}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.065779001, 0.023697}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.068935998, 0.0120286}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.07, 0}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.068935998, -0.0120286}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.065779001, -0.023697}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.060619999, -0.034644701}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.053619999, -0.044539198}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.044996001, -0.0530756}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.035, -0.060004599}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.023940001, -0.065111198}, 1}, {"ForwardVec", 1, "WeaponAim", {-0.012152, -0.068236098}, 1}, {"ForwardVec", 1, "WeaponAim", {0, -0.069289297}, 1}};
                        };
                    };
                    class TargetDiamond
                    {
                        condition = "1-missilelocked";
                        blinkingPattern[] = {0.30000001, 0.30000001};
                        blinkingStartsOn = 1;
                        class shape
                        {
                            type = "line";
                            width = 2;
                            points[] = {{"Target", 1, "Limit0109", 1, {0.027740801, 0.0054619699}, 1}, {"Target", 1, "Limit0109", 1, {0.027740801, -0.0054619699}, 1}, {}, {"Target", 1, "Limit0109", 1, {0.023517501, -0.0155544}, 1}, {"Target", 1, "Limit0109", 1, {0.0157139, -0.023278801}, 1}, {}, {"Target", 1, "Limit0109", 1, {0.0055179899, -0.0274592}, 1}, {"Target", 1, "Limit0109", 1, {-0.0055179899, -0.0274592}, 1}, {}, {"Target", 1, "Limit0109", 1, {-0.0157139, -0.023278801}, 1}, {"Target", 1, "Limit0109", 1, {-0.023517501, -0.0155544}, 1}, {}, {"Target", 1, "Limit0109", 1, {-0.027740801, -0.0054619601}, 1}, {"Target", 1, "Limit0109", 1, {-0.027740801, 0.0054619801}, 1}, {}, {"Target", 1, "Limit0109", 1, {-0.023517501, 0.0155544}, 1}, {"Target", 1, "Limit0109", 1, {-0.0157139, 0.023278801}, 1}, {}, {"Target", 1, "Limit0109", 1, {-0.0055179801, 0.0274592}, 1}, {"Target", 1, "Limit0109", 1, {0.0055179899, 0.0274592}, 1}, {}, {"Target", 1, "Limit0109", 1, {0.0157139, 0.023278801}, 1}, {"Target", 1, "Limit0109", 1, {0.023517501, 0.0155544}, 1}, {}, {"Target", 1, "Limit0109", 1, {0.027740801, 0.0054619499}, 1}, {"Target", 1, "Limit0109", 1, {0.027740801, -0.0054619699}, 1}, {}, {"Target", 1, "Limit0109", 1, {0.023517501, -0.0155544}, 1}, {"Target", 1, "Limit0109", 1, {0.0157139, -0.023278801}, 1}, {}, {"Target", 1, "Limit0109", 1, {0.0055179801, -0.0274592}, 1}, {"Target", 1, "Limit0109", 1, {-0.0055180001, -0.0274592}, 1}, {}, {"Target", 1, "Limit0109", 1, {-0.0157139, -0.023278801}, 1}, {"Target", 1, "Limit0109", 1, {-0.023517501, -0.0155544}, 1}, {}, {}, {"Target", 1, {"Limit0109", -0.02, -2.3607599e-010}, 1}, {"Target", 1, {"Limit0109", -0.015, -1.7705699e-010}, 1}, {}, {"Target", 1, {"Limit0109", -1.74846e-009, 0.019796999}, 1}, {"Target", 1, {"Limit0109", -1.31134e-009, 0.0148477}, 1}, {}, {"Target", 1, {"Limit0109", 0.02, 8.6535201e-010}, 1}, {"Target", 1, {"Limit0109", 0.015, 6.4901401e-010}, 1}, {}, {"Target", 1, {"Limit0109", 0, -0.019796999}, 1}, {"Target", 1, {"Limit0109", 0, -0.0148477}, 1}};
                        };
                    };
                    class TargetLocked
                    {
                        condition = "missilelocked";
                        class shape
                        {
                            type = "line";
                            width = 3;
                            points[] = {{"Target", 1, "Limit0109", {0, -0.019796999}, 1}, {"Target", 1, "Limit0109", {0.0034719999, -0.019495999}, 1}, {"Target", 1, "Limit0109", {0.0068399999, -0.0186032}, 1}, {"Target", 1, "Limit0109", {0.0099999998, -0.017144199}, 1}, {"Target", 1, "Limit0109", {0.012856, -0.0151645}, 1}, {"Target", 1, "Limit0109", {0.01532, -0.0127255}, 1}, {"Target", 1, "Limit0109", {0.01732, -0.00989848}, 1}, {"Target", 1, "Limit0109", {0.018794, -0.0067705601}, 1}, {"Target", 1, "Limit0109", {0.019695999, -0.00343675}, 1}, {"Target", 1, "Limit0109", {0.02, 0}, 1}, {"Target", 1, "Limit0109", {0.019695999, 0.00343675}, 1}, {"Target", 1, "Limit0109", {0.018794, 0.0067705601}, 1}, {"Target", 1, "Limit0109", {0.01732, 0.00989848}, 1}, {"Target", 1, "Limit0109", {0.01532, 0.0127255}, 1}, {"Target", 1, "Limit0109", {0.012856, 0.0151645}, 1}, {"Target", 1, "Limit0109", {0.0099999998, 0.017144199}, 1}, {"Target", 1, "Limit0109", {0.0068399999, 0.0186032}, 1}, {"Target", 1, "Limit0109", {0.0034719999, 0.019495999}, 1}, {"Target", 1, "Limit0109", {0, 0.019796999}, 1}, {"Target", 1, "Limit0109", {-0.0034719999, 0.019495999}, 1}, {"Target", 1, "Limit0109", {-0.0068399999, 0.0186032}, 1}, {"Target", 1, "Limit0109", {-0.0099999998, 0.017144199}, 1}, {"Target", 1, "Limit0109", {-0.012856, 0.0151645}, 1}, {"Target", 1, "Limit0109", {-0.01532, 0.0127255}, 1}, {"Target", 1, "Limit0109", {-0.01732, 0.00989848}, 1}, {"Target", 1, "Limit0109", {-0.018794, 0.0067705601}, 1}, {"Target", 1, "Limit0109", {-0.019695999, 0.00343675}, 1}, {"Target", 1, "Limit0109", {-0.02, 0}, 1}, {"Target", 1, "Limit0109", {-0.019695999, -0.00343675}, 1}, {"Target", 1, "Limit0109", {-0.018794, -0.0067705601}, 1}, {"Target", 1, "Limit0109", {-0.01732, -0.00989848}, 1}, {"Target", 1, "Limit0109", {-0.01532, -0.0127255}, 1}, {"Target", 1, "Limit0109", {-0.012856, -0.0151645}, 1}, {"Target", 1, "Limit0109", {-0.0099999998, -0.017144199}, 1}, {"Target", 1, "Limit0109", {-0.0068399999, -0.0186032}, 1}, {"Target", 1, "Limit0109", {-0.0034719999, -0.019495999}, 1}, {"Target", 1, "Limit0109", {0, -0.019796999}, 1}, {}, {"Target", 1, {"Limit0109", -0.02, -2.3607599e-010}, 1}, {"Target", 1, {"Limit0109", -0.015, -1.7705699e-010}, 1}, {}, {"Target", 1, {"Limit0109", -1.74846e-009, 0.019796999}, 1}, {"Target", 1, {"Limit0109", -1.31134e-009, 0.0148477}, 1}, {}, {"Target", 1, {"Limit0109", 0.02, 8.6535201e-010}, 1}, {"Target", 1, {"Limit0109", 0.015, 6.4901401e-010}, 1}, {}, {"Target", 1, {"Limit0109", 0, -0.019796999}, 1}, {"Target", 1, {"Limit0109", 0, -0.0148477}, 1}};
                        };
                    };
                    class IncomingMissile
                    {
                        condition = "incomingmissile";
                        blinkingPattern[] = {0.30000001, 0.30000001};
                        blinkingStartsOn = 0;
                        class Text
                        {
                            type = "text";
                            source = "static";
                            text = "!INCOMING MISSILE!";
                            align = "center";
                            scale = 1;
                            pos[] = {{0.48500001, 0.217766}, 1};
                            right[] = {{0.54500002, 0.217766}, 1};
                            down[] = {{0.48500001, 0.267259}, 1};
                        };
                    };
                    class RtdOnlyGroup
                    {
                        condition = "simulRTD";
                        class CollectiveNumber
                        {
                            type = "text";
                            source = "rtdCollective";
                            sourceScale = 100;
                            align = "left";
                            scale = 1;
                            pos[] = {{0.18000001, 0.53500003}, 1};
                            right[] = {{0.23, 0.53500003}, 1};
                            down[] = {{0.18000001, 0.56999999}, 1};
                        };
                        class CollectiveText
                        {
                            type = "text";
                            source = "static";
                            text = "%";
                            align = "right";
                            scale = 1;
                            pos[] = {{0.18000001, 0.53500003}, 1};
                            right[] = {{0.23, 0.53500003}, 1};
                            down[] = {{0.18000001, 0.56999999}, 1};
                        };
                    };
                    class SpeedNumber
                    {
                        type = "text";
                        source = "speed";
                        sourceScale = 3.5999999;
                        sourceLength = 3;
                        align = "right";
                        scale = 1;
                        pos[] = {{0.16, 0.07}, 1};
                        right[] = {{0.23999999, 0.07}, 1};
                        down[] = {{0.16, 0.12}, 1};
                    };
                    class VspeedNumber
                    {
                        type = "text";
                        source = "vspeed";
                        sourceScale = 1;
                        sourceLength = 2;
                        align = "left";
                        scale = 1;
                        pos[] = {{0.92000002, 0.52999997}, 1};
                        right[] = {{0.99000001, 0.52999997}, 1};
                        down[] = {{0.92000002, 0.59500003}, 1};
                    };
                    class AltNumber
                    {
                        type = "text";
                        source = "altitudeAGL";
                        sourceScale = 1;
                        sourceOffset = -2;
                        sourceLength = 3;
                        align = "left";
                        scale = 1;
                        pos[] = {{0.83999997, 0.07}, 1};
                        right[] = {{0.92000002, 0.07}, 1};
                        down[] = {{0.83999997, 0.12}, 1};
                    };
                    class VspeedNumberStaticP30
                    {
                        type = "text";
                        source = "static";
                        text = "+30";
                        scale = 1;
                        sourceScale = 1;
                        align = "right";
                        pos[] = {{0.93000001, 0.583}, 1};
                        right[] = {{0.97000003, 0.583}, 1};
                        down[] = {{0.93000001, 0.61299998}, 1};
                    };
                    class VspeedNumberStatic0
                    {
                        type = "text";
                        source = "static";
                        text = " 0";
                        scale = 1;
                        sourceScale = 1;
                        align = "right";
                        pos[] = {{0.93000001, 0.70300001}, 1};
                        right[] = {{0.97000003, 0.70300001}, 1};
                        down[] = {{0.93000001, 0.73299998}, 1};
                    };
                    class VspeedNumberStaticM30
                    {
                        type = "text";
                        source = "static";
                        text = "-30";
                        scale = 1;
                        sourceScale = 1;
                        align = "right";
                        pos[] = {{0.93000001, 0.82300001}, 1};
                        right[] = {{0.97000003, 0.82300001}, 1};
                        down[] = {{0.93000001, 0.85299999}, 1};
                    };
                    class AltGroup
                    {
                        condition = "53 -altitudeAGL";
                        class Static
                        {
                            type = "line";
                            width = 4;
                            points[] = {{"SliderAltitudeSource", {-0.015, 0.0099999998}, 1}, {"SliderAltitudeSource", {0, 0}, 1}, {"SliderAltitudeSource", {-0.015, -0.0099999998}, 1}, {"SliderAltitudeSource", {-0.015, 0.0099999998}, 1}, {}, {{0.85000002, "0.2 + 0 * 0.065"}, 1}, {{0.85000002, "0.2 + 5 * 0.065"}, 1}, {}, {{0.85000002, "0.2 + 0 * 0.065"}, 1}, {{0.87, "0.2 + 0 * 0.065"}, 1}, {}, {{0.86000001, "0.2 + 1 * 0.065"}, 1}, {{0.87, "0.2 + 1 * 0.065"}, 1}, {}, {{0.86000001, "0.2 + 2 * 0.065"}, 1}, {{0.87, "0.2 + 2 * 0.065"}, 1}, {}, {{0.86000001, "0.2 + 3 * 0.065"}, 1}, {{0.87, "0.2 + 3 * 0.065"}, 1}, {}, {{0.86000001, "0.2 + 4 * 0.065"}, 1}, {{0.87, "0.2 + 4 * 0.065"}, 1}, {}, {{0.85000002, "0.2 + 5 * 0.065"}, 1}, {{0.87, "0.2 + 5 * 0.065"}, 1}, {}};
                        };
                        class AltStatic50
                        {
                            type = "text";
                            source = "static";
                            text = "50";
                            scale = 1;
                            sourceScale = 1;
                            align = "right";
                            pos[] = {{0.88, 0.183}, 1};
                            right[] = {{0.92000002, 0.183}, 1};
                            down[] = {{0.88, 0.213}, 1};
                        };
                        class AltStatic0
                        {
                            type = "text";
                            source = "static";
                            text = "0";
                            scale = 1;
                            sourceScale = 1;
                            align = "right";
                            pos[] = {{0.88, 0.50800002}, 1};
                            right[] = {{0.92000002, 0.50800002}, 1};
                            down[] = {{0.88, 0.53799999}, 1};
                        };
                    };
                    class SpeedGroup
                    {
                        condition = "speed-2.78";
                        class Static
                        {
                            type = "line";
                            width = 4;
                            points[] = {{"SliderSpeedSource", {0.015, 0.0099999998}, 1}, {"SliderSpeedSource", {0, 0}, 1}, {"SliderSpeedSource", {0.015, -0.0099999998}, 1}, {"SliderSpeedSource", {0.015, 0.0099999998}, 1}, {}, {{0.25, 0.2}, 1}, {{0.25, 0.52499998}, 1}, {}, {{0.25, 0.2}, 1}, {{0.23, 0.2}, 1}, {}, {{0.23999999, 0.26499999}, 1}, {{0.23, 0.26499999}, 1}, {}, {{0.23999999, 0.33000001}, 1}, {{0.23, 0.33000001}, 1}, {}, {{0.23999999, 0.39500001}, 1}, {{0.23, 0.39500001}, 1}, {}, {{0.23999999, 0.46000001}, 1}, {{0.23, 0.46000001}, 1}, {}, {{0.25, 0.52499998}, 1}, {{0.23, 0.52499998}, 1}, {}};
                        };
                        class SpeedStatic500
                        {
                            type = "text";
                            source = "static";
                            text = "500";
                            scale = 1;
                            sourceScale = 1;
                            align = "left";
                            pos[] = {{0.22, 0.183}, 1};
                            right[] = {{0.25999999, 0.183}, 1};
                            down[] = {{0.22, 0.213}, 1};
                        };
                        class SpeedStatic0
                        {
                            type = "text";
                            source = "static";
                            text = "0";
                            scale = 1;
                            sourceScale = 1;
                            align = "left";
                            pos[] = {{0.22, 0.50800002}, 1};
                            right[] = {{0.25999999, 0.50800002}, 1};
                            down[] = {{0.22, 0.53799999}, 1};
                        };
                    };
                    class HeadingNumber
                    {
                        type = "text";
                        source = "heading";
                        sourceScale = 1;
                        align = "center";
                        scale = 1;
                        pos[] = {{0.5, 0}, 1};
                        right[] = {{0.57999998, 0}, 1};
                        down[] = {{0.5, 0.050000001}, 1};
                    };
                    class HeadingHeadNumber
                    {
                        type = "text";
                        source = "cameraDir";
                        sourceScale = 1;
                        align = "center";
                        scale = 1;
                        pos[] = {{0.5, 0.057999998}, 1};
                        right[] = {{0.57999998, 0.057999998}, 1};
                        down[] = {{0.5, 0.108}, 1};
                    };
                    class HeadingGroupLeft
                    {
                        clipTL[] = {0, 0};
                        clipBR[] = {0.44999999, 1};
                        class HeadingScale
                        {
                            type = "scale";
                            horizontal = 1;
                            source = "heading";
                            sourceScale = 0.1;
                            width = 4;
                            NeverEatSeaWeed = 1;
                            top = 0.30000001;
                            center = 0.5;
                            bottom = 0.69999999;
                            lineXleft = 0.11;
                            lineYright = 0.1;
                            lineXleftMajor = 0.11;
                            lineYrightMajor = 0.090000004;
                            majorLineEach = 2;
                            numberEach = 2;
                            step = 0.5;
                            stepSize = 0.055555601;
                            align = "center";
                            scale = 1;
                            pos[] = {0.30000001, "0.00 + 0.05"};
                            right[] = {0.36000001, "0.00 + 0.05"};
                            down[] = {0.30000001, "0.04 + 0.05"};
                        };
                    };
                    class HeadingGroupRight: HeadingGroupLeft
                    {
                        clipTL[] = {0.55000001, 0};
                        clipBR[] = {1, 1};
                        class HeadingScale: HeadingScale {};
                    };
                    class Static
                    {
                        type = "line";
                        width = 4;
                        points[] = {{{0.46200001, 0.064999998}, 1}, {{0.53799999, 0.064999998}, 1}, {{0.55800003, 0.085000001}, 1}, {{0.53799999, 0.105}, 1}, {{0.46200001, 0.105}, 1}, {{0.442, 0.085000001}, 1}, {{0.46200001, 0.064999998}, 1}, {}, {{0.44499999, 0.0049999999}, 1}, {{0.55500001, 0.0049999999}, 1}, {{0.55500001, 0.045000002}, 1}, {{0.44499999, 0.045000002}, 1}, {{0.44499999, 0.0049999999}, 1}, {}, {"HorizonBank2", {0, -0.0019797001}, 1}, {"HorizonBank2", {0.001, -0.00171442}, 1}, {"HorizonBank2", {0.001732, -0.00098984805}, 1}, {"HorizonBank2", {0.0020000001, 0}, 1}, {"HorizonBank2", {0.001732, 0.00098984805}, 1}, {"HorizonBank2", {0.001, 0.00171442}, 1}, {"HorizonBank2", {0, 0.0019797001}, 1}, {"HorizonBank2", {-0.001, 0.00171442}, 1}, {"HorizonBank2", {-0.001732, 0.00098984805}, 1}, {"HorizonBank2", {-0.0020000001, 0}, 1}, {"HorizonBank2", {-0.001732, -0.00098984805}, 1}, {"HorizonBank2", {-0.001, -0.00171442}, 1}, {"HorizonBank2", {0, -0.0019797001}, 1}, {}, {"HorizonBank2", {0, -0.029695399}, 1}, {"HorizonBank2", {0.015, -0.0257162}, 1}, {"HorizonBank2", {0.025979999, -0.0148477}, 1}, {"HorizonBank2", {0.029999999, 0}, 1}, {}, {"HorizonBank2", {-0.029999999, 0}, 1}, {"HorizonBank2", {-0.025979999, -0.0148477}, 1}, {"HorizonBank2", {-0.015, -0.0257162}, 1}, {"HorizonBank2", {0, -0.029695399}, 1}, {}, {"HorizonBank2", {0.029999999, 1.29803e-009}, 1}, {"HorizonBank2", {0.050000001, 2.1633799e-009}, 1}, {}, {"HorizonBank2", {-0.029999999, -3.5411399e-010}, 1}, {"HorizonBank2", {-0.050000001, -5.9019101e-010}, 1}, {}, {"WeaponAim", {-0.050000001, 2.1633799e-009}, 1}, {"WeaponAim", {-0.059999999, 2.59606e-009}, 1}, {}, {"WeaponAim", {0.050000001, -5.9019101e-010}, 1}, {"WeaponAim", {0.059999999, -7.0822898e-010}, 1}, {}, {"WeaponAim", {-0.025, 0.0428617}, 1}, {"WeaponAim", {-0.029999999, 0.051433999}, 1}, {}, {"WeaponAim", {0.025, 0.0428617}, 1}, {"WeaponAim", {0.029999999, 0.051433999}, 1}, {}, {"WeaponAim", {-0.043301299, 0.0247462}, 1}, {"WeaponAim", {-0.0519615, 0.029695399}, 1}, {}, {"WeaponAim", {0.043301299, 0.0247462}, 1}, {"WeaponAim", {0.0519615, 0.029695399}, 1}, {}, {"SliderVSpeedSource", {-0.015, 0.0099999998}, 1}, {"SliderVSpeedSource", {0, 0}, 1}, {"SliderVSpeedSource", {-0.015, -0.0099999998}, 1}, {"SliderVSpeedSource", {-0.015, 0.0099999998}, 1}, {}, {{0.89999998, "0.6 - 0.3 * 0.04"}, 1}, {{0.89999998, "0.6 + 6.3 * 0.04"}, 1}, {}, {{0.89999998, "0.6 + 0 * 0.04"}, 1}, {{0.92000002, "0.6 + 0 * 0.04"}, 1}, {}, {{0.91000003, "0.6 + 1 * 0.04"}, 1}, {{0.92000002, "0.6 + 1 * 0.04"}, 1}, {}, {{0.91000003, "0.6 + 2 * 0.04"}, 1}, {{0.92000002, "0.6 + 2 * 0.04"}, 1}, {}, {{0.89999998, "0.6 + 3 * 0.04"}, 1}, {{0.92000002, "0.6 + 3 * 0.04"}, 1}, {}, {{0.91000003, "0.6 + 4 * 0.04"}, 1}, {{0.92000002, "0.6 + 4 * 0.04"}, 1}, {}, {{0.91000003, "0.6 + 5 * 0.04"}, 1}, {{0.92000002, "0.6 + 5 * 0.04"}, 1}, {}, {{0.89999998, "0.6 + 6 * 0.04"}, 1}, {{0.92000002, "0.6 + 6 * 0.04"}, 1}, {}, {{0.31, 0.112}, 1}, {{0.69, 0.112}, 1}, {}};
                    };
                    class Weapons
                    {
                        type = "text";
                        source = "weapon";
                        sourceScale = 1;
                        align = "right";
                        scale = 0.5;
                        pos[] = {{0.1, 0.93000001}, 1};
                        right[] = {{"0.16 - 0.02", 0.93000001}, 1};
                        down[] = {{0.1, 0.97000003}, 1};
                    };
                    class Ammo
                    {
                        type = "text";
                        source = "ammo";
                        sourceScale = 1;
                        align = "right";
                        scale = 0.5;
                        pos[] = {{0.1, 0.88}, 1};
                        right[] = {{"0.16 - 0.02", 0.88}, 1};
                        down[] = {{0.1, 0.92000002}, 1};
                    };
                    class cmWeapons
                    {
                        type = "text";
                        source = "cmweapon";
                        sourceScale = 1;
                        align = "left";
                        scale = 0.5;
                        pos[] = {{0.89999998, 0.93000001}, 1};
                        right[] = {{0.94, 0.93000001}, 1};
                        down[] = {{0.89999998, 0.97000003}, 1};
                    };
                    class cmAmmo
                    {
                        type = "text";
                        source = "cmammo";
                        sourceScale = 1;
                        align = "left";
                        scale = 0.5;
                        pos[] = {{0.89999998, 0.88}, 1};
                        right[] = {{0.94, 0.88}, 1};
                        down[] = {{0.89999998, 0.92000002}, 1};
                    };
                };
            };
        };
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret
            {
                body = "searchLight_HRot";
                gun = "searchLight_VRot";
                animationSourceBody = "searchLight_HRot";
                animationSourceGun = "searchLight_VRot";
                cameraBegin = "z_searchLight_pos";
                cameraEnd = "z_searchLight_dir";
                memoryPointGunnerOptics = "z_searchLight_pos";
                primaryObserver = 1;
                primaryGunner = 1;
                proxyIndex = 1;
                minElev = -74;
                maxElev = 14;
                initElev = -5;
                minTurn = -171;
                maxTurn = 171;
                initTurn = 0;
                GunnerDoor = "DoorL1_Open";
                class ViewOptics;
                class HitPoints
                {
                    class HitLightTurret
                    {
                        name = "hit_light_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitLightGun
                    {
                        name = "light";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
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
                        initFov = 0.46599999;
                        minFov = 0.46599999;
                        maxFov = 0.46599999;
                        visionMode[] = {"Normal", "NVG"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = 0.093000002;
                        minFov = 0.093000002;
                        maxFov = 0.093000002;
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                        initFov = 0.028999999;
                        minFov = 0.028999999;
                        maxFov = 0.028999999;
                    };
                };
                class OpticsOut
                {
                    class Monocular
                    {
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        minFov = 0.25;
                        maxFov = 1.25;
                        initFov = 0.75;
                        visionMode[] = {"Normal", "NVG"};
                        gunnerOpticsModel = "";
                        gunnerOpticsEffect[] = {};
                    };
                };
                class ViewGunner: ViewPilot
                {
                    initAngleX = -15;
                };
                startEngine = 0;
                gunnerHasFlares = 0;
                class Reflectors
                {
                    class Right
                    {
                        color[] = {7000, 7500, 10000};
                        ambient[] = {70, 75, 100};
                        intensity = 50;
                        size = 1;
                        innerAngle = 5;
                        outerAngle = 65;
                        coneFadeCoef = 10;
                        position = "z_searchLight_pos";
                        direction = "z_searchLight_dir";
                        hitpoint = "light";
                        selection = "z_searchLight_cone";
                        useFlare = 1;
                        dayLight = 0;
                        FlareSize = 4;
                        class Attenuation
                        {
                            start = 0;
                            constant = 0;
                            linear = 0;
                            quadratic = 0.050000001;
                            hardLimitStart = 400;
                            hardLimitEnd = 450;
                        };
                    };
                };
            };
            class LeftTurret: MainTurret
            {
                body = "GunL_HRot";
                gun = "GunL_VRot";
                animationSourceBody = "GunL_HRot";
                animationSourceGun = "GunL_VRot";
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
                selectionFireAnim = "zaslehL";
                minElev = -50;
                maxElev = 30;
                initElev = -30;
                minTurn = -3;
                maxTurn = 173;
                initTurn = 88;
                gunnerName = "$STR_A3_LEFT_GUNNER";
                gunnerOpticsModel = "\A3\Weapons_F_Beta\Reticle\Heli_Transport_01_Optics_Gunner_F";
                gunnerOutOpticsShowCursor = 1;
                gunnerOpticsShowCursor = 1;
                gunnerAction = "ACH_MH146_Gunner_Left";
                gunnerInAction = "ACH_MH146_Gunner_Left";
                gunnerLeftHandAnimName = "";
                gunnerRightHandAnimName = "";
                gunnerLeftLegAnimName = "";
                gunnerRightLegAnimName = "";
                commanding = -1;
                proxyIndex = 3;
                primaryObserver = 0;
                primaryGunner = 0;
                canEject = 0;
                gunnerCompartments = "Compartment2";
                soundServo[] = {"", 0.0099999998, 1};
                animationSourceHatch = "";
                stabilizedInAxes = "StabilizedInAxesNone";
                class ViewOptics: ViewOptics
                {
                    initAngleX = 0;
                    minAngleX = -30;
                    maxAngleX = 30;
                    initAngleY = 0;
                    minAngleY = -100;
                    maxAngleY = 100;
                    initFov = 0.69999999;
                    minFov = 0.25;
                    maxFov = 1.1;
                };
                memoryPointsGetInGunner = "pos gunner L";
                memoryPointsGetInGunnerDir = "pos gunner L dir";
                preciseGetInOut = 1;
                memoryPointsGetInGunnerPrecise = "pos gunner L";
                gunBeg = "z_gunL_muzzle";
                gunEnd = "z_gunL_chamber";
                memoryPointGun = "z_machinegunL";
                memoryPointGunnerOptics = "z_gunnerviewL";
                soundAttenuationTurret = "HeliAttenuationGunner";
                GunnerDoor = "";
                class HitPoints
                {
                    class HitLeftTurret
                    {
                        name = "hit_left_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitLeftGun
                    {
                        name = "hit_left_gun";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
            };
            class RightTurret: LeftTurret
            {
                body = "GunR_HRot";
                gun = "GunR_VRot";
                animationSourceBody = "GunR_HRot";
                animationSourceGun = "GunR_VRot";
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
                selectionFireAnim = "zaslehR";
                minTurn = -173;
                maxTurn = 3;
                initTurn = -88;
                gunnerName = "$STR_A3_RIGHT_GUNNER";
                commanding = -2;
                primaryGunner = 0;
                proxyIndex = 4;
                gunnerCompartments = "Compartment2";
                gunnerAction = "ACH_MH146_Gunner_Right";
                gunnerInAction = "ACH_MH146_Gunner_Right";
                gunnerLeftHandAnimName = "";
                gunnerRightHandAnimName = "";
                gunnerLeftLegAnimName = "";
                gunnerRightLegAnimName = "";
                GunnerDoor = "";
                memoryPointsGetInGunner = "pos gunner R";
                memoryPointsGetInGunnerDir = "pos gunner r dir";
                preciseGetInOut = 1;
                memoryPointsGetInGunnerPrecise = "pos gunner R";
                gunBeg = "z_gunR_muzzle";
                gunEnd = "z_gunR_chamber";
                memoryPointGun = "z_machinegunR";
                memoryPointGunnerOptics = "z_gunnerviewR";
                soundAttenuationTurret = "HeliAttenuationGunner";
                class HitPoints
                {
                    class HitRightTurret
                    {
                        name = "hit_right_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitRightGun
                    {
                        name = "hit_right_gun";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
            };
            class FLIRTurret: MainTurret
            {
                body = "FLIR_HRot";
                gun = "FLIR_VRot";
                animationSourceBody = "FLIR_HRot";
                animationSourceGun = "FLIR_VRot";
                cameraBegin = "z_FLIR_pos";
                cameraEnd = "z_FLIR_dir";
                memoryPointGunnerOptics = "z_FLIR_pos";
                gunnerAction = "ACH_MH146_Gunner_Flir";
                gunnerInAction = "ACH_MH146_Gunner_Flir";
                weapons[] = {"LaserDesignator_mounted"};
                magazines[] = {"LaserBatteries"};
                minElev = -90;
                maxElev = 45;
                initElev = 0;
                minTurn = -180;
                maxTurn = 180;
                initTurn = 0;
                primaryObserver = 0;
                primaryGunner = 0;
                canEject = 0;
                proxyIndex = 2;
                gunnerName = "FLIR Operator";
                gunnerCompartments = "Compartment2";
                memoryPointsGetInGunner = "pos cargo L";
                memoryPointsGetInGunnerDir = "pos cargo L dir";
                preciseGetInOut = 2;
                memoryPointsGetInGunnerPrecise = "pos cargo L";
                GunnerDoor = "";
                gunnerGetInAction = "ACH_MH146_GetInLeft";
                gunnerGetOutAction = "ACH_MH146_GetOutLeft";
                class ViewOptics;
                class HitPoints
                {
                    class HitFlirTurret
                    {
                        name = "hit_flir_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitFlirGun
                    {
                        name = "flir";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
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
                        initFov = 0.46599999;
                        minFov = 0.46599999;
                        maxFov = 0.46599999;
                        visionMode[] = {"Normal", "NVG", "Ti"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = 0.093000002;
                        minFov = 0.093000002;
                        maxFov = 0.093000002;
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                        initFov = 0.028999999;
                        minFov = 0.028999999;
                        maxFov = 0.028999999;
                    };
                };
                class OpticsOut
                {
                    class Monocular
                    {
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        minFov = 0.25;
                        maxFov = 1.25;
                        initFov = 0.75;
                        visionMode[] = {"Normal", "NVG"};
                        gunnerOpticsModel = "";
                        gunnerOpticsEffect[] = {};
                    };
                };
            };
        };
        class Components: Components
        {
            class SensorsManagerComponent
            {
                class Components
                {
                    class PassiveRadarSensorComponent: SensorTemplatePassiveRadar {};
                };
            };
            class VehicleSystemsDisplayManagerComponentLeft: VehicleSystemsTemplateLeftPilot {};
            class VehicleSystemsDisplayManagerComponentRight: VehicleSystemsTemplateRightPilot {};
            class TransportPylonsComponent
            {
                uiPicture = "\A3\Air_F_EPB\Heli_Light_03\data\UI\Heli_Light_03_3DEN_CA.paa";
                class Pylons
                {
                    class PylonLeft1
                    {
                        attachment = "rhs_mag_M151_7";
                        priority = 5;
                        hardpoints[] = {"RHS_HP_FFAR_ARMY", "RHS_HP_MELB", "RHS_HP_FFAR_USMC", "ACH_MH146_TOW_PYLON"};
                        UIposition[] = {0.059999999, 0.40000001};
                    };
                    class PylonRight1: PylonLeft1
                    {
                        attachment = "rhs_mag_M151_7";
                        mirroredMissilePos = 1;
                        hardpoints[] = {"RHS_HP_FFAR_ARMY", "RHS_HP_MELB", "RHS_HP_FFAR_USMC", "ACH_MH146_TOW_PYLON"};
                        UIposition[] = {0.58999997, 0.40000001};
                    };
                };
                class Presets
                {
                    class Empty
                    {
                        displayName = "$STR_empty";
                        attachment[] = {};
                    };
                    class Default
                    {
                        displayName = "$STR_vehicle_default";
                        attachment[] = {"rhs_mag_M151_7", "rhs_mag_M151_7"};
                    };
                    class M151_19
                    {
                        displayName = "Hydra M151 (19)";
                        attachment[] = {"rhs_mag_M151_19", "rhs_mag_M151_19"};
                    };
                    class M229_19
                    {
                        displayName = "Hydra M229 (19)";
                        attachment[] = {"rhs_mag_M229_19", "rhs_mag_M229_19"};
                    };
                    class M257
                    {
                        displayName = "Hydra M257 (осветительные)";
                        attachment[] = {"rhs_mag_M257_7", "rhs_mag_M257_7"};
                    };
                    class TOW
                    {
                        displayName = "BGM-71E TOW-2A";
                        attachment[] = {"ACH_MH146_PylonRack_2Rnd_TOW2A", "ACH_MH146_PylonRack_2Rnd_TOW2A"};
                    };
                };
            };
        };
        class RenderTargets
        {
            class MDF1
            {
                renderTarget = "rendertarget0";
                class View01
                {
                    pointPosition = "z_FLIR_pos";
                    pointDirection = "z_FLIR_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip0_topLeft", "pip0_topRight", "pip0_bottomLeft", "pip0_bottomRight"};
            };
            class MDF2
            {
                renderTarget = "rendertarget1";
                class View01
                {
                    pointPosition = "z_searchLight_pos";
                    pointDirection = "z_searchLight_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip1_topLeft", "pip1_topRight", "pip1_bottomLeft", "pip1_bottomRight"};
            };
            class MDF3
            {
                renderTarget = "rendertarget2";
                class View01
                {
                    pointPosition = "z_FLIR_pos";
                    pointDirection = "z_FLIR_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip2_topLeft", "pip2_topRight", "pip2_bottomLeft", "pip2_bottomRight"};
            };
        };
        class TextureSources
        {
            class AAF_01
            {
                displayName = "AAF";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_02
            {
                displayName = "AAF (Digital)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_dig_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_dig_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_dig_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_dig_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_03
            {
                displayName = "AAF (Green)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf_green\heli_medium01_main_aaf_green_co.paa", "ACH_MH146\data\skins\aaf_green\heli_medium01_main_aaf_green_co.paa", "ACH_MH146\data\skins\aaf_green\Heli_Medium01_ext_aaf_green_co.paa", "ACH_MH146\data\skins\aaf_green\Heli_Medium01_ext1_aaf_green_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_04
            {
                displayName = "AAF (Gray)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_gray_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_gray_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_ext_aaf_gray_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_ext1_aaf_gray_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_aaf_ca.paa"};
                factions[] = {};
            };
            class CAMO_01
            {
                displayName = "Camo (Desert)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\camo\heli_medium01_main_camo_des_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_main_camo_des_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext_camo_des_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext1_camo_des_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CAMO_02
            {
                displayName = "Camo (Digital)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\camo\heli_medium01_main_camo_digital_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_main_camo_digital_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext_camo_digital_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext1_camo_digital_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CAMO_03
            {
                displayName = "Camo (VSR)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\camo\heli_medium01_main_camo_vsr_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_main_camo_vsr_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext_camo_vsr_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext1_camo_vsr_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_01
            {
                displayName = "CSAT";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_02
            {
                displayName = "CSAT (Gray Hex)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_gray_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_gray_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_gray_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_gray_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_03
            {
                displayName = "CSAT (Pacific)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext1_csat_ghex_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class BLK_01
            {
                displayName = "Black";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext_nato_blk_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext1_nato_blk_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class ITA_01
            {
                displayName = "Italian Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\ita\heli_medium01_main_ita_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_main_ita_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_ext_ita_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_ext1_ita_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ita_ca.paa"};
                factions[] = {};
            };
            class NATO_01
            {
                displayName = "NATO";
                author = "joker006";
                textures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class NATO_02
            {
                displayName = "NATO (Sand)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_sand_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_sand_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext_nato_sand_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext1_nato_sand_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class NATO_03
            {
                displayName = "NATO (Veteran)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_ext_co.paa", "ACH_MH146\data\skins\veteran\Heli_Medium01_vietnam_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class Military
            {
                displayName = "Military";
                author = "joker006";
                textures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class LDF_01
            {
                displayName = "LDF";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext1_ldf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class TKA_01
            {
                displayName = "Takistan Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext1_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_in_tka_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class UN_01
            {
                displayName = "United Nations";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\un\heli_medium01_main_un_co.paa", "ACH_MH146\data\skins\un\heli_medium01_main_un_co.paa", "ACH_MH146\data\skins\un\Heli_Medium01_ext_un_co.paa", "ACH_MH146\data\skins\un\Heli_Medium01_ext1_un_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_un_ca.paa"};
                factions[] = {};
            };
            class US_01
            {
                displayName = "United States Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\us\heli_medium01_main_us_co.paa", "ACH_MH146\data\skins\us\heli_medium01_main_us_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext_us_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext1_us_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_us_ca.paa"};
                factions[] = {};
            };
            class US_02
            {
                displayName = "United States Army (Desert)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\us\heli_medium01_main_us_des_co.paa", "ACH_MH146\data\skins\us\heli_medium01_main_us_des_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext_us_des_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext1_us_des_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class US_03
            {
                displayName = "United States Army (Black)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_ext_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_ext1_nato_blk_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_us_ca.paa"};
                factions[] = {};
            };
            class Veteran
            {
                displayName = "Veteran";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_ext_co.paa", "ACH_MH146\data\skins\veteran\Heli_Medium01_vietnam_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class Wolves_01
            {
                displayName = "Wolves PMC";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
                factions[] = {};
            };
            class Wolves_02
            {
                displayName = "Wolves PMC (Blue)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_blue_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_blue_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_blue_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_blue_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
                factions[] = {};
            };
            class Wolves_03
            {
                displayName = "Wolves PMC (Desert)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_des_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_des_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_des_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_des_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
                factions[] = {};
            };
        };
        hiddenSelections[] = {"camo1", "camo2", "camo3", "camo4", "camo5", "camo6"};
        hiddenSelectionsTextures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
    };
    class ACH_MH146_B_Gunship: ACH_MH146_Gunship_Base
    {
        scope = 2;
        scopeCurator = 2;
        author = "joker006, ACH";
        displayName = "MH-146 Griffin (Gunship)";
        side = 1;
        faction = "BLU_F";
        crew = "B_Helipilot_F";
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret {};
            class LeftTurret: LeftTurret
            {
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class RightTurret: RightTurret
            {
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class FLIRTurret: FLIRTurret {};
        };
        hiddenSelectionsTextures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
    };
    class ACH_MH146_B_Wolves_Gunship: ACH_MH146_Gunship_Base
    {
        scope = 2;
        scopeCurator = 2;
        author = "joker006, ACH";
        displayName = "MH-146 Griffin (Gunship)";
        side = 1;
        faction = "ACH_MH146_Wolves";
        crew = "B_Helipilot_F";
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret {};
            class LeftTurret: LeftTurret
            {
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class RightTurret: RightTurret
            {
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class FLIRTurret: FLIRTurret {};
        };
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
    };
    class ACH_MH146_I_Gunship: ACH_MH146_Gunship_Base
    {
        scope = 2;
        scopeCurator = 2;
        author = "joker006, ACH";
        displayName = "CH-146 Griffin (Gunship)";
        side = 2;
        faction = "IND_F";
        crew = "I_Helipilot_F";
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret {};
            class LeftTurret: LeftTurret
            {
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class RightTurret: RightTurret
            {
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class FLIRTurret: FLIRTurret {};
        };
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_I_E_Gunship: ACH_MH146_Gunship_Base
    {
        scope = 2;
        scopeCurator = 2;
        author = "joker006, ACH";
        displayName = "CH-146 Griffin (Gunship)";
        side = 2;
        faction = "IND_E_F";
        crew = "I_E_Helipilot_F";
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret {};
            class LeftTurret: LeftTurret
            {
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class RightTurret: RightTurret
            {
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class FLIRTurret: FLIRTurret {};
        };
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext1_ldf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_Gunship: ACH_MH146_Gunship_Base
    {
        scope = 2;
        scopeCurator = 2;
        author = "joker006, ACH";
        displayName = "PO-146 Griffin (Gunship)";
        side = 0;
        faction = "OPF_F";
        crew = "O_Helipilot_F";
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret {};
            class LeftTurret: LeftTurret
            {
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class RightTurret: RightTurret
            {
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class FLIRTurret: FLIRTurret {};
        };
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_T_Gunship: ACH_MH146_Gunship_Base
    {
        scope = 2;
        scopeCurator = 2;
        author = "joker006, ACH";
        displayName = "PO-146 Griffin (Gunship)";
        side = 0;
        faction = "OPF_T_F";
        crew = "O_T_Helipilot_F";
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret {};
            class LeftTurret: LeftTurret
            {
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class RightTurret: RightTurret
            {
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class FLIRTurret: FLIRTurret {};
        };
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext1_csat_ghex_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_TKA_Gunship: ACH_MH146_Gunship_Base
    {
        scope = 2;
        scopeCurator = 2;
        author = "joker006, ACH";
        displayName = "CH-146 Griffin (Gunship)";
        side = 0;
        faction = "ACH_MH146_TKA";
        crew = "O_Helipilot_F";
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret {};
            class LeftTurret: LeftTurret
            {
                weapons[] = {"ACH_MH146_M134_L"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class RightTurret: RightTurret
            {
                weapons[] = {"ACH_MH146_M134_R"};
                magazines[] = {"rhs_mag_762x51_m80a1_4000"};
            };
            class FLIRTurret: FLIRTurret {};
        };
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\Heli_Medium01_ext_tka_co.paa", "ACH_MH146\data\skins\tka\Heli_Medium01_ext1_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_in_tka_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_Utility_Base: ACH_MH146_Base
    {
        scope = 0;
        displayName = "MH-146 Griffin";
        model = "ACH_MH146\ACH_MH146_utility.p3d";
        armor = 50;
        slingLoadMaxCargoMass = 3000;
        slingLoadMemoryPoint = "slingLoad0";
        weapons[] = {"CMFlareLauncher"};
        magazines[] = {"240Rnd_CMFlare_Chaff_Magazine"};
        memoryPointCM[] = {"flare_launcher1", "flare_launcher2"};
        memoryPointCMDir[] = {"flare_launcher1_dir", "flare_launcher2_dir"};
        transportSoldier = 9;
        cargoProxyIndexes[] = {1, 2, 3, 4, 5, 6, 7, 8, 9};
        getInProxyOrder[] = {1, 2, 3, 4, 5, 6, 7, 8, 9};
        cargoIsCoDriver[] = {0, 0, 0, 0, 0, 0, 0, 0, 0};
        hideWeaponsCargo = 1;
        cargopreciseGetInOut[] = {2};
        cargoGetInAction[] = {"ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft"};
        cargoGetOutAction[] = {"ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft"};
        cargoDoors[] = {"DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open"};
        cargoCompartments[] = {"Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2"};
        memoryPointsGetInCargo[] = {"pos Cargo R", "pos Cargo L", "pos Cargo R", "pos Cargo R", "pos Cargo L", "pos Cargo R", "pos Cargo L", "pos Cargo R", "pos Cargo L"};
        memoryPointsGetInCargoDir[] = {"pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir"};
        memoryPointsGetInCargoPrecise[] = {"pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir"};
        cargoAction[] = {"ACH_MH146_Passenger_Right_01", "ACH_MH146_Passenger_Left_02", "ACH_MH146_Passenger_Right_02", "ACH_MH146_Side_Passenger_Right_02", "ACH_MH146_Side_Passenger_Left_02", "ACH_MH146_Passenger_01", "ACH_MH146_Passenger_01", "passenger_flatground_generic02", "passenger_flatground_generic02"};
        editorPreview = "\ACH_MH146\preview\utility.jpg";
        ace_cargo_space = 4;
        ace_cargo_hasCargo = 1;
        ace_fastroping_enabled = 1;
        ace_fastroping_ropeOrigins[] = {"fastrope0", "fastrope1"};
        class AnimationSources: AnimationSources
        {
            class AddWinch: AddWinch
            {
                initPhase = 0;
            };
            class AddCargohook: AddCargohook
            {
                initPhase = 0;
            };
            class AddCargoHook_cover: AddCargoHook_cover
            {
                initPhase = 1;
            };
            class AddFlareLauncher
            {
                displayName = "Hide Flare Launchers";
                source = "user";
                animPeriod = 1;
                initPhase = 0;
                isComponent = 1;
            };
            class AddNoseradar
            {
                displayName = "Hide Nose Radar";
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
        };
        class UserActions: UserActions
        {
            class DoorL3_Open: DoorL1_Open
            {
                displayName = "Open Left door";
                position = "action_doorL3";
                condition = "((this DoorPhase 'DoorL3_Open') == 0) && (alive this)";
                statement = "this animatedoor ['DoorL3_Open', 1]";
            };
            class DoorR3_Open: DoorL1_Open
            {
                displayName = "Open Right door";
                position = "action_doorR3";
                condition = "((this DoorPhase 'DoorR3_Open') == 0) && (alive this)";
                statement = "this animatedoor ['DoorR3_Open', 1]";
            };
            class DoorL3_Close: DoorL1_Close
            {
                displayName = "Close Left door";
                position = "action_doorL3";
                condition = "((this DoorPhase 'DoorL3_Open') > 0) && (alive this)";
                statement = "this animatedoor ['DoorL3_Open', 0]";
            };
            class DoorR3_Close: DoorL1_Close
            {
                displayName = "Close Right door";
                position = "action_doorR3";
                condition = "((this DoorPhase 'DoorR3_Open') > 0) && (alive this)";
                statement = "this animatedoor ['DoorR3_Open', 0]";
            };
        };
        class CargoTurret;
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret
            {
                body = "searchLight_HRot";
                gun = "searchLight_VRot";
                animationSourceBody = "searchLight_HRot";
                animationSourceGun = "searchLight_VRot";
                cameraBegin = "z_searchLight_pos";
                cameraEnd = "z_searchLight_dir";
                memoryPointGunnerOptics = "z_searchLight_pos";
                primaryObserver = 0;
                proxyIndex = 1;
                minElev = -74;
                maxElev = 14;
                initElev = -5;
                minTurn = -171;
                maxTurn = 171;
                initTurn = 0;
                GunnerDoor = "DoorL1_Open";
                class ViewOptics;
                class HitPoints
                {
                    class HitLightTurret
                    {
                        name = "hit_light_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitLightGun
                    {
                        name = "light";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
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
                        initFov = 0.46599999;
                        minFov = 0.46599999;
                        maxFov = 0.46599999;
                        visionMode[] = {"Normal", "NVG"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = 0.093000002;
                        minFov = 0.093000002;
                        maxFov = 0.093000002;
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                        initFov = 0.028999999;
                        minFov = 0.028999999;
                        maxFov = 0.028999999;
                    };
                };
                class OpticsOut
                {
                    class Monocular
                    {
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        minFov = 0.25;
                        maxFov = 1.25;
                        initFov = 0.75;
                        visionMode[] = {"Normal", "NVG"};
                        gunnerOpticsModel = "";
                        gunnerOpticsEffect[] = {};
                    };
                };
                class ViewGunner: ViewPilot
                {
                    initAngleX = -15;
                };
                startEngine = 0;
                gunnerHasFlares = 0;
                class Reflectors
                {
                    class Right
                    {
                        color[] = {7000, 7500, 10000};
                        ambient[] = {70, 75, 100};
                        intensity = 50;
                        size = 1;
                        innerAngle = 5;
                        outerAngle = 65;
                        coneFadeCoef = 10;
                        position = "z_searchLight_pos";
                        direction = "z_searchLight_dir";
                        hitpoint = "light";
                        selection = "z_searchLight_cone";
                        useFlare = 1;
                        dayLight = 0;
                        FlareSize = 4;
                        class Attenuation
                        {
                            start = 0;
                            constant = 0;
                            linear = 0;
                            quadratic = 0.050000001;
                            hardLimitStart = 400;
                            hardLimitEnd = 450;
                        };
                    };
                };
            };
            class FLIRTurret: MainTurret
            {
                body = "FLIR_HRot";
                gun = "FLIR_VRot";
                animationSourceBody = "FLIR_HRot";
                animationSourceGun = "FLIR_VRot";
                cameraBegin = "z_FLIR_pos";
                cameraEnd = "z_FLIR_dir";
                memoryPointGunnerOptics = "z_FLIR_pos";
                gunnerAction = "ACH_MH146_Gunner_Flir";
                gunnerInAction = "ACH_MH146_Gunner_Flir";
                weapons[] = {"LaserDesignator_mounted"};
                magazines[] = {"LaserBatteries"};
                minElev = -90;
                maxElev = 45;
                initElev = 0;
                minTurn = -180;
                maxTurn = 180;
                initTurn = 0;
                primaryObserver = 1;
                primaryGunner = 1;
                canEject = 0;
                proxyIndex = 2;
                gunnerName = "FLIR Operator";
                gunnerCompartments = "Compartment2";
                memoryPointsGetInGunner = "pos cargo L";
                memoryPointsGetInGunnerDir = "pos cargo L dir";
                preciseGetInOut = 2;
                memoryPointsGetInGunnerPrecise = "pos cargo L";
                GunnerDoor = "DoorL3_Open";
                gunnerGetInAction = "ACH_MH146_GetInLeft";
                gunnerGetOutAction = "ACH_MH146_GetOutLeft";
                class ViewOptics;
                class HitPoints
                {
                    class HitFlirTurret
                    {
                        name = "hit_flir_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitFlirGun
                    {
                        name = "flir";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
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
                        initFov = 0.46599999;
                        minFov = 0.46599999;
                        maxFov = 0.46599999;
                        visionMode[] = {"Normal", "NVG", "Ti"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = 0.093000002;
                        minFov = 0.093000002;
                        maxFov = 0.093000002;
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                        initFov = 0.028999999;
                        minFov = 0.028999999;
                        maxFov = 0.028999999;
                    };
                };
                class OpticsOut
                {
                    class Monocular
                    {
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        minFov = 0.25;
                        maxFov = 1.25;
                        initFov = 0.75;
                        visionMode[] = {"Normal", "NVG"};
                        gunnerOpticsModel = "";
                        gunnerOpticsEffect[] = {};
                    };
                };
            };
        };
        class Components: Components
        {
            class SensorsManagerComponent
            {
                class Components
                {
                    class PassiveRadarSensorComponent: SensorTemplatePassiveRadar {};
                };
            };
            class VehicleSystemsDisplayManagerComponentLeft: VehicleSystemsTemplateLeftPilot {};
            class VehicleSystemsDisplayManagerComponentRight: VehicleSystemsTemplateRightPilot {};
        };
        class RenderTargets
        {
            class MDF1
            {
                renderTarget = "rendertarget0";
                class View01
                {
                    pointPosition = "z_FLIR_pos";
                    pointDirection = "z_FLIR_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip0_topLeft", "pip0_topRight", "pip0_bottomLeft", "pip0_bottomRight"};
            };
            class MDF2
            {
                renderTarget = "rendertarget1";
                class View01
                {
                    pointPosition = "z_searchLight_pos";
                    pointDirection = "z_searchLight_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip1_topLeft", "pip1_topRight", "pip1_bottomLeft", "pip1_bottomRight"};
            };
            class MDF3
            {
                renderTarget = "rendertarget2";
                class View01
                {
                    pointPosition = "z_FLIR_pos";
                    pointDirection = "z_FLIR_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip2_topLeft", "pip2_topRight", "pip2_bottomLeft", "pip2_bottomRight"};
            };
        };
        hiddenSelections[] = {"camo1", "camo2", "camo3", "camo4", "camo5", "camo6"};
        hiddenSelectionsTextures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
        class TextureSources
        {
            class AAF_01
            {
                displayName = "AAF";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_02
            {
                displayName = "AAF (Digital)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_dig_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_dig_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_dig_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_dig_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_03
            {
                displayName = "AAF (Green)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf_green\heli_medium01_main_aaf_green_co.paa", "ACH_MH146\data\skins\aaf_green\heli_medium01_main_aaf_green_co.paa", "ACH_MH146\data\skins\aaf_green\Heli_Medium01_ext_aaf_green_co.paa", "ACH_MH146\data\skins\aaf_green\Heli_Medium01_ext1_aaf_green_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_04
            {
                displayName = "AAF (Gray)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_gray_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_gray_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_ext_aaf_gray_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_ext1_aaf_gray_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_aaf_ca.paa"};
                factions[] = {};
            };
            class CAMO_01
            {
                displayName = "Camo (Desert)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\camo\heli_medium01_main_camo_des_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_main_camo_des_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext_camo_des_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext1_camo_des_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CAMO_02
            {
                displayName = "Camo (Digital)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\camo\heli_medium01_main_camo_digital_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_main_camo_digital_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext_camo_digital_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext1_camo_digital_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CAMO_03
            {
                displayName = "Camo (VSR)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\camo\heli_medium01_main_camo_vsr_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_main_camo_vsr_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext_camo_vsr_co.paa", "ACH_MH146\data\skins\camo\heli_medium01_ext1_camo_vsr_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_01
            {
                displayName = "CSAT";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_02
            {
                displayName = "CSAT (Gray Hex)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_gray_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_gray_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_gray_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_gray_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_03
            {
                displayName = "CSAT (Pacific)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext1_csat_ghex_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class BLK_01
            {
                displayName = "Black";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext_nato_blk_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext1_nato_blk_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class ITA_01
            {
                displayName = "Italian Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\ita\heli_medium01_main_ita_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_main_ita_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_ext_ita_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_ext1_ita_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ita_ca.paa"};
                factions[] = {};
            };
            class NATO_01
            {
                displayName = "NATO";
                author = "joker006";
                textures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class NATO_02
            {
                displayName = "NATO (Sand)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_sand_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_sand_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext_nato_sand_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext1_nato_sand_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class NATO_03
            {
                displayName = "NATO (Veteran)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_ext_co.paa", "ACH_MH146\data\skins\veteran\Heli_Medium01_vietnam_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class Military
            {
                displayName = "Military";
                author = "joker006";
                textures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class LDF_01
            {
                displayName = "LDF";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext1_ldf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class TKA_01
            {
                displayName = "Takistan Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext1_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_in_tka_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class UN_01
            {
                displayName = "United Nations";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\un\heli_medium01_main_un_co.paa", "ACH_MH146\data\skins\un\heli_medium01_main_un_co.paa", "ACH_MH146\data\skins\un\Heli_Medium01_ext_un_co.paa", "ACH_MH146\data\skins\un\Heli_Medium01_ext1_un_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_un_ca.paa"};
                factions[] = {};
            };
            class US_01
            {
                displayName = "United States Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\us\heli_medium01_main_us_co.paa", "ACH_MH146\data\skins\us\heli_medium01_main_us_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext_us_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext1_us_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_us_ca.paa"};
                factions[] = {};
            };
            class US_02
            {
                displayName = "United States Army (Desert)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\us\heli_medium01_main_us_des_co.paa", "ACH_MH146\data\skins\us\heli_medium01_main_us_des_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext_us_des_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext1_us_des_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class US_03
            {
                displayName = "United States Army (Black)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_ext_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_ext1_nato_blk_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_us_ca.paa"};
                factions[] = {};
            };
            class Veteran
            {
                displayName = "Veteran";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_ext_co.paa", "ACH_MH146\data\skins\veteran\Heli_Medium01_vietnam_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class Wolves_01
            {
                displayName = "Wolves PMC";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
                factions[] = {};
            };
            class Wolves_02
            {
                displayName = "Wolves PMC (Blue)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_blue_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_blue_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_blue_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_blue_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
                factions[] = {};
            };
            class Wolves_03
            {
                displayName = "Wolves PMC (Desert)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_des_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_des_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_des_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_des_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
                factions[] = {};
            };
        };
    };
    class ACH_MH146_FFV_Base: ACH_MH146_Utility_Base
    {
        scope = 0;
        displayName = "MH-146 Griffin (FFV)";
        model = "ACH_MH146\ACH_MH146_utility.p3d";
        armor = 50;
        slingLoadMaxCargoMass = 3000;
        slingLoadMemoryPoint = "slingLoad0";
        weapons[] = {"CMFlareLauncher"};
        magazines[] = {"240Rnd_CMFlare_Chaff_Magazine"};
        memoryPointCM[] = {"flare_launcher1", "flare_launcher2"};
        memoryPointCMDir[] = {"flare_launcher1_dir", "flare_launcher2_dir"};
        transportSoldier = 0;
        cargoProxyIndexes[] = {2, 3};
        getInProxyOrder[] = {2, 3};
        cargoIsCoDriver[] = {0, 0, 0, 0, 0, 0, 0, 0, 0};
        hideWeaponsCargo = 1;
        cargopreciseGetInOut[] = {2};
        cargoGetInAction[] = {"ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft"};
        cargoGetOutAction[] = {"ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft"};
        cargoDoors[] = {"DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open"};
        cargoCompartments[] = {"Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2", "Compartment2"};
        memoryPointsGetInCargo[] = {"pos Cargo R", "pos Cargo L", "pos Cargo R", "pos Cargo R", "pos Cargo L", "pos Cargo R", "pos Cargo L", "pos Cargo R", "pos Cargo L"};
        memoryPointsGetInCargoDir[] = {"pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir"};
        memoryPointsGetInCargoPrecise[] = {"pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir"};
        cargoAction[] = {"ACH_MH146_Passenger_Right_01", "ACH_MH146_Passenger_Left_02", "ACH_MH146_Passenger_Right_02", "ACH_MH146_Side_Passenger_Right_02", "ACH_MH146_Side_Passenger_Left_02", "ACH_MH146_Passenger_01", "ACH_MH146_Passenger_01", "passenger_flatground_generic02", "passenger_flatground_generic02"};
        class AnimationSources: AnimationSources
        {
            class DoorL3_Open
            {
                source = "user";
                sound = "RollDoorsSound";
                animPeriod = 1;
                initPhase = 1;
            };
            class DoorR3_Open: DoorL3_Open {};
            class AddWinch: AddWinch
            {
                initPhase = 0;
            };
            class AddCargohook: AddCargohook
            {
                initPhase = 0;
            };
            class AddCargoHook_cover: AddCargoHook_cover
            {
                initPhase = 1;
            };
            class AddFlareLauncher
            {
                displayName = "Hide Flare Launchers";
                source = "user";
                animPeriod = 1;
                initPhase = 0;
                isComponent = 1;
            };
            class AddNoseradar
            {
                displayName = "Hide Nose Radar";
                source = "user";
                animPeriod = 1;
                initPhase = 1;
                isComponent = 1;
            };
        };
        class UserActions: UserActions {};
        class CargoTurret;
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret
            {
                body = "searchLight_HRot";
                gun = "searchLight_VRot";
                animationSourceBody = "searchLight_HRot";
                animationSourceGun = "searchLight_VRot";
                cameraBegin = "z_searchLight_pos";
                cameraEnd = "z_searchLight_dir";
                memoryPointGunnerOptics = "z_searchLight_pos";
                primaryObserver = 0;
                proxyIndex = 1;
                minElev = -74;
                maxElev = 14;
                initElev = -5;
                minTurn = -171;
                maxTurn = 171;
                initTurn = 0;
                GunnerDoor = "DoorL1_Open";
                class ViewOptics;
                class HitPoints
                {
                    class HitLightTurret
                    {
                        name = "hit_light_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitLightGun
                    {
                        name = "light";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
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
                        initFov = 0.46599999;
                        minFov = 0.46599999;
                        maxFov = 0.46599999;
                        visionMode[] = {"Normal", "NVG"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = 0.093000002;
                        minFov = 0.093000002;
                        maxFov = 0.093000002;
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                        initFov = 0.028999999;
                        minFov = 0.028999999;
                        maxFov = 0.028999999;
                    };
                };
                class OpticsOut
                {
                    class Monocular
                    {
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        minFov = 0.25;
                        maxFov = 1.25;
                        initFov = 0.75;
                        visionMode[] = {"Normal", "NVG"};
                        gunnerOpticsModel = "";
                        gunnerOpticsEffect[] = {};
                    };
                };
                class ViewGunner: ViewPilot
                {
                    initAngleX = -15;
                };
                startEngine = 0;
                gunnerHasFlares = 0;
                class Reflectors
                {
                    class Right
                    {
                        color[] = {7000, 7500, 10000};
                        ambient[] = {70, 75, 100};
                        intensity = 50;
                        size = 1;
                        innerAngle = 5;
                        outerAngle = 65;
                        coneFadeCoef = 10;
                        position = "z_searchLight_pos";
                        direction = "z_searchLight_dir";
                        hitpoint = "light";
                        selection = "z_searchLight_cone";
                        useFlare = 1;
                        dayLight = 0;
                        FlareSize = 4;
                        class Attenuation
                        {
                            start = 0;
                            constant = 0;
                            linear = 0;
                            quadratic = 0.050000001;
                            hardLimitStart = 400;
                            hardLimitEnd = 450;
                        };
                    };
                };
            };
            class FLIRTurret: MainTurret
            {
                body = "FLIR_HRot";
                gun = "FLIR_VRot";
                animationSourceBody = "FLIR_HRot";
                animationSourceGun = "FLIR_VRot";
                cameraBegin = "z_FLIR_pos";
                cameraEnd = "z_FLIR_dir";
                memoryPointGunnerOptics = "z_FLIR_pos";
                gunnerAction = "ACH_MH146_Gunner_Flir";
                gunnerInAction = "ACH_MH146_Gunner_Flir";
                weapons[] = {"LaserDesignator_mounted"};
                magazines[] = {"LaserBatteries"};
                minElev = -90;
                maxElev = 45;
                initElev = 0;
                minTurn = -180;
                maxTurn = 180;
                initTurn = 0;
                primaryObserver = 1;
                primaryGunner = 1;
                canEject = 0;
                proxyIndex = 2;
                gunnerName = "FLIR Operator";
                gunnerCompartments = "Compartment2";
                memoryPointsGetInGunner = "pos cargo L";
                memoryPointsGetInGunnerDir = "pos cargo L dir";
                preciseGetInOut = 2;
                memoryPointsGetInGunnerPrecise = "pos cargo L";
                GunnerDoor = "DoorL3_Open";
                gunnerGetInAction = "ACH_MH146_GetInLeft";
                gunnerGetOutAction = "ACH_MH146_GetOutLeft";
                class ViewOptics;
                class HitPoints
                {
                    class HitFlirTurret
                    {
                        name = "hit_flir_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitFlirGun
                    {
                        name = "flir";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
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
                        initFov = 0.46599999;
                        minFov = 0.46599999;
                        maxFov = 0.46599999;
                        visionMode[] = {"Normal", "NVG", "Ti"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = 0.093000002;
                        minFov = 0.093000002;
                        maxFov = 0.093000002;
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                        initFov = 0.028999999;
                        minFov = 0.028999999;
                        maxFov = 0.028999999;
                    };
                };
                class OpticsOut
                {
                    class Monocular
                    {
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        minFov = 0.25;
                        maxFov = 1.25;
                        initFov = 0.75;
                        visionMode[] = {"Normal", "NVG"};
                        gunnerOpticsModel = "";
                        gunnerOpticsEffect[] = {};
                    };
                };
            };
            class CargoTurret_01: CargoTurret
            {
                gunnerName = "FFV Left Front";
                gunnerGetInAction = "GetInLOW";
                gunnerGetOutAction = "GetOutLOW";
                gunnerAction = "passenger_bench_1";
                gunnerCompartments = "5";
                memoryPointsGetInGunner = "pos Cargo L";
                memoryPointsGetInGunnerDir = "pos Cargo L dir";
                proxyIndex = 1;
                maxElev = 40;
                minElev = -60;
                maxTurn = 75;
                minTurn = -60;
                isPersonTurret = 1;
                ejectDeadGunner = 0;
                playerPosition = 4;
                soundAttenuationTurret = "";
                disableSoundAttenuation = 1;
                LODTurnedIn = 1000;
                LODTurnedOut = 1000;
            };
            class CargoTurret_05: CargoTurret_01
            {
                gunnerName = "FFV Left Inside";
                proxyIndex = 5;
                gunnerAction = "passenger_inside_2";
                maxTurn = 105;
                minTurn = 35;
            };
            class CargoTurret_07: CargoTurret_01
            {
                gunnerName = "FFV Left Middle";
                proxyIndex = 7;
                gunnerAction = "passenger_inside_2";
                maxTurn = 50;
                minTurn = -40;
            };
            class CargoTurret_09: CargoTurret_01
            {
                gunnerName = "FFV Left Back";
                proxyIndex = 9;
                gunnerAction = "passenger_inside_2";
                maxTurn = 40;
                minTurn = -40;
            };
            class CargoTurret_10: CargoTurret
            {
                gunnerName = "FFV Right Front";
                gunnerGetInAction = "GetInLOW";
                gunnerGetOutAction = "GetOutLOW";
                gunnerAction = "passenger_bench_1";
                gunnerCompartments = "5";
                memoryPointsGetInGunner = "pos Cargo R";
                memoryPointsGetInGunnerDir = "pos Cargo R dir";
                proxyIndex = 10;
                maxElev = 40;
                minElev = -60;
                maxTurn = 75;
                minTurn = -60;
                isPersonTurret = 1;
                ejectDeadGunner = 0;
                playerPosition = 4;
                soundAttenuationTurret = "";
                disableSoundAttenuation = 1;
                LODTurnedIn = 1000;
                LODTurnedOut = 1000;
            };
            class CargoTurret_04: CargoTurret_10
            {
                gunnerName = "FFV Right Inside";
                proxyIndex = 4;
                gunnerAction = "passenger_inside_2";
                maxTurn = -35;
                minTurn = -105;
            };
            class CargoTurret_06: CargoTurret_10
            {
                gunnerName = "FFV Right Middle";
                proxyIndex = 6;
                gunnerAction = "passenger_inside_2";
                maxTurn = 50;
                minTurn = -40;
            };
            class CargoTurret_08: CargoTurret_10
            {
                gunnerName = "FFV Right Back";
                proxyIndex = 8;
                gunnerAction = "passenger_inside_2";
                maxTurn = 40;
                minTurn = -40;
            };
        };
        class Components: Components
        {
            class SensorsManagerComponent
            {
                class Components
                {
                    class PassiveRadarSensorComponent: SensorTemplatePassiveRadar {};
                };
            };
            class VehicleSystemsDisplayManagerComponentLeft: VehicleSystemsTemplateLeftPilot {};
            class VehicleSystemsDisplayManagerComponentRight: VehicleSystemsTemplateRightPilot {};
        };
        class RenderTargets
        {
            class MDF1
            {
                renderTarget = "rendertarget0";
                class View01
                {
                    pointPosition = "z_FLIR_pos";
                    pointDirection = "z_FLIR_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip0_topLeft", "pip0_topRight", "pip0_bottomLeft", "pip0_bottomRight"};
            };
            class MDF2
            {
                renderTarget = "rendertarget1";
                class View01
                {
                    pointPosition = "z_searchLight_pos";
                    pointDirection = "z_searchLight_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip1_topLeft", "pip1_topRight", "pip1_bottomLeft", "pip1_bottomRight"};
            };
            class MDF3
            {
                renderTarget = "rendertarget2";
                class View01
                {
                    pointPosition = "z_FLIR_pos";
                    pointDirection = "z_FLIR_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip2_topLeft", "pip2_topRight", "pip2_bottomLeft", "pip2_bottomRight"};
            };
        };
    };
    class ACH_MH146_B_Utility: ACH_MH146_Utility_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "MH-146 Griffin";
        side = 1;
        faction = "BLU_F";
        crew = "B_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
    };
    class ACH_MH146_B_Wolves_Utility: ACH_MH146_Utility_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "MH-146 Griffin";
        side = 1;
        faction = "ACH_MH146_Wolves";
        crew = "B_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
    };
    class ACH_MH146_I_Utility: ACH_MH146_Utility_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin";
        side = 2;
        faction = "IND_F";
        crew = "I_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_I_E_Utility: ACH_MH146_Utility_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin";
        side = 2;
        faction = "IND_E_F";
        crew = "I_E_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext1_ldf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_Utility: ACH_MH146_Utility_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "PO-146 Griffin";
        side = 0;
        faction = "OPF_F";
        crew = "O_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_T_Utility: ACH_MH146_Utility_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "PO-146 Griffin";
        side = 0;
        faction = "OPF_T_F";
        crew = "O_T_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext1_csat_ghex_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_TKA_Utility: ACH_MH146_Utility_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin";
        side = 0;
        faction = "ACH_MH146_TKA";
        crew = "O_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext1_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_in_tka_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_B_FFV: ACH_MH146_FFV_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "MH-146 Griffin (FFV)";
        side = 1;
        faction = "BLU_F";
        crew = "B_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
    };
    class ACH_MH146_B_Wolves_FFV: ACH_MH146_FFV_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "MH-146 Griffin (FFV)";
        side = 1;
        faction = "ACH_MH146_Wolves";
        crew = "B_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
    };
    class ACH_MH146_I_FFV: ACH_MH146_FFV_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin (FFV)";
        side = 2;
        faction = "IND_F";
        crew = "I_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_I_E_FFV: ACH_MH146_FFV_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin (FFV)";
        side = 2;
        faction = "IND_E_F";
        crew = "I_E_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext1_ldf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_FFV: ACH_MH146_FFV_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "PO-146 Griffin (FFV)";
        side = 0;
        faction = "OPF_F";
        crew = "O_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_T_FFV: ACH_MH146_FFV_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "PO-146 Griffin (FFV)";
        side = 0;
        faction = "OPF_T_F";
        crew = "O_T_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext1_csat_ghex_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_TKA_FFV: ACH_MH146_FFV_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin (FFV)";
        side = 0;
        faction = "ACH_MH146_TKA";
        crew = "O_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_main_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext1_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_in_tka_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_Medevac_Base: ACH_MH146_Base
    {
        scope = 0;
        displayName = "MH-146 Griffin (Medevac)";
        model = "ACH_MH146\ACH_MH146_medevac.p3d";
        attendant = 1;
        maximumLoad = 4309.1279;
        slingLoadMemoryPoint = "slingLoad0";
        slingLoadMaxCargoMass = 1900;
        memoryPointSupply = "doplnovani";
        supplyRadius = 2;
        slingLoadCargoMemoryPoints[] = {"slingLoadCargo1", "slingLoadCargo2", "slingLoadCargo3", "slingLoadCargo4"};
        weapons[] = {"CMFlareLauncher"};
        magazines[] = {"240Rnd_CMFlare_Chaff_Magazine"};
        memoryPointCM[] = {"flare_launcher1", "flare_launcher2"};
        memoryPointCMDir[] = {"flare_launcher1_dir", "flare_launcher2_dir"};
        transportSoldier = 5;
        getInProxyOrder[] = {1, 2, 3, 4, 5};
        cargoIsCoDriver[] = {0, 0, 0, 0, 0};
        cargoCanEject = 1;
        hideWeaponsCargo = 1;
        cargopreciseGetInOut[] = {2};
        cargoGetInAction[] = {"ACH_MH146_GetInLeft", "ACH_MH146_GetInLeft", "ACH_MH146_GetInLeft", "ACH_MH146_GetInRight", "ACH_MH146_GetInLeft"};
        cargoGetOutAction[] = {"ACH_MH146_GetOutLeft", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutLeft", "ACH_MH146_GetOutRight", "ACH_MH146_GetOutLeft"};
        cargoDoors[] = {"DoorL3_Open", "DoorL3_Open", "DoorL3_Open", "DoorR3_Open", "DoorL3_Open"};
        memoryPointsGetInCargo[] = {"pos Cargo L", "pos Cargo L", "pos Cargo L", "pos Cargo R", "pos Cargo L"};
        memoryPointsGetInCargoDir[] = {"pos Cargo L dir", "pos Cargo L dir", "pos Cargo L dir", "pos Cargo R dir", "pos Cargo L dir"};
        memoryPointsGetInCargoPrecise[] = {"pos Cargo L", "pos Cargo L", "pos Cargo L", "pos Cargo R", "pos Cargo L"};
        cargoAction[] = {"ACH_MH146_stretcher", "ACH_MH146_stretcher", "ACH_MH146_stretcher", "ACH_MH146_Passenger_01", "ACH_MH146_Passenger_01"};
        editorPreview = "\ACH_MH146\preview\medevac.jpg";
        ace_cargo_space = 2;
        ace_cargo_hasCargo = 1;
        ace_fastroping_enabled = 0;
        class AnimationSources: AnimationSources
        {
            class AddWinch: AddWinch
            {
                initPhase = 0;
            };
            class AddCargohook: AddCargohook
            {
                initPhase = 0;
            };
            class AddCargoHook_cover: AddCargoHook_cover
            {
                initPhase = 1;
            };
            class AddFlareLauncher
            {
                displayName = "Hide Flare Launchers";
                source = "user";
                animPeriod = 1;
                initPhase = 0;
                isComponent = 1;
            };
        };
        class UserActions: UserActions
        {
            class DoorL3_Open: DoorL1_Open
            {
                displayName = "Open Left door";
                position = "action_doorL3";
                condition = "((this DoorPhase 'DoorL3_Open') == 0) && (alive this)";
                statement = "this animatedoor ['DoorL3_Open', 1]";
            };
            class DoorR3_Open: DoorL1_Open
            {
                displayName = "Open Right door";
                position = "action_doorR3";
                condition = "((this DoorPhase 'DoorR3_Open') == 0) && (alive this)";
                statement = "this animatedoor ['DoorR3_Open', 1]";
            };
            class DoorL3_Close: DoorL1_Close
            {
                displayName = "Close Left door";
                position = "action_doorL3";
                condition = "((this DoorPhase 'DoorL3_Open') > 0) && (alive this)";
                statement = "this animatedoor ['DoorL3_Open', 0]";
            };
            class DoorR3_Close: DoorL1_Close
            {
                displayName = "Close Right door";
                position = "action_doorR3";
                condition = "((this DoorPhase 'DoorR3_Open') > 0) && (alive this)";
                statement = "this animatedoor ['DoorR3_Open', 0]";
            };
        };
        class Turrets: Turrets
        {
            class CopilotTurret: CopilotTurret
            {
                body = "searchLight_HRot";
                gun = "searchLight_VRot";
                animationSourceBody = "searchLight_HRot";
                animationSourceGun = "searchLight_VRot";
                cameraBegin = "z_searchLight_pos";
                cameraEnd = "z_searchLight_dir";
                memoryPointGunnerOptics = "z_searchLight_pos";
                proxyIndex = 1;
                primaryObserver = 1;
                minElev = -74;
                maxElev = 14;
                initElev = -5;
                minTurn = -171;
                maxTurn = 171;
                initTurn = 0;
                class ViewOptics;
                class HitPoints
                {
                    class HitLightTurret
                    {
                        name = "hit_light_turret";
                        visual = "";
                        armor = 0.5;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.1;
                        radius = 0.15000001;
                    };
                    class HitLightGun
                    {
                        name = "light";
                        visual = "";
                        armor = 0.40000001;
                        material = -1;
                        passThrough = 0.1;
                        minimalHit = 0.0099999998;
                        explosionShielding = 0.2;
                        radius = 0.1;
                    };
                };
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
                        initFov = 0.46599999;
                        minFov = 0.46599999;
                        maxFov = 0.46599999;
                        visionMode[] = {"Normal", "NVG"};
                        thermalMode[] = {0, 1};
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Medium: Wide
                    {
                        opticsDisplayName = "M";
                        initFov = 0.093000002;
                        minFov = 0.093000002;
                        maxFov = 0.093000002;
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                    };
                    class Narrow: Wide
                    {
                        opticsDisplayName = "N";
                        gunnerOpticsModel = "A3\Weapons_F\Reticle\Optics_Gunner_MBT_02_w_F.p3d";
                        initFov = 0.028999999;
                        minFov = 0.028999999;
                        maxFov = 0.028999999;
                    };
                };
                class OpticsOut
                {
                    class Monocular
                    {
                        initAngleX = 0;
                        minAngleX = -30;
                        maxAngleX = 30;
                        initAngleY = 0;
                        minAngleY = -100;
                        maxAngleY = 100;
                        minFov = 0.25;
                        maxFov = 1.25;
                        initFov = 0.75;
                        visionMode[] = {"Normal", "NVG"};
                        gunnerOpticsModel = "";
                        gunnerOpticsEffect[] = {};
                    };
                };
                class ViewGunner: ViewPilot
                {
                    initAngleX = -15;
                };
                startEngine = 0;
                gunnerHasFlares = 0;
                class Reflectors
                {
                    class Right
                    {
                        color[] = {7000, 7500, 10000};
                        ambient[] = {70, 75, 100};
                        intensity = 50;
                        size = 1;
                        innerAngle = 5;
                        outerAngle = 65;
                        coneFadeCoef = 10;
                        position = "z_searchLight_pos";
                        direction = "z_searchLight_dir";
                        hitpoint = "light";
                        selection = "z_searchLight_cone";
                        useFlare = 1;
                        dayLight = 0;
                        FlareSize = 4;
                        class Attenuation
                        {
                            start = 0;
                            constant = 0;
                            linear = 0;
                            quadratic = 0.050000001;
                            hardLimitStart = 400;
                            hardLimitEnd = 450;
                        };
                    };
                };
            };
        };
        class RenderTargets
        {
            class MDF1
            {
                renderTarget = "rendertarget0";
                class View01
                {
                    pointPosition = "z_searchLight_pos";
                    pointDirection = "z_searchLight_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip0_topLeft", "pip0_topRight", "pip0_bottomLeft", "pip0_bottomRight"};
            };
            class MDF2
            {
                renderTarget = "rendertarget1";
                class View01
                {
                    pointPosition = "z_searchLight_pos";
                    pointDirection = "z_searchLight_dir";
                    renderQuality = 2;
                    renderVisionMode = 0;
                    fov = 0.69999999;
                };
                bBoxes[] = {"pip1_topLeft", "pip1_topRight", "pip1_bottomLeft", "pip1_bottomRight"};
            };
        };
        class TextureSources
        {
            class AAF_01
            {
                displayName = "AAF";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_med_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_med_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_02
            {
                displayName = "AAF (Digital)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_dig_med_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_dig_med_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_dig_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_dig_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class AAF_04
            {
                displayName = "AAF (Gray)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_sar_l_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_sar_r_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_ext_aaf_gray_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_ext1_aaf_gray_co.paa", "ACH_MH146\data\heli_medium01_medic_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_aaf_ca.paa"};
                factions[] = {};
            };
            class CSAT_01
            {
                displayName = "CSAT";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_med_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_med_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_02
            {
                displayName = "CSAT (Gray Hex)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_gray_med_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_gray_med_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_gray_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_gray_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class CSAT_03
            {
                displayName = "CSAT (Pacific)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_med_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_med_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext1_csat_ghex_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class BLK_01
            {
                displayName = "Black";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_med_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_blk_med_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext_nato_blk_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext1_nato_blk_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class ITA_01
            {
                displayName = "Italian Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\ita\heli_medium01_main_ita_med_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_main_ita_med_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_ext_ita_co.paa", "ACH_MH146\data\skins\ita\heli_medium01_ext1_ita_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ita_ca.paa"};
                factions[] = {};
            };
            class NATO_01
            {
                displayName = "NATO";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_med_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_med_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class NATO_02
            {
                displayName = "NATO (Sand)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_sand_med_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_sand_med_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext_nato_sand_co.paa", "ACH_MH146\data\skins\nato\Heli_Medium01_ext1_nato_sand_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class Military
            {
                displayName = "Military";
                author = "joker006";
                textures[] = {"ACH_MH146\data\Heli_Medium01_military_main_med_co.paa", "ACH_MH146\data\Heli_Medium01_military_main_med_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class LDF_01
            {
                displayName = "LDF";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_med_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_med_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext1_ldf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class TKA_01
            {
                displayName = "Takistan Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\tka\heli_medium01_main_tka_med_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_main_tka_med_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_ext1_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_in_tka_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
                factions[] = {};
            };
            class UN_01
            {
                displayName = "United Nations";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\un\heli_medium01_main_un_med_co.paa", "ACH_MH146\data\skins\un\heli_medium01_main_un_med_co.paa", "ACH_MH146\data\skins\un\Heli_Medium01_ext_un_co.paa", "ACH_MH146\data\skins\un\Heli_Medium01_ext1_un_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_un_ca.paa"};
                factions[] = {};
            };
            class US_01
            {
                displayName = "United States Army";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\us\heli_medium01_main_us_med_co.paa", "ACH_MH146\data\skins\us\heli_medium01_main_us_med_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext_us_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext1_us_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_us_ca.paa"};
                factions[] = {};
            };
            class US_02
            {
                displayName = "United States Army (Desert)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\us\heli_medium01_main_us_des_med_co.paa", "ACH_MH146\data\skins\us\heli_medium01_main_us_des_med_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext_us_des_co.paa", "ACH_MH146\data\skins\us\heli_medium01_ext1_us_des_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class US_03
            {
                displayName = "United States Army (Black)";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\us\heli_medium01_main_us_blk_med_co.paa", "ACH_MH146\data\skins\us\heli_medium01_main_us_blk_med_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_ext_nato_blk_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_ext1_nato_blk_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_us_ca.paa"};
                factions[] = {};
            };
            class Veteran
            {
                displayName = "Veteran";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_main_co.paa", "ACH_MH146\data\skins\veteran\Heli_medium01_vietnam_ext_co.paa", "ACH_MH146\data\skins\veteran\Heli_Medium01_vietnam_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
                factions[] = {};
            };
            class Wolves_01
            {
                displayName = "Wolves PMC";
                author = "joker006";
                textures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_med_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_med_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
                factions[] = {};
            };
        };
        hiddenSelections[] = {"camo1", "camo2", "camo3", "camo4", "camo5", "camo6"};
        hiddenSelectionsTextures[] = {"ACH_MH146\data\heli_medium01_military_main_co.paa", "ACH_MH146\data\heli_medium01_military_main_co.paa", "ACH_MH146\data\heli_medium01_military_ext_co.paa", "ACH_MH146\data\heli_medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_ca.paa"};
    };
    class ACH_MH146_B_Medevac: ACH_MH146_Medevac_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "MH-146 Griffin (Medevac)";
        side = 1;
        faction = "BLU_F";
        crew = "B_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\nato\heli_medium01_main_nato_med_co.paa", "ACH_MH146\data\skins\nato\heli_medium01_main_nato_med_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext_co.paa", "ACH_MH146\data\Heli_Medium01_military_ext1_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_B_Wolves_Medevac: ACH_MH146_Medevac_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "MH-146 Griffin (Medevac)";
        side = 1;
        faction = "ACH_MH146_Wolves";
        crew = "B_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_med_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_main_wolves_med_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext_wolves_co.paa", "ACH_MH146\data\skins\wolves_pmc\heli_medium01_ext1_wolves_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_rondel_ca.paa"};
    };
    class ACH_MH146_I_Medevac: ACH_MH146_Medevac_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin (Medevac)";
        side = 2;
        faction = "IND_F";
        crew = "I_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_med_co.paa", "ACH_MH146\data\skins\aaf\heli_medium01_main_aaf_med_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext_aaf_co.paa", "ACH_MH146\data\skins\aaf\Heli_Medium01_ext1_aaf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_I_E_Medevac: ACH_MH146_Medevac_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin (Medevac)";
        side = 2;
        faction = "IND_E_F";
        crew = "I_E_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_med_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_main_ldf_med_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext_ldf_co.paa", "ACH_MH146\data\skins\ldf\heli_medium01_ext1_ldf_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_Medevac: ACH_MH146_Medevac_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "PO-146 Griffin (Medevac)";
        side = 0;
        faction = "OPF_F";
        crew = "O_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_med_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_med_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext_csat_co.paa", "ACH_MH146\data\skins\csat\Heli_Medium01_ext1_csat_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_T_Medevac: ACH_MH146_Medevac_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "PO-146 Griffin (Medevac)";
        side = 0;
        faction = "OPF_T_F";
        crew = "O_T_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_med_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_main_csat_ghex_med_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext_csat_ghex_co.paa", "ACH_MH146\data\skins\csat\heli_medium01_ext1_csat_ghex_co.paa", "ACH_MH146\data\heli_medium01_military_in_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
    class ACH_MH146_O_TKA_Medevac: ACH_MH146_Medevac_Base
    {
        scope = 2;
        scopeCurator = 2;
        displayName = "CH-146 Griffin (Medevac)";
        side = 0;
        faction = "ACH_MH146_TKA";
        crew = "O_Helipilot_F";
        hiddenSelectionsTextures[] = {"ACH_MH146\data\skins\tka\heli_medium01_main_tka_med_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_main_tka_med_co.paa", "ACH_MH146\data\skins\tka\Heli_Medium01_ext_tka_co.paa", "ACH_MH146\data\skins\tka\Heli_Medium01_ext1_tka_co.paa", "ACH_MH146\data\skins\tka\heli_medium01_in_tka_co.paa", "ACH_MH146\data\decals\heli_medium01_stickers_blank_ca.paa"};
    };
};
