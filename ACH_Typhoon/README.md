# ACH_Typhoon — семейство «Тайфун»

Один PBO `ACH_Typhoon.pbo` (префикс `ACH_Typhoon`): КамАЗ-4386, КамАЗ-53949, 2С41, Урал-63095. Зависит **только от RHS AFRF**; варианты Урала для ЧСО и ЧДКЗ используют фракции RHS GREF, как в оригинале.

**Перед правкой прочитать [`../wiki-src.md`](../wiki-src.md)** — проверенные причины прошлых ошибок. Новые находки дописывать туда, а не сюда.

Здесь только действующее состояние. Прежний README с историей версий (v1–v18) — [`README_full_2026-12-09.md`](../../_archive_RHS_docs/ACH_Typhoon/README_full_2026-12-09.md): нужен, только если надо понять, почему когда-то сделали иначе.

## Происхождение и разрешения

| Что | Источник |
|---|---|
| КамАЗ-4386, БМ-30-Д, звуки, физика, прицел | `MMM_RU_TyphoonVDV`, автор Makarov Ivan Andreyavich; пересборка с его разрешения |
| 2С41 | `ACH_2S41_Drok` (ACH) |
| Урал-63095 | `ural63095.pbo`, автор lemfy; с его разрешения (со слов пользователя) |
| ДШКМ | модель и текстуры RHS; разрешение получено (со слов пользователя), в `author` класса — Red Hammer Studios |
| КамАЗ-53949 | FBX из `Downloads\kamaz-typhoon-k`, модель собирается своими скриптами |

Прежние PBO (`MMM_RU_TyphoonVDV`, `ACH_2S41_Drok`, `ural63095`) лежат в `ACH 141 Pack\_backup_typhoon_2026-11-13\`. Вместе с `ACH_Typhoon.pbo` их не загружать. Старые имена классов (`MMM_KamAZ4386*`, `ACH_2S41_Drok`, `mkk_ural63095_*`, `ACH_Typhoon_K4386_Kord`) не поддерживаются: миссии с ними перерасставить.

## Машины

| Класс | В редакторе | Модель | Где |
|---|---|---|---|
| `ACH_Typhoon_K4386` | КамАЗ-4386 | `ACH_Typhoon_K4386.p3d` | Россия (ВДВ) → Машина |
| `ACH_Typhoon_K4386_DShKM` | КамАЗ-4386 (ДШКМ) | `ACH_Typhoon_K4386_DShKM.p3d` | Россия (ВДВ) → Машина |
| `ACH_Typhoon_K4386_BM30D` | КамАЗ-4386 (БМ-30-Д) | `ACH_Typhoon_K4386_BM30D.p3d` | Россия (ВДВ) → Машина |
| `ACH_Typhoon_2S41` | 2С41 Дрок | `ACH_Typhoon_2S41.p3d` | Россия (ВДВ) → Артиллерия |
| `ACH_Typhoon_K53949` | КамАЗ-53949 «Тайфун-К» | `ACH_Typhoon_K53949.p3d` | Россия (ВДВ) → Машина |
| `ACH_Typhoon_U63095` | Урал-63095 «Тайфун-У» | `ACH_Typhoon_U63095.p3d` | OPFOR, `rhs_faction_vpvo` → Грузовики |
| `ACH_Typhoon_U63095_B` | то же (окраска ЧСО) | то же | BLUFOR, `rhsgref_faction_cdf_ground_b` |
| `ACH_Typhoon_U63095_I` | то же (окраска ЧДКЗ) | то же | INDEP, `rhsgref_faction_cdf_ground` |

Наследование (`*_base`):

```
MRAP_01_gmg_base_F
└─ K4386_BM30D_base          общие HitPoints, броня, crewVulnerable=0
   ├─ K4386_BM30D
   ├─ K4386_base ─ K4386
   │  └─ K53949_base ─ K53949
   ├─ K4386_DShKM_base ─ K4386_DShKM
   └─ 2S41_base ─ 2S41
