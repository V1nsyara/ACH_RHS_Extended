# Avenger: этап 6, MLOD (2026-12-22)

Собрана полная модель `models/mlod/ACH_HMMWV_Avenger.p3d`: корпус RHS этапа 1 и своя башня во всех LOD. Проверена пробной сборкой PBO и декомпиляцией ODOL, **в игре не проверено**. Аддон семейства (`ACH_HMMWV/addons`) ещё пуст, в игру ничего не ставилось. Листы — `src/renders/stage6/`, числа сверки — `check.json` там же.

## LOD

| LOD | Граней | Из них башня | Что в башне |
|---|---|---|---|
| res 1, View Gunner | 42 471 | 27 268 | всё, с салоном наводчика |
| res 2 | 21 465 | 13 930 | без болтов и мелочи |
| res 3 | 10 456 | 5 396 | без салона |
| res 4 | 5 437 | 2 098 | без салона и антенн |
| View Pilot | 15 280 | 5 396 | как res 3 |
| Shadow 10000 / 10010 | 16 518 / 4 429 | 9 270 / 2 814 | замкнутые тела, на 5 мм внутрь |

## Коллизии

| LOD | Тела башни |
|---|---|
| Geometry | 9: кабина целиком, погон, пусковые, пулемёт, оптика, кормовые блоки, патронный ящик |
| Geometry PhysX | 3: кабина и две пусковые |
| View Geometry | 13: кабина отдельными листами, поэтому остекление не закрывает обзор |
| Fire Geometry | 18: листы кабины 7 мм, стекло, погон, ствол, ось и остальное; прокси наводчика внутри |

Башня **не добавляет массы**: остаётся 2382 кг и центр масс этапа 1. Настоящий Avenger тяжелее, но с массой просела бы подвеска RHS и выросла бы опасность опрокидывания. Если в игре машина ведёт себя слишком легко — массу добавить.

## Кости и анимации

Свой скелет `ACH_HMMWV_Avenger_Skeleton`: 93 кости RHS и 13 своих (`otocvez`, `otochlaven`, `zasleh`, `av_stg1…8`, `aerial_1/2`). Из анимаций RHS оставлена 61, убрано 16 (стёкла 3–6, шноркели, старые антенны и крыши, которых на машине нет). Своих 17: поворот башни и орудия, вспышка, 8 пустеющих труб, качание антенн. Порядок пуска: 1, 5, 2, 6, 3, 7, 4, 8 — по очереди из левой и правой пусковой.

## Точки

- **Memory** (41): оси башни и орудия, `usti hlavne`, `konec hlavne`, `machinegun`, выброс гильз, `gunnerview`, вход наводчика `pos_gunner`, оси антенн, `stinger_1…8` с направлениями, `spice rakety`, `konec rakety`.
- **HitPoints** (26): `vez` — 18 точек в стенках кабины, `zbran` — 8 точек в пусковых и пулемёте.

Из Memory донора убрано выделение `otocvez`: под этим именем там лежали оси снятых антенн.

## Стёкла

Фонарь и коллиматорное стекло получили свою копию rvmat окон RHS (`data/ach_hmmwv_av_window.rvmat` и `_damage`): с общим материалом Binarize переносил их в ODOL раньше краски башни. Карты и текстуры остаются RHS. PSD и PAA не менялись.

## Проверки

| Проверка | Итог |
|---|---|
| `vkit check` | ошибок 0, предупреждений 2 (оба от донора, см. ниже) |
| `vkit build` | код 0, ODOL, PBO 40,5 МБ |
| ODOL против MLOD | граней столько же во всех LOD, выделения и прокси на месте, анимаций 78 |
| Порядок материалов | как у RHS, стекло после краски |
| Масса, выпуклость тел, прокси экипажа в Fire Geometry | в порядке |
| Позы костей по точкам Memory | лист `05_pose.jpg` |

Предупреждения:

- `dep-refs`: прокси `driver.p3d` и `cargo01.p3d` без папки — так у самого RHS;
- `shadows`: три ребра в `Shadow 10010` — те же в `rhsusf_m998_2dr`.

В логе Binarize есть `Selection chassis needs a section` для тени 0 (из корпуса) и обычные `Stage 1 has no texture`.

## Входные данные для этапа 7

| Что | Значение |
|---|---|
| Прокси наводчика | `crew_tank01\gunner.001`: `proxyType = "CPGunner"`, `proxyIndex = 1` |
| Поза | `gunnerAction` = `gunnerInAction` = `RHS_Stryker_M1126_Gunner_in` (`rhsusf_c_stryker`), `gunnerLeft/RightLegAnimName = "otocvez"` |
| Пулемёт | `gunBeg = "usti hlavne"`, `gunEnd = "konec hlavne"`, `memoryPointGun = "machinegun"`, `selectionFireAnim = "zasleh"` |
| Прицел | `memoryPointGunnerOptics = "gunnerview"` |
| Ракеты | у турели `missileBeg` / `missileEnd`; у машины `memoryPointMissile[]` / `memoryPointMissileDir[]` |
| AnimationSources | `muzzle_rot_mg` (`ammorandom`), `av_stinger_ammo` (`source = "ammo"`, 8 ракет) |
| Вход | `memoryPointsGetInGunner = "pos_gunner"` |
| Урон | HitPoints `vez`, `zbran`; те же имена есть в Fire Geometry для `armorComponent`; тройки `class Damage` вместе с rvmat окон |
| Окраски | `hiddenSelections = "camo_av"` (и выделения RHS), лес и пустыня |

**Решить на этапе 7:** оставлять ли командиру стрельбу личным оружием из окна, как у M1097A2. Предлагаю оставить; позу со сдвинутым прокси манекеном не проверял.

## Как пересобрать

Из `ACH_HMMWV/avenger` в Git Bash, после этапа 4 (свежие `models/uv/turret.obj` и `data/`):

```
bash src/tools/stage6_run.sh <tmp>
```

`<tmp>` — как для этапа 4; кроме `m998_2dr.p3d` в `<tmp>/out_rhs/` нужен `model.cfg` корпуса. Нужны ещё hemtt, Arma 3 Tools и Dep3d.
