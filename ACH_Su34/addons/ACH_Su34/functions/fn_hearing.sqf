/*
	ACE Hearing не знает attenuationEffectType самолётов ("PlaneAttenuation") и считает экипаж ничем не
	защищённым: очередь ГШ-30-1 глушит лётчика и штурмана. Задаём ослабление закрытой кабины только для ACE,
	звук игры не меняется. Именно 0: снаряд ГШ ACE считает артиллерийским (громкость около 4,3), и при 0.02
	слух всё ещё портился (замер в игре 2026-12-27). Заодно экипаж не глохнет и от близких взрывов.
*/
if (!hasInterface || {isNil "ace_common_fnc_updatePlayerVehAttenuation"} || {isNil "CBA_fnc_addPlayerEventHandler"}) exitWith {};

private _onSeat = {
	// на следующем кадре: ACE в этом же событии пишет своё значение, порядок обработчиков не определён
	[{
		if ((vehicle ace_player) isKindOf "ACH_Su34_Base") then {
			ace_common_playerVehAttenuation = 0;
		};
	}] call CBA_fnc_execNextFrame;
};

["vehicle", _onSeat, true] call CBA_fnc_addPlayerEventHandler;
["turret", _onSeat] call CBA_fnc_addPlayerEventHandler;
