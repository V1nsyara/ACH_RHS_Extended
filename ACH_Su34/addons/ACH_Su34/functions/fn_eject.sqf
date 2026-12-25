/*
    Катапультирование экипажа Су-34. Зовёт действие Eject (любой член экипажа) и ACH_Su34_fnc_ejectAI.
    Штатная BIS_fnc_planeEjection рассчитана на одного лётчика, здесь уходят оба: штурман первым, лётчик за ним.

    Параметры: 0: OBJECT — самолёт
*/
params [["_plane", objNull, [objNull]]];

if (isNull _plane) exitWith {};
if (!local _plane) exitWith {[_plane] remoteExecCall ["ACH_Su34_fnc_eject", _plane]};
if (!alive _plane || {vectorMagnitude velocity _plane < 0.3}) exitWith {};
if (_plane getVariable ["ACH_Su34_ejected", false]) exitWith {};

private _crew = [
    [_plane turretUnit [0], "pos_eject_r", "seat_r_hide", -1],
    [driver _plane, "pos_eject_l", "seat_l_hide", 1]
] select {!isNull (_x select 0) && {alive (_x select 0)}};
if (_crew isEqualTo []) exitWith {};

_plane setVariable ["ACH_Su34_ejected", true, true];
_plane animateSource ["canopy_hide", 1, true];

{
    _x params ["_unit", "_point", "_anim", "_side"];
    [_plane, _unit, _point, _anim, _side, _forEachIndex * 0.4] remoteExec ["ACH_Su34_fnc_ejectUnit", _unit];
} forEach _crew;

// самолёт без экипажа: двигатели глохнут, сесть обратно нельзя
_plane spawn {
    private _timeout = time + 5;
    waitUntil {sleep 0.1; isNull _this || {(crew _this) findIf {alive _x} < 0} || {time > _timeout}};
    if (isNull _this) exitWith {};
    if (local _this) then {
        _this setFuel 0;
        _this lock 2;
    } else {
        [_this, 0] remoteExec ["setFuel", _this];
        [_this, 2] remoteExec ["lock", _this];
    };
};
