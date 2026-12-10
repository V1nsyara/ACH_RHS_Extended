/*
    Кормовые двери десанта открываются на посадку и высадку и закрываются через 3 с после последней.
    0: техника <OBJECT>
    1: роль <STRING>
*/
params ["_vehicle", ["_role", "cargo"]];

if (_role != "cargo") exitWith {};

_vehicle animateDoor ["DoorsRear_Open", 1];

private _index = (_vehicle getVariable ["ACH_LAV_doorIndex", 0]) + 1;
_vehicle setVariable ["ACH_LAV_doorIndex", _index, true];

[_vehicle, _index] spawn {
    params ["_vehicle", "_index"];
    sleep 3;
    if ((_vehicle getVariable ["ACH_LAV_doorIndex", 0]) == _index) then {
        _vehicle animateDoor ["DoorsRear_Open", 0];
    };
};
