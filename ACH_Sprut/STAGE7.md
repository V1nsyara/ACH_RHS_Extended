# Этап 7: конфиг и сборка (2026-12-06; PBO установлен в пак без подписи, в игре не проверено)

Классы, оружие командира, оптика, дымы, текстуры, зоны урона и ACE лежат в `addons/ACH_Sprut/config.cpp`. Модель в `addons`, `model.cfg` (классы анимаций), развёртка, текстуры и `data\` **не менялись**; новых состояний `CfgMoves` нет; `stage4_run.sh` и `stage6_run.sh` не запускались. Добавлено: `config.cpp`, `src/tools/stage7_check.js`, поле `install` в `vehicle.json`.

## Решения пользователя (2026-12-06)

| Вопрос | Решение |
|---|---|
| Основа ПКТМ | `rhs_weap_pktm`; свой класс `ACH_Sprut_weap_PKTM` со своими `GunParticles` |
| Боекомплект модуля | 250 в оружии + 1 запасная 250 (`rhs_mag_762x54mm_250`) |
| Камера оптики командира | панорама `ach_pano_view` во всех режимах (точка `ach_mod_view` в конфиге не используется) |
| `minOutTurn` командира | −75 (вместо −90) |
| Имена | классы `ACH_Sprut_SDM_VDV`, `ACH_Sprut_SDM_Armored_VDV`; «Спрут-СДМ» / «Спрут-СДМ (навесная броня)» |
| Картинки | временные от RHS «Спрут-СД» (`picture`, `Icon`, `editorPreview` наследуются); настоящие — отдельным шагом после «ок» по стандарту иконок |
| Флажок брони в гараже | «Скрыть навесную броню» (галка = фаза 1 = спрятано) |

## Что в конфиге

| Раздел | Что сделано |
|---|---|
| `CfgPatches` | `ACH_Sprut`; `requiredAddons`: `rhs_c_sprut`, `rhs_sprut`, `rhs_bmd_34` (PBO БМД), `rhs_optics`, `rhs_heavyweapons`, `rhs_c_heavyweapons`, `rhs_weapons`, `rhs_c_weapons` |
| Наследование | `ACH_Sprut_SDM_Base` (scope 0) ← `rhs_sprut_vdv` ← `rhs_a3spruttank_base` ← `Tank_F`; цепочка объявлена как в начале `config.cpp` RHS (только заглушки нужных классов). Классы в редакторе — фракция, экипаж, подкатегория, звуки, физика, колёса, двигатель, `EventHandlers`, `UserActions`, `Reflectors`, `Exhausts`, атрибуты Eden — **наследуются от донора без изменений** |
| Модель | `\ACH_Sprut\ACH_Sprut_SDM.p3d`, скелет донора + 5 новых костей (`model.cfg` этапа 6) |
| Текстуры | `hiddenSelections`: `camo1`, `camo2`, `camo3`, `n1`, `n2`, `n3`, `i1` (порядок донора: скрипты RHS ставят номера и значок по индексам 3–6) и **последним `camo_ach`**. Текстуры: `camo1` — `sprut_hull_co`, `camo2` — `ach_sprut_turret_co`, `camo3` — `rhs_bmd4m_w_co` (иначе на катках текстура катка «Спрута»), `n1` — `no_ca`, `camo_ach` — `ach_sprut_co`. `textureSources` — только `standard` (три текстуры), `#1`–`#5` донора не переносились |
| `Damage` | тройки: корпус, башня RHS, гусеница, **катки БМД-4М** (`rhs_bmd4m_w`, `rhs_dam_…`, `rhs_destr_…`), `ach_sprut*`, `ach_sprut_glass*`, ваниль `default` |
| `AnimationSources` | к донорским добавлены `ach_armor_hide` и `ach_armor_turret_hide` (`source = "user"`, `animPeriod 0,001`, одноимённые с `model.cfg`, у обоих `displayName` для гаража). `СДМ`: `initPhase 1` (броня спрятана), `с бронёй`: 0 |
| Оружие | `ACH_Sprut_weap_PKTM` ← `rhs_weap_pktm`: темп 0,075 с, разброс 0,00125, режимы manual + ИИ как у PKT. `GunParticles`: `MachineGunCloud` на `usti hlavne3` → `konec hlavne3`, `MachineGunCartridge2` на `ach_mod_eject_pos` → `ach_mod_eject_dir` |
| Командир (`CommanderOptics`, наследует донорскую) | `weapons` = ПКТМ, `magazines` = 2 × `rhs_mag_762x54mm_250`; `memoryPointGun` / `gunBeg` / `gunEnd` — `usti` / `konec hlavne3`; `memoryPointGunnerOptics` = `ach_pano_view`; `selectionFireAnim = ""` (у модуля нет выделения вспышки); `minOutTurn = −75`. Донорские `body` / `gun` (`obsTurret` / `obsGun`), `animationSourceBody` / `Gun`, `memoryPointGunnerOutOptics` (`commanderview`), пределы, позы, люк, `HitTurretCom` / `HitGunCom` — как были |
| Оптика командира (`OpticsIn`) | `DayWide` (0,7, `rhs_1k13_3s_1x`), `DayNarrow` (0,14, `rhs_1k13_3s_5x`) — как у донора; `TIWide` (0,2333) и `TINarrow` (0,0583) — как у RHS БМД-2М: `visionMode` Normal + TI, `thermalMode` 0 / 1 (белый / чёрный), `rhs_thermalscreen_empty`. Тепловая текстура машины идёт через `StageTI` rvmat |
| Зоны урона | турель командира: `HitPano` (`name = "ach_pano"`), `HitModule` (`name = "ach_module"`, `isGun = 1`); `armor 0,5`, `minimalHit 0,1`, `radius 0,12`, `visual = "-"` |
| ACE | `ace_repair_hitpointGroups`: `HitHull` ← `#light_l`, `#light_fg125` (у танка корпус — `HitHull`, не `HitBody`); `HitTurretCom` ← `HitPano`, `HitModule` |
| Дымы | магазин `rhs_mag_3d17_6` донора (**6**) на оружии `rhs_weap_902a` — уже по числу труб; точки `smoke1`–`6` / `_dir` на новых мортирках, колпачки скрывает штатный `smokecap_revolving_source` (`smokecap_N_hide`) |
| Живучесть | **не менялась**: `armor 200`, `armorStructural 500`, `HitHull.minimalHit 0,54`, `crewVulnerable 0` — как у донора (см. ниже) |

