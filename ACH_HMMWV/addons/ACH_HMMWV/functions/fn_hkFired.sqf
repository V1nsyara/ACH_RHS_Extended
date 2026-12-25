/*
 * ACH_HMMWV_fnc_hkFired - выстрел Hawkeye.
 * Орудие стреляет только полностью разложенным. Иначе выстрел (компьютер, ИИ, скрипт) снимается, а патрон возвращается.
 * При настоящем выстреле после отката падает гильза: как rhs_fnc_fired_m119, но без утяжеления до 220 кг, чтобы
 * гильза не толкала машину. Снаряд и боезапас - там, где локальна турель, поэтому и обработчик работает только там.
 */
params ["_veh", "_weapon", "", "", "", "_magazine", "_projectile"];
if (_weapon != "ACH_HMMWV_Hawkeye_Howitzer" || {!(_veh turretLocal [1])}) exitWith {};

private _phase = _veh animationSourcePhase "ach_deploy";
if (_phase < 0.999 || {!(_veh getVariable ["ACH_HMMWV_Hawkeye_deployed", true])}) exitWith {
    deleteVehicle _projectile;
    if (_magazine in (_veh magazinesTurret [1])) then {
        _veh setMagazineTurretAmmo [_magazine, (_veh magazineTurretAmmo [_magazine, [1]]) + 1, [1]];
    } else {
        _veh addMagazineTurret [_magazine, [1], 1];
    };
    diag_log format ["ACH_HMMWV Hawkeye: выстрел снят, ход раскладывания %1", _phase];
    private _me = missionNamespace getVariable ["bis_fnc_moduleRemoteControl_unit", objNull];
    if (isNull _me) then { _me = player };
    if ((_veh turretUnit [1]) isEqualTo _me) then { hint "Сначала разложите орудие" };
};

_veh spawn {
    private _veh = _this;
    private _until = time + 6;
    sleep 0.5;
    waitUntil { sleep 0.05; isNull _veh || {(_veh animationPhase "recoil_begin") < 0.37} || {time > _until} };
    if (isNull _veh) exitWith {};
    private _pos = _veh modelToWorldVisual (_veh selectionPosition ["ejector_pos", "Memory"]);
    private _dir = _veh modelToWorldVisual (_veh selectionPosition ["ejector_dir", "Memory"]);
    private _case = "rhs_casing_105mm_m14b1" createVehicle [0, 0, 0];
    _case disableCollisionWith _veh;
    _case setPosASL (AGLToASL _pos);
    _case setVectorDirAndUp [vectorNormalized (_dir vectorDiff _pos), vectorUp _veh];
    _case setVelocity (((vectorNormalized (_dir vectorDiff _pos)) vectorMultiply 3.5) vectorAdd [0, 0, 1 + random 0.5]);
    sleep (_veh getVariable ["rhs_caseDeleteTime", 120]);
    deleteVehicle _case;
};
