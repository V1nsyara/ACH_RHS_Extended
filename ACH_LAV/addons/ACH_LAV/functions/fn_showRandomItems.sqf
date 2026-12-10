/*
    Прячет все предметы списка и показывает несколько случайных.
    0: техника <OBJECT>
    1: сколько показать <NUMBER>
    2: источники анимации <ARRAY>
*/
params ["_vehicle", ["_count", 0], ["_sources", []]];

if (!local _vehicle) exitWith {};
if (_vehicle getVariable ["ACH_LAV_disableRandomization", false]) exitWith {};

{ _vehicle animateSource [_x, 1, true] } forEach _sources;
for "_i" from 1 to (_count min count _sources) do {
    _vehicle animateSource [selectRandom _sources, 0, true];
};
