/*
	ACH_Typhoon_fnc_smokeSalvo (2026-11-17)
	902V "Tucha" salvo of the KamAZ-53949 from the user action (driver or commander); since 2026-11-17 also the
	902A of the 2S41 (driver or gunner: the mortar turret must keep a single weapon for the ACE range table).
	Does not depend on the driver being able to select and fire a vehicle weapon: it fires every loaded tube itself and takes the rounds out of the
	driver's magazine, so rearming (vanilla / ACE) refills it as usual.
	Called on the player's machine; re-runs itself where the vehicle is local (magazine ammo, shells, sound), the cap
	particles go to every machine through ACH_Typhoon_fnc_smokeShell.
	Params: [vehicle]
*/
params ["_veh"];
if (isNull _veh || {!alive _veh}) exitWith {};
if (!local _veh) exitWith { [_veh] remoteExec ["ACH_Typhoon_fnc_smokeSalvo", _veh]; };
if (_veh getVariable ["ACH_Typhoon_smokeBusy", false]) exitWith {};

private _mag = "ACH_Typhoon_mag_902v";
private _count = getNumber (configFile >> "CfgMagazines" >> _mag >> "count");
private _left = _veh magazineTurretAmmo [_mag, [-1]];
if (_left <= 0) exitWith {};

_veh setVariable ["ACH_Typhoon_smokeBusy", true];
[_veh, _mag, _count, _left] spawn {
	params ["_veh", "_mag", "_count", "_left"];
	for "_i" from (_count - _left + 1) to _count do {
		if (!alive _veh) exitWith {};
		[_veh, _i, "ACH_Typhoon_ammo_3d17"] remoteExec ["ACH_Typhoon_fnc_smokeShell", 0];
		playSound3D ["A3\Sounds_F_Arsenal\weapons\UGL\UGL_01.wss", _veh, false, getPosASL _veh, 3, 0.85 + random 0.1, 450];
		_veh setMagazineTurretAmmo [_mag, _count - _i, [-1]];
		sleep 0.12;
	};
	_veh setVariable ["ACH_Typhoon_smokeBusy", false];
};
