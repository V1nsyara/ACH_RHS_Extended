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