## Как проверено

| Проверка | Результат |
|---|---|
| CfgConvert (`-bin`) на `config.cpp` | без ошибок |
| `node src/tools/stage7_check.js <rhs_c_sprut.cpp> <rhs_c_heavyweapons.cpp>` (дерево «донор + наш конфиг», наследование развёрнуто) | проблем нет: обе машины — потомки `rhs_sprut_vdv`; донорские `AnimationSources` (14), `UserActions`, `EventHandlers`, `Reflectors`, `Exhausts`, 18 колёс, `HitPoints` — на месте; у командира `weapons` = ПКТМ, `OpticsIn` = 4 режима, 4 зоны урона |
| Источники `model.cfg` против конфига | все объявлены: `autoloader`, `elev`, `elev_bank`, `lead`, `offset`, `recoil_source`, `reload_source`, `reload_magazine_source`, `muzzle_rot_cannon`, `smokecap_revolving_source`, `hatchC/G/D` — в `AnimationSources`; `user`-анимации — одноимённые классы; `obsturret` / `obsgun` дают `animationSourceBody` / `Gun` командира (классы анимаций `body` / `gun` = `obsTurret` / `obsGun` есть в `model.cfg`) |
| Имена конфиг ↔ модель | точки Memory (`usti` / `konec hlavne3`, `ach_mod_eject_pos/dir`, `ach_pano_view`, `commanderview`, `smoke1–6(_dir)`, `ejector_pos/dir`, `usti` / `konec hlavne2`, фары), выделения HitPoints (`ach_pano`, `ach_module`, `vez`, `zbran`…), `camo_ach` и остальные `hiddenSelections`, `smokecap1–6` — найдены |
| `isKindOf "rhs_sprut_vdv"` | истина у обоих классов: проверка в `rhs_sprut_init.sqf` пройдёт, ветка «первый выстрел не заряжен» выполнится |
| `vkit check ACH_Sprut` | ошибок 0; предупреждения те же донорские (прокси без пути, две точки Memory в неродственных костях) |

