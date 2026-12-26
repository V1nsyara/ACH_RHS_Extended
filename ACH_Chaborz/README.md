# ACH_Chaborz

Чаборз М-6 для Arma 3. Один PBO, префикс `ACH_Chaborz`, зависит от RHS AFRF.

**Лицензия.** Модель взята из набора Broken Arrow («Chaborz M-6: all modifications | Broken Arrow»). Сначала мод планировался только для своего сервера. С 2026-11-16 пользователь держит его в `ACH 141 Pack` (решение пользователя), и вместе с паком он уходит в Workshop. ДШКМ и ПКП — модели RHS, используются с разрешения.

## Машины

| Класс | Название | Редактор |
|---|---|---|
| `ACH_Chaborz_M6_DShKM` | Чаборз М-6 (ДШКМ) | RHS ВДВ → Car |
| `ACH_Chaborz_M6` | Чаборз М-6 (без вооружения) | RHS ВДВ → Car |

- **Масштаб:** ×1,10 от исходника. Габариты 4,72 × 2,09 × 2,12 м.
- **Экипаж, 5 мест:**
  - водитель: своя поза `ACH_Chaborz_Driver` (`driver_lsv02` с кистями на ободе руля), руль поворачивается на ±45° (`drivewheel`, кисти следуют за ним IK-ом);
  - стрелок ДШКМ стоит в кузове за кольцом, поворачивается вместе с кольцом;
  - стрелок ПКП сидит справа спереди;
  - 2 пассажира второго ряда стреляют из своего оружия (FFV).
- **Оружие:**
  - ДШКМ: `rhs_weap_DSHKM`, 8 лент по 50;
  - ПКП: `rhs_weap_pkt`, 4 ленты по 250, поворот ±30°.
- **Физика, звуки, живучесть:** ванильный Qilin (`LSV_02_base_F`). Масса 3924 кг, центр масс (0; 0,60; 0), инерция тангаж/рыскание/крен 8500/11095/3200. Своё руление (быстрее Qilin, на 100 км/ч до 60 % угла) и антикрен 4/12 (с 2026-11-30, см. wiki-src).
- **Раскраски:** только схемы «Тайфунов» (решение пользователя 2026-11-17), список и веса как у них: Зелёная (грязная) и Зелёная (вес 1), Песочная (грязная), Песочная, Тёмно-серая (грязная), Тёмно-серая (вес 0). По умолчанию и в модели — зелёная грязная. Каждая — пара текстур `camo1` (`_co`) и `camo2` (`_ca`, вырезы). 5 схем исходника (Стандартная, Альтернативная, Росгвардия 1/3, Зимняя) в мод больше не входят: их PAA лежат в `src/archive/source_skins`, а PNG исходника нужны только как сырьё для `chaborz_schemes.py`.
  - Раскраски «Тайфунов» делает `blender/chaborz_schemes.py`. Маска краски — пиксели Standard, отличающиеся хотя бы от одной другой схемы исходника (ржавчина, резина, стекло, фары, надписи во всех 5 одинаковы). Цвет = целевой × (яркость пикселя / медиана краски), так что рельеф и износ панелей остаются.
  - Цвета пересчитаны под материал Чаборза (DT нейтральная, diffuse/ambient 1): зелёный и песочный K4386 и его грязь — линейное ×2 (у «Тайфунов» белая DT); тёмно-серый — Qilin Black ×0,45 (у Qilin diffuse 0,4 / ambient 0,5). Итог в текстуре: зелёный 45/47/38, песочный 98/90/74, серый 30/27/28 (с поправкой оттенка после теста в игре, см. wiki-src), грязь 59/53/38.
  - **Чистые схемы без грязи исходника** (после теста в игре 2026-11-16): в окрашенных UV-островах (≥ 30 % краски) бежевые брызги, ржавые кромки и потёртости перекрашены в цвет краски. Чёрные детали, стекло, фары, болты и светлые металлические полоски остаются. Мелкая деталь краски ограничена ±20 %, крупные разводы износа сглажены. В грязных схемах грязь исходника оставлена и добавлена своя. Подножка остаётся ржавой: это отдельный, почти целиком ржавый остров.
  - Грязи-автора у Чаборза нет, она нарисована по 3D-положению текселя: низ кузова до ~0,9 м, брызги у колёсных арок, пыль на горизонтальных поверхностях, разбита 3D-шумом. Превью: `blender/schemes_render.py` → `renders/schemes_v1/sheet.png`.
- **Свет:** 2 фары и 2 противотуманки (`Light_1..4`), габариты и стоп-сигналы, задний ход (белые секции на задних фонарях + `Reverse_1/2`).
- **Повреждения турелей:** ДШКМ — станок и ствол (по 40 ед.), ПКП — шкворень и ствол (по 25 ед.), `isTurret`/`isGun`.
- **Тепловизор:** своя `_ti_ca` по схеме Qilin: двигатель под кузовом, выхлоп, шины.

## Сборка

Все пути от `src/`. `B` — `blender.exe`. Подробности и найденные проблемы — в `../wiki-src.md`.

