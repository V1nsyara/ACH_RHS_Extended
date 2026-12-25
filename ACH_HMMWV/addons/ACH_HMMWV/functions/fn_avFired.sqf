/*
    Avenger: обработчик Fired машины. Пара missileBeg / missileEnd у башни одна (труба stinger_1), поэтому снаряд
    переносится в трубу, чья очередь: порядок тот же, по которому model.cfg скрывает пустые трубы
    (avenger/src/tools/stage6_modelcfg.js, ORDER). Направление полёта не меняется.
    Параметры — события Fired: техника, оружие, дуло, режим, боеприпас, магазин, снаряд, стреляющий.
*/
params ["_vehicle", "_weapon", "", "", "", "_magazine", "_projectile", ["_shooter", objNull]];

if (_weapon != "ACH_HMMWV_weap_Stinger" || {isNull _projectile} || {!local _projectile}) exitWith {};
if (isNull _shooter) then { _shooter = gunner _vehicle };

private _order = [1, 5, 2, 6, 3, 7, 4, 8];
private _count = getNumber (configFile >> "CfgMagazines" >> _magazine >> "count");

// остаток магазина турели после выстрела: weaponState [техника, путь башни, оружие], индекс 4
private _turret = _vehicle unitTurret _shooter;
if (_turret isEqualTo []) then { _turret = [0] };
private _state = weaponState [_vehicle, _turret, _weapon];
private _left = if (count _state > 4 && {(_state select 4) >= 0}) then { _state select 4 } else { _shooter ammo _weapon };

private _shot = ((_count - _left) max 1) min (count _order);
private _point = _vehicle selectionPosition [format ["stinger_%1", _order select (_shot - 1)], "Memory"];
if (_point isEqualTo [0, 0, 0]) exitWith {};

_projectile setPosASL (AGLToASL (_vehicle modelToWorld _point));
