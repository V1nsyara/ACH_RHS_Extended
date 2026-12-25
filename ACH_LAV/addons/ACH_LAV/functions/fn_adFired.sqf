/*
    LAV-AD: обработчик Fired машины, перебор труб Stinger и звук пуска.
    Точку старта задаёт config: missileBeg / missileEnd башни (с 2026-12-20 — точки ствола muzzle_1 / chamber_1, трубы им параллельны).
    Здесь снаряд переносится в трубу, которая сейчас по очереди: stinger_N, N = ёмкость магазина − остаток после выстрела
    (то же число скрывает пустую трубу в model.cfg). Направление полёта не менялось.
    Строки в RPT начинаются с "ACH_LAV_AD fired": где снаряд родился по config и куда перенесён.
    2026-12-17: вариант Hydra убран; звук пуска из MDE LAV-AD (автор thomasmeunier, разрешение получено): снаружи —
    playSound3D (запуск, вдали — дальний звук), в башне — playSoundUI.
    0..7: параметры события Fired (техника, оружие, дуло, режим, боеприпас, магазин, снаряд, стреляющий)
*/
params ["_vehicle", "_weapon", "", "", "", "_magazine", "_projectile", ["_shooter", objNull]];

// 2026-12-18, диагностика захвата: есть ли у ракеты цель от движка (missileTarget) и что видят сенсоры машины.
// "цель <null>" при пуске по видимой воздушной цели — захвата движком не было; имя цели — захват был, ракета наводится.
// Пишется и для ванильного missiles_titan_AA (контрольный класс ACH_LAV_AD_Test_Titan).
if (_weapon in ["ACH_LAV_AD_weap_Stinger", "missiles_titan_AA"] && {!isNull _projectile} && {local _projectile}) then {
    [_projectile, _vehicle, _weapon] spawn {
        params ["_projectile", "_vehicle", "_weapon"];
        sleep 0.2;
        if (isNull _projectile) exitWith {};
        private _air = (getSensorTargets _vehicle) select {(_x select 0) isKindOf "Air"} apply {[typeOf (_x select 0), _x select 2, round ((_x select 0) distance _vehicle), _x select 3]};
        diag_log format ["ACH_LAV_AD lock %6 %7: цель %1 (%2), курсор %3, воздушные цели сенсоров [класс, свой/враг, м, какими сенсорами] %4, сенсоры %5",
            missileTarget _projectile, typeOf (missileTarget _projectile), typeOf cursorTarget, _air, listVehicleSensors _vehicle, typeOf _vehicle, _weapon];
    };
};

// 2026-12-20: выстрел GAU-12 в башне. Звуки выстрела из config (closeShot / midShot) ближе 3,5 м от ствола молчат, хвосты — ближе 12 м,
// поэтому экипаж в башне почти ничего не слышал. Как у MDE LAV-AD (fn_gunFar.sqf, звук gau12_in): на каждый выстрел — запись салона
// через playSoundUI, когда камера внутри этой машины. Громкость подбирается в консоли: ACH_LAV_AD_gunInVol (у MDE 0,665)
if (_weapon == "ACH_LAV_AD_weap_GAU12") exitWith {
    if (!hasInterface) exitWith {};
    if !((vehicle focusOn isEqualTo _vehicle) && {cameraView in ["INTERNAL", "GUNNER"]}) exitWith {};
    playSoundUI [format ["\ACH_LAV\sounds\ad_gau12_in_%1.ogg", 1 + floor random 3], missionNamespace getVariable ["ACH_LAV_AD_gunInVol", 1.6], 0.97 + random 0.06];
};

if (_weapon != "ACH_LAV_AD_weap_Stinger" || {isNull _projectile}) exitWith {};
if (isNull _shooter) then { _shooter = gunner _vehicle };

private _count = getNumber (configFile >> "CfgMagazines" >> _magazine >> "count");
// остаток заряженного магазина в башне стрелка: weaponState [техника, путь башни, оружие], индекс 4.
// `ammo` у человека в башне может не видеть оружие башни (проверка 2026-12-09); его значение пишется в RPT для сравнения
private _turret = _vehicle unitTurret _shooter;
if (_turret isEqualTo []) then { _turret = [0] };
private _state = weaponState [_vehicle, _turret, _weapon];
private _leftAmmo = _shooter ammo _weapon;
private _left = if (count _state > 4 && {(_state select 4) >= 0}) then { _state select 4 } else { _leftAmmo };
private _tube = ((_count - _left) max 1) min (_count max 1);
private _spawn = _vehicle worldToModel (ASLToAGL (getPosASL _projectile));
private _point = _vehicle selectionPosition ["stinger_" + str _tube, "Memory"];

diag_log format ["ACH_LAV_AD fired %1: башня %2, магазин %3, ёмкость %4, осталось %5 (ammo %6), труба %7, родился в модели %8, точка трубы %9", _weapon, _turret, _magazine, _count, _left, _leftAmmo, _tube, _spawn, _point];
// 2026-12-20: угол места (°) оружия по движку и ракеты при пуске — должны совпадать с углом ствола
private _elev = { params ["_v"]; (_v select 2) atan2 (vectorMagnitude [_v select 0, _v select 1, 0]) };
diag_log format ["ACH_LAV_AD fired %1: угол места оружия %2, ракеты %3", _weapon, [_vehicle weaponDirection _weapon] call _elev, [vectorDir _projectile] call _elev];
if (_point isEqualTo [0, 0, 0]) exitWith {};

_projectile setPosASL (AGLToASL (_vehicle modelToWorld _point));

// ---- звук пуска (только на машинах с интерфейсом) ----
if (!hasInterface) exitWith {};
private _mouth = AGLToASL (_vehicle modelToWorld _point);
private _inside = (vehicle focusOn isEqualTo _vehicle) && {cameraView in ["INTERNAL", "GUNNER"]};
if (_inside) exitWith {
    // 2026-12-20: было 0,73 (как у MDE) — в башне слабо слышно; подбирается в консоли: ACH_LAV_AD_stingerInVol
    playSoundUI [format ["\ACH_LAV\sounds\ad_stinger_in_%1.ogg", 1 + floor random 3], missionNamespace getVariable ["ACH_LAV_AD_stingerInVol", 1.8], 0.97 + random 0.06];
};
private _dist = (AGLToASL (positionCameraToWorld [0, 0, 0])) vectorDistance _mouth;
if (_dist > 3500) exitWith {};
// близко — запуск, дальше 300 м — плавный переход на дальний звук
private _near = ((600 - _dist) / 300) max 0 min 1;
if (_near > 0.005) then {
    playSound3D [format ["\ACH_LAV\sounds\ad_stinger_launch_%1.ogg", 1 + floor random 3], objNull, false, _mouth, 5 * _near, 0.97 + random 0.06, 650];
};
if (_dist > 300) then {
    private _far = (((_dist - 300) / 300) max 0 min 1) * (((3500 - _dist) / 800) max 0 min 1);
    playSound3D [format ["\ACH_LAV\sounds\ad_stinger_far_%1.ogg", 1 + floor random 3], objNull, false, _mouth, 1.6 * _far, 0.97 + random 0.06, 6000];
};
