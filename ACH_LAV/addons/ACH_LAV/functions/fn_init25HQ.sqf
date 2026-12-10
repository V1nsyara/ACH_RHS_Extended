/*
    Инициализация LAV-25 HQ.
    0: техника <OBJECT>
*/
params ["_vehicle"];

if (local _vehicle && {(_vehicle animationSourcePhase "Duke_Hide") > 0.5}) then {
    [_vehicle, 1, [0]] call rhs_fnc_duke_vg;
};

[_vehicle] call ACH_LAV_fnc_initVehicle;

[_vehicle, [
    [2, "front_hatch", "Cargo_02", [0.4, 0, 0, 1.4]],
    [3, "rear_hatch", "Cargo_03", [0.4, 0, 0, -1.6]]
]] call ACH_LAV_fnc_addCargoHatches;

if (!is3DEN) then {
    _vehicle spawn {
        sleep 5;
        [_this, 2, ["sparewheel_1_hide", "sparewheel_2_hide", "camonet_roll2_hide"]] call ACH_LAV_fnc_showRandomItems;
        [_this, 2, ["shovels_hide", "tools_hide", "tow_rope_hide"]] call ACH_LAV_fnc_showRandomItems;
        [_this, 2, ["basket_Hide", "jerrycan_left_hide", "jerrycan_right_hide"]] call ACH_LAV_fnc_showRandomItems;
        [_this, 2, ["backpacks_front_left_2_hide", "camonet_roll_hide", "backpacks_rear_right_hide"]] call ACH_LAV_fnc_showRandomItems;
        [_this, 2, ["backpacks_front_left_hide", "backpacks_front_right_hide", "backpacks_rear_left_hide"]] call ACH_LAV_fnc_showRandomItems;
    };
};

if (isServer) then { _vehicle spawn ACH_LAV_fnc_waterLoop };
