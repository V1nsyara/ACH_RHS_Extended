/*
    Общая инициализация: случайный выбор окраски из textureList (если не выключен атрибутом Eden).
    Автор исходных скриптов: 3 Commando Brigade; переписано без CBA.
    0: техника <OBJECT>
*/
if (is3DEN) exitWith {};

params ["_vehicle"];
if (!local _vehicle) exitWith {};
if (_vehicle getVariable ["ACH_LAV_disableRandomization", false]) exitWith {};

[_vehicle, "", false, false] call BIS_fnc_initVehicle;

// после выбора окраски раздать текстуры всем машинам сети
_vehicle spawn {
    sleep 5;
    if (isNull _this) exitWith {};
    { _this setObjectTextureGlobal [_forEachIndex, _x] } forEach (getObjectTextures _this);
};
