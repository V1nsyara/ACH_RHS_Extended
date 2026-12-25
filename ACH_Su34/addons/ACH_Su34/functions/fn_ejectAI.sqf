/*
    Экипаж ИИ покидает подбитый самолёт. Обработчик hit, условия — rhs_fnc_AI_Eject. Если на борту игрок, решает он.

    Параметры: 0: OBJECT — самолёт (остальное из события hit не нужно)
*/
params ["_plane"];

if (!local _plane || {!alive _plane} || {_plane getVariable ["ACH_Su34_aiEject", false]}) exitWith {};
if ((crew _plane) findIf {isPlayer _x} >= 0) exitWith {};
if (
    damage _plane <= random [0.25, 0.4, 0.6]
    && {_plane getHitPointDamage "HitEngine" < 1}
    && {_plane getHitPointDamage "HitEngine2" < 1}
) exitWith {};

_plane setVariable ["ACH_Su34_aiEject", true];
_plane spawn {
    sleep random 2;
    if (alive _this) then {[_this] call ACH_Su34_fnc_eject};
    // на земле без хода катапульта не срабатывает — позволить следующему попаданию попробовать снова
    if (!(_this getVariable ["ACH_Su34_ejected", false])) then {_this setVariable ["ACH_Su34_aiEject", nil]};
};