```
$B -b --factory-startup -P blender/chaborz_prep.py -- source/obj/Chaborz_M6_Lineup.obj 2_ models/m6_dshkm/00_src.blend 1.10
node tools/layout.js models/m6_dshkm/layout                   # позы, места, установка ДШКМ/ПКП -> layout.json + rtm
$B -b models/m6_dshkm/00_src.blend -P blender/chaborz_export.py -- models/m6_dshkm/layout.json models/m6_dshkm/export.json source/obj/textures/RU_Chaborz_Standard_BaseColor.png
$B -b --factory-startup -P blender/chaborz_textures.py -- source/obj/textures models/m6_dshkm/tex   # PNG -> ImageToPAA -> addons/.../data
$B -b models/m6_dshkm/00_src.blend -P blender/chaborz_schemes.py -- source/obj/textures models/m6_dshkm/tex   # раскраски «Тайфунов» (green/tan/grey + _dirt) -> ImageToPAA
$B -b models/m6_dshkm/00_src.blend -P blender/chaborz_ti.py -- source/obj/textures/RU_Chaborz_Standard_BaseColor.png models/m6_dshkm/tex/ach_chaborz_m6_ti_ca.png   # тепловизор -> ImageToPAA
node tools/chaborz_data.js ../addons/ACH_Chaborz/data         # rvmat
node tools/gen_modelcfg.js ../addons/ACH_Chaborz/model.cfg
node tools/anim/ffv_set.js reference/cfg/cargoposes_f_heli.cpp "<Arma 3>/Heli/Addons/cargoposes_f_heli.pbo" reference/poses/driver_lsv02.rtm ../addons/ACH_Chaborz/anim ../addons/ACH_Chaborz/ffv_moves.hpp
node tools/anim/kia_align.js models/m6_dshkm/layout.json reference/poses models/m6_dshkm/anim   # один раз после layout.js: позы ПКП/ДШКМ и прокси под ванильные KIA
node tools/driver_pose.js models/m6_dshkm/layout.json models/m6_dshkm/export.json models/m6_dshkm/anim/ACH_Chaborz_Driver.rtm
cp models/m6_dshkm/anim/ACH_Chaborz_{DShKM,PKP}_Gunner.rtm models/m6_dshkm/anim/ACH_Chaborz_Driver.rtm ../addons/ACH_Chaborz/anim/
node tools/chaborz_build.js models/m6_dshkm/export.json models/m6_dshkm/layout.json ../addons/ACH_Chaborz/ACH_Chaborz_M6_DShKM.p3d dshkm
node tools/chaborz_build.js models/m6_dshkm/export.json models/m6_dshkm/layout.json ../addons/ACH_Chaborz/ACH_Chaborz_M6.p3d unarmed
node ../../ACH_Typhoon/src/tools/export_obj.js ../addons/ACH_Chaborz/ACH_Chaborz_M6_DShKM.p3d renders/obj_final --lod "res 0" --tex renders/tex_all
$B -b --factory-startup -P blender/editor_preview.py -- renders/obj_final/model.obj ../addons/ACH_Chaborz/ui/ach_chaborz_m6_dshkm_preview.jpg
node ../../_kit/vkit.js build ACH_Chaborz --install          # общий инструмент (../_kit/README.md), настройки в ../vehicle.json
```

С 2026-12-04 собирать через `_kit`: результат побайтно равен прежнему `tools/build.js` (он оставлен для сверки).

Используются инструменты из `ACH_Typhoon/src/tools`: `mlod*.js`, `anim/*`, `list_refs.js`, `extract_a3_refs.js`, `sort_alpha.js`, `export_obj.js`, `render*.js`.

## Гладкие трубы (2026-12-04; в игре не проверено)

`chaborz_build.js`: у цилиндров (шкворень ПКП, дальние колёса) радиальные нормали, шкворень 16 граней вместо 10. Обе модели пересобраны, PBO установлен без новой подписи.

## Состояние

- **2026-12-26 (ещё позже):** щиток перед водителем мешал виду от первого лица: уменьшен по высоте вдвое (верх 1,39 → 1,28 м), болты опущены вместе с ним, ширина прежняя (`shrinkWindscreen`, `WS_K` в `chaborz_build.js`). PBO подписан v1nsyara; **в игре не проверено**.
- **2026-12-26 (позже):** уничтоженное колесо (отзыв из игры): скрывается только покрышка, диск со ступицей остаются (раньше пропадало всё колесо); задние покрышки снова скрываются (`hitlbwheel` / `hitrbwheel` в model.cfg, см. wiki/07). PBO подписан v1nsyara; **в игре не проверено**.
- **2026-12-26:** руль крутился зеркально колёсам (отзыв из игры): у `drivingwheel` поменян знак углов в `gen_modelcfg.js` (точки `drivewheel_axis` идут от центра к водителю, у образца BI наоборот). Колёса не менялись. PBO подписан v1nsyara; **в игре не проверено**.
- **2026-12-09:** сверка со справочником BIKI и исправления по [`BIKI_FIXES.md`](../../_archive_RHS_docs/ACH_Chaborz/BIKI_FIXES.md): задние колёса — `HitLF2Wheel` / `HitRF2Wheel` (было по два узла урона); экипаж и вспышки во всех видимых LOD'ах; точки следов колёс, `sensorPos`, `TaskMarker_1_pos`, `circulumReference`; точки `Body_hitpoint` внутри корпуса; бак в Fire Geometry не пересекает двигатель; `aggregateReflectors` для фар. Установлено без подписи, **в игре не проверено**; прежние файлы — `_backup_biki_2026-12-09`, прежний PBO — `T:Arma3Готовая сборка для AB_backup_chaborz_2026-12-09`.
- **2026-12-06:** исправлены перевёрнутые нормали деталей RHS (ДШКМ, ПКП «светились» на солнце), модели пересобраны, PBO установлен без подписи; в игре не проверено.
- **2026-11-17, позже:** в моде оставлены только раскраски «Тайфунов» (PBO 63 → 40 МБ). Установлено без подписи.
- **2026-11-17:** после теста в игре: руль ±45° вместо ±80°; смерть стрелков ПКП и ДШКМ — ванильные позы Qilin, под которые сдвинуты позы и прокси (`tools/anim/kia_align.js`). Свои KIA-классы сломали позы у RHS и ACH_Typhoon и убраны (см. wiki-src). Установлено без подписи, перепроверить в игре.

