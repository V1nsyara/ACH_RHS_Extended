/*
 * ACH_HMMWV_fnc_hkWatch - раскладывание Hawkeye.
 * Запускается init-обработчиком машины на каждом компьютере (сервер, клиенты, JIP); каждый делает только то, что у него
 * локально: владелец машины - ход опор, места расчёта, двигатель и решения ИИ; владелец турели [1] - пределы наведения;
 * владелец бойца - позу.
 *
 * Желаемое положение - переменная машины ACH_HMMWV_Hawkeye_deployed (публичная; её ставят действия "Разложить / Сложить
 * орудие"); пока её нет, берётся из положения самих опор (гараж, редактор). Источник ach_deploy: 0 - поход, 1 - бой, 12 с.
 *
 * Сложено:          орудие заперто по носу, возвышение 0; оружия в турели нет (магазины на месте), компьютер не даётся.
 *                   fn_hkFired - запасная защита от выстрела скриптом.
 * Раскладывание:    опоры, площадка; на 0,90 хода наводчик и заряжающий разом переносятся на площадку и встают.
 * Разложено:        орудие свободно, машина стоит: двигатель глушится. Над кабиной возвышение не ниже +1.
 * Складывание:      орудие возвращается в 0 / 0 (через 3 с - рывком) -> опоры идут обратно, самое позднее через 5 с ->
 *                   на 0,90 расчёт садится -> машина может ехать. Пока ствол не вернулся, оружие остаётся в турели.
 *                   Водитель складывать не может (действие в config.cpp): пустую турель движок не поворачивает, поэтому
 *                   без наводчика складывание разрешено только с орудием по носу.
 *
 * Человек наводчик или заряжающий у разложенной машины может "Сесть в кузов" (fn_hkSit): боец пересаживается на скамью
 * (скамья крутится вместе с орудием, поэтому оно встаёт по носу и не стреляет), "Встать к орудию" возвращает на площадку.
 * Кто сидит - публичные переменные ACH_HMMWV_Hawkeye_sitGunner / sitLoader (сам боец). ИИ всегда стоит.
 *
 * Поза сверяется по animationState и ставится playMoveNow / switchMove. isTurnedOut и action "TurnIn" / "TurnOut" не
 * использовать: у этой машины признак всегда false и у игрока, TurnOut - "Unknown action", а каждый его вызов выбрасывает
 * игрока из прицела (тест 2026-12-25). Штатный люк выключен: canHideGunner = 0.
 *
 * ИИ (в машине нет людей): стоит 20 с без приказа ехать - раскладывается, получил приказ - складывается.
 * Отключить: машина setVariable ["ACH_HMMWV_Hawkeye_auto", false, true].
 *
 * Турели: [0] командир, [1] наводчик, [2] заряжающий. Пределы повторяют config.cpp (-45..45 / -5..72): менять вместе.
 */
params ["_veh"];
if (is3DEN) exitWith {};
if (_veh getVariable ["ACH_HMMWV_Hawkeye_watching", false]) exitWith {};
_veh setVariable ["ACH_HMMWV_Hawkeye_watching", true];

private _src = "ach_deploy";
private _gun = "ACH_HMMWV_Hawkeye_Howitzer";
private _poseAt = 0.90;         // ход, на котором меняется поза; на нём же model.cfg переносит расчёт (0,899…0,901)
private _homeWait = 3;          // с: плавный возврат орудия, дальше пределы ставятся рывком
private _stowWait = 5;          // с: предел ожидания орудия перед складыванием
private _aiStill = 20;          // с: сколько ИИ стоит до раскладывания
private _aiOrder = 3;           // с: сколько держится приказ ехать до складывания