## Сборка и установка

- `vkit build ACH_Sprut`: проверки — ошибок 0 (предупреждения донорские); Binarize — код 0, `model.cfg, line N` нет, ODOL сделан; PBO **32,5 МБ, 16 записей**, «не попало в PBO: 0»; предупреждения прежние (`Stage 1 has no texture` по одному на видимый LOD, 20 × `very small normal`, вершины `gunnerview` и `damagevez` в двух костях — донорские).
- **Найдено в логе Binarize (в STAGE6 не отмечалось):** 48 строк `Opposite edge … shadow geometry is not closed` — открытые рёбра **по индексам вершин** в `Shadow 10000`, только в **своих** телах (носовые клетки корпуса слева и справа, два места у панорамы и антенны); у донора и в модели этапа 1 их 0. Соседние тела держат вершины в 2–6 мм друг от друга, но не общими; `vkit check` сваривает по положению и их не видит.
- **Исправление (решение пользователя: «сварить шагом сборки»):** `src/tools/stage7_shadow_weld.js`, шаг `steps` в `vehicle.json` — правит только копию модели в песочнице (концы открытых рёбер сводятся в одну вершину в допуске 6 мм; 60 точек сварено, 72 вырожденные грани и 60 осиротевших точек убраны, `Shadow 10000`: 5972 → 5900 граней). **MLOD в `addons` не менялся.** После пересборки в логе Binarize 0 строк `Opposite edge`. Вид теней в игре не проверялся.
- **Установка:** пользователь подтвердил установку («ставить сейчас»); поставлена пересобранная версия со сваркой, а не первая сборка (оба варианта выбраны в одном ответе — если нужна именно несваренная, скажите). Файл `T:\Arma3\Готовая сборка для AB\ACH 141 Pack\addons\ACH_Sprut.pbo` (34 115 603 байт, префикс `ACH_Sprut`), **без подписи**, `.bisign` нет; старого PBO не было, ничего не перезаписано, остальные файлы пака не тронуты; побайтно сверен с `C:\Temp\vkit\ACH_Sprut\pbo\ACH_Sprut.pbo`. Подпись ставит пользователь.

## Первый тест в игре (2026-12-07): ошибка скелета

- **RPT:** `Embedded skeleton rhs_sprut_skeleton in ach_sprut..ach_sprut_sdm.p3d has different [ bones count ] in different p3d files. Skeleton/model rhsafrf..rhs_sprut..rhs_sprut.p3d will probably not work correctly` (одна строка, других ошибок про Sprut / конфиг в этом RPT нет).
- **Причина:** `model.cfg` этапа 1/6 оставил имя скелета донора `rhs_sprut_skeleton`, но с 5 новыми костями; оригинальная `rhs_sprut.p3d` (любой RHS «Спрут» в сцене) несёт скелет с тем же именем и другим числом костей — игра предупреждает, что **оба** модели могут работать неверно (анимации RHS «Спрута» тоже).
- **Исправление:** скелет переименован в `ACH_Sprut_Skeleton` (`CfgSkeletons` и `skeletonName` в `addons/ACH_Sprut/model.cfg`; классы анимаций и кости не менялись). В новом ODOL имя есть, `rhs_sprut_skeleton` — нет; пересборка без ошибок. Первая попытка установки не прошла (пак занят запущенной игрой), **после закрытия игры установлено** (34 115 603 байт, побайтно сверено с `C:\Temp\vkit\ACH_Sprut\pbo\ACH_Sprut.pbo` , без подписи).
- `stage6_run.sh` / `modelcfg.js` берут имя скелета из Dep3d донора: **после перезапуска этапа 6 вернуть `ACH_Sprut_Skeleton`**.

