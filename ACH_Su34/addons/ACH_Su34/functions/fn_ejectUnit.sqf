/*
    Один член экипажа: кресло RHS К-36Д-5, подъём, парашют. Выполняется там, где локален боец.
    Скорости и высота раскрытия — как у BIS_fnc_planeEjection, время двигателя кресла — как у rhs_fnc_K36D_seatEjection.

    Параметры:
        0: OBJECT — самолёт
        1: OBJECT — боец
        2: STRING — точка Memory кресла
        3: STRING — анимация скрытия кресла в кабине
        4: NUMBER — сторона: 1 левое кресло, -1 правое
        5: NUMBER — задержка, с
*/
params ["_plane", "_unit", "_point", "_anim", "_side", ["_delay", 0]];

if (!canSuspend) exitWith {_this spawn ACH_Su34_fnc_ejectUnit};
if (!local _unit) exitWith {};
sleep _delay;
if (isNull _plane || {!alive _unit} || {!(_unit in _plane)}) exitWith {};

private _vulnerable = isDamageAllowed _unit;
_unit allowDamage false;

private _seat = createVehicle ["rhs_k36d5_seat", [0, 0, 1000], [], 0, "CAN_COLLIDE"];
_seat allowDamage false;
_seat disableCollisionWith _plane;
_seat attachTo [_plane, [0, 0, 2], _point];

// пересадка в кресло
private _timeout = time + 3;
waitUntil {moveOut _unit; sleep 0.01; !(_unit in _plane) || {time > _timeout}};
_timeout = time + 3;
waitUntil {_unit moveInCargo _seat; sleep 0.01; _unit in _seat || {time > _timeout}};
_plane animateSource [_anim, 1, true];

if !(_unit in _seat) exitWith {
    detach _seat;
    deleteVehicle _seat;
    _unit allowDamage _vulnerable;
};
_seat lock 2;

// пуск: 50 м/с вверх по оси самолёта, кресла расходятся в стороны
private _velocity = (velocityModelSpace _plane) apply {_x / 10};
detach _seat;
_seat setVelocityModelSpace (_velocity vectorAdd [-3 * _side, 0.5, 50]);
_seat animate ["hide_booster", 1, true];
[_seat, _plane] remoteExec ["ACH_Su34_fnc_ejectFX", 0];

sleep 0.49;
_seat animate ["hide_booster", 0, true];
_unit allowDamage _vulnerable;

// спуск в кресле до 350 м, не раньше чем через секунду
private _open = time + 0.5;
private _down = time + 60;
private _crashed = false;
waitUntil {
    sleep 0.05;
    private _v = velocity _seat;
    private _h = (getPos _seat) select 2;
    _crashed = time > _open && {_h < 2} && {vectorMagnitude _v < 0.5};
    !alive _unit || {isNull _seat} || {!(_unit in _seat)} || {_crashed}
    || {time > _open && {_h < 350} && {(_v select 2) < -0.5}} || {time > _down && {_h < 350}}
};

if (alive _unit && {_unit in _seat}) then {
    _seat lock 0;
    if (_crashed) then {
        // кресло упало на землю с человеком
        moveOut _unit;
        _unit setDamage 1;
    } else {
        _unit allowDamage false;
        private _pos = _seat modelToWorldWorld [0, 0, 2.5];
        private _dir = getDir _seat;
        private _speed = (velocity _seat) apply {_x / 4};
        private _chute = createVehicle ["Steerable_Parachute_F", [0, 0, 1000], [], 0, "CAN_COLLIDE"];
        _chute disableCollisionWith _seat;
        _chute setDir _dir;
        _chute setPosWorld _pos;
        _chute setVelocity _speed;

        _timeout = time + 3;
        waitUntil {moveOut _unit; sleep 0.01; !(_unit in _seat) || {time > _timeout}};
        _timeout = time + 3;
        waitUntil {_unit moveInDriver _chute; sleep 0.01; _unit in _chute || {time > _timeout}};
        _unit allowDamage _vulnerable;
        unassignVehicle _unit;
        [_unit] allowGetIn false;
    };
};
_unit allowDamage _vulnerable;

sleep 60;
if (!isNull _seat && {(crew _seat) isEqualTo []}) then {deleteVehicle _seat};