private _fnc_able = {
    alive _this && {lifeState _this != "INCAPACITATED"} && {!(_this getVariable ["ACE_isUnconscious", false])}
};
// человек: игрок или бот под управлением Zeus (владельца публично ставят и ZEN, и модуль BIS)
private _fnc_human = {
    isPlayer _this || {!isNull (_this getVariable ["bis_fnc_moduleRemoteControl_owner", objNull])}
};
// едет ли водитель-ИИ куда-то: назначение дальше 30 м
private _fnc_ordered = {
    private _dest = expectedDestination _this;
    (_dest select 1) != "DoNotPlan" && {(_dest select 0) isNotEqualTo [0, 0, 0]} && {(_dest select 0) distance2D _this > 30}
};
// турель, поза стоя, переменная "сидит в кузове", источник места (0 - скамья, 1 - площадка)
private _crew = [
    [[1], "ACH_HMMWV_Hawkeye_Gunner", "ACH_HMMWV_Hawkeye_sitGunner", "ach_crew_gunner"],
    [[2], "ACH_HMMWV_Hawkeye_Loader", "ACH_HMMWV_Hawkeye_sitLoader", "ach_crew_loader"]
];
private _fnc_sits = {
    params ["_turret", "", "_var"];
    private _unit = _veh turretUnit _turret;
    !isNull _unit && {(_veh getVariable [_var, objNull]) isEqualTo _unit}
};
private _seat = "ACH_HMMWV_Hawkeye_Seat";

private _cmd = -1;              // какой ход опор уже заказан этим компьютером
private _lock = "";             // какие пределы орудия уже поставлены этим компьютером
private _lockAt = 0;
private _lockHard = false;
private _stowSince = -1;
private _warnAt = 0;
private _aiAt = 0;
private _stillSince = -1;
private _orderSince = -1;
private _logged = "";

// двигатель разложенной машины глушится сразу, а не на следующем шаге цикла
_veh addEventHandler ["Engine", {
    params ["_veh", "_on"];
    if (_on && {local _veh} && {_veh getVariable ["ACH_HMMWV_Hawkeye_locked", false]}) then { _veh engineOn false };
}];

