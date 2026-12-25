# Avenger: этап 0, замеры (2026-12-22)

Корпус — RHS `rhsusf_m998_2dr` (`res 1`), башня — Arma 2 `M998A2_Avenger` (`res 1`), образец — Broken Arrow `US_HMMWV_Avenger` и `US_HMMWV_Avenger_8`. Из Broken Arrow в мод ничего не идёт.

Координаты: X влево, Y вверх от земли, Z вперёд (MLOD RHS с развёрнутым Z), метры. Всё ниже — расчёт по моделям, в игре не проверено. Числа — `src/renders/stage0/measure.json`, `sweep.json`.

| Лист | Что |
|---|---|
| `01_compare.jpg` | образец, донор, башня Arma 2 на RHS |
| `02_side_top.jpg` | то же сбоку и сверху |
| `03_turrets.jpg` | детализация башен рядом с LAV-AD |

## Совмещение по осям колёс

| | RHS | Arma 2 | Broken Arrow |
|---|---|---|---|
| Колёсная база | 3,290 | 3,303 | 3,396 |
| Сдвиг к RHS (y; z) | — | +1,215; −0,324 | −0,029; −0,170 |

Масштаб Arma 2 и RHS совпадает (1 см на базе): башня встаёт без масштабирования.

## Оси (после сдвига)

| Узел | Arma 2 | Broken Arrow |
|---|---|---|
| Ось башни, z | −1,532 (9 см перед задней осью RHS) | −1,472 |
| Ось возвышения, y / z | 2,277 / −1,924 | 1,967 / −1,650 |
| Срез пулемёта | −0,930; 2,166; −0,634 | — |
| Глаз прицела | 0,738; 2,003; −1,457 | — |
| Прокси наводчика | 0; 1,618; −1,355 | — |

## Размеры и детализация

| | Arma 2 | Broken Arrow |
|---|---|---|
| Основание, треугольников | 4591 | 3998 |
| Качающаяся часть, треугольников | 2881 | 5859 |
| Ширина по пусковым | 2,28 | 2,38 |
| Верх пусковых | 2,77 | 2,72 |

Форма донора и образца почти одна. Донор проще LAV-AD: трубы гранёные и пустые, фасок и крепежа нет, люки и лючки нарисованы текстурой. У донора есть салон (кресло, панель, рукоятка) и отдельное остекление; у образца остекление — глухая грань.

Заметаемый радиус: 1,24 у основания (y 1,2–1,8), 1,45 по пусковым (y 2,2–2,8).

## Кузов RHS под башню

| Что | RHS | Arma 2 | Broken Arrow |
|---|---|---|---|
| Пол кузова | 0,908 | 0,902 | 0,904 |
| Площадка под погоном | нет | 1,177 | 1,07–1,08 |
| Крыша кабины | 1,85 (мягкий тент) | 1,91 (жёсткая) | 1,84 (жёсткая) |

Низ башни — 1,172, поэтому между полом RHS и погоном нужна своя площадка высотой около 0,26.

### Что снять с RHS

| Узел RHS | Почему |
|---|---|
| `2drtarp_2` | тент кузова на месте башни |
| `2drcargocomplete` и `interior` / `interior_wood` позади z −0,15 | борта и скамьи: задевают основание почти на всех азимутах |
| `snorkel1`, `snorkel2` | высокая выхлопная труба и шноркель: задевают основание и пусковые; у образца их нет |
| `antena1`, `antena2`, `a2_antenna` | задние антенны на пути пусковых; у башни свои две |
| `a2_cip` | панели опознавания на бортах: задевают основание на 50–150° и 220–320° |
| прокси `cargo.002`–`cargo.007`, лишний `cargo01` | места десанта в кузове |

После этого (`stage0_sweep.py`): основание не касается корпуса на всех 72 азимутах (шаг 5°); пусковые и пулемёт свободны при −10° на всех 36 азимутах (шаг 10°). Диапазон донора −10…+70° сохраняется.

Не проверено: пересечения качающейся части с самим основанием. Их число почти не меняется от −10 до +75° (101–124 пары граней), то есть это в основном ось и крепление внутри корпуса; точная проверка — на этапе 2 со своей геометрией.

## Вооружение в RHS

| Что | Есть |
|---|---|
| Stinger | `rhs_weap_stinger_Launcher`, магазин на 8 уже есть у нашего LAV-AD |
| 12,7 мм | `RHS_M2` и наследник `rhs_weap_gau21_1` (GAU-21, то же семейство M3); класса M3P в просмотренных конфигах нет — свой класс |

## Как пересобрать

`<tmp>` — временная папка, из `ACH_HMMWV/avenger/src`:

```
hemtt utils pbo extract <RHSUSAF>/rhsusf_hmmwv.pbo 'rhsusf_m998_2dr.p3d' <tmp>/m998_2dr.p3d
hemtt utils pbo extract <Arma 2>/AddOns/wheeled2.pbo 'HMMWV\M998A2_Avenger\M998A2_Avenger.p3d' <tmp>/avenger_a2.p3d
Dep3d.exe <tmp>/m998_2dr.p3d -o <tmp>/out_rhs --rvmat ; Dep3d.exe <tmp>/avenger_a2.p3d -o <tmp>/out_a2 --rvmat
node tools/donor_obj.js rhs <tmp>/out_rhs/m998_2dr.p3d "res 1" <tmp>/obj/rhs_res1.obj
node tools/donor_obj.js a2 <tmp>/out_a2/avenger_a2.p3d "res 1" <tmp>/obj/a2_res1.obj
node tools/donor_obj.js a2 <tmp>/out_a2/avenger_a2.p3d "View Gunner" <tmp>/obj/a2_gunner.obj
python ../../../ACH_Stryker/src/tools/ba_unpack.py <units_assets_all_*.bundle> <tmp>/cab
python tools/ba_export_hmmwv.py ../../../ACH_Stryker/src/tools <tmp>/cab <tmp>/ba
blender -b --factory-startup -P blender/stage0_measure.py -- <tmp>/obj <tmp>/ba/obj ../../../ACH_LAV/lav_ad/models/turret/turret.obj <tmp>/stage0
blender -b --factory-startup -P blender/stage0_sweep.py -- <tmp>/obj <tmp>/stage0/measure.json renders/stage0/sweep.json
python tools/stage0_sheets.py <tmp>/stage0/ortho renders/stage0
```
