# ACH_Stryker

Семейство Stryker для Arma 3: изменённые RHS Stryker. **Вся серия — один аддон** `ACH_Stryker.pbo`, префикс `ACH_Stryker` (решение 2026-12-05). Требует RHS USAF.

## Семейный аддон

| Машина | Классы | Документы и исходники |
|---|---|---|
| M1128 MGS (M2) | `ACH_Stryker_M1128_M2_wd`, `_od`, `_d` | эта папка: `PLAN.md`, `HANDOFF.md`, `src` |
| M1129, 120-мм миномёт | `ACH_Stryker_M1129_wd`, `_od`, `_d` | `m1129/` |

| Что | Где |
|---|---|
| Аддон | `addons/ACH_Stryker/`: `config.cpp` (общий, правится руками), две модели, `data`, `anim`, `ui`, `functions` |
| `model.cfg` | генерируется: фрагменты `src/models/model.cfg` и `m1129/src/models/model.cfg` → `node src/tools/merge_modelcfg.js` |
| Сборка | из `ACH_RHS_Extended`: `node _kit/vkit.js build ACH_Stryker [--install]` |
| Свои позы | один блок в `CfgMovesMaleSdr >> States`, первым — якорь `ACH_Stryker_Anchor`; порядок не менять |
| Проверка геометрии против образца BA (после правки башни или салона M1128) | `node src/tools/ba_vertex_check.js` |

Новая машина семейства: своя подпапка, свои фрагмент `model.cfg` (строка в `merge_modelcfg.js`), блок в общем `config.cpp`, эталон в `vehicle.json`.

## M1128 MGS

Модифицированный RHS Stryker со своей башней. Broken Arrow — только образец внешнего вида.

**План работ — `PLAN.md`.** Находки и грабли — `../wiki-src.md`.

Отчёты этапов 1–6, на которые ссылается «Состояние» (`HULL.md`, `TURRET.md`, `TEXTURES.md`, `INTERIOR.md`, `MODEL.md`), — в [`../../_archive_RHS_docs/ACH_Stryker/`](../../_archive_RHS_docs/ACH_Stryker/).

## Решения пользователя (2026-11-30)

**Новое направление** (заменяет полный перенос из Broken Arrow):

| Вопрос | Решение |
|---|---|
| Основа | модели RHS, их модифицируем |
| Broken Arrow | только образец: в PBO нет ни граней, ни текстур игры, запекания с её мешей тоже нет |
| Что первым | M1128 MGS |
| Геометрия | этапами до уровня RHS, после каждого этапа рендеры и «ок» |
| Текстуры | атласы RHS + свой атлас; окраски в одном PSD |
| Первая версия | башня + M2, окраски RHS (WD, D, OD). Mk19, решётки, Trophy и свои камуфляжи — позже |
| Компоновка | прежняя: 3 места, боеукладка вместо скамей, командир в люке сам стреляет из пулемёта (с 12-02 может забраться внутрь), пост наводчика с монитором; дымы у наводчика |
| Прежний PBO | удалить полностью |
| Права RHS | разрешение пользователя распространяется на изменённые модели в паке, идущем в Workshop |
| Установка | `ACH 141 Pack\addons` без подписи |

**Остаётся в силе из прежних решений:** упрощённый боекомплект без разделения по автомату заряжания; физика, живучесть, водитель и прицелы от RHS; моды Lurker1011 (M1296, M-SHORAD, CROWS-J) не менять.

## Состояние

