/*
    Волноотражатель: поднимается, когда машина на плаву. Крутится на сервере, пока машина цела.
    _this: техника <OBJECT>
*/
private _vehicle = _this;

while { alive _vehicle } do {
    private _target = [1, 0] select ((getPosASLW _vehicle select 2) > -0.2);
    if (abs ((_vehicle animationPhase "front_panel") - _target) > 0.5) then {
        _vehicle animateSource ["front_panel", _target, 1];
    };
    sleep 5;
};
