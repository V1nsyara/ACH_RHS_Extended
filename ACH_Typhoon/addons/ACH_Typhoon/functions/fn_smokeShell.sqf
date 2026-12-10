/*
	ACH_Typhoon_fnc_smokeShell (2026-11-17)
	902V "Tucha" of the KamAZ-53949: one 3D17 shell from tube <_index>.
	Same scheme as RHS_fnc_effectFiredSmokeLauncher (Memory points smoke<i> / smoke<i>_dir, shell class from the ammo's
	rhs_smokeShell, flying cap particle), but the shell is created where the VEHICLE is local: RHS checks turret [0],
	which this vehicle does not have.
	Runs on every machine (cap particle is local); the shell only on the vehicle's owner.
	Params: [vehicle, index 1..6, ammo class]
*/
params ["_veh", "_index", ["_ammo", "ACH_Typhoon_ammo_3d17"]];
if (isNull _veh) exitWith {};

private _speed = getNumber (configFile >> "CfgMagazines" >> "ACH_Typhoon_mag_902v" >> "initSpeed");
if (_speed <= 0) then { _speed = 50; };
private _posBeg = _veh modelToWorldVisual (_veh selectionPosition [format ["smoke%1", _index], "Memory"]);
private _posEnd = _veh modelToWorldVisual (_veh selectionPosition [format ["smoke%1_dir", _index], "Memory"]);
private _vector = _posBeg vectorFromTo _posEnd;

if (local _veh) then {
	private _shell = createVehicle [getText (configFile >> "CfgAmmo" >> _ammo >> "rhs_smokeShell"), _posBeg vectorAdd _vector, [], 0, "CAN_COLLIDE"];
	_shell setVectorUp _vector;
	_shell setVelocity ((velocity _veh) vectorAdd (_vector vectorMultiply _speed));
};

if (hasInterface) then {
	private _particle = "#particlesource" createVehicleLocal _posBeg;
	_particle setParticleParams [
		["rhsafrf\addons\rhs_heavyweapons\3d17\rhs_smokecap", 1, 0, 1], "", "SpaceObject", 1, 20, [0, 0, 0],
		(velocity _veh) vectorAdd (_vector vectorMultiply (6 + random 18)), 3 + random 3, 99, 1, 0.15,
		[1], [[1, 1, 1, 1]], [0], 0.3, 1, "", "", _particle, 0, true, 0.15
	];
	_particle setDropInterval 10;
	_particle spawn { sleep 1; deleteVehicle _this; };
};