- **2026-11-30, прежний порт:** был собран с корпусом и башней из Broken Arrow, один тест в игре.
- **2026-11-30, отмена:** удалены `ACH_Stryker.pbo` из `ACH 141 Pack`, оба P3D, папки `data` и `ui`. Остались `config.cpp`, `model.cfg`, скрипты, образец (`src/source`) и рендеры.
- **2026-11-30, этап 0:** замеры и чертёжные листы (`MEASURE.md`, `src/renders/stage0/`) приняты. Решения: антенну DUKE убрать, задние крышные люки опустить вместе с крышей.
- **2026-12-01, этап 1:** корпус переделан (`HULL.md`, `src/renders/stage1/`), принят. Диффузор выхлопа RHS (`Hide_ExDiff`) — скрыть по умолчанию.
- **2026-12-01, этап 2:** своя башня, крупные формы (`TURRET.md`, `src/renders/stage2/`), принят. Решение: пулемёт командира поворачивается только на 150° вправо и 9° влево.
- **2026-12-01, этап 3:** детали башни и M2 из RHS (`TURRET.md`, `src/renders/stage3/`), принят.
- **2026-12-01, этап 4:** развёртка, текстуры WD / D / OD, PSD (`TEXTURES.md`, `src/renders/stage4/`), принят. Дальше — этап 5 (салон). Чтобы продолжить в новом чате — `HANDOFF.md`.
- **2026-12-01, этап 5:** салон (`INTERIOR.md`, `src/renders/stage5/`), принят. Решение: пулемёт командира сдвинуть вперёд на 14 см.
- **2026-12-01, этап 6:** модель и `model.cfg` (`MODEL.md`, `src/renders/stage6/`), принят.
- **2026-12-01, этап 7:** конфиг и сборка (`BUILD.md`), установлено без подписи в `ACH 141 Pack`. **В игре не проверено.** Классы `ACH_Stryker_M1128_M2_wd`, `_od`, `_d`.
- **2026-12-02…04, этап 8:** тесты в игре; командир забирается внутрь, дымы у наводчика, исправлены тёмные окна водителя (порядок граней), BFT, поза рук и откат. v1 принята пользователем в игре.
- **2026-12-04, окончательная v1:** своя поза наводчика и веер дымовых труб (рендеры приняты), PBO установлен; эти две доработки в игре ещё не проверены (`HANDOFF.md`). Дальше — v2 (Mk19).

## Конфиг

Основа — `rhsusf_stryker_m1126_base`; классы, оружие, пределы и список проверок в игре — `BUILD.md`.

## Образец из Broken Arrow

Уже выгружен в `src/source`. Повторная выгрузка (`<tmp>` — временная папка, бандл 5,5 ГБ в проект не класть):

```
python -m venv <tmp>/ba_venv
<tmp>/ba_venv/Scripts/pip install --only-binary=:all: UnityPy numpy
PY=<tmp>/ba_venv/Scripts/python
$PY src/tools/ba_unpack.py "G:/SteamLibrary/steamapps/common/broken_arrow/BrokenArrow_Data/StreamingAssets/aa/PC/units_assets_all_<хэш>.bundle" <tmp>/cab
$PY src/tools/ba_export.py <tmp>/cab src/source
$PY src/tools/ba_vt.py "G:/SteamLibrary/steamapps/common/broken_arrow/BrokenArrow_Data/StreamingAssets" src/source
```

| Файл | Содержимое |
|---|---|
| `obj/hull.obj` | корпус: `Chassis`, `BaseArmor`, `Armor` (решётки), `Armor_Trophy`, каждый в 3 LOD |
| `obj/turret_m2.obj`, `turret_mk19.obj` | башня, M240, M2 или Mk19 |
| `obj/*.json` | дерево узлов с мировыми позициями, габариты мешей |
| `textures/` | PNG; нормали — обычные RGB, зелёный вверх; `materials.json` |

Объект OBJ называется `<префаб>|<лод>|<меш>|<кость>`. Колёса `L001…L004`, `R001…R004`, башня `turret_0`, люк командира `turret_0_0`, пулемёт `weapon_0`, орудие `weapon_0_1`, откат `recoil_0_0`.

## Модель RHS

```
hemtt utils pbo unpack -r "<Arma 3>/!Workshop/@RHSUSAF/addons/rhsusf_stryker.pbo" <tmp>/pbo_stryker
T:/Arma3/Разбинаривание/Dep3d.exe <tmp>/pbo_stryker -o <tmp>/mlod --rvmat
```

Конфиг машин — в `rhsusf_c_stryker.pbo`.
