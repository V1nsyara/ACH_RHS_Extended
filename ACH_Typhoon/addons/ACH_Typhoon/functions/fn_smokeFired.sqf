/*
	ACH_Typhoon_fnc_smokeFired (2026-11-17)
	Fired handler of ACH_Typhoon_ammo_3d17 (CfgAmmo EventHandlers): the driver fired the 902V with the weapon itself.
	Tube index = rounds already fired from the magazine (driver weapon: magazineTurretAmmo [-1], 'ammo' is wrong there).
	Params: standard fired EH [unit, weapon, muzzle, mode, ammo, magazine, ...]
*/
params ["_veh", "", "", "", "_ammo", "_mag"];
private _count = getNumber (configFile >> "CfgMagazines" >> _mag >> "count");
private _index = _count - (_veh magazineTurretAmmo [_mag, [-1]]);
if (_index < 1 || {_index > _count}) then { _index = _count; };
[_veh, _index, _ammo] call ACH_Typhoon_fnc_smokeShell;
