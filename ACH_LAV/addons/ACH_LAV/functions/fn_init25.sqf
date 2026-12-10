/*
    Инициализация LAV-25.
    0: техника <OBJECT>
*/
params ["_vehicle"];

if (!is3DEN) then {
    _vehicle spawn {
        // тепловизор по умолчанию выключен, включается атрибутом Eden
        _this disableTIEquipment true;
        if (local _this && {(_this animationSourcePhase "Duke_Hide") > 0.5}) then {
            [_this, 1, [0, 0]] call rhs_fnc_duke_vg;
        };
    };
};

[_vehicle] call ACH_LAV_fnc_initVehicle;

[_vehicle, [
    [1, "top_hatch_left", "Cargo_05", [0.25, 0.28, 0.09, 0]],
    [2, "top_hatch_right", "Cargo_06", [0.25, 0.28, 0.10, 0]]
]] call ACH_LAV_fnc_addCargoHatches;

if (!is3DEN) then {
    _vehicle spawn {
        sleep 5;
        [_this, 2, ["sparewheel_1_hide", "sparewheel_2_hide", "sparewheel_3_hide"]] call ACH_LAV_fnc_showRandomItems;
        [_this, 2, ["shovels_hide", "tools_hide", "tow_rope_hide"]] call ACH_LAV_fnc_showRandomItems;
        [_this, 2, ["basket_Hide", "camonet_roll_hide", "jerrycan_left_hide", "jerrycan_right_hide"]] call ACH_LAV_fnc_showRandomItems;
        [_this, 2, ["backpacks_front_left_hide", "backpacks_front_right_hide", "backpacks_rear_left_hide", "backpacks_rear_right_hide"]] call ACH_LAV_fnc_showRandomItems;
    };
};

if (isServer) then { _vehicle spawn ACH_LAV_fnc_waterLoop };