while {!isNull _veh && {alive _veh}} do {
    private _phase = _veh animationSourcePhase _src;
    private _want = _veh getVariable ["ACH_HMMWV_Hawkeye_deployed", _phase > 0.5];
    private _free = _want && {_phase > 0.999};          // орудие свободно
    private _parked = _want || {_phase > 0.001};        // машина стоит на месте
    private _yaw = deg (_veh animationSourcePhase "mainTurret");
    private _elev = deg (_veh animationSourcePhase "mainGun");
    private _home = abs _yaw < 0.6 && {abs _elev < 0.6};
    private _gunner = _veh turretUnit [1];
    private _me = missionNamespace getVariable ["bis_fnc_moduleRemoteControl_unit", objNull];
    if (isNull _me) then { _me = player };

    if (_want) then { _stowSince = -1 } else { if (_stowSince < 0) then { _stowSince = time } };

    // кто-то из расчёта сам сел в кузов: орудие по носу и заперто
    private _ready = _free && {_crew findIf { _x call _fnc_sits } < 0};

    // ---- пределы орудия
    if (_veh turretLocal [1]) then {
        private _limits = "home";
        if (_ready) then {
            // ствол над кабиной - до 40 градусов от носа (запас к таблице этапа 2: на 35 уже нельзя ниже -3)
            _limits = ["cab", "side"] select (abs _yaw > ([41, 40.5] select (_lock == "side")));
        };
        if (_limits != _lock) then {
            // сидящий в кузове крутится вместе с орудием - возвращать сразу
            private _soft = !isNull _gunner && {alive _gunner} && {!_free || {_ready}};
            switch (_limits) do {
                case "home": { _veh setTurretLimits [[1], 0, 0, 0, 0, _soft] };
                case "cab": { _veh setTurretLimits [[1], -45, 45, 1, 72, _soft] };
                case "side": { _veh setTurretLimits [[1], -45, 45, -5, 72, false] };
            };
            _lock = _limits;
            _lockAt = time;
            _lockHard = !_soft;
        } else {
            // плавный возврат не дошёл - поставить рывком
            if (_limits == "home" && {!_home} && {time - _lockAt > _homeWait}) then {
                diag_log format ["ACH_HMMWV Hawkeye: орудие не дома (yaw=%1 elev=%2), пределы рывком, прежде рывком=%3", _yaw, _elev, _lockHard];
                _veh setTurretLimits [[1], 0, 0, 0, 0, false];
                _lockAt = time;
                _lockHard = true;
            };
        };
    } else {
        _lock = "";
    };

    // ---- огонь только с опор: у неразложенной машины орудия в турели нет, поэтому нет ни выстрела, ни звука, ни вспышки.
    // Магазины остаются в турели; какой был заряжен, помнит публичная переменная (владелец турели может смениться)
    if (_veh turretLocal [1]) then {
        private _has = _gun in (_veh weaponsTurret [1]);
        if (_ready && {!_has}) then {
            _veh addWeaponTurret [_gun, [1]];
            private _mag = _veh getVariable ["ACH_HMMWV_Hawkeye_mag", ""];
            if (_mag != "" && {_veh currentMagazineTurret [1] != _mag} && {_mag in (_veh magazinesTurret [1])}) then {
                _veh loadMagazine [[1], _gun, _mag];
            };
            _veh selectWeaponTurret [_gun, [1]];
        };
        // при складывании оружие убирается, только когда ствол вернулся: без оружия турель может не довернуть возвышение
        if (!_ready && {_has} && {_want || _home || {_phase < 0.999} || {time - _stowSince > _stowWait}}) then {
            _veh setVariable ["ACH_HMMWV_Hawkeye_mag", _veh currentMagazineTurret [1], true];
            _veh removeWeaponTurret [_gun, [1]];
            diag_log format ["ACH_HMMWV Hawkeye: орудие заперто, магазины %1", magazinesAllTurrets _veh select { (_x select 1) isEqualTo [1] } apply { [_x select 0, _x select 2] }];
        };
    };

    // нажал огонь или открыл артиллерийский компьютер на неразложенной машине - подсказка
    if (!_free && {!isNull _gunner} && {_gunner == _me}) then {
        if (shownArtilleryComputer) then {
            closeDialog 0;
            hint "Сначала разложите орудие";
        };
        if (inputAction "defaultAction" > 0) then { hint "Сначала разложите орудие" };
    };

    // ---- позы наводчика и заряжающего
    private _stand = _phase >= _poseAt;
    {
        _x params ["_turret", "_pose", "_var"];
        private _unit = _veh turretUnit _turret;
        // орудие сложено, боец ушёл с места или им больше не управляет человек - сидеть в кузове некому
        private _sitter = _veh getVariable [_var, objNull];
        if (local _veh && {!isNull _sitter} && {!_stand || {_sitter isNotEqualTo _unit} || {alive _unit && {!(_unit call _fnc_human)}}}) then {
            _veh setVariable [_var, objNull, true];
        };
        if (!isNull _unit && {local _unit} && {_unit call _fnc_able} && {time > (_unit getVariable ["ACH_HMMWV_Hawkeye_turnAt", 0])}) then {
            private _state = [_seat, _pose] select (_stand && {!(_x call _fnc_sits)});
            private _tries = _unit getVariable ["ACH_HMMWV_Hawkeye_turnTries", 0];
            if (animationState _unit == _state) then {
                if (_tries > 0) then { _unit setVariable ["ACH_HMMWV_Hawkeye_turnTries", 0] };
            } else {
                _tries = _tries + 1;
                _unit setVariable ["ACH_HMMWV_Hawkeye_turnTries", _tries];
                // не вышло за 5 попыток - дальше раз в 10 с, чтобы не дёргать бойца
                _unit setVariable ["ACH_HMMWV_Hawkeye_turnAt", time + ([1, 10] select (_tries > 5))];
                // первые 3 попытки и дальше каждая 30-я - в RPT
                if (_tries <= 3 || {_tries mod 30 == 0}) then {
                    diag_log format ["ACH_HMMWV Hawkeye: турель %1 (%2) -> %3, попытка %4, поза %5, ход %6",
                        _turret, ["ИИ", "игрок"] select (_unit call _fnc_human), _state, _tries, animationState _unit, _phase];
                };
                // сначала переход между позами, каждая третья попытка - поза сразу
                if (_tries mod 3 == 0) then { _unit switchMove _state } else { _unit playMoveNow _state };
            };
        };
    } forEach _crew;

    // ---- где наводчик и заряжающий: на площадке или на скамье
    if (local _veh) then {
        {
            _x params ["", "", "", "_place"];
            private _deck = [0, 1] select (_stand && {!(_x call _fnc_sits)});
            if (abs ((_veh animationSourcePhase _place) - _deck) > 0.01) then { _veh animateSource [_place, _deck, true] };
        } forEach _crew;
    };

    // ---- ход опор и двигатель
    if (local _veh) then {
        if (_want) then {
            if (_cmd != 1) then {
                _veh animateSource [_src, 1];
                _cmd = 1;
            };
        } else {
            if (_cmd != 0 && {_phase < 0.001 || _home || {time - _stowSince > _stowWait}}) then {
                diag_log format ["ACH_HMMWV Hawkeye: опоры идут обратно (yaw %1, elev %2)", round _yaw, round _elev];
                _veh animateSource [_src, 0];
                _cmd = 0;
            };
        };
        if (_parked && {isEngineOn _veh}) then {
            _veh engineOn false;
            if (driver _veh == _me && {time > _warnAt}) then {
                hint "Машина на опорах: сложите орудие, чтобы ехать";
                _warnAt = time + 10;
            };
        };
    } else {
        _cmd = -1;
    };
    if ((_veh getVariable ["ACH_HMMWV_Hawkeye_locked", false]) isNotEqualTo _parked) then {
        _veh setVariable ["ACH_HMMWV_Hawkeye_locked", _parked];
    };

    // ---- ИИ сам раскладывается на стоянке и складывается по приказу ехать
    if (local _veh && {time > _aiAt}) then {
        _aiAt = time + 1;
        private _able = crew _veh select { _x call _fnc_able };
        if ((_veh getVariable ["ACH_HMMWV_Hawkeye_auto", true]) && {_gunner in _able} && {_able findIf { _x call _fnc_human } < 0}) then {
            private _driver = driver _veh;
            private _ordered = _driver in _able && {_driver call _fnc_ordered};
            if (_ordered) then {
                if (_orderSince < 0) then { _orderSince = time };
            } else {
                _orderSince = -1;
            };
            if (!_want && {!_ordered} && {abs (speed _veh) < 1} && {isTouchingGround _veh} && {isNull (isVehicleCargo _veh)}) then {
                if (_stillSince < 0) then { _stillSince = time };
            } else {
                _stillSince = -1;
            };
            if (_want) then {
                if (_ordered && {time - _orderSince > _aiOrder}) then { _veh setVariable ["ACH_HMMWV_Hawkeye_deployed", false, true] };
            } else {
                if (_stillSince >= 0 && {time - _stillSince > _aiStill}) then { _veh setVariable ["ACH_HMMWV_Hawkeye_deployed", true, true] };
            };
        } else {
            _stillSince = -1;
            _orderSince = -1;
        };
    };

    // смена состояния - одна строка в RPT у владельца машины
    if (local _veh) then {
        private _state = switch (true) do {
            case (_free): { "разложено" };
            case (_want): { "раскладывается" };
            case (_phase > 0.001): { "складывается" };
            default { "сложено" };
        };
        if (_state != _logged) then {
            diag_log format ["ACH_HMMWV Hawkeye: %1 (ход %2, yaw %3, elev %4)", _state, _phase, round _yaw, round _elev];
            _logged = _state;
        };
    };

    // возле переноса расчёта - каждый кадр, чтобы поза менялась вместе с местом
    private _step = [0.25, 0.1] select (_parked && {!_free || {_veh turretLocal [1]}});
    if (abs (_phase - _poseAt) < 0.02) then { _step = 0.001 };
    sleep _step;
};
