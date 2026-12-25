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
// Стоит ли расчётный номер. Тест 2026-12-18 22:56: бот в позе стоя (gunnerAction), а isTurnedOut = false, и движок отвечает
// "Unknown action" на TurnOut / TurnIn: у ИИ люком управляет сам движок. Поэтому "стоит" = высунут по движку или в позе стоя.
// [unit, turret] call _fnc_up
private _poses = [["ach_stryker_m1129_gunner", "ACH_Stryker_M1129_Gunner"], ["ach_stryker_m1129_cmdr", "ACH_Stryker_M1129_Cmdr"], ["ach_stryker_m1129_loader", "ACH_Stryker_M1129_Loader"]];
private _fnc_up = {
    params ["_unit", "_turret"];
    isTurnedOut _unit || {animationState _unit == ((_poses select (_turret select 0)) select 0)}
};
// Человек: игрок или бот под управлением Zeus. ACH 2026-12-19: бота под управлением Zeus (ZEN / BIS) isPlayer не считает
// игроком, и скрипт выталкивал его наружу через playMoveNow, как только он забирался внутрь. Переменную владельца
// ставят публично и ZEN, и модуль BIS.
private _fnc_human = {
    isPlayer _this || {!isNull (_this getVariable ["bis_fnc_moduleRemoteControl_owner", objNull])}
};

private _closedSince = -1;
private _seatedSince = -1;
private _hatchCmd = -1;     // какая команда створкам уже отдана этим компьютером
private _lock = "";         // какие пределы миномёта уже поставлены этим компьютером
private _lockAt = 0;
private _lockHard = false;  // запирающие пределы уже ставились рывком
private _homeLogged = false;
// ACH 2026-12-20: тест Arma3_x64_2026-12-20_20-47-11.rpt - при закрытых створках круг 17 с стоял у 5 градусов и ушёл к 0,
// а не к 180: пределы setTurretLimits, судя по всему, считаются от initTurn (180). Поэтому сначала цель 0; если круг так
// и не пришёл назад (поставлено рывком, прошло 3 с), отсчёт меняется на "от нуля модели" (цель +-180).
private _limMode = _veh getVariable ["ACH_Stryker_M1129_limMode", 0];
private _mg = "";           // то же для пулемёта
private _stood = objNull;   // наводчик, который уже вставал при открытых створках: дальше садится по своей воле
private _logged = "";       // последняя запись в RPT о наводчике-игроке

