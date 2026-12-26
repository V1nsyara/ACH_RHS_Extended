# ACH_Sprut: передача (2026-12-06)

**2026-12-26, этап 12:** на верхнем лобовом листе три секции ДЗ (`gl` / `gc` / `gr`), всего 28. Установлено с подписью v1nsyara, в игре не проверено; прежнее — `_backup_stage12/`. Подробности — конец `STAGE7.md`.

**2026-12-18, этап 11а:** тест — ДЗ срабатывает, но РПГ в кормовые секции поджигал машину: струя после ДЗ ×0,1 доходила до борта, а сферы точек `motor` донора выходят за борт слева. HEAT у `ACH_Sprut_ERA` ×0,1 → ×0,03. Установлено без подписи, в игре не проверено; прежний PBO — `_backup_stage11/`. Подробности — конец `STAGE7.md`.

**2026-12-18, этап 11:** решётки заменены на механику ДЗ как у Bradley RHS и kgn25 (`ACH_Sprut_ERA`, `era_<id>_hitpoint`, эффекты взрыва в точках `fx_<id>`, `ace_vehicle_damage_eraHitpoints`); вид решёток не менялся. Установлено без подписи, в игре не проверено. Подробности — конец `STAGE7.md`.

**2026-12-17, этап 10:** после теста — катки без ржавчины (`ach_sprut_wheel_co`), камера командира на дульном срезе ПКТМ, решётки гасят кумулятивную струю ×0,05 (РПГ в секцию выбивал башню). Установлено без подписи, в игре не проверено. Подробности — конец `STAGE7.md`.

**2026-12-09, этап 9:** решётки — 25 секций с «уничтоженным» видом (как ДЗ RHS), гусеница без ржавого оттенка. Установлено без подписи, в игре не проверено. Подробности — конец `STAGE7.md`; 5 зон из `stage8_slat_zones.js` заменены.

**2026-12-09:** сверка со справочником BIKI — камера панорамы не наклонялась за ПКТМ (точка `ach_pano_view` не в поднимаемой кости). Исправлено: `src/tools/stage8_pano_elev.js` + `model.cfg` (`ach_pano_gun`), PBO установлен без подписи, в игре не проверено; копии до правки — `_backup_stage7/`. Там же решётки на 5 зон с ACE (нос, борта, башня слева и справа) (`stage8_slat_zones.js`) и дальность ПКТМ — собрано и установлено, в игре не проверено. Подробности — в конце `STAGE7.md`, раздел «Сверка со справочником BIKI».

**Этап 7 (конфиг и сборка) сделан 2026-12-06, ждёт «ок»** — [`STAGE7.md`](STAGE7.md): `config.cpp` (классы `ACH_Sprut_SDM_VDV` / `ACH_Sprut_SDM_Armored_VDV` от `rhs_sprut_vdv`, ПКТМ `ACH_Sprut_weap_PKTM`, панорама с тепловизором, броня-флажки, текстуры, ACE), `src/tools/stage7_check.js` (сверка с конфигом донора и моделью), `vehicle.json` с `install`. PBO (32,5 МБ, `C:\Temp\vkit\ACH_Sprut (временная)`), **установлен в `ACH 141 Pack\addons` без подписи** (старого не было); 48 открытых рёбер теней у Binarize закрыты шагом сборки `stage7_shadow_weld.js`. Дальше этап 8 (итог, список «проверить в игре» — в `STAGE7.md`).

**Этап 6 (MLOD) принят 2026-12-06** — [`STAGE6.md`](../../_archive_RHS_docs/ACH_Sprut/STAGE6.md): своя геометрия вклеена в `addons/ACH_Sprut/ACH_Sprut_SDM.p3d`, `model.cfg` дополнен; модель и `model.cfg` этапа 1 — в `_backup_stage1/` (сборка идёт из них: `src/tools/stage6_run.sh`). `config.cpp` по-прежнему заглушка, в пак ничего не ставилось.

**Где мы:** этапы 1–5 приняты. Этап 5 (экипаж, [`STAGE5.md`](../../_archive_RHS_docs/ACH_Sprut/STAGE5.md)): наводчик в люке пересекается с качающимся модулем — **решение пользователя: оставить (вариант А)**, ось модуля и прокси не двигаются. Следующий — этап 6 (MLOD). Модель и `model.cfg` в `addons/ACH_Sprut` — этапа 1, `config.cpp` там — заглушка до этапа 7; в `data` текстуры и rvmat'ы этапа 4. В игре ничего не проверялось, PBO никуда не ставился.

Своя геометрия: `src/blender/shape/new_parts.py` (этап 2) + `details.py` (этап 3); с развёрткой — `src/models/uv/own.obj` (этап 4, источник для этапа 6); ПКТ и лента RHS — `src/tools/gun.js`. Всё сразу: `src/tools/stage4_run.sh`.

Гребни гусеницы — боковые донорские (решение пользователя); центральный ряд (`src/tools/horns.js`) отклонён и нужен только для листа `06_horns_option.jpg`.