## Первый тест в игре, продолжение (2026-12-07): пулемёт и решётки

Жалобы пользователя (скриншот из панорамы): **пулемёт командира бьёт не в зону прицела** (трассеры уходят вверх от горизонта на ≈ 10°, у ствола пушки `initElev = 10`), **решётки не сдерживают РПГ, как ДЗ**. Исправления собраны и установлены (34 117 612 байт, без подписи), **в игре не проверены**:

| Что | Что сделано | Почему |
|---|---|---|
| ПКТМ | у `ACH_Sprut_weap_PKTM` заданы `muzzlePos = "usti hlavne3"`, `muzzleEnd = "konec hlavne3"` (у турели `gunBeg` / `gunEnd` уже были) | **предположение**: оружие брало точки дула по умолчанию (`usti` / `konec hlavne` главной пушки) — совпадает с ≈ 10° вверх; прямой проверки нет. Если после этого пули всё равно уходят — нужны данные (дальность, куда ложатся, `weaponDirection` и `getCameraViewDirection` в консоли) |
| Решётки | `CfgArmorSimulations >> ACH_Sprut_Slat` (по образцу `RHS_Composite_*` из rhs_main: HEAT струя ×0,3 как у `RHS_SLAT`, тандем ×0,6, остальное без изменений); два хитпоинта `HitSlat_Hull` (`armorComponent = "ach_armor"`) и `HitSlat_Turret` (`"ach_armor_turret"`): `armor 999`, `passThrough 0`, `minimalHit 1` — не расходуются; имена `hitslat_*` ACE при ремонте пропускает | у RHS решётки и ДЗ Т-72 — это хитпоинты с `armorComponent` (именованное выделение Fire Geometry) и `simulation`; без них плиты 7 мм РПГ просто прошивает. Выделения `ach_armor` и `ach_armor_turret` в Fire Geometry модели есть, модель не менялась |

- Параллакс остаётся: ось ПКТМ левее камеры панорамы примерно на 1,4 м (при 100 м ≈ 0,8°). Варианты, если мешает: камера модуля (`ach_mod_view`, нужен сдвиг точки) или смещение камеры; только с согласия.
- `name` у `HitSlat_*` (`ach_slat_*_hit`) в HitPoints LOD нет — `vkit check` предупреждает; у RHS композитных зон такие же «пустые» имена (не проверено, как поведёт себя движок). Одна зона на весь корпус и одна на башню: сила ослабления не зависит от места попадания.
- Если нужно сильнее «как ДЗ»: взять `RHS_ERA_K1` (HEAT ×0,1; расходуется) или поставить в `ACH_Sprut_Slat` меньший множитель.

## Сверка со справочником BIKI (2026-12-09): камера панорамы не наклонялась