Truck_F
└─ U63095_base ─ U63095, _B, _I
```

Оружие мода: `ACH_Typhoon_weap_902v` / `ACH_Typhoon_mag_902v` / `ACH_Typhoon_ammo_3d17` (залп «Тучи», вписано в `units[]` / `weapons[]` CfgPatches).

## Структура

```
ACH_Typhoon/
  addons/ACH_Typhoon/    ИСХОДНИК PBO
    config.cpp           все классы; правится руками
    model.cfg            генерируется: src/tools/build_modelcfg.js
    *.p3d                MLOD-модели (машины и колёса)
    data/ ui/ functions/ anim/
  vehicle.json           настройки _kit: шаги над копиями моделей, путь установки
  src/
    tools/               node-скрипты (без зависимостей)
    blender/             свои детали и запекание
    reference/           оригиналы MMM, данные из ODOL, props_a3 / props_ext (только для сборки)
    models/<машина>/     промежуточные стадии моделей
    renders/             превью
```

Пути и имена файлов задаются в `src/tools/paths.js` (`mmm_ru_typhoonvdv\…`, `ach_2s41_drok\…` → `ACH_Typhoon\…`; файлы `MMM_*` → `ACH_Typhoon_*`).

## Сборка и проверки

Из папки `ACH_RHS_Extended` (подробности — [`../_kit/README.md`](../_kit/README.md)):

```
node _kit/vkit.js check ACH_Typhoon              # проверки без сборки
node _kit/vkit.js build ACH_Typhoon              # проверки, Binarize, PBO в %TEMP%\vkit\ACH_Typhoon\pbo
node _kit/vkit.js build ACH_Typhoon --install    # плюс копия в ACH 141 Pack\addons, без подписи
```

`src/tools/build.js` — прежняя сборка: в ней нет `fix_geometry`, в пак из неё не ставить.

При сборке меняются только **копии** моделей, MLOD в `addons` остаются как есть. `vkit` сам сортирует прозрачные грани в конец (иначе «белое сквозь стекло») и выполняет `steps` из `vehicle.json`; новый такой скрипт добавлять туда же.

| Шаг | Что делает |
|---|---|
| `fire_proxies.js` | копирует недостающие прокси экипажа в Fire Geometry |
| `fire_armor.js` | броня корпуса в Fire Geometry → 22 мм (см. «Броня и урон») |
| `memory_lights.js` | добавляет в Memory точки `P svetlo`, `cargo_light_1` (иначе свет из-под пола) |
| `damage_sel.js` | башня ДШКМ в `zbytek` (иначе без текстуры повреждений) |
| `fix_geometry.js` | `splitFrontArmor`, `closeUralShadows`, `splitUralCab` |

**Итог `vkit check` на 2026-12-09: ошибок 0, предупреждений 3.** Все три известные и приняты:

| Предупреждение | Почему оставлено |
|---|---|
| `names`: `cabin_light`, `cargo_light_1` | у оригинала MMM светящихся граней тоже нет: свет идёт из Memory, плафон не светится |
| `bones`: `mainsight` + `otochlaven` (БМ-30-Д) | как у оригинала; в ODOL вершины только на `mainsight` |
| `convex`: `component53`, `component141` (MMM), 2С41 `component01`, K-53949 `Component04/05` | выступы 1–2 см; у K-53949 в `Geometry PhysX` 12 см |

Запись в `names` по `wheel_X_Y_damage` у колёс Урала — не дефект (так пишет ваниль).

Ожидаемые предупреждения Binarize: «Stage 1 has no texture…», «Section without material…» (ванильные материалы), «vertices of bone mainsight are shared with bone otochlaven» (БМ-30-Д), «Subskeleton index out of range».

Файлы игры и RHS для Binarize `vkit` достаёт сам. Откат установленных сборок — `T:\Arma3\Готовая сборка для AB\_backup_typhoon_2026-12-04` и `_backup_smooth_2026-12-04`.

**PBO не подписан**: закрытого ключа на диске нет, подпись ставит владелец ключа. После пересборки старый `.bisign` недействителен.

## Как изменить или добавить машину

- Конфиг правится прямо в `addons/ACH_Typhoon/config.cpp`. `build_config.js` не запускать: он один раз слил конфиги MMM и Drok.
- Геометрия правится скриптом по стадиям в `src/models/<машина>/`, результат кладётся в `addons/ACH_Typhoon/`, затем `vkit build`.
- Новая машина:
  - взять стадию с исправленными костями: `src/models/k4386/00_fixed.p3d` или `src/models/2s41/stages/00_source_fixed.p3d`;
  - новые текстуры — свой файл в `data/` и своя hiddenSelection (`camo3`, `camo4` заняты 2С41);
  - имя `ACH_Typhoon_<Вариант>.p3d`; если модель берётся из старых файлов — добавить в `MODELS` в `paths.js`;
  - добавить класс модели в `build_modelcfg.js`: если кости не менялись, скелет `ACH_Typhoon_K4386_skeleton`, иначе свой (как `drok_from_reference.json`);
  - в `config.cpp` — `_base` и класс со `scope=2`, оба в `units[]`.
- В `requiredAddons` только RHS и то, что уже есть.
- После каждого изменения модели: `vkit check`, Binarize, сравнение анимаций (`odol_anims.js` с `reference/anims_*.json`; у безоружного K4386 выпадение `zasleh_rot` и оси `2a42recoil` — норма).

## Общее для всех машин

### Броня и урон

Цель: ПКП (7,62×54R) не выбивает двигатель и не пробивает корпус; 12,7 мм пробивают.

- `fire_armor.js`: `armour.rvmat` → `data/ACH_Typhoon_pen_armour`, `glass_armored.rvmat` → `data/ACH_Typhoon_pen_glass`, плиты Урала `armour_plate_*` и `metal_plate` корпуса — тоже. `metal_plate` турели и пулемёта, `glass_plate`, шины, `vehicle_interior` — ванильные.
- Оба `.bisurf`: `Thickness=22`, `bulletPenetrabilityWithThickness=15`. Порог меняется одним числом `Thickness`. У стекла `impact=hitGlass`, `soundHit=Glass`.
- Пробитие: 7,62×54R 12–14 мм — нет; RHS M2 ~31 мм до ~400 м; Корд / ДШКМ ~34 мм до ~500 м; M2 SLAP ~51 мм — да. Две плиты подряд (44 мм) M2 не пробьёт.
- `HitBody` / `HitEngine` / `HitFuel` засчитывают попадание при hit ≥ 17 (ACE vehicle damage). `minimalHit` (корпус / двигатель / бак): машины с `armor=200` — `0.0142` / `0.17` / `0.17`; K-53949 (`armor=250`) — `0.0113` / `0.136` / `0.136`; у Урала двигатель и бак `0.136`, `HitHull` `0.2`.
- `crewVulnerable=0`: экипаж ранит только пуля, долетевшая до него. Поэтому прокси экипажа обязаны быть в Fire Geometry.

### Раскраски

- У КамАЗов 6 схем: Green, Green Dirty, Tan, Tan Dirty, Grey, Grey Dirty (`Grey*` с весом 0: только Garage / Eden). У Урала 9 окрасок оригинала.
- Текстуры `Grey` делает `tools/grey_scheme.js <addons/ACH_Typhoon/data> <рабочая папка>` из `Green`: цель — краска Qilin Black с поправкой оттенка `GREY_CORR` (в текстуре ~19 / 17 / 17,5).
- DT у «Тайфунов» белая (шейдер удваивает диффуз): тёмное альбедо в игре выглядит оливковым.

## КамАЗ-4386, БМ-30-Д, 2С41: как получены модели

Декомпиляция MMM (`Dep3d`) имеет дефекты; они исправлены по данным ODOL оригинала.

| Модель | Цепочка |
|---|---|
| K4386 | `step0_fix_res0_bones.js` → `shadows_full.js` → `remap_model.js` |
| K4386_BM30D | `models/2s41/stages/00_source_fixed.p3d` (тот же step0) → `shadows_full.js` → `bm30d_recoil_axis.js` → `remap_model.js` |
| 2С41 | конвейер 2С41 → `models/2s41/stages/05_final.p3d` → `remap_model.js` |
| Колёса L / R / damaged | `wheels.js` → `remap_model.js` |

Что чинят скрипты:
- **step0** — кости прокси перепутаны; у БМ-30-Д ещё 16-битные индексы вершин в res 0;
- **shadows_full / wheels** — декомпилированные теневые LOD'ы вешают Binarize: восстанавливаются авторские тени (у колёс — профиль шины на 2,5 см внутри протектора);
- **bm30d_recoil_axis** — вырожденная ось отката 2А72.

Команды (из `src/`, `N="node --max-old-space-size=8192"`):
```
$N tools/step0_fix_res0_bones.js reference/mmm/MMM_KamAZ_4386_unarmed_mlod.p3d reference/odol_unarmed_res0_vertex_bones.json models/k4386/00_fixed.p3d reference/mmm/MMM_KamAZ_4386_unarmed.p3d reference/anims_unarmed.json
$N tools/shadows_full.js models/k4386/00_fixed.p3d reference/mmm/MMM_KamAZ_4386_unarmed_mlod.p3d models/k4386/01_shadows.p3d
$N tools/shadows_full.js models/bm30d/00_fixed.p3d reference/mmm/MMM_KamAZ_4386_mlod.p3d models/bm30d/01_shadows.p3d
$N tools/bm30d_recoil_axis.js models/bm30d/01_shadows.p3d reference/anims_armed.json models/bm30d/02_recoil.p3d
$N tools/wheels.js reference/mmm/MMM_KamAZ_wheel_L_mlod.p3d models/wheels/wheel_L.p3d          # R и damaged так же
$N tools/remap_model.js <стадия> ../addons/ACH_Typhoon/<ACH_Typhoon_*.p3d>
node tools/build_modelcfg.js "$PWD" ../addons/ACH_Typhoon/model.cfg
node tools/prepare_data.js "$PWD" <полный путь>/addons/ACH_Typhoon "<Arma 3 Tools>\CfgConvert\CfgConvert.exe"     # data/ui/functions
```

Скелеты: K4386 и БМ-30-Д — `ACH_Typhoon_K4386_skeleton`, 2С41 — `ACH_Typhoon_2S41_skeleton`.

**2С41:**
- в `MainTurret` только `rhs_weap_2b14` (второе оружие прячет таблицу стрельбы ACE); `elevationMode=3` (PgUp / PgDn), возвышение 0…85°;
- «Туча» — оружие водителя, наводчик даёт залп действием;
- Zeus «Огневая поддержка» (2026-12-18): 2С41 не стреляла, как другая артиллерия. В `ACH_Typhoon_2S41_base` добавлен `availableForSupportTypes[]={"Artillery"}` (есть у ACH_Stryker_M1129 и RHS 2B14, у Дрока не было). **В игре не проверено**; если не поможет — проверить расчёт ИИ (`getArtilleryAmmo`, `inRangeOfArtillery`) и возвышение 0…85°;
- камера наводчика — `ach_gunnerview_fwd` (2026-12-17): прежняя `gunnerview` при подъёме ствола проходила сквозь кожух башни (полоса в прицеле); точку на 0,14 м впереди добавляет шаг `drok_gunnerview.js`. В игре не проверено;
- конвейер и команды — [`PROGRESS.md`](../../_archive_RHS_docs/ACH_Typhoon/docs/2s41/PROGRESS.md). Шаги 4 / 4b пишут пути `ach_2s41_drok\…`, их переводит `remap_model.js`.

## КамАЗ-4386 (ДШКМ)

K4386 с открытой турелью над круглым люком крыши. Модель пулемёта — `DShKM_mg.p3d` из `rhs_heavyweapons\DShKM` (копия в `src/models/k4386_dshkm/rhs_dshkm/mlod/`); текстуры RHS не копируются, остаются пути `rhsafrf\…`.

**Конфиг:** `rhs_weap_DSHKM`, 12 × `rhs_mag_127x108mm_50`; возвышение −10…+38° (выше ствол упирается в раму); дальности 100…1500; `RHS_RscWeaponZeroing`.

**Поза стрелка** `ACH_Typhoon_DShKM_Gunner` (`anim/ACH_Typhoon_DShKM_Gunner.rtm`, уже бинаризованная BMTR v5): стоит прямо, кисти на уровне плеч.
- `gunnerLeftLegAnimName` / `gunnerRightLegAnimName` = `otocvez` — без этого ноги тянутся в струну при повороте.
- Пересобрать (из `src/`):
  ```
  node tools/anim/mkpose_upright.js models/k4386_dshkm/anim/DShKM_Gunner_rhs.rtm ../addons/ACH_Typhoon/anim/ACH_Typhoon_DShKM_Gunner.rtm 8 0.78 6 0.20
  ```
- Проверка без игры: `tools/anim/posemodel.js` (поза на манекене `anim/Male.p3d`), `fkpose.js` (координаты суставов).

**Геометрия** (`src/blender/kord_build.py`, `GUN='DSHKM'`; плиты — таблица `PLATES`):
- защита по образцу MCTAGS M1151: высокие борта с бронестёклами, щит перед пулемётом; стёкла — `ach_typhoon_kord_glass.rvmat` (стекло K4386 давало сетку);
- люк прорезан (`cutHole` в `kord_merge.js`, `HOLE_R` 0,53), крышка откинута назад; колодец `WELL_DEPTH` 0,19 в res 0–4 и 0,335 в View Pilot;
- ось качания `TRUNNION` (0; −0,77; 0,49), площадка под ногами r 0,27, на 0,253 ниже точки прокси RHS;
- `axis_turret` перенесён на центр люка, корзина БМ-30-Д из салона удалена.

**Цепочка** (из `src/`, `B` = blender.exe; имена `kord*` остались от прежнего Корда):
```
$B -b --factory-startup -P blender/kord_export.py -- "$PWD/models/k4386_dshkm/turret" "$PWD/reference/tex_png" 2048
node --max-old-space-size=8192 tools/kord_merge.js ../addons/ACH_Typhoon/ACH_Typhoon_K4386.p3d models/k4386_dshkm/turret/kord.json models/k4386_dshkm/01_dshkm.p3d
cp models/k4386_dshkm/01_dshkm.p3d ../addons/ACH_Typhoon/ACH_Typhoon_K4386_DShKM.p3d
node tools/kord_data.js <models\k4386_dshkm\turret\tex> <addons\ACH_Typhoon\data>      # rvmat + ImageToPAA
node tools/build_modelcfg.js "$PWD" ../addons/ACH_Typhoon/model.cfg
```
Раскраски турели — hiddenSelection `camo_kord`. Превью — `tools/render_preview.py` (`KORD_TURRET`, `KORD_DUMMY`, `KORD_OBJ`). Вариант с Кордом сохранён: `src/models/k4386_kord/01_kord.p3d`, `GUN='KORD'`.

## КамАЗ-53949 «Тайфун-К»

Без оружия и без анимации дверей. Длина 6,37 м, масса 13,7 т; физика и звуки K4386. Экипаж 8: водитель, командир (cargo 0 — действия «Тучи»), 6 десантников по 3 вдоль бортов лицом друг к другу. Скелет `ACH_Typhoon_K53949_skeleton` (`src/models/k53949/model_k53949.cfg`).

**Цепочка** (из `src/`, `B` = blender.exe):
```
$B -b --factory-startup -P blender/k53949_textures.py -- <fbx> <textures> "$PWD/renders/tex" "$PWD/models/k53949/tex"
$B -b --factory-startup -P blender/k53949_floor.py    -- "$PWD/models/k53949/tex"
$B -b --factory-startup -P blender/k53949_lining.py   -- "$PWD/models/k53949/tex"
$B -b --factory-startup -P blender/k53949_wheel.py    -- <textures> "$PWD/models/k53949/tex"
$B -b --factory-startup -P blender/k53949_export.py   -- <fbx> "$PWD/models/k53949/export.json"
node --max-old-space-size=8192 tools/k53949_build.js models/k53949/export.json models/k53949/01_built.p3d
node --max-old-space-size=8192 tools/k53949_interior.js models/k53949/01_built.p3d ../addons/ACH_Typhoon/ACH_Typhoon_K4386.p3d models/k53949/02_interior.p3d
node --max-old-space-size=8192 tools/k53949_lights.js models/k53949/02_interior.p3d models/k53949/03_lights.p3d
node --max-old-space-size=8192 tools/k53949_furnish.js models/k53949/03_lights.p3d reference/props_a3 models/k53949/04_furnish.p3d
node --max-old-space-size=8192 tools/k53949_exterior.js models/k53949/04_furnish.p3d reference/props_ext models/k53949/05_exterior.p3d
cp models/k53949/05_exterior.p3d ../addons/ACH_Typhoon/ACH_Typhoon_K53949.p3d
node tools/k53949_data.js <models\k53949\tex> <addons\ACH_Typhoon\data>      # rvmat + ImageToPAA
node tools/build_modelcfg.js "$PWD" ../addons/ACH_Typhoon/model.cfg
```
Цепочка 01 → 04 воспроизводится побайтно.

| Скрипт | Что делает и что настраивать |
|---|---|
| `k53949_export.py` | FBX → MLOD (перёд −Z, лево +X, земля y = 0); LOD'ы decimate 1 / 0,5 / 0,25 / 0,1 / 0,04; выпуклые оболочки коллизии; теневой объём (`shadow_pieces`); нормали с разрезом 35° |
| `k53949_build.js` | 16 LOD'ов, прокси, Memory, HitPoints (имена из базового конфига), Fire Geometry, масса |
| `k53949_interior.js` | кабина и сиденья из K4386: сдвиг кабины (0; +0,23; +0,77), водитель `DADJ`, ряды десанта `TROOP_OUT`, `rowLift` (сиденья на ступенчатом полу 1,146 / 1,197), коврик `addFloor` |
| `k53949_lights.js` | светящиеся диски фар (`l svetlo` / `p svetlo`) по поверхности фары, кость `cabinlights` |
| `k53949_furnish.js` | обивка, поручни, плафоны, снаряжение (ящик, рация, канистра, огнетушитель), стёкла фар, задние фонари (`reverse_light` от `gear`) |
| `k53949_exterior.js` | антенны, «Туча» 2 × 3 трубы (`smoke1…6`, `*_dir`), шанцевый инструмент, канистры, трос, серьги |

**Материалы и краска:**
- кузов: блеск через `_body_smdi` (G ≈ 0,06, глянец ≈ 0,5), AO запечён в альбедо; DT белая, шасси — нейтральная;
- кабина: свои `data/ACH_Typhoon_K53949_int_*.rvmat` без свечения вместо ванильных `_vp`; корпус торпедо — выделение `camo2` с матовым `_dash.rvmat` на текстурах K4386;
- ванильная геометрия снаряжения ссылается на текстуры a3, в PBO не копируется.

**Тень** (`prefershadowvolume=1`): отдельный объём, не коллизия. Наружные куски на 5 см под обшивкой с наклонным верхом (`top_plane`), торцы порезаны на ячейки (`end_cells`), за внутренними панелями — тонкие призмы. Проверки: `k53949_shadowcheck_interior.js`, `k53949_shadowcheck_skin.js` (салон засвечен ~3,4 %).

**Тени колёс** (2026-12-17, после теста «колёса как будто дополнительно затенены» рядом с K4386): в модели колесо в `Shadow 10000` — глухой цилиндр (диск и боковина у обода внутри объёма, 31 % видимых граней колеса в тени), в `Shadow 11000` — копия res 2 на поверхности шины. Шаг сборки `k53949_wheel_shadow.js` заменяет обе на тело вращения по профилю колеса, утопленное на 2,5 см (832 треугольника на колесо, в тени 0,1–1,3 %). MLOD в `addons` не меняется. В игре не проверено; разбор — `wiki/04_shadows.md`.

**«Туча»:** 6 × 3Д17 — один залп, пополняется перезарядкой; действие «Дымовая завеса» → `fn_smokeSalvo` (снаряды — `fn_smokeShell`).

**Груз ACE:** `ace_cargo_space=12`.

## Урал-63095 «Тайфун-У»

ODOL оригинала → Dep3d 2.0 → `src/models/ural63095/mlod/` (оригиналы — в `orig/`). Скрипт `tools/u63095_build.js <распакованный ural63095.pbo>` переписывает пути (`mapUral` в `paths.js`) и кладёт модель, data и картинки в аддон; model.cfg — `src/models/ural63095/model_u63095.cfg`, скелет `ACH_Typhoon_U63095_skeleton`.

- Не взято: `mg_*`, `stringtable.xml`, `driver.rtm` и класс `CfgMovesMaleSdr >> Driver` (оригинал глобально подменял ванильное состояние).
- Зеркала переведены с материала чужого мода на `a3\data_f\mirror.rvmat`.
- `Turrets` без базового класса, только два пассажирских места в кабине.
- Урон приведён к K-53949 (`armor=250`, `armorStructural=5`, `HitHull minimalHit 0.2`): с авторскими значениями держал несколько РПГ из-за ACE vehicle damage. Расчётная оценка, в игре не измерялась. Радиусы точек колёс и стёкол — свои.

## Проверить в игре

Последние правки (свет и раскраски, поза ДШКМ v10–v13, K-53949 v17–v18, урон Урала, шаги `fix_geometry`, гладкие поручни K-53949 2026-12-04) **в игре не подтверждены**. PBO установлен без подписи.

- **Общее:** ПКП по кабине и корпусу не пробивает; сколько ПГ-7ВЛ / РПГ-26 нужно Уралу и K-53949 (должно совпадать); раскраски в Garage; RPT без новых ошибок.
- **K4386:** стрельба в нижнюю переднюю часть под решёткой.
- **2С41:** прицел наводчика чистый на всём подъёме 0…85° (нет полосы); край ствола слева в кадре.
- **ДШКМ:** ноги на площадке при повороте; стрелок не задевает кольцо и крышку; вспышка, обзор через раму; по стрелку можно попасть.
- **K-53949:** поворот колёс и подвеска; езда на 13,7 т; посадка экипажа, руки водителя на руле; руль и стрелки; щели между торпедо и стеклом; фары, задний ход, выхлоп; «Туча»; тени на крыше и бортах; яркость кузова и колёс рядом с K4386 (после шага теней колёс 2026-12-17: диск и боковина не темнее, чем у K4386; тень колеса на земле на месте; колёса не мигают на ходу и при повороте).
- **Урал:** тени спереди при низком солнце; нет невидимой преграды над капотом, управление без изменений; водитель в своей позе.
