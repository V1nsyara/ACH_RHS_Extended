/*
    Стрелки десанта в верхних люках (FFV): крышка люка и сдвиг тела при «высунуться» / «забраться».
    0: техника <OBJECT>
    1: места <ARRAY> элементов [номер турели, крышка люка, префикс источников, [translate, horiz, vert, rotate]]

    Таблица хранится на самой машине: у LAV-25 и LAV-25 HQ разные номера турелей и смещения.
*/
params ["_vehicle", "_seats"];

_vehicle setVariable ["ACH_LAV_cargoHatches", _seats];

_vehicle addEventHandler ["TurnOut", {
    params ["_vehicle", "", "_turret"];
    {
        _x params ["_index", "_lid", "_prefix", "_values"];
        if (_index == _turret param [0, -1]) then {
            _vehicle animateSource [_lid, 1, true];
            { _vehicle animateSource [_prefix + _x, _values select _forEachIndex, true] } forEach ["_Translate", "_Horiz_Slide", "_Vert_Slide", "_Rotate"];
        };
    } forEach (_vehicle getVariable ["ACH_LAV_cargoHatches", []]);
}];

// вернуть тело в положение «внутри»
_vehicle setVariable ["ACH_LAV_resetCargo", {
    params ["_vehicle", "_turret"];
    {
        _x params ["_index", "", "_prefix"];
        if (_index == _turret param [0, -1]) then {
            { _vehicle animateSource [_prefix + _x, 0, true] } forEach ["_Translate", "_Horiz_Slide", "_Vert_Slide", "_Rotate"];
        };
    } forEach (_vehicle getVariable ["ACH_LAV_cargoHatches", []]);
}];

_vehicle addEventHandler ["TurnIn", {
    params ["_vehicle", "", "_turret"];
    [_vehicle, _turret] call (_vehicle getVariable "ACH_LAV_resetCargo");
}];

// при посадке и пересадке в такое место игрок оказывается внутри (иначе движок оставляет его позу)
_vehicle setVariable ["ACH_LAV_enterCargo", {
    params ["_vehicle", "_unit", "_turret"];
    if (isNull _unit || {!local _unit}) exitWith {};
    private _index = _turret param [0, -1];
    if ((_vehicle getVariable ["ACH_LAV_cargoHatches", []]) findIf { _x select 0 == _index } < 0) exitWith {};
    if (isPlayer _unit) then { _unit action ["TurnIn", _vehicle] };
    [_vehicle, _turret] call (_vehicle getVariable "ACH_LAV_resetCargo");
}];

_vehicle addEventHandler ["GetIn", {
    params ["_vehicle", "", "_unit", "_turret"];
    [_vehicle, _unit, _turret] call (_vehicle getVariable "ACH_LAV_enterCargo");
}];

_vehicle addEventHandler ["SeatSwitched", {
    params ["_vehicle", "_unit1", "_unit2"];
    {
        if (!isNull _x && {local _x}) then {
            private _role = assignedVehicleRole _x;
            if (count _role > 1) then { [_vehicle, _x, _role select 1] call (_vehicle getVariable "ACH_LAV_enterCargo") };
        };
    } forEach [_unit1, _unit2];
}];