- **Найдено:** точка `ach_pano_view` (`memoryPointGunnerOptics`) лежала только в кости `ach_pano_turret`, которая поворачивается по `obsturret`, но не наклоняется. У донора `commanderview` и у образца BI `Test_Tank_01` точка прицела — в кости, которую наклоняет `obsGun`. Вероятная причина жалобы «ПКТМ бьёт выше прицела»: пулемёт поднимается, вид остаётся горизонтальным. Образец BI задаёт пулемёт командира так же, как мы, и без `muzzlePos`, поэтому прежнее предположение про точки дула слабое (`muzzlePos` / `muzzleEnd` оставлены, они ничему не мешают).
- **Исправление (согласие пользователя 2026-12-09):** `src/tools/stage8_pano_elev.js` правит Memory в `addons/ACH_Sprut/ACH_Sprut_SDM.p3d`: новая кость `ach_pano_gun` (родитель `ach_pano_turret`) только с `ach_pano_view`; ось `ach_pano_gun_axis` — новая точка там же, в `ach_pano_turret`; `ach_mod_view` (не используется) перенесена из `ach_mod_turret` в `ach_mod_gun`. В `model.cfg`: кость в `ACH_Sprut_Skeleton`, анимация `ach_pano_gun_elevate` (`rotationX`, `obsgun`, те же значения, что у `ach_mod_gun_elevate`). Видимые LOD не менялись, головка панорамы не качается.
- **Копии до правки:** `_backup_stage7/` (модель, `model.cfg`, `config.cpp`). **После перезапуска этапа 6** снова запустить `node src/tools/stage8_pano_elev.js addons/ACH_Sprut/ACH_Sprut_SDM.p3d` и вернуть в `model.cfg` кость и анимацию (и имя скелета, см. выше).
- **Сборка:** `vkit check` — ошибок 0, предупреждения прежние; Binarize — код 0, строк `model.cfg, line` и `Opposite edge` нет; в ODOL есть `ach_pano_gun`, `ach_pano_gun_axis`, `ach_pano_gun_elevate`. PBO 32,5 МБ **установлен в пак без подписи**, в игре не проверено.
- **Проверить в игре:** командир в панораме поднимает и опускает ПКТМ — вид наклоняется вместе с ним, трассеры идут в перекрестие (с поправкой на параллакс ≈ 1,4 м влево); пределы −5…+60°.
- **Решётки: 4 зоны, дальность ПКТМ (2026-12-09, решение пользователя «пункт 3; решётки — 4 зоны», затем «башню тоже раздели на левую и правую» — итого 5 зон):**
  - `src/tools/stage8_slat_zones.js` (повторный запуск ничего не меняет): Fire Geometry — выделения `ach_slat_front` (11 тел: носовые клетки, лобовые листы), `ach_slat_left` / `ach_slat_right` (по 16: бортовые лист, секции решёток, кормовая пластина борта), `ach_slat_turret_left` / `ach_slat_turret_right` (по 7); HitPoints — по точке в центре каждого тела, в выделении зоны и в кости `ach_armor` / `ach_armor_turret`. Делёж: центр тела z < −3,0 — нос, иначе по знаку x. Башня — по знаку x. Кормы нет.
  - `config.cpp`: `HitSlat_Front` / `_Left` / `_Right` / `_TurretLeft` / `_TurretRight` вместо `HitSlat_Hull` / `_Turret`, числа как у решёток RHS Т-72 (`armor −60`, `minimalHit −0,5`, `explosionShielding 0,07`, `radius 0,16`), `simulation` прежняя; `ace_vehicle_damage_slatHitpoints[]` — все пять. С ACE Vehicle Damage (по коду ACE 3.21.4): кумулятивная граната ломает зону, машина цела; следующая в ту же зону проходит; тандем и бронебойный ломают и проходят.
  - Командир: `turretInfoType = "RscWeaponRangeZeroing"`, `discreteDistance[]` 100–1500 через 100, начальная 300 м (как в образце BI `Test_Tank_01`).
  - Копии до этой правки — `_backup_stage8_pano/`. После перезапуска этапа 6: `stage8_pano_elev.js`, затем `stage8_slat_zones.js`.
  - Сборка: `vkit check` ошибок 0, предупреждение про имена зон ушло; Binarize код 0; `stage7_check.js` — проблем нет. PBO установлен без подписи, **в игре не проверено**.
  - Проверить в игре: РПГ в каждую зону с ACE и без (с ACE: второй выстрел в ту же зону проходит, в соседнюю — нет); `getAllHitPointsDamage` — пять `hitslat_*`; PgUp / PgDn у командира, 300 м на старте.
  - Скрипт на модели с зонами ничего не делает: чтобы поменять делёж, вернуть модель из `_backup_stage8_pano/` и запустить снова.