- **2026-11-16:** собрано и установлено, без подписи. **В игре не проверено.**
- **2026-11-16, 22:10:** добавлены 6 раскрасок «Тайфунов» (зелёная, песочная, тёмно-серая + грязные).
- **2026-11-16, 22:36:** после теста в игре: с чистых схем убрана грязь исходника, серый сдвинут от синего (как у «Тайфунов»). Установлено, перепроверить в игре.
- **2026-11-16, ночью (2):** добавлен безоружный `ACH_Chaborz_M6`: кольцо и кронштейн остались, стволов нет; водитель + 4 FFV (2 во втором ряду, спереди справа, стоя в кольце — ванильная поза Qilin `vehicle_passenger_stand_2`). В игре не проверен.
- **2026-11-16, ночью:** второй тест в игре — всё работает (после «якоря» в ходах). Добавлены задний ход, повреждение турелей, тепловизионная текстура (в игре не проверены).
- **2026-11-16, вечером:** добавлены руль с анимацией, поза водителя с руками на руле и превью для редактора.
- **Что проверить в первую очередь:**
  - ход и подвеска;
  - фары;
  - стрелок ДШКМ: руки на рукоятях, ступни на полу;
  - стрелок ПКП: руки на пулемёте при повороте;
  - FFV второго ряда: ноги не уходят под пол;
  - повреждения;
  - вырезы (решётки) не мерцают.
- **2026-11-30:** управление (отзыв: тугой поворот, переворачивается): центр масс ниже и ближе к центру машины, инерция ближе к Qilin, руление быстрее, на скорости угол меньше, антикрен сильнее. Установлено без подписи, проверить в игре.
- **2026-11-21:** после теста в игре: в `Geometry PhysX` добавлены крыша, верх каркаса и задняя стойка (при опрокидывании каркасы уходили в землю). Установлено, перепроверить в игре.

## Проверить в игре (после сверки с BIKI 2026-12-09)

1. Задние колёса: один узел на колесо, ремонт ACE (пункт 1).
2. Экипаж виден издалека, 200–500 м в бинокль (пункт 2).
3. Следы колёс на песке или грязи (пункт 3).
4. Разрыв гранаты в 2–3 м: урон не больше, чем у Qilin (пункт 4).
5. Задний ход ночью: белые фонари горят, разбитый фонарь гаснет. `reverse_light` нет в `sections[]`; если разбитый фонарь светится, добавить `reverse_light` в `SECTIONS` в `gen_modelcfg.js`.
6. RPT без новых ошибок.

## Не дефекты: не трогать (сверка с BIKI)

- `HitHull` с `name="Fuel_hitpoint"` — так у Qilin.
- `Reflectors color[]={1.9,1.8,1.7}`, `intensity=100` — значения Qilin; «0–1» из BIKI 11.1 не про этот случай (1.9 × 100).
- Подвеска: `damper` `offset0=-0.1`, `offset1=0.05`, `springDamperRate` (k ≈ 0,4 при формуле BIKI 6.3) — как у Qilin, масса та же (3924 кг). Без отзыва из игры не менять.
- `attenuationEffectType` не задан — как у Qilin (у него `disableDriverAttenuation=1`, `soundAttenuationCargo[]={0}`): для открытой машины ACE считает так же, как `OpenCarAttenuation`.
- `face-order: прозрачные грани не в конце` в `vkit check` — информация: сборка сортирует копию.
- `View Pilot/Gunner/Cargo` — копии `res 0`; `Geometry PhysX` 436 граней — так решено 2026-11-21 (каркас при опрокидывании).
- Унаследованные узлы `HitGlass1…6`, `HitRGlass`, `HitLGlass`, `HitLMWheel`, `HitRMWheel` без точек в модели — как у Qilin, урона не получают.
- Точки фар `light_1…4`, `reverse_light_hit` вне Fire Geometry — фары и должны биться легко (`armorLights=0.02`).