**Читать:** [`README.md`](README.md) (решения), [`STAGE1.md`](../../_archive_RHS_docs/ACH_Sprut/STAGE1.md), [`STAGE4.md`](../../_archive_RHS_docs/ACH_Sprut/STAGE4.md), [`MEASURE.md`](MEASURE.md), [`PLAN.md`](PLAN.md), [`../wiki-src.md`](../wiki-src.md) с файлами `wiki/01`, `wiki/02`, `wiki/06`, `wiki/08`.

## Восстановить исходники

Разобранные модели RHS в проекте не хранятся:

```
bash ACH_Sprut/src/tools/prepare.sh <новая папка>
```

| В новой папке | Что |
|---|---|
| `mlod/rhs_sprut.p3d`, `mlod/model.cfg` | донор в MLOD, скелет и анимации |
| `mlod_bmd4m/rhs_bmd_4m.p3d` | БМД-4М, откуда берутся колёса |
| `rhs_obj/rhs_res1.obj`, `rhs_obj/bmd4m_res1.obj` | основные виды для рендеров |
| `rhs_sprut/x`, `rhs_c_sprut/x`, `rhs_bmd_34/x` | распакованные PBO, в том числе `config.cpp` донора |
| `mlod_pkt/rhs_pkt.p3d`, `mlod_pkm/pkm.p3d`, `rhs_guns` | пулемёт модуля и лента (этап 3), их `_co` |

Выгрузка образца лежит в `src/source`. Python с numpy, Pillow и scipy — в своём окружении: `uv venv <папка>`, `uv pip install --python <папка>/Scripts/python.exe numpy pillow scipy`.

## Что пригодится дальше

| Что | Где |
|---|---|
| Своя геометрия этапа 2 (источник для этапов 3 и 6) | `src/blender/shape/new_parts.py` (тела — `ACH_Stryker/src/blender/turret/shapes.py`), трубы RHS — `src/tools/mortars.js` (пишет и развёртку RHS) |
| Замеры образца | `ref_parts.js`, `ref_bars.js`, `src/blender/ref_close.py` + `grid_sheet.py` |
| Пересечения и обзор | `src/blender/stage2_check.py`, донор по костям — `stage2_donor.js` |
| Правки модели этапа 1 | `src/tools/stage1_build.js` → `remove.js`, `gear.js`, `wheel.js`, `modelcfg.js` |
| Развёртка, запекание, краска, материалы, PSD | `src/blender/textures/`, `src/tools/sprut_textures.py`, `sprut_materials.py`, `sprut_psd.jsx`, `turret_clean.py` |
| Рендеры с текстурами | `src/blender/stage4_render.py`, донор — `src/tools/tex_obj.js` |
| Точки и прокси | `node ACH_Sprut/src/tools/mlod_points.js <p3d> [regex]` |
| Габариты кусков | `src/tools/obj_bbox.js`, `obj_parts.js`; связные куски MLOD — `islands` в `remove.js` |
| Порядок граней | `vehicle.json`: эталон — `rhs_sprut`, `keepRuns`, `alias` для материала колёс БМД-4М |

## Для следующих этапов

| Этап | Что не забыть |
|---|---|
| 5 | сделан, `STAGE5.md`: прокси экипажа (res 1 донора) переносятся в Fire Geometry и остаются на своих местах; ось модуля не сдвигать (решение А); камера модуля в 16 мм от вилки; `minOutTurn = −75` командиру (этап 7) |
| 6 | сделан (`STAGE6.md`, ждёт «ок»); было: своя геометрия вклеивается в MLOD из `src/models/uv/own.obj` (этап 2 в `addons` не вносился); выделение `camo_ach`, материалы — `src/models/uv/materials.json`; новые кости `ach_pano_turret`, `ach_mod_turret`, `ach_mod_gun`, `ach_armor`, `ach_armor_turret`; правый штырь RHS (`antena2`, вместе с корнем) заменить толстой антенной и перенести оси `osa_antena3/4`; точки осей — в `STAGE2.md`; камера панорамы y 3,06 |
| 6 | тени и дальние виды сделаны: числа в `STAGE6.md` |
| 6 | точки `smoke1`–`6` и `_dir` поставлены на новые мортирки; колпачки труб оставлены, анимации `smokecap_N_hide` возвращены в `model.cfg` |
| 7 | сделан, `STAGE7.md`; было: список «для этапа 7» — в конце `STAGE6.md` (источники `user` для брони, оружие и дымы по точкам Memory, зоны `ach_pano` / `ach_module`); `hiddenSelectionsTextures`: `camo2` — `ach_sprut_turret_co`, `camo_ach` — `ach_sprut_co`, `camo3` и тройки `Damage` колёс — на `rhs_bmd4m_w` (иначе на колёсах текстура катка «Спрута»); в `Damage` добавить `ach_sprut*`; гусеница донорская; `requiredAddons` — PBO БМД, `rhs_heavyweapons`, `rhs_weapons`; `rhs_sprut_init.sqf` проверяет `isKindOf "rhs_sprut_vdv"` перед досылкой первого выстрела |