- **Осталось:** 5 907 точек в Fire Geometry (по справочнику меньше 3 500, у донора 3 339) — оставлено, последствия по BIKI не описаны.

## Что решено без согласования (можно изменить)

- **Живучесть не менялась.** Правило вики про `armor × armorStructural` и `minimalHit` — для лёгких колёсных машин («Тайфун», K-53949): у ACE для класса `Car` есть ×1,5 к `ammoEffectiveness`, у танка (`Tank`) его нет; у донора уже 200 × 500 и `minimalHit` 0,54. Подгонять под K-53949 (250 × 5) значило бы вывести сильно слабее исходного «Спрута». Если нужно «хрупче» — назовите числа.
- `HitPano` / `HitModule` без собственного `visual` (иначе одни и те же грани, уже стоящие в `zbytek`, подчинялись бы двум зонам); `HitModule` с `isGun = 1` (повреждение ухудшает наведение ПКТМ), `HitPano` — просто зона. На работу панорамы не влияют.
- Два флажка в гараже («корпус» и «башня»), а не один: связать их одной галкой без правки `model.cfg` не удалось, `forceAnimate` надёжно проверить нельзя.
- `selectionFireAnim = ""`: у ПКТМ нет вспышки, выделения `zasleh3` в модели нет (у донора оно тоже указано зря).
- Модуль из конфига по знаку и ограничению возвышения — донорские −5…+60° (`minElev` / `maxElev` командира); этап 5 проверял −10…+60° без пересечений.
- Камера оптики **одна на башню**, поэтому `ach_mod_view` не используется; прицельная линия панорамы параллельна оси ПКТМ, ось модуля левее камеры примерно на 1,4 м — **сдвиг попаданий от линии прицеливания на любой дальности** (для 0,5–1 км заметно меньше градуса). Если мешает — вариант «камера модуля» (нужен сдвиг `ach_mod_view` от вилки: сейчас 16 мм, только с согласия).

## Проверить в игре

1. RPT: нет `Cannot find base class`, `No entry …States/…`, ошибок `RHS_fnc_sprut_init`; в Eden две машины (РФ ВДВ, танки RHS); «Спрут-СД» RHS работает как раньше (мы его не меняли).
2. Первый выстрел главного орудия: на машине с игроком-наводчиком пушка стоит незаряженной, автомат заряжает (`rhs_sprut_init.sqf`, порядок `weapons vehicle`: PKTM командира добавлен в список оружия — если `(weapons _vehicle) select 0` вдруг окажется не пушкой, досылки не будет; запасной путь — свой init).
3. Текстуры: корпус и башня (`camo2` = `ach_sprut_turret_co`), броня (`camo_ach`), катки БМД-4М; номера и значок RHS (`n1`–`n3`, `i1`) по Eden-атрибутам; повреждённый вид.
4. Гараж: два флажка «Скрыть навесную броню»; класс «с бронёй» стартует с бронёй, «СДМ» — без; скрываются ли при этом компоненты геометрий (ширина 3,98 м → донорская), проезд.
5. Командир: ПКТМ стреляет (дым у дула, гильзы влево), знак возвышения `obsgun` и поворота `obsturret` (панорама и модуль вращаются вместе с горбом RHS), пределы −5…+60°, 4 режима оптики (день, день ×5, ТВ, ТВ ×4 с белым / чёрным), камера панорамы (головка 12 см от стенки), параллакс ПКТМ, 250 + 250, перезарядка, звук.
6. Командир высунут: поза донора, пределы тела −75…+90, бедро у основания антенны.
7. Дымы: 6 труб, колпачки открываются по очереди, гранаты уходят из точек `smoke1–6`.
8. Повреждения: зоны `ach_pano` / `ach_module`; ACE: фары как дочерние `HitHull`, полный ремонт (диагностика: `getAllHitPointsDamage` + `ace_repair_fnc_getSelectionsToIgnore` на `cursorObject`; в RPT нет `Invalid hitpoint … in hitpointGroups`).
9. Все пункты «Не проверено» из `STAGE6.md` (знаки `rotationX/Y`, скрытие брони и компонентов, антенна, тени, ширина, физика).

