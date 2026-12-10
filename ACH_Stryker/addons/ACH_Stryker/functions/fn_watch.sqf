/*
 * ACH_Stryker_M1129_fnc_watch - створки миномёта и пулемёт командира.
 * Запускается init-обработчиком машины на каждом компьютере (сервер, клиенты, JIP); каждый делает только то, что
 * у него локально. Желаемое положение створок - переменная машины ACH_Stryker_M1129_closed (её ставят действия "открыть /
 * закрыть"); пока её нет, берётся из положения самих створок (гараж, редактор).
 *
 * Створки открыты:  круг свободен, пока наводчик стоит (высунут) или места нет никому; заряжающий всегда стоит.
 *                   Наводчик-игрок может забраться внутрь и сидеть: миномёт тогда мёртв (круг сам уходит назад и
 *                   запирается, артиллерийский компьютер закрывается, выстрел снимается). Наводчика-ИИ скрипт ставит снова.
 * Закрытие:         круг возвращается стволом назад и запирается -> расчёт садится -> створки идут вниз.
 * Открытие:         створки идут вверх -> после половины хода расчёт встаёт -> круг отпирается.
 * Пулемёт:          командир внутри - заперт по носу; высунут пятый номер - влево не дальше +63.
 *
 * Турели: [0] наводчик миномёта, [1] командир, [2] заряжающий, [3] пятый номер.
 * Свободные пределы повторяют config.cpp (миномёт -360..360 / -17..21, пулемёт -105..90 / -15..20): менять вместе.
 */
params ["_veh"];
if (is3DEN) exitWith {};
if (_veh getVariable ["ACH_Stryker_M1129_watching", false]) exitWith {};
_veh setVariable ["ACH_Stryker_M1129_watching", true];

private _src = "ACH_Stryker_M1129_Hatches";
private _fnc_able = {
    alive _this && {lifeState _this != "INCAPACITATED"} && {!(_this getVariable ["ACE_isUnconscious", false])}
};

private _closedSince = -1;
private _seatedSince = -1;
private _hatchCmd = -1;     // какая команда створкам уже отдана этим компьютером
private _lock = "";         // какие пределы миномёта уже поставлены этим компьютером
private _lockAt = 0;
private _mg = "";           // то же для пулемёта
private _stood = objNull;   // наводчик, который уже вставал при открытых створках: дальше садится по своей воле
private _logged = "";       // последняя запись в RPT о наводчике-игроке

// Миномёт мёртв, пока наводчик внутри или створки не раскрыты: выстрел (компьютер, ИИ, скрипт) снимается, мина
// возвращается в магазин. Обработчик срабатывает у всех, но снаряд и боезапас - там, где локальна турель.
_veh addEventHandler ["Fired", {
    params ["_veh", "_weapon", "", "", "", "_magazine", "_projectile"];
    if (_weapon != "ACH_Stryker_M1129_Mortar" || {!(_veh turretLocal [0])}) exitWith {};
    private _gunner = _veh turretUnit [0];
    if (!isNull _gunner && {isTurnedOut _gunner} && {_veh animationSourcePhase "ACH_Stryker_M1129_Hatches" >= 0.95}) exitWith {};
    deleteVehicle _projectile;
    if (_magazine in (_veh magazinesTurret [0])) then {
        _veh setMagazineTurretAmmo [_magazine, (_veh magazineTurretAmmo [_magazine, [0]]) + 1, [0]];
    } else {
        _veh addMagazineTurret [_magazine, [0], 1];
    };
}];

