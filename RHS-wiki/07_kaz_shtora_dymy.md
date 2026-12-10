# 7. КАЗ, «Штора», дымы

Всё без метки `[игра]` в игре не проверено. Метки — в [README](README.md).

## Что есть в РХС `[конфиг]`

| Система | Состояние |
|---|---|
| «Штора» на Т-80УК | конфиг вызывает `RHS_fnc_shtoraInit` и `RHS_fnc_shtoraIncomingMissileEH`, но **эти функции не объявлены ни в одном PBO RHS AFRF**. Вероятно, не работает |
| «Штора» на Т-90 | флаг `rhs_aps_shtora = 1`, узлы `Hit_Shtora_L/R` (фары можно разбить); скрипта постановки помех нет |
| «Афганит» (Т-14, Т-15) | **не используем** (решение пользователя, 2026-12-09) |
| Дымовые гранатомёты | работают штатным механизмом, см. ниже |
| DUKE | имитация глушителя против фугасов, к ракетам не относится |

## Дымы

### Гранатомёты `[конфиг]`

| Оружие | Магазин | Перезарядка, с | Дым закрывает от |
|---|---|---|---|
| `rhs_weap_902a` / `902b` («Туча») | `rhs_mag_3d17` (4, 6, 12) | 60 | визуального, ИК и лазера (`weaponLockSystem "1+2+4"`) |
| `rhsusf_weap_M250` (танк, на башне командира) | `rhsusf_mag_L8A3_12` | 60 | только визуального (`"1"`) |
| `rhsusf_weap_M257` | `rhsusf_mag_L8A3_16` | 60 | — |
| ванильный `SmokeLauncher` | `SmokeLauncherMag` | 60 | `"1+2+4"` |

Все они `simulation = "cmlauncher"`. Дым у РХС создаётся скриптом на `fired` самого боеприпаса (`rhs_ammo_3d17`, `rhsusf_ammo_L8A3`); `effectsSmoke` движка отключён.

### Параметры машины

```cpp
smokeLauncherGrenadeCount = 6;   // гранат за залп
smokeLauncherVelocity = 14;
smokeLauncherAngle = 60;         // сектор
smokeLauncherOnTurret = 1;       // летят вместе с башней
// или точки модели:
memoryPointCM[]    = {"smoke1","smoke2"};
memoryPointCMDir[] = {"smoke1_dir","smoke2_dir"};
```

### Правила

1. Точки `smoke<i>` / `smoke<i>_dir` в Memory: РХС выбирает трубу по номеру выпущенной гранаты. Магазин — по числу труб.
2. Дым РХС создаётся только там, где локальна турель `[0]`. У машины без турелей дыма не будет ([запись «Туча»](../wiki/07_config_damage_ace.md)).
3. В артиллерийской башне дымовые гранатомёты не ставить: пропадёт таблица ACE.
4. Разрушаемые трубы по образцу РХС: узлы `smoketube_N_hitpoint`, источники `smoketube_N_source` (`source = "Hit"`).

## Предупреждения экипажу

| Параметр машины | Что замечает |
|---|---|
| `lockDetectionSystem` | захват: 4 — лазер, 8 — радар |
| `incomingMissileDetectionSystem` | подлёт ракеты: 16 — по самому факту пуска |
| `countermeasureActivationRadius` | радиус, для наземной техники 2000 м |

У Т-72Б3 и M1A2 SEPv1 обе системы 0; у Т-80УК `lockDetectionSystem = 4` `[конфиг]`.

## Свой КАЗ

В движке готовой активной защиты я не знаю; ниже — своя основа на командах, которыми пользуется ACE (`ProjectileCreated`, `local`, `deleteVehicle`, `getShotParents`). **Не запускалась.** Страницы BIKI по этим командам прочитать не удалось.

Что перехватывает: объекты классов `MissileBase` (ПТУР) и `RocketBase` (РПГ). Танковые снаряды (`ShellBase`) не трогает.

```sqf
// ACH_APS_fnc_init — на сервере и каждом клиенте, один раз (postInit)
if (!isNil "ACH_APS_eh") exitWith {};
if (isNil "ACH_APS_vehicles") then { ACH_APS_vehicles = []; };

ACH_APS_eh = addMissionEventHandler ["ProjectileCreated", {
    params ["_projectile"];
    if (!local _projectile || {ACH_APS_vehicles isEqualTo []}) exitWith {};
    private _cfg = configFile >> "CfgAmmo";
    if !(typeOf _projectile isKindOf ["MissileBase", _cfg]
        || {typeOf _projectile isKindOf ["RocketBase", _cfg]}) exitWith {};

    addMissionEventHandler ["EachFrame", {
        _thisArgs params ["_projectile"];
        if (!alive _projectile) exitWith {
            removeMissionEventHandler ["EachFrame", _thisEventHandler];
        };
        private _pos = getPosASL _projectile;
        private _vel = velocity _projectile;
        private _shooter = (getShotParents _projectile) param [0, objNull];
        {
            if (!alive _x || {_x == _shooter}) then { continue };
            if ((_x getVariable ["ACH_APS_charges", 0]) <= 0) then { continue };
            private _to = (aimPos _x) vectorDiff _pos;
            private _dist = vectorMagnitude _to;
            if (_dist > 30) then { continue };
            // летит к машине и пройдёт ближе 6 м
            private _dir = vectorNormalized _vel;
            private _along = _to vectorDotProduct _dir;
            if (_along <= 0) then { continue };
            if (sqrt ((_dist^2 - _along^2) max 0) > 6) then { continue };

            _x setVariable ["ACH_APS_charges", (_x getVariable "ACH_APS_charges") - 1, true];
            createVehicle ["SmallSecondary", ASLToAGL _pos, [], 0, "CAN_COLLIDE"];
            deleteVehicle _projectile;
            removeMissionEventHandler ["EachFrame", _thisEventHandler];
            break;
        } forEach ACH_APS_vehicles;
    }, [_projectile]];
}];
```

```sqf
// регистрация машины, на сервере
_vehicle setVariable ["ACH_APS_charges", 4, true];
ACH_APS_vehicles pushBackUnique _vehicle;
publicVariable "ACH_APS_vehicles";
```

### Правила для КАЗ

1. Действовать там, где снаряд локален; заряды и список машин — общие переменные.
2. Радиус не меньше 25–30 м: ракета 300 м/с за кадр при 20 FPS проходит 15 м `[вывод]`.
3. Нужны ограничения, иначе защита непробиваема: число зарядов, секторы (`getRelDir`), мёртвая зона сверху, перезарядка.
4. `SmallSecondary` в основе — только заглушка взрыва перехвата. Какой урон она наносит своей машине и пехоте рядом, не проверено; настроить отдельно.
5. `deleteVehicle` убирает ракету без подрыва и без пенетратора `[вывод]`.
6. TOW-2B бьёт сверху с дистанции — решить, ловит ли его защита.

## Чек-лист теста

- [ ] Т-80УК: есть ли у командира пункт меню «Shtora»; в RPT — ошибки `RHS_fnc_shtora…`.
- [ ] Дым «Тучи» между машиной и Javelin: сбивается ли захват.
- [ ] КАЗ: РПГ и «Корнет» перехватываются, танковый снаряд проходит.
- [ ] КАЗ в мультиплеере: стреляет клиент, машина на сервере; стреляет ИИ.
- [ ] Свои ракеты и дымы КАЗ не трогает.
