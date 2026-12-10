/*
    LAV-AD: обработчик Fired машины, перебор труб.
    Точку старта задаёт config: missileBeg / missileEnd башни (одна пара на башню: stinger_1 у варианта Stinger, hydra_1 у варианта Hydra).
    Здесь снаряд переносится в трубу, которая сейчас по очереди: stinger_N или hydra_N, N = ёмкость магазина − остаток после выстрела
    (то же число скрывает пустую трубу в model.cfg). Направление полёта не меняется.
    Строки в RPT начинаются с "ACH_LAV_AD fired": где снаряд родился по config и куда перенесён.
    0..7: параметры события Fired (техника, оружие, дуло, режим, боеприпас, магазин, снаряд, стреляющий)
*/
params ["_vehicle", "_weapon", "", "", "", "_magazine", "_projectile", ["_shooter", objNull]];

private _prefix = switch (_weapon) do {
    case "ACH_LAV_AD_weap_Stinger": { "stinger_" };
    case "ACH_LAV_AD_weap_Hydra": { "hydra_" };
    default { "" };
};
if (_prefix == "" || {isNull _projectile}) exitWith {};
if (isNull _shooter) then { _shooter = gunner _vehicle };

private _count = getNumber (configFile >> "CfgMagazines" >> _magazine >> "count");
// остаток заряженного магазина в башне стрелка: weaponState [техника, путь башни, оружие], индекс 4.
// `ammo` у человека в башне может не видеть оружие башни (проверка 2026-12-09); его значение пишется в RPT для сравнения
private _turret = _vehicle unitTurret _shooter;
if (_turret isEqualTo []) then { _turret = [0] };
private _state = weaponState [_vehicle, _turret, _weapon];
private _leftAmmo = _shooter ammo _weapon;
private _left = if (count _state > 4 && {(_state select 4) >= 0}) then { _state select 4 } else { _leftAmmo };
private _tube = ((_count - _left) max 1) min (_count max 1);
private _spawn = _vehicle worldToModel (ASLToAGL (getPosASL _projectile));
private _point = _vehicle selectionPosition [_prefix + str _tube, "Memory"];

diag_log format ["ACH_LAV_AD fired %1: башня %2, магазин %3, ёмкость %4, осталось %5 (ammo %6), труба %7, родился в модели %8, точка трубы %9", _weapon, _turret, _magazine, _count, _left, _leftAmmo, _tube, _spawn, _point];
if (_point isEqualTo [0, 0, 0]) exitWith {};

_projectile setPosASL (AGLToASL (_vehicle modelToWorld _point));