while {!isNull _veh && {alive _veh}} do {
    private _phase = _veh animationSourcePhase _src;
    private _closed = _veh getVariable ["ACH_Stryker_M1129_closed", _phase < 0.5];
    if (_closed) then {
        if (_closedSince < 0) then { _closedSince = time };
    } else {
        _closedSince = -1;
    };

    // походное положение круга - 180 градусов (ствол назад); ближайшее из -180 / 180, чтобы не крутить лишний оборот
    private _yaw = deg (_veh animationSourcePhase "mainTurret");
    private _home = abs ((sin _yaw) atan2 (cos _yaw)) > 178;
    private _aft = [180, -180] select (_yaw < 0);

    private _gunner = _veh turretUnit [0];
    private _inside = !isNull _gunner && {!isTurnedOut _gunner};
    if (_closed || {_gunner != _stood}) then { _stood = objNull };
    if (!_closed && {!isNull _gunner} && {isTurnedOut _gunner}) then { _stood = _gunner };

    // ---- круг миномёта
    if (_veh turretLocal [0]) then {
        // заперт назад: створки закрыты или в ходу, либо наводчик внутри (сидячая поза верна только в этом положении)
        if (_closed || {_phase < 0.95} || {_inside}) then {
            private _soft = !isNull _gunner;
            if (_lock != "home") then {
                _veh setTurretLimits [[0], _aft, _aft, 0, 0, _soft];
                _lock = "home";
                _lockAt = time;
            } else {
                // плавный возврат не дошёл - поставить сразу
                if (!_home && {time - _lockAt > 15}) then {
                    _veh setTurretLimits [[0], _aft, _aft, 0, 0, false];
                    _lockAt = time;
                };
            };
        } else {
            if (_lock != "free") then {
                _veh setTurretLimits [[0], -360, 360, -17, 21, false];
                _lock = "free";
            };
        };
    } else {
        _lock = "";
    };

    // артиллерийский компьютер наводчику внутри не даётся (тем же приёмом его закрывает ACE)
    if (_inside && {_gunner == player} && {shownArtilleryComputer}) then {
        closeDialog 0;
        hint "Миномёт заблокирован: наводчик внутри";
    };
    if (_gunner == player && {!isNull _gunner}) then {
        private _state = format ["inside=%1 closed=%2", _inside, _closed];
        if (_state != _logged) then {
            diag_log format ["ACH_Stryker M1129: наводчик %1 hatches=%2 yaw=%3 anim=%4", _state, _phase, round _yaw, animationState _gunner];
            _logged = _state;
        };
    };

    // ---- расчёт на круге: наводчик и заряжающий
    private _wantIn = _closed && {_home || {time - _closedSince > 20}};
    private _wantOut = !_closed && {_phase > 0.55};
    {
        private _unit = _veh turretUnit _x;
        if (!isNull _unit && {local _unit} && {_unit call _fnc_able}) then {
            private _out = isTurnedOut _unit;
            // наводчика-игрока, который уже стоял и сам забрался внутрь, не выталкивать
            private _stay = isPlayer _unit && {_unit == _stood};
            if (((_wantOut && !_out && !_stay) || {_wantIn && _out}) && {time > (_unit getVariable ["ACH_Stryker_M1129_turnAt", 0])}) then {
                _unit action [["TurnIn", "TurnOut"] select _wantOut, _veh];
                _unit setVariable ["ACH_Stryker_M1129_turnAt", time + 2];
            };
        };
    } forEach [[0], [2]];

    // ---- сами створки
    if (local _veh) then {
        if (_closed) then {
            // вниз - только когда круг дома и никто не стоит (стоящего заряжающего створки задевают), плюс время на переход
            private _standing = ([[0], [2]] findIf {
                private _unit = _veh turretUnit _x;
                !isNull _unit && {_unit call _fnc_able} && {isTurnedOut _unit}
            }) > -1;
            if (_home && {!_standing}) then {
                if (_seatedSince < 0) then { _seatedSince = time };
            } else {
                _seatedSince = -1;
            };
            if (_hatchCmd != 0 && {_phase < 0.01 || {_seatedSince >= 0 && {time - _seatedSince > 1.6}} || {time - _closedSince > 30}}) then {
                _veh animateSource [_src, 0];
                _hatchCmd = 0;
            };
        } else {
            _seatedSince = -1;
            if (_hatchCmd != 1) then {
                _veh animateSource [_src, 1];
                _hatchCmd = 1;
            };
        };
    } else {
        _hatchCmd = -1;
    };

    // ---- пулемёт командира
    if (_veh turretLocal [1]) then {
        private _cmdr = _veh turretUnit [1];
        private _fifth = _veh turretUnit [3];
        private _want = call {
            if (isNull _cmdr) exitWith {"free"};
            if (!isTurnedOut _cmdr) exitWith {"inside"};
            if (!isNull _fifth && {isTurnedOut _fifth}) exitWith {"fifth"};
            "free"
        };
        if (_want != _mg) then {
            private _soft = !isNull _cmdr;
            switch (_want) do {
                case "inside": { _veh setTurretLimits [[1], 0, 0, 0, 0, _soft] };
                case "fifth": { _veh setTurretLimits [[1], -105, 63, -15, 20, _soft] };
                default { _veh setTurretLimits [[1], -105, 90, -15, 20, _soft] };
            };
            _mg = _want;
        };
    } else {
        _mg = "";
    };

    sleep 0.25;
};
