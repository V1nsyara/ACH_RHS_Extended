/*
 * ACH_HMMWV_fnc_hkSit - действия "Сесть в кузов" / "Встать к орудию" у наводчика и заряжающего разложенного Hawkeye.
 * [машина, сесть (true) или встать (false), выполнить] call ACH_HMMWV_fnc_hkSit
 * Без третьего параметра только отвечает, доступно ли действие (условие UserActions). Само место, позу и запор орудия
 * меняет fn_hkWatch по публичной переменной; штатный люк движка не используется: "TurnOut" у этой машины не работает.
 */
params ["_veh", "_sit", ["_do", false]];
private _me = missionNamespace getVariable ["bis_fnc_moduleRemoteControl_unit", objNull];
if (isNull _me) then { _me = player };
if (!alive _veh || {!alive _me}) exitWith { false };

private _var = switch (_me) do {
    case (_veh turretUnit [1]): { "ACH_HMMWV_Hawkeye_sitGunner" };
    case (_veh turretUnit [2]): { "ACH_HMMWV_Hawkeye_sitLoader" };
    default { "" };
};
if (_var == "") exitWith { false };

private _sits = (_veh getVariable [_var, objNull]) isEqualTo _me;
private _phase = _veh animationSourcePhase "ach_deploy";
private _can = _phase >= 0.9 && {_sits isNotEqualTo _sit} && {_veh getVariable ["ACH_HMMWV_Hawkeye_deployed", _phase > 0.5]};
if (_can && _do) then {
    _veh setVariable [_var, [objNull, _me] select _sit, true];
    // позу менять сразу, не дожидаясь паузы прежних попыток
    _me setVariable ["ACH_HMMWV_Hawkeye_turnAt", 0];
    _me setVariable ["ACH_HMMWV_Hawkeye_turnTries", 0];
    diag_log format ["ACH_HMMWV Hawkeye: %1 %2", _var, ["встал к орудию", "сел в кузов"] select _sit];
    if (_sit) then { hint "Орудие стоит по носу и не стреляет, пока расчёт в кузове" };
};
_can
