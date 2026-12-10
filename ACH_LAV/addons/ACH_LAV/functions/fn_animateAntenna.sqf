/*
    Мачта связи LAV-25 HQ. Пока мачта поднята, топливо слито (машина не едет), дальность рации TFAR больше.
    0: техника <OBJECT>
    1: поднять <BOOL>
*/
params ["_vehicle", "_raise"];

if (isNull _vehicle) exitWith {};

if (_raise) then {
    _vehicle setVariable ["ACH_LAV_fuel", fuel _vehicle, true];
    _vehicle setFuel 0;
    _vehicle animateSource ["Antena1", 1];
    _vehicle spawn {
        sleep 4;
        _this setVariable ["tf_range", 50000, true];
    };
} else {
    _vehicle animateSource ["Antena1", 0];
    _vehicle setVariable ["tf_range", 30000, true];
    _vehicle spawn {
        sleep 4;
        _this setFuel (_this getVariable ["ACH_LAV_fuel", 0]);
    };
};
