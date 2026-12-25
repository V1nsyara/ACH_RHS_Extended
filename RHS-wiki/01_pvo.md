# 1. ПВО-машины

Всё без метки `[игра]` в игре не проверено. Метки — в [README](README.md).

## Что есть в РХС `[конфиг]`

| Машина | Оружие | `radarType` | Сенсоры техники | Сеть |
|---|---|---|---|---|
| ЗСУ-23-4 `rhs_zsu234_aa` | `RHS_weap_AZP23`, 2000 патронов | 4 | активная РЛС | `receiveRemoteTargets=1` |
| M6 Linebacker `RHS_M6` | M242, M240, `rhs_weap_stinger_Launcher` 3×4 | 1 | **нет** | нет |
| РЛС П-37 `rhs_p37_turret_vpvo` | — | 2 | РЛС и датаканал | `reportRemoteTargets=1` |
| Треноги «Игла», «Стингер» | по 2 ракеты в пуске | нет | **нет** | нет |
| ЗУ-23 (станок, Урал, ГАЗ-66) | 23 мм | нет | нет | нет |

Avenger в РХС нет. M6 может захватывать цель только головкой самой ракеты; работает ли это, `[вывод]` не ясно. Это первый тест в чек-листе.

### Сенсор ЗСУ-23-4

| Параметр | Значение |
|---|---|
| `angleRangeHorizontal` / `Vertical` | 360 / 100 |
| `AirTarget` | 14 000 м |
| `GroundTarget` | −1 (по земле не видит) |
| `aimDown` | −35 |
| Скорость цели | 25…555 м/с (стоящую в воздухе не видит) |
| `minTrackableATL` | 50 м |

Башня: подъём −4,5…+85°, `maxHorizontalRotSpeed=0.94`, `maxVerticalRotSpeed=0.6`, `ballisticsComputer=4` (метка упреждения), `weaponLockSystem=8` (радар), `canLock=2`.

### Сенсоры П-37

РЛС 360 × 80°, воздух и земля 20 000 м, скорость цели до 230 м/с, высота цели до 1000 м. `[конфиг]` Быстрые и высокие самолёты она, вероятно, не увидит `[вывод]`.

## Правила своей ПВО-машины

### Сенсоры и сеть

1. `Components >> SensorsManagerComponent` объявлять у техники: ИК, визуальный, при радаре — `ActiveRadarSensorComponent` и `DataLinkSensorComponent`. Шаблоны `SensorTemplate*` объявить в корне конфига.
2. `animDirection` ИК и визуального — по орудию (`"mainGun"`), РЛС — без него (круговой обзор) `[конфиг]`.
3. `radarType` 1, 2 или 4 — иначе ИИ сенсорами не пользуется (справочник 9.4). `gunnerCanSee` должен включать 1 (`31` годится).
4. Сеть: `reportRemoteTargets=1` отдаёт цели, `receiveRemoteTargets=1` принимает.
5. Панели сенсоров — `VehicleSystemsDisplayManagerComponentLeft/Right` с `SensorDisplay` в `Components` каждой башни. Без них оператор не видит отметки.
6. `canUseScanners = 0` у места не ставить.

### Пушка

7. Прицел зенитки: `ballisticsComputer = "2 + 4"` и `FCSMaxLeadSpeed` по скорости цели. Задавать **и в классе оружия, и в каждом стволе** (`HE`, `AP`): стволы наследуют своё, а не от оружия `[конфиг]` ([запись LAV](../wiki/07_config_damage_ace.md)).
8. Возвышение 65–85°, скорость поворота не ниже, чем у ЗСУ.
9. Крутящийся блок стволов: источник `revolving` идёт от 1 до 0 по остатку магазина, а не считает выстрелы. Угол на весь источник = угол на выстрел × ёмкость.

### Пусковые

