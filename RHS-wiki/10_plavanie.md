# 10. Плавание

Всё без метки `[игра]` в игре не проверено. Метки — в [README](README.md).

## Три условия `[конфиг]`

1. `canFloat = 1` в конфиге.
2. Свойство `buoyancy = 1` в Geometry.
3. LOD `Geometry Buoyancy` (2e13): выпуклый, триангулированный, без пересечений, иначе объём считается дважды (справочник 2.2).

У вашего LAV-25 и у `rhs_btr80a.p3d` есть и свойство, и этот LOD.

## Кто плавает в РХС `[конфиг]`

| Машина | `canFloat` | `waterLeakiness` | `maxFordingDepth` | `waterResistance` |
|---|---|---|---|---|
| БТР-60 / 70 / 80 / 80А | 1 | 2,5 | 1,2 | 0,145…0,195 |
| БМП-1, БРМ-1К | 1 | 250 | 0,05 | 0,015 |
| **БМП-2Д** | **0** | 250 | 0,05 | 0,015 |
| БМП-3 | 1 | 250 | 0,05 | 0,15 |
| БМД-2 | 1 | 250 | 0,1 | 0,33 |
| БМД-4М | 1 | 250 | 10,1 | 0,375 |
| «Спрут-СД» | 1 | 250 | 0,1 | 0,35 |
| M113 | 1 | 250 | 0,1 | 0,475 |
| M2A3, Stryker | нет | 10 / 2,5 | 0 / 0,5 | 0 / 1 |

У колёсных БТР дополнительно `waterSpeedFactor = 0.8`, `rudderForceCoef = 0.3`.

## Параметры

| Параметр | Смысл |
|---|---|
| `canFloat` | машина держится на воде |
| `waterLeakiness` | вода внутрь, л/с; у плавающей действует после переворота или уничтожения |
| `maxFordingDepth` | глубина брода |
| `waterSpeedFactor` | доля скорости на воде |
| `rudderForceCoef`, `rudderForceCoefAtMaxSpeed` | поворотливость |
| `waterLinearDampingCoefX/Y`, `waterAngularDampingCoef` | гашение сноса и качки |
| `waterResistance`, `waterResistanceCoef` | сопротивление |
| `waterPPInVehicle` | эффект «под водой» в кабине (0 — выключен) |

## Волноотражатель и шноркель `[конфиг]`

На `rhs_btr80a` оба идут от источника `altsurface`:

```cpp
class wavebreaker
{
    type = "rotation"; source = "altsurface";
    selection = "wavebreaker"; axis = "wavebreaker_axis";
    minValue = 1; maxValue = 2;
    angle0 = 0; angle1 = 1.7453293;   // 100°
    animPeriod = 3;
};
class snorkel
{
    type = "translation"; source = "altsurface";
    selection = "snorkel"; axis = "snorkel_axis";
    minValue = 1; maxValue = 2;
    offset0 = 0; offset1 = 1;
    animPeriod = 3;
};
```

## Эффекты и вода внутри

- Брызги и выхлоп: `leftFastWaterEffect` / `right…`, `leftEngineEffect` / `right…`, точки `memoryPointsLeftWaterEffect` (`waterEffectL/R`) и `memoryPointsLeftEngineEffect` (`engineEffectL/R`).
- Чтобы вода не заливала отделения изнутри, в видимых LOD'ах лежит грань с `antiwater_ca.paa`. В рендерах и замерах её выбрасывать ([запись LAV](../wiki/02_mlod_faces.md)).

## Ваш LAV-25

`canFloat 1`, `waterLeakiness 250`, `maxFordingDepth 0.15`, `rudderForceCoef 1.5` (на полной скорости 0,3), `waterAngularDampingCoef 10`, `waterLinearDampingCoefX/Y 2`, `waterResistance 0.85`.

`[вывод]` `waterResistance` здесь в 4–6 раз выше, чем у БТР РХС, а перевёрнутый или уничтоженный LAV с `waterLeakiness 250` утонет намного быстрее БТР. Если на воде он ведёт себя не так, начинать с этих двух чисел.

## Правила

1. Плавание брать целиком от ближайшего аналога РХС, а не по одному числу.
2. Объём Buoyancy строить по водоизмещающей части корпуса, без колёс и навесного.
3. После изменения массы проверять осадку заново: от неё зависит, где проходит вода.
4. Точки посадки и высадки проверять на плаву.
5. Навесной обвес (решётки, ящики) в Buoyancy не включать.

## Чек-лист теста

- [ ] Заход с берега и выход: не застревает, не переворачивается.
- [ ] Осадка: вода не выше палубы и не заливает окна.
- [ ] Скорость и поворот на воде, задний ход.
- [ ] Волноотражатель поднимается и опускается.
- [ ] Башня и стрельба на плаву.
- [ ] Повреждённая машина тонет с разумной скоростью.