// Миномёт мёртв, пока наводчик внутри или створки не раскрыты: выстрел (компьютер, ИИ, скрипт) снимается, мина
// возвращается в магазин. Обработчик срабатывает у всех, но снаряд и боезапас - там, где локальна турель.
_veh addEventHandler ["Fired", {
    params ["_veh", "_weapon", "", "", "", "_magazine", "_projectile"];
    if (_weapon != "ACH_Stryker_M1129_Mortar" || {!(_veh turretLocal [0])}) exitWith {};
    private _gunner = _veh turretUnit [0];
    // стоит: высунут по движку или в позе стоя (см. _fnc_up)
    if (!isNull _gunner && {isTurnedOut _gunner || {animationState _gunner == "ach_stryker_m1129_gunner"}}
        && {_veh animationSourcePhase "ACH_Stryker_M1129_Hatches" >= 0.95}) exitWith {};
    diag_log format ["ACH_Stryker M1129: выстрел снят: наводчик %1 out=%2 anim=%3 створки=%4",
        name _gunner, isTurnedOut _gunner, animationState _gunner, _veh animationSourcePhase "ACH_Stryker_M1129_Hatches"];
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
    private _inside = !isNull _gunner && {!([_gunner, [0]] call _fnc_up)};
    if (_closed || {_gunner != _stood}) then { _stood = objNull };
    if (!_closed && {!isNull _gunner} && {!_inside}) then { _stood = _gunner };

    // ---- круг миномёта
    if (_veh turretLocal [0]) then {
        // заперт назад: створки закрыты или в ходу, либо наводчик внутри (сидячая поза верна только в этом положении)
        if (_closed || {_phase < 0.95} || {_inside}) then {
            private _soft = !isNull _gunner;
            // цель в пределах: 0 - если движок считает пределы от initTurn (180), иначе _aft (от нуля модели)
            private _tgt = [0, _aft] select _limMode;
            if (_lock != "home") then {
                _veh setTurretLimits [[0], _tgt, _tgt, 0, 0, _soft];
                _lock = "home";
                _lockAt = time;
                _lockHard = false;
                _homeLogged = false;
            } else {
                // плавный возврат не дошёл за 15 с - поставить сразу; не дошёл и так за 3 с - пределы считаются от
                // другого нуля: сменить отсчёт (запоминается на машине) и поставить снова
                if (!_home && {time - _lockAt > ([15, 3] select _lockHard)}) then {
                    if (_lockHard) then {
                        _limMode = 1 - _limMode;
                        _veh setVariable ["ACH_Stryker_M1129_limMode", _limMode];
                        _tgt = [0, _aft] select _limMode;
                    };
                    diag_log format ["ACH_Stryker M1129: круг не дома (yaw=%1), пределы %2 рывком, отсчёт %3",
                        round _yaw, _tgt, ["от initTurn", "от нуля модели"] select _limMode];
                    _veh setTurretLimits [[0], _tgt, _tgt, 0, 0, false];
                    _lockAt = time;
                    _lockHard = true;
                };
                if (_home && {!_homeLogged}) then {
                    diag_log format ["ACH_Stryker M1129: круг дома за %1 с, отсчёт %2",
                        round (time - _lockAt), ["от initTurn", "от нуля модели"] select _limMode];
                    _homeLogged = true;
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
    private _me = missionNamespace getVariable ["bis_fnc_moduleRemoteControl_unit", objNull];
    if (isNull _me) then { _me = player };
    if (_inside && {_gunner == _me} && {shownArtilleryComputer}) then {
        closeDialog 0;
        hint "Миномёт заблокирован: наводчик внутри";
    };
    // диагностика (2026-12-18): смена состояния наводчика (игрок или ИИ) - одна строка в RPT
    if (!isNull _gunner && {local _gunner}) then {
        private _state = format ["%1 inside=%2 closed=%3", ["ИИ", "игрок"] select (_gunner call _fnc_human), _inside, _closed];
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
            private _out = [_unit, _x] call _fnc_up;
            // наводчика-игрока, который уже стоял и сам забрался внутрь, не выталкивать
            private _stay = (_unit call _fnc_human) && {_unit == _stood};
            private _tries = _unit getVariable ["ACH_Stryker_M1129_turnTries", 0];
            if (((_wantOut && !_out && !_stay) || {_wantIn && _out}) && {time > (_unit getVariable ["ACH_Stryker_M1129_turnAt", 0])}) then {
                _tries = _tries + 1;
                _unit setVariable ["ACH_Stryker_M1129_turnTries", _tries];
                // диагностика (2026-12-18): первые 3 попытки и дальше каждая 15-я; рядом в RPT ищется "Unknown action"
                if (_tries <= 3 || {_tries mod 15 == 0}) then {
                    diag_log format ["ACH_Stryker M1129: турель %1 %2 (%3) попытка %4 %5: out=%6 anim=%7 поведение=%8 створки=%9",
                        _x, name _unit, ["ИИ", "игрок"] select (_unit call _fnc_human), _tries, ["TurnIn", "TurnOut"] select _wantOut,
                        _out, animationState _unit, behaviour _unit, _phase];
                };
                // сначала штатное действие; ИИ, которому движок его не дал (вторая попытка и дальше), - переход в позу
                // напрямую: из сидячей через ..._TurnOut в стоячую, обратно через ..._TurnIn
                if (isPlayer _unit || {_tries < 2}) then {
                    _unit action [["TurnIn", "TurnOut"] select _wantOut, _veh];
                } else {
                    private _pose = (_poses select (_x select 0)) select 1;
                    _unit playMoveNow ([_pose + "_In", _pose] select _wantOut);
                };
                _unit setVariable ["ACH_Stryker_M1129_turnAt", time + 2];
            } else {
                if (_tries > 0 && {(_wantOut && _out) || {_wantIn && !_out}}) then {
                    diag_log format ["ACH_Stryker M1129: турель %1 %2 (%3) %4 после %5 попыток, anim=%6",
                        _x, name _unit, ["ИИ", "игрок"] select (_unit call _fnc_human), ["сел", "встал"] select _out, _tries, animationState _unit];
                    _unit setVariable ["ACH_Stryker_M1129_turnTries", 0];
                };
            };
        };
    } forEach [[0], [2]];

    // ---- сами створки
    if (local _veh) then {
        if (_closed) then {
            // вниз - только когда круг дома и никто не стоит (стоящего заряжающего створки задевают), плюс время на переход
            private _standing = ([[0], [2]] findIf {
                private _unit = _veh turretUnit _x;
                !isNull _unit && {_unit call _fnc_able} && {[_unit, _x] call _fnc_up}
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
            // ACH 2026-12-20: как у наводчика - бот и бот под Zeus стоят у пулемёта с isTurnedOut = false, и пулемёт был заперт
            if (!([_cmdr, [1]] call _fnc_up)) exitWith {"inside"};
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