10. Оружие — наследник `rhs_weap_stinger_Launcher` (или он сам). Боеприпас — `rhs_ammo_fim92_missile` без своего подкласса.
11. Свой магазин (например, на 8 ракет) — наследник `rhs_mag_4Rnd_stinger` с другим `count`.
12. У башни задать `missileBeg` (передняя) и `missileEnd` (задняя) на свои точки Memory. `memoryPointGun` — только для пулемёта. `[игра]` без них ракеты вылетают из корпуса (2026-12-07); само исправление не проверено.
12а. **Задать машине `memoryPointMissile[]` / `memoryPointMissileDir[]`** (уровень техники, не башни) на точки Memory в кости ствола: у `TankOrCar` направление ракеты и захвата берётся отсюда. По умолчанию `spice rakety` / `usti hlavne` и `konec rakety` / `konec hlavne`; если их нет в модели, `weaponDirection` ракетного оружия нулевой и захват идёт только у горизонта `[игра]` (LAV-AD, 2026-12-20).
13. Пара точек одна на башню. Чтобы ракеты шли по очереди из труб, переносить снаряд скриптом на `fired` (образец — `ACH_LAV/addons/ACH_LAV/functions/fn_adFired.sqf`).
14. Пропадание труб: `source = "ammo"` с `weapon`; значение — **число патронов в магазине**. Труба t из N: `minValue 0`, `maxValue N`, `hideValue 0`, `unHideValue (N − t + 0,5)/N`.
15. У блока НАР оставить нужные режимы: `rhs_weap_FFARLauncher` несёт семь режимов игрока, их перебирает клавиша F.

### ACE

- Vehicle Damage считает урон сам; свой `HandleDamage` на технику не ставить.
- Захват `rhs_ammo_fim92_missile` ACE не меняет: он остаётся ванильным.
- ЗУР «Игла» и «Стрела» под ACE наводит ACE ([раздел 2](02_stinger.md#что-меняет-ace)).

## Шаблон `config.cpp`

Синтаксис взят из `ACH_LAV_AD_Base`. Дальности — оттуда же, это выбор LAV-AD, а не норма РХС.

```cpp
class SensorTemplateIR;
class SensorTemplateVisual;
class SensorTemplateActiveRadar;
class SensorTemplateDataLink;

class CfgVehicles
{
    class ACH_AA_Base: ACH_Parent   // Components объявить в стабе родителя
    {
        gunnerCanSee = 31;
        radarType = 2;
        reportRemoteTargets = 1;
        receiveRemoteTargets = 1;
        class Components: Components
        {
            class SensorsManagerComponent
            {
                class Components
                {
                    class IRSensorComponent: SensorTemplateIR
                    {
                        class AirTarget { minRange=500; maxRange=4000; objectDistanceLimitCoef=-1; viewDistanceLimitCoef=1; };
                        animDirection = "mainGun";
                    };
                    class VisualSensorComponent: SensorTemplateVisual { animDirection = "mainGun"; };
                    class ActiveRadarSensorComponent: SensorTemplateActiveRadar
                    {
                        class AirTarget    { minRange=9000; maxRange=9000; objectDistanceLimitCoef=-1; viewDistanceLimitCoef=-1; };
                        class GroundTarget { minRange=6000; maxRange=6000; objectDistanceLimitCoef=-1; viewDistanceLimitCoef=-1; };
                        angleRangeHorizontal = 360;
                        angleRangeVertical = 100;
                        aimDown = -45;
                    };
                    class DataLinkSensorComponent: SensorTemplateDataLink {};
                };
            };
        };
        // в башне наводчика:
        //   missileBeg = "stinger_1_dir";
        //   missileEnd = "stinger_1";
    };
};
```

Пустой `class X {}` вместо наследования убирает функцию родителя: после правки пройти `Turrets`, `AnimationSources`, `Reflectors`.

## Чек-лист теста

- [ ] M6 Linebacker РХС (без ACE и с ACE): захватывает ли «Стингер» самолёт. От этого зависит, нужны ли сенсоры для захвата.
- [ ] Своя машина: Ctrl+R включает РЛС, на панели есть воздушные цели.
- [ ] T выбирает цель, у ракет есть звук и метка захвата.
- [ ] Ракеты стартуют из труб, трубы пропадают по порядку и возвращаются после перезарядки.
- [ ] Пушка: метка упреждения по самолёту на HE и AP.
- [ ] ИИ-наводчик сам обнаруживает и обстреливает вертолёт.
- [ ] RPT: нет `No entry … Components` и `Cannot find base class`.
