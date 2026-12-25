/*
    Звук и дым кресла на каждой машине с экраном; частицы — ванильный класс FX_EjectorSeatSmoke.

    Параметры: 0: OBJECT — кресло, 1: OBJECT — самолёт
*/
params [["_seat", objNull, [objNull]], ["_plane", objNull, [objNull]]];

if (!hasInterface || {isNull _seat}) exitWith {};
if (!canSuspend) exitWith {_this spawn ACH_Su34_fnc_ejectFX};

_seat say3D "rhs_eject_sound";

private _light = "#lightpoint" createVehicleLocal (getPos _seat);
_light setLightBrightness 0.3;
_light setLightAmbient [0.8, 0.6, 0.2];
_light setLightColor [1, 0.5, 0.2];
_light lightAttachObject [_seat, [0, 0, 0]];

private _trail = "#particlesource" createVehicleLocal (getPos _seat);
_trail setParticleClass "FX_EjectorSeatSmoke";
_trail attachTo [_seat, [0, 0, 0]];

private _smoke = objNull;
if (!isNull _plane) then {
    _smoke = "#particlesource" createVehicleLocal (getPos _plane);
    _smoke setParticleClass "FX_EjectorSeatSmoke";
    _smoke attachTo [_plane, [0, 0, 0], "pos_eject_canopy"];
};

sleep 0.05;
deleteVehicle _light;
deleteVehicle _smoke;
sleep 0.44;
deleteVehicle _trail;