## Команды

```
node src/tools/stage7_check.js <rhs_c_sprut.cpp> <rhs_c_heavyweapons.cpp>   # derap: CfgConvert -txt -dst out.cpp config.bin из PBO RHS
node _kit/vkit.js check ACH_Sprut
node _kit/vkit.js build ACH_Sprut [--install]
```

## Этап 9: решётки секциями и гусеница (2026-12-09; установлено без подписи, в игре не проверено)

Отзыв после теста: решётка держит взрыв; сделать секциями, как ДЗ на Bradley RHS; выбитая секция должна выглядеть уничтоженной; траки выглядят ржавыми.

| Что | Как |
|---|---|
| Секции | 25 вместо 5 зон: борта по 7 + клин у носа (`l1`–`l7`, `lf`, `r1`–`r7`, `rf`), нос `nl` / `nc` / `nr` (брусья разрезаны у стоек x = ±0,355), башня `tla` / `tlb` / `tlc` и `tra` / `trb` / `trc` (полка спереди, скула, бок) |
| Сплошные листы | в секции не входят: обычные плиты Fire Geometry без зоны |
| Устройство | как у RHS `era_N`: кость `ach_sl_<id>` (брусья, тень, плиты Fire Geometry, точки HitPoints) прячется при уроне зоны ≥ 0,9; кость `ach_sl_<id>_d` (разорванные и погнутые брусья) появляется. Обе — дети `ach_armor` / `ach_armor_turret`, флажки брони действуют |
| Вид выбитой секции | res 1 / 2: дыра у случайной точки, обрывки загнуты и провисают, часть оторвана; res 4 / 8 и тени: две полосы по краям. Краска `ach_sprut_burnt_co` + матовый `ach_sprut_burnt.rvmat`. Рендер: `src/renders/stage9/01_sections.jpg` |
| Конфиг | `HitSlat_L1`…`HitSlat_TRC` (числа прежние, решётки Т-72), все в `ace_vehicle_damage_slatHitpoints`; 25 источников `ach_sl_<id>_source` (`source = "Hit"`) |
| Гусеница | своя `ach_sprut_track_co` (донорская без коричневого оттенка), материал и нормали донора; в `vehicle.json` — alias для порядка граней. Катки БМД-4М не менялись (у них своя ржавчина RHS) |

Проверено: `vkit check` ошибок 0; Binarize без замечаний по новым костям; в ODOL кости и анимации на месте; `stage7_check.js` — проблем нет. Копии до правки и прежний установленный PBO — `_backup_stage9/`.

**Проверить в игре:** РПГ в разные секции — меняется только та, куда попали (с ACE и без); второй выстрел в то же место проходит; не ломаются ли секции от пулемётного огня и осколков; полное восстановление возвращает решётки; траки.

После перезапуска этапа 6: `stage8_pano_elev.js`, затем `node src/tools/stage9_slat_sections.js addons/ACH_Sprut/ACH_Sprut_SDM.p3d addons/ACH_Sprut/model.cfg` (`stage8_slat_zones.js` больше не нужен). Текстуры: `src/tools/stage9_textures.py`; рендер: `stage9_dump.js` + `src/blender/stage9_render.py`.
