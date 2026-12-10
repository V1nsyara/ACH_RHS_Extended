# Arma 3: база знаний по созданию техники

Колёсная и гусеничная техника, вертолёты и самолёты. Составлено по BI Wiki и документации ACE3 своими словами, 07.12.2026.

## 0. Как пользоваться

### 0.1 Метки

| Метка | Значение |
|---|---|
| `[W]` | Страница вики прочитана (PDF или сохранённая копия) |
| `[S]` | Только фрагмент страницы. Сверить перед использованием |
| `[A]` | Документация или исходный код ACE3 версии 3.21.4 (07.12.2026). После обновления ACE сверить |

Примеры кода составлены по вики и в игре не проверялись. `ACH_Vehicle_Base`, `ACH_Gun` и пути `ach\vehicle\` условные.

### 0.2 Правила для Claude

1. Идти по этапам. Перед этапом прочитать его раздел, после него пройти чек-лист (13.2).
2. Не угадывать параметры. Нет в базе: искать на вики (приложение Б) или в Config Viewer.
3. Проверил в игре: дописать дату и что проверено.
4. Проблемы отдельных машин сюда **не записывать**. Только общее правило.

### 0.3 Этапы

| Этап | Колёсная | Гусеничная | Авиация |
|---|---|---|---|
| 1. Планирование | да | да | да |
| 2. Модель и LOD | да | да | да |
| 3. Текстуры и материалы | да | да | да |
| 4. model.cfg | да | да | да |
| 5. config.cpp: основа | да | да | да |
| 6. Шасси | 6.1, 6.3–6.5 | 6.1, 6.2, 6.4 | - |
| 7. Авиация | - | - | да |
| 8. Башни и оружие | да | да | да |
| 9. Сенсоры и контрмеры | если есть | если есть | да |
| 10. Броня и повреждения | да | да | да |
| 11. Свет и экраны | да | да | да |
| 12. Сборка | да | да | да |
| 13. Проверка | да | да | да |
| 14. Поддержка ACE3 | да | да | да |

### 0.4 Главное правило: имена сквозные

Одно имя живёт в нескольких файлах и должно совпадать везде.

| Механика | config.cpp | model.cfg | p3d |
|---|---|---|---|
| Башня | `body`, `gun`, `animationSourceBody/Gun` | класс анимации, `source` | выделение + ось в Memory |
| Вылет пули | `gunBeg`, `gunEnd` | - | точки в Memory |
| Вылет ракеты | `missileBeg`, `missileEnd` | - | точки в Memory |
| Анимация оружия | `AnimationSources` → `weapon` | `source` | выделение + ось |
| Решётка, ДЗ | `armorComponent`, `name` | - | Fire Geometry, Hit-points |
| Камуфляж | `hiddenSelections[]` | `sections[]` | выделение |
| Фара | `position`, `direction`, `hitpoint`, `selection` | - | Memory, Hit-points, визуальные LOD |
| Колесо | `center`, `boundary`, `boneName` | кость | точки в Memory |
| Пилон | порядок в `class Pylons` | - | номер прокси |

---

## 1. Этап 1. Планирование

### 1.1 Тип симуляции

| Техника | `simulation` | Раздел | Метка |
|---|---|---|---|
| Колёсная | `carx` | 6 | `[W]` |
| Гусеничная | `tankx` | 6 | `[W]` |
| Вертолёт | `helicopterX`; `helicopterRTD` для расширенной модели полёта | 7 | `[S]` |
| Самолёт | `airplaneX` | 7 | `[W]` |

### 1.2 Решить до моделирования

- Масса и центр тяжести: от них зависят подвеска и полёт.
- Места экипажа и десанта.
- Башни и оружие на каждой.
- Навесное, которое скрывается: сразу отдельными выделениями.
- Варианты камуфляжа: сколько выделений `camo`.
- Разрушаемые детали: секции решётки, блоки ДЗ.

---

## 2. Этап 2. Модель и LOD

### 2.1 Обзор LOD `[W]`

| LOD | Resolution | Назначение | Обязательно знать |
|---|---|---|---|
| Визуальные | 1, 2, 3... | Видимая модель | Несколько уровней; последний около 500 полигонов и минимум секций. Прокси нужны в каждом LOD, где они видны |
| Geometry | 1e13 | Столкновения с не-PhysX объектами, масса | Компоненты `ComponentXX`, замкнутые и выпуклые; **есть масса**; толщина от 0,5 м |
| Geometry PhysX | 4e13 | Столкновения PhysX | Как Geometry, но **без массы** и проще |
| Memory | 1e15 | Точки и оси | Имена из config.cpp и model.cfg |
| LandContact | 2e15 | Контакт с землёй | Одна вершина на точку |
| Hit-points | 5e15 | Точки повреждаемых узлов | Отдельные вершины с именами, без граней |
| View Geometry | 6e15 | Закрывает обзор | Нет LOD: берётся Geometry |
| Fire Geometry | 7e15 | Пули, ракеты, броня | Замкнутые выпуклые `ComponentXX`, **меньше 3500 точек**, материал пробития на каждом |

### 2.2 Ловушки `[W]`

- **Fire Geometry без прокси экипажа:** экипаж неуязвим. Проверять геометрию до добавления прокси.
- **Нет Fire Geometry:** игра берёт View Geometry, затем Geometry.
- **Ствол или длинные части башни в Geometry PhysX:** машину может подбросить при повороте.
- **Пустое выделение в последнем визуальном LOD**, если его использует анимация: возможен вылет игры.
- **Edit LOD:** удалить перед сборкой, иначе попадут в бинаризованный файл.
- **Прозрачные тени:** `forcenotalpha = 1` в Geometry.
- **Плавающая техника:** `buoyancy = 1` в Geometry и отдельный LOD Buoyancy: выпуклый, триангулированный, без пересечений, иначе объём считается дважды.
- **Shadow Volume:** замкнутый, триангулированный, с острыми рёбрами, чуть меньше видимой модели.

### 2.3 Бюджет на примере танка T-100 `[S]`

| | LOD 1 | LOD 2 | LOD 3 | LOD 4 | LOD 5 | LOD 6 |
|---|---|---|---|---|---|---|
| Точки | 27 600 | 18 400 | 11 500 | 5 100 | 2 500 | 800 |
| Грани | 14 100 | 9 100 | 5 500 | 2 300 | 1 200 | 350 |
| Секции | 12 | 12 | 12 | 12 | 11 | 7 |

- Каждый следующий LOD примерно вдвое легче.
- Переключает движок, дистанцию задать нельзя. Одинаковые LOD бесполезны.
- **30 и более LOD** могут уронить binarize.
- Последнему LOD карта нормалей не нужна.

### 2.4 Секции `[W]`

Секция = уникальная пара «текстура + материал». Учитывается **полный путь**: одинаковые файлы в разных папках дают разные секции.

- Реальная цена в 3–6 раз выше из-за света и теней.
- Мелкие текстуры объединять в 2048 или 4096.
- Мелкие детали с общей текстурой не выносить в прокси.
- Превышен предел костей: появляется лишняя секция.
- После копирования граней счётчик может врать: сохранить и открыть заново.

### 2.5 Нормали модели (Object Builder) `[W]`

| Клавиша | Действие |
|---|---|
| F5 | Пересчитать нормали, нужно после поворота частей |
| W | Развернуть грань |
| U / I | Острые / гладкие рёбра |

- Новые объекты сглажены по умолчанию.
- Закрепить нормали: Points → Lock Normals (станут розовыми).
- Каждая грань с текстурой должна иметь UV: Structure → Check Faces.

### 2.6 Проверка геометрии `[W]`

- Выпуклость: Structure → Convexity → Find non-convex.
- Замкнутость: Structure → Topology → findNonClosed.
- Масса: окно Mass, 1 единица = 1 кг.
- Компонент без имени не работает.
- У модели прокси `autocenter = 0`.

### 2.7 Named Properties `[W]`

| Свойство | Смысл |
|---|---|
| `autocenter = 0` | Центр модели = 0,0,0 из p3d. Нужно для прокси |
| `armor` | Общая прочность, по умолчанию 200. |
| `prefershadowvolume` | 1 Shadow Volume (по умолчанию), 0 Shadow Buffer |
| `sbsource` | Чем отбрасывать тень: `explicit`, `visual`, `shadowvolume`, `none` |
| `lodnoshadow = 1` | Ставится в **визуальном** LOD: он не даёт тени |
| `loddensitycoef` | Скорость смены LOD: меньше = раньше. У BI 0,45–1,25 |
| `drawimportance` | Меньше = объект раньше исчезает вдали |
| `forcenotalpha = 1` | Тени на модели с прозрачностью; возможны артефакты |

Имена писать **строчными**.

### 2.8 Точки в Memory LOD `[W]`

| Назначение | Имя |
|---|---|
| Ось и обод колеса | `wheel_X_Y_axis`, `wheel_X_Y_bound` |
| Фары | `LightCarHeadL01`, `LightCarHeadL01_end` |
| Зеркала, экраны | `pipX_pos`, `pipX_dir` |
| Посадка | `pos_driver`, `pos_driver_dir`; так же gunner, commander, cargo |
| Пополнение | `supply` |
| Выхлоп | `exhaust_start`, `exhaust_end` |
| Следы колёс | `tyreTrack_1_1l`, `tyreTrack_1_1r` |

Имена свободные, но должны совпадать с config.cpp.

По пересказу вики, точки орудия не следуют за анимацией. Проверять выстрелом при башне, повёрнутой на 90°.

### 2.9 Требования по типам `[W]`

**Колёсная:** Geometry PhysX содержит только корпус, около 60 граней; колёса добавляет движок. Навесное не должно делить выделения с корпусом и стёклами.

**Гусеничная:** колёса одного борта на одной линии и одного размера.

**Плавающая:** LOD Buoyancy и `buoyancy = 1` (2.2).

**Прокси экипажа:** классы `ProxyDriver`, `ProxyGunner`, `ProxyCommander`, `ProxyCargo`.

---

## 3. Этап 3. Текстуры и материалы

### 3.1 Суффиксы текстур `[W]`

Суффикс определяет способ сжатия. Ошибка в имени портит картинку.

| Суффикс | Назначение |
|---|---|
| `_CO` | Цвет без прозрачности |
| `_CA` | Цвет с прозрачностью (стёкла, сетки, надписи) |
| `_NOHQ` | Нормали |
| `_SMDI` | Блеск |
| `_AS` | Затенение |
| `_MC` | Грязь и потёртости |
| `_DT` / `_CDT` | Деталь; **средний цвет 0,5** |

Правила `[W]`:

- Исходник лучше PNG. TGA только без сжатия.
- Имена: латиница, цифры, подчёркивания. **Одна точка**, без кириллицы.
- Мип-уровни создаются сами. Пакетно: `Pal2PacE`.

### 3.2 Каналы `[W]`

| Карта | R | G | B | A |
|---|---|---|---|---|
| `_SMDI` | всегда 1 | сила блеска | гладкость: чёрный шершавый, белый гладкий | - |
| `_AS` | не важен | **свет: белый полный, чёрный нет** | не важен | - |
| `_MC` | цвет | цвет | цвет | 1 только MC, 0 только основа |
| `_NOHQ` | X | Y | Z | - |

### 3.3 Карта нормалей `[W]`

Tangent-space, **X+ Y−**, то есть **DirectX**, как в Unreal Engine.

### 3.4 Super shader `[W]`

Основной шейдер техники. `PixelShaderID` и `VertexShaderID` = `"Super"`.

| Стадия | Карта | Что даёт | Заглушка |
|---|---|---|---|
| 1 | `_NOHQ` | Нормали | `#(argb,8,8,3)color(0.5,0.5,1,1)` |
| 2 | `_DT` | Деталь вблизи | `#(argb,8,8,3)color(0.5,0.5,0.5,0.5,DT)` |
| 3 | `_MC` | Грязь, потёртости | `#(argb,8,8,3)color(0,0,0,0)` |
| 4 | `_AS` | Затенение | `#(argb,8,8,3)color(1,1,1,1,AS)` |
| 5 | `_SMDI` | Блеск | `#(argb,8,8,3)color(1,0,1,0,SMDI)` |
| 6 | Френель | Блеск под углом | `#(ai,64,1,1)fresnel(0.4,0.2)` |
| 7 | Окружение | Отражения | `a3\data_f\env_land_co.paa` |

Френель `fresnel(N,K)`: сталь `3.12,3.87`; алюминий `1.3,7`; титан `3.21,4.01`; медь `2.08,7.15`; по умолчанию `0.4,0.2`.

### 3.5 Шаблон rvmat

```cpp
ambient[]={0.9,0.9,0.9,1};
diffuse[]={0.9,0.9,0.9,1};
forcedDiffuse[]={0,0,0,0};
emmisive[]={0,0,0,0};   // именно так, с двумя "m"
specular[]={0.3,0.3,0.3,0};
specularPower=40;
PixelShaderID="Super";
VertexShaderID="Super";
class Stage1 {
  texture="ach\vehicle\data\hull_nohq.paa"; uvSource="tex";
  class uvTransform {aside[]={1,0,0}; up[]={0,1,0}; dir[]={0,0,0}; pos[]={0,0,0};};
};
// Stage2-Stage5 так же, текстуры из таблицы 3.4
class Stage6 { texture="#(ai,64,1,1)fresnel(0.4,0.2)"; uvSource="none"; };
// Stage7 так же, как Stage1, с текстурой окружения
```

### 3.6 Освещение `[W]`

| Параметр | Смысл |
|---|---|
| `ambient`, `diffuse` | Цвет в тени / на солнце. Обычно **равны**; контраст материалом не исправлять |
| `forcedDiffuse` | Подсветка в тени. Для техники 0 |
| `emmisive` | Свечение (фары, лампы). Само ничего не освещает |
| `specular`, `specularPower` | Сила и резкость блика |

Флаги `renderFlags[]`:

| Флаг | Когда |
|---|---|
| `NoZWrite` | Наклейки и номера поверх корпуса: убирает артефакты тени |
| `NoAlphaWrite` | Двухпроходное стекло |
| `AlphaTest32/64/128` | Сетки, листва: жёсткая граница прозрачности |

Материал Fire Geometry ссылается на `.bisurf` через `surfaceInfo`. Там `bulletPenetrability` и `thickness` (мм).

### 3.7 Ловушки `[W]`

- Super принимает `_NO`/`_NOHQ` и `_SMDI`. `_SM` **не поддерживается**.
- **Multimaterial для техники не подходит:** нет френеля.
- Для MC и AS вики советует второй UV (`tex1`), но в её умолчаниях `tex`.

---

## 4. Этап 4. model.cfg

### 4.1 Основа

- Скелет: пары `"кость", "родитель"`; пустой родитель означает корень `[W]`.
- `isDiscrete = 1`: вершина целиком принадлежит одной кости `[W]`.
- Имя класса в `CfgModels` = имя p3d без расширения `[W]`.
- Наследование: `sectionsInherit` для секций, `skeletonInherit` для костей `[W]`. Забыл: родительские секции или кости не попадут в модель.
- Файлы `[W]`: `model.cfg`, `<имя папки>.cfg`, `<имя p3d>.cfg`. **Если в папке есть `model.cfg` и `<папка>.cfg`, читается только второй.**
- Обрабатывается при бинаризации `[W]`: **после правки пересобрать PBO**.

### 4.2 Типы и поля анимаций `[W]`

| Тип | Параметры |
|---|---|
| `rotation`, `rotationX/Y/Z` | `angle0`, `angle1` |
| `translation`, `translationX/Y/Z` | `offset0`, `offset1` |
| `hide` | `hideValue`, `unHideValue` (больше `hideValue`) |
| `direct` | `axisPos[]`, `axisDir[]`, `angle` (**в градусах**), `axisOffset` |

| Поле | Смысл |
|---|---|
| `source` | Что управляет. **Не указан: ищется класс из AnimationSources с именем анимации** |
| `selection` | Кость |
| `axis` | Ось; вместо неё можно `begin` + `end` |
| `memory` | Ось в Memory LOD, по умолчанию да |
| `minValue` / `maxValue` | Диапазон источника |
| `sourceAddress` | За диапазоном: `clamp` (по умолчанию, стоп), `loop`, `mirror` |

### 4.3 Источники: оружие и наземная техника `[W]`

**Оружие**

| Источник | Значение |
|---|---|
| `revolving` | **1 полный магазин → 0 пустой**. Шаг 1/ёмкость, плавно за `reloadTime` |
| `ammo` | Число патронов, **скачком** (45 → 44) |
| `ammoRandom` | Новое случайное число на каждый выстрел: поворот вспышки |
| `reload` | 1 в момент выстрела → 0 за время перезарядки: откат, вспышка |
| `reloadMagazine` | У техники: 1 в начале смены → 0 в конце |
| `isEmpty`, `hasMagazine` | Магазин пуст / есть |

Несколько стволов у оружия: индекс через точку (`reload.0` первый, `.1` второй, `.-1` выбранный).

**Техника**

| Источник | Значение |
|---|---|
| `mainTurret`, `mainGun`, `obsTurret`, `obsGun` | Башни; имена задаются в конфиге башни |
| `wheel`; `wheelL`, `wheelR` | Колёса; гусеницы |
| `drivingWheel`, `damper` | Руль; подвеска |
| `damage` | Общий урон 0–1 |
| `user` / `direct` | Скрипт: плавно / мгновенно |
| `time`, `rpm`, `speed` (в **м/с**), `fuel` | Время и приборы |
| `propeller`, `inWater`, `altSurface` | Вода: винт, признак, высота над дном (волноотражатель) |
| `activeSensorsOn`, `activeSensorsPhase` | Радар включён; вращение антенны |
| `turretGunTemp`, `engineTemp`, `wheelsTemp` | Нагрев |

Урон узла `[W]`: в AnimationSources класс с `source = "Hit"` и `hitpoint`, например `class HitAvionics {source = "Hit"; hitpoint = "HitAvionics";};`.

Авиационные источники: раздел 7.2.

---

## 5. Этап 5. config.cpp: основа

### 5.1 Общие параметры `[W]`

| Параметр | Смысл |
|---|---|
| `scope` | 0 база, 1 скрыт в редакторе, 2 виден |
| `crewCrashProtection` | Меньше = экипаж целее при авариях |
| `hullDamageCauseExplosion` | 1: взрыв при HitHull выше 0,9 |
| `hullExplosionDelay[]` | Задержка взрыва, секунды {мин, макс} |
| `maximumLoad` | Вместимость груза (`transportMax...` уже не работает) |
| `damageResistance` | Только для ИИ: стоит ли стрелять |
| `threat[]` | Опасность для пехоты, брони, авиации |
| `driverCompartments`, `cargoCompartments[]` | Между какими местами можно пересесть |
| `hasDriver = -1` | Без мехвода, ведёт командир |

Свои обработчики событий класть в подкласс, чтобы не затереть чужие:

```cpp
class EventHandlers: EventHandlers {
  class ACH { init = "..."; };
};
```

IK рук: неверное имя кости или её скрытие **роняет игру**.

### 5.2 AnimationSources `[W]`

```cpp
class AnimationSources: AnimationSources {
  class gun_reload_src {source = "reload"; weapon = "ACH_Gun";};
  class door_src       {source = "user"; animPeriod = 1; initPhase = 0;};
};
```

- `animPeriod`: секунд на переход, **обязателен** для `user`. Для мгновенного скрытия BI ставит `0.000001`.
- `initPhase`: начальное положение, по умолчанию 0.
- **Не называть класс именем встроенного источника:** он его перекроет. Намеренно: `source = "::wheel"`.
- Чтобы не путаться: имя в AnimationSources = имя анимации = имя кости.

### 5.3 hiddenSelections `[W]`

Имя в **трёх местах**: выделение в p3d, `sections[]` в model.cfg, `hiddenSelections[]` в config.cpp.

```cpp
hiddenSelections[]         = {"camo1", "camo2"};
hiddenSelectionsTextures[] = {"ach\vehicle\data\hull_co.paa", "ach\vehicle\data\turret_co.paa"};
```

- Порядок текстур = порядок выделений.
- Выделение без текстуры **скрывается**.
- В старой части вики предел 10 элементов.

### 5.4 Варианты раскраски `[W]`

Вместо отдельного класса на каждый камуфляж (`..._WD`, `..._D`):

```cpp
class textureSources {
  class Woodland {
    displayName = "Woodland"; author = "ACH";
    textures[] = {"ach\vehicle\data\hull_wd_co.paa"}; // порядок hiddenSelections
    factions[] = {};                              // пусто = всем
  };
  class Desert: Woodland {
    displayName = "Desert";
    textures[] = {"ach\vehicle\data\hull_d_co.paa"};
  };
};
textureList[] = {"Woodland", 1}; // один вариант = всегда он
```

Вероятности в `textureList[]` и `animationList[]`: 0 никогда, 1 всегда, между ними случайно.

### 5.5 Случайное навесное (Vehicle Customisation) `[W]`

- Обработчик `postInit` вызывает `BIS_fnc_initVehicle`.
- Она читает `animationList[]`: пары «источник, вероятность». **Список наследуется от родителя.**
- Источник может менять массу (`mass`) и блокировать места (`lockCargo[]`).
- Навесное скрывать в обработчике `killed`.
- Отключить в миссии: `disableRandomization[] = {"ACH_Vehicle_Base"};` в description.ext.

---

## 6. Этап 6. Шасси

### 6.1 Отличия колёсной и гусеничной `[W]`

| | Колёсная `carx` | Гусеничная `tankx` |
|---|---|---|
| Имя `wheel_X_Y` | X от носа, Y: 1 лево, 2 право | X: 1 лево, 2 право, Y от носа |
| `boneName` | кость **видимого колеса** | кость **подвески** |

`center` и `boundary` обязательны: по ним считается радиус.

### 6.2 Гусеничная `[W]`

- До 20 колёс, по 10 на борт. Колёса борта в одну линию и **одного размера**, иначе скорость может застрять около 10 км/ч.
- `boneName` = кость **подвески**, не видимого колеса.
- Ведущее и направляющее колёса: `maxCompression = 0`, `maxDroop = 0`. **Противоречие в вики:** страница Handling требует, чтобы хотя бы одно было больше 0. При ошибках PhysX поставить 0,01.
- Старт: `MOI = 50`, `dampingRate = 0.1`, `dampingRateInAir = 8000`, ход 0,15.
- `tankTurnForce`: начать с 11 × масса машины.
- Подвеска в model.cfg: `translation`, `source = "damper"`, `offset0` = maxCompression, `offset1` = -maxDroop.

### 6.3 Колёсная `[W]`

- Кости: `wheel_1_1_damper` → `wheel_1_1_steering` → `wheel_1_1`.
- Подвеска: ось длиной в ход, `translation`, `source = "damper"`, `offset0 = 0.5`, `offset1 = -0.5`.
- `steering = 1` у управляемых колёс, `maxHandBrakeTorque = 0` у передних.
- `differentialType`: `all_`, `front_`, `rear_` + `open` или `limited`. По умолчанию `all_limited`.

**Подвеска**

```
sprungMass       = масса машины / число колёс
springStrength   = частота² × sprungMass              (частота 5–10)
springDamperRate = 2 × k × √(springStrength × sprungMass)   (k = 0,8–1,2)
MOI              = 0,5 × масса колеса × радиус²
```

**Сумма `sprungMass` всех колёс = масса машины.**

Пример, 8 колёс, 13 000 кг, частота 5, k = 1: `sprungMass = 1625`, `springStrength = 40625`, `springDamperRate = 16250`.

| Симптом | Что менять |
|---|---|
| Раскачивается после кочки | k выше |
| Дёргается, подпрыгивает | Частоту ниже |
| Вялая, долго выравнивается | Частоту выше |
| Опрокидывается в повороте | `antiRollbarForceCoef` выше, предел до 2 |
| Буксует на старте | `thrustDelay` или `MOI` выше |
| Колесо входит в корпус | `maxCompression` ниже |

### 6.4 Двигатель и КПП `[W]`

- `enginePower` в кВт. `peakTorque` в Н·м.
- `maxOmega = обороты × 2 × 3,1416 / 60`. `minOmega` так же для холостых.
- `idleRpm`, `redRpm`: **только звук**.
- `torqueCurve[]`: до 8 точек.
- `maxSpeed` км/ч: ограничитель, не мощность.
- `latency` **больше** `switchTime`, иначе машина тормозит на переключениях.
- `GearboxRatios[]`: **одна** задняя (минус), **одна** нейтраль (0), передние **по убыванию**.
- `changeGearMinEffectivity[]`: значений столько же, сколько передач; нейтраль 0,15, остальные 0,95.
- Нулевые `dampingRate...` делают симуляцию неустойчивой.
- `accelAidForceCoef`: искусственная помощь. Сначала настроить с 0.
- `terrainCoef`: больше = медленнее по бездорожью. У ванильных колёсных БТР 1,5.

### 6.5 Плавание `[W]`

- `canFloat = 1`.
- `waterLeakiness = 10`: литров в секунду; для `canFloat` действует после переворота или уничтожения.
- Анимации: `propeller` (винт), `altSurface` (волноотражатель).

---

## 7. Этап 7. Авиация

### 7.1 Порядок работы

1. Выбрать полёт: вертолёт обычный (7.4) или RTD (7.9), самолёт (7.5).
2. Анимации рулей, винтов, шасси (7.2, 7.3).
3. Настроить полёт **до** вооружения: масса меняет всё.
4. Пилоны (7.6), катапульта (7.7), повреждения (7.8).

### 7.2 Источники анимаций `[W]`

**Вертолёт**

| Источник | Значение |
|---|---|
| `rotorH`, `rotorV` | Несущий и рулевой винт |
| `rotorHDive`, `rotorVDive` | Наклон винтов |
| `cyclicForward`, `cyclicAside`, `collective` | Управление |
| `RotorHFullyDestroyed`, `tailRotorHFullyDestroyed` | 1, если винт разрушен ударом |
| `slingloading` | Груз на подвеске |
| `...RTD` (`rpm1RTD`, `torqueRTD`) | Приборы расширенной модели |

**Самолёт**

| Источник | Значение |
|---|---|
| `aileron`, `elevator`, `rudder` | Рули; с заклиниванием: раздел 7.8 |
| `flap` | 0 убраны, 0,5 наполовину, 1 выпущены |
| `speedBrake`, `aileronT`, `aileronB` | Тормоза |
| `thrustVector` | СВВП: 0 полёт, 1 висение |
| `rotor`, `cabin`, `noseWheelTurn`, `aoa` | Винт, фонарь, носовое колесо, угол атаки |

**Общие**

| Источник | Значение |
|---|---|
| `gear` | **0 шасси выпущено, 1 убрано** |
| `altBaro`, `altRadar`, `vertSpeed`, `horizonBank`, `horizonDive` | Приборы |
| `gmeter`, `gmeterX/Y/Z` | Перегрузка |
| `pilotCameraRotX`, `pilotCameraRotY` | Прицельный контейнер |

### 7.3 Вертолёт: винты `[W]`

Пример старый (Armed Assault), кости `mainRotor`, `tailRotor`.

```cpp
// model.cfg
class mainRotor {
  type = "rotationY"; source = "rotorH"; selection = "mainRotor";
  sourceAddress = "loop"; memory = 1;
  angle0 = 0; angle1 = "rad +360";
};
class tailRotor {
  type = "rotationX"; source = "rotorV"; selection = "tailRotor";
  sourceAddress = "loop"; memory = 1;
  angle0 = 0; angle1 = "rad -360";
};
```

Стоящий и размытый винт: отдельные выделения.

```cpp
// config.cpp
selectionHRotorStill = "mainRotorStatic";  selectionHRotorMove = "mainRotorBlurred";
selectionVRotorStill = "tailRotorStatic";  selectionVRotorMove = "tailRotorBlurred";
mainRotorSpeed = 1.0;  backRotorSpeed = 1.5; // минус = в другую сторону
```

### 7.4 Вертолёт: обычная модель

- `envelope[]`: 15 значений подъёма для 0–140 % `maxSpeed`, шаг 10 % `[W]`, старое.
- Скорость реально задаёт **масса**; `maxSpeed` нужен ИИ и как база расчётов `[W]`, старое.
- `fuelConsumptionRate` работает только у вертолётов `[W]`.

### 7.5 Самолёт: полёт `[W]`

Почти всё завязано на `maxSpeed`. **Скорость он не ограничивает**: это база для графиков и ИИ. Поменял `maxSpeed`: сдвинулись все графики.

**Графики по скорости**

| Массив | Что задаёт | Шкала |
|---|---|---|
| `thrustCoef[]` | Тяга. **Реальный предел скорости: где падает к 0** | 0–150 % `maxSpeed` |
| `aileronCoef[]`, `elevatorCoef[]`, `rudderCoef[]` | Сила рулей | 0–150 % |
| `envelope[]` | Подъёмная сила, G | **0–125 %** |

Точки делят шкалу поровну: 7 точек = шаг 25 %, 13 точек = шаг 12,5 %.

**Значения ванильных машин**

| Параметр | Wipeout (штурмовик) | Caesar (лёгкий) | Blackfish (СВВП) |
|---|---|---|---|
| `maxSpeed`, км/ч | 706 | 435 | 550 |
| `landingSpeed` | 195 | 110 | 230 |
| `landingAoa` | 0,1745 рад | `rad 3` | `1*3.1415/180` |
| `aileronSensitivity` | 0,75 | 0,85 | 0,5 |
| `elevatorSensitivity` | 1,9 | 0,3 | 0,5 |
| `aileronControlsSensitivityCoef` | 3 | 3,6 | 1 |
| `elevatorControlsSensitivityCoef` | 4 | 2 | 3 |
| `rudderControlsSensitivityCoef` | 4 | 2 | 1,5 |
| `rudderInfluence` | 0,01 | 0,3 | 0,9396 |
| `draconicForceXCoef` | 7,4 | 7,5 | 15 |
| `draconicForceYCoef` | 3 | 1 | 0,5 |
| `draconicForceZCoef` | 0,1 | 2,5 | 0,2 |
| `draconicTorqueXCoef` | 1,2 | график 14 → 9,6 → 12 | - |
| `draconicTorqueYCoef` | 3 | график 7 → 1,8 | - |
| `flapsFrictionCoef` | 0,5 | 0,4 | 0,2 |
| `wheelSteeringSensitivity` | 1 | 1,2 | 0,8 |
| `altFullForce` / `altNoForce`, м | - | 6000 / 7500 | 2000 / 7000 |

Графики Wipeout: `aileronCoef[] = {0.6,1,0.95,0.9,0.85,0.8,0.75}`, `elevatorCoef[] = {0.6,0.9,0.5,0.4,0.35,0.3,0.3}`.

**Что за что отвечает**

| Параметр | Смысл |
|---|---|
| `...Sensitivity` | Сила руля. Меньше = тяжёлая машина |
| `...ControlsSensitivityCoef` | Скорость отклика на клавиши. **На ИИ не влияет** |
| `rudderInfluence` | Косинус предельного угла руля направления |
| `draconicForceX/Y/Z` | Как быстро вектор скорости идёт за носом: вбок, вверх, вперёд |
| `draconicTorqueX/Y` | Как сильно нос возвращается по потоку: по курсу, по тангажу. Число или график |
| `angleOfIndicence` | Установочный угол крыла, радианы (опечатка движка) |
| `airFrictionCoefs0/1/2[]` | Сопротивление по осям X, Y, Z |
| `altFullForce`, `altNoForce` | Высота, где тяга начинает падать / исчезает |
| `airBrake`, `airBrakeFrictionCoef` | Тормоза, анимация `speedBrake` |
| `flaps`, `flapsFrictionCoef` | Закрылки: больше сопротивления и подъёма |
| `stallWarningTreshold` | Порог предупреждения о сваливании (опечатка движка) |

- **`stallSpeed` движок не читает**, считает от `maxSpeed`. Задать своё: `stallSpeedForced` (с 2.22).
- Arma не считает срыв потока по крыльям: `draconicTorqueYCoef` должен сам опускать нос при потере скорости.
- `driveOnComponent[]` устарел: с 1.68 колёса PhysX.

```
сопротивление = v·|v|·coefs2 + v·coefs1 + знак(v)·coefs0
```

Ванильный пример: `coefs2 = {0.001, 0.0005, 0.00006}`, `coefs1 = {0.1, 0.05, 0.006}`, `coefs0 = {0,0,0}`.

**Настройка по симптомам** (вывод из описаний вики)

| Симптом | Что менять |
|---|---|
| Слишком быстрый / медленный | `thrustCoef[]`, `airFrictionCoefs2` |
| Не отрывается, проваливается | `envelope[]` на малых скоростях |
| Вяло кренится | `aileronSensitivity` выше |
| Вяло задирает нос | `elevatorSensitivity`, `draconicForceYCoef` выше |
| Нос не слушается руля | `draconicTorque...` ниже или рули сильнее |
| Заносит боком | `draconicForceXCoef` выше |
| Разворот одним рулём направления | `draconicTorqueXCoef` выше, `rudderInfluence` ниже |
| Висит носом вверх без скорости | `draconicTorqueYCoef` выше |
| ИИ бьётся при посадке | `landingSpeed`, `landingAoa`; глиссады в игре 3–5° |

**Шасси и кабина**

`gearRetracting`, `gearUpTime` (3,33 с), `gearDownTime` (2 с), `gearsUpFrictionCoef` (сопротивление выпущенного), `lightOnGear` (фары только с выпущенным), `cabinOpening` (фонарь открывается при выключенном двигателе).

**СВВП: `vtol`**

| Значение | Поведение |
|---|---|
| 0 | Нет |
| 1 | Вертикальный взлёт, старт с горизонтальной тягой |
| 2 | Короткий взлёт: ниже 5 км/ч тяга только горизонтально |
| 3 | Ниже 5 м тяга около 60° и выше: винты не бьют о землю (Blackfish) |
| 4 | Старт с вертикальной тягой (Xi'an) |

Управление на висении: `VTOLPitchInfluence` 3, `VTOLRollInfluence` 10, `VTOLYawInfluence` 6 (Blackfish). Анимация `thrustVector`.

**Прыжки и выброс:** `cargoCanEject = 1` для десантирования, `ejectSpeed[]` {x, y, z} м/с: Wipeout {0,60,0}, Blackfish {0,-2,0}.

### 7.6 Пилоны `[W]`

```cpp
class Components: Components {
  class TransportPylonsComponent {
    class pylons {
      class pylons1 {
        hardpoints[] = {"B_BOMB_PYLON"};
        attachment = "PylonPod_1Rnd_Missile_AA_04_F";
        maxweight = 560; priority = 2; bay = -1;
        UIposition[] = {0.1, 0.25};
        turret[] = {};                   // пусто = пилот
      };
      class pylons2: pylons1 { mirroredMissilePos = 1; }; // симметричный
    };
  };
};
```

| Где | Что нужно |
|---|---|
| p3d | Прокси пилонов, **номер = порядок в `class pylons`** |
| CfgNonAIVehicles | Класс прокси, `simulation = "pylonpod"` |
| CfgMagazines | `pylonWeapon` (обязателен), `hardpoints[]`, `model`, `count` |
| CfgWeapons | Магазин перечислен в `magazines[]` оружия |

- Магазин ставится, если **хотя бы один** `hardpoint` совпал с пилоном и вес не больше `maxweight`.
- Внутренний отсек: `class Bays`, у пилона `bay` = номер. Пуск только когда створка и пилон в фазе 1.
- `initSpeedY = -25`: отброс ракеты вниз при сходе.
- Анимации: `bay.X`, `pylonReadyPos.X`, `pylonIsEmpty.X`, `pylonReload.X`, `pylonRevolving.X`.

### 7.7 Катапульта `[W]`

Только одноместные самолёты, функция `BIS_fnc_planeEjection`.

1. Выключить старую: `driverCanEject`, `gunnerCanEject`, `cargoCanEject` = 0.
2. `class EjectionSystem`: `EjectionSeatEnabled = 1`, `EjectionDual = 0`, `EjectionSeatClass`, `CanopyClass`, `EjectionSeatHideAnim`, `CanopyHideAnim`, `EjectionSeatRailAnim`, `EjectionSeatPos`, `CanopyPos`, `EjectionParachute`, `EjectionSeatForce` (50), `CanopyForce` (30).
3. Memory: `pos_eject` (в составе выделения кресла), `pos_eject_canopy`.
4. model.cfg: `hide` для кресла и фонаря (`user`, `hideValue = 0.001`), `translation` для вылета кресла.
5. Кресло и фонарь: отдельные классы техники.

### 7.8 Узлы повреждений

**Самолёт `[W]`**

| Группа в HUD | Узлы | Что ломает |
|---|---|---|
| HULL | `HitHull` | Корпус |
| ENG | `HitEngine`, `HitEngine2` | Тяга; при двух двигателях по половине |
| FUEL | `HitFuel`, `HitFuel2` | Утечка: при уроне 0,9 останется 0,1 топлива |
| CTRL | `HitLAileron`, `HitRAileron`, `HitLCElevator`, `HitRElevator`, `HitLCRudder`, `HitRRudder` | Управление |
| INST | `HitAvionics` | HUD и шлем; **экраны в кабине сами не гаснут** |
| GEAR | **узла нет** | Шасси ломает PhysX при жёсткой посадке |

`LC` = левый или единственный. Других имён движок не знает: лишние баки связывать через `depends`.

**Заклинивание рулей.** Обычный источник не реагирует на повреждение, заменить:

| Было | Стало | Узел |
|---|---|---|
| `aileron` | `aileronLeftDamaged`, `aileronRightDamaged` | `HitLAileron`, `HitRAileron` |
| `elevator` | `elevatorLeftCenterDamaged`, `elevatorRightDamaged` | `HitLCElevator`, `HitRElevator` |
| `rudder` | `rudderLeftCenterDamaged`, `rudderRightDamaged` | `HitLCRudder`, `HitRRudder` |
| `aileronT`, `aileronB` | `aileronTLeftDamaged`, `aileronBLeftDamaged`, так же `Right` | элероны |

**Погасить экраны:**

```cpp
// config.cpp
class AnimationSources: AnimationSources {
  class HitAvionics {source = "Hit"; hitpoint = "HitAvionics";};
};
// model.cfg
class MFD_Damage_Hide {
  type = "hide"; source = "HitAvionics"; selection = "MFD_Damage_Hide";
  minValue = 0; maxValue = 1; hideValue = 0.5;
};
```

**Вертолёт `[S]`:** `HitHRotor` (несущий винт, тяга), `HitVRotor` (рулевой, вращение), `HitEngine`, `HitFuel`, `HitAvionics`.

Ориентир `armor` для авиации: 15–60 `[W]`, старое.

### 7.9 Вертолёт: модель RTD (XML) `[W]`

Нужна только для `helicopterRTD`. Работает, если расширенная модель включена у игрока. Самый трудоёмкий путь: требует реальных данных о машине.

**Осторожно:** документация версии 4.0 (Take On Helicopters), в Arma 3 версия 4.1.1. Известные отличия `[S]`: `maxPower` → `emergencyPowerHP`; у `DriveTrains` убраны пределы момента; переделан раздел управления. Брать за основу **ванильный XML**, а не эту схему.

```
<GenHeli600 version="1.0">
  MomentsOfInertia, Mass, CenterOfGravity   кг·м², кг, м
  Fuselage              подъём, сопротивление, моменты корпуса
  Engines               двигатели
  DriveTrains           трансмиссия
  ControlSystem         связь ручек с винтами
  Rotors                винты
  StabilizersAndWings   хвостовое оперение
  GroundContacts        колёса, полозья
</GenHeli600>
```

- **Оси: X вправо, Y вперёд, Z вверх.** Положения в метрах.
- **Винты:** несущий `FGRotorBladeElementTheory` (точнее), рулевой `FGRotorMomentumTheory` (дешевле).
  - Геометрия: `Position`, `Tilt` (плюс = вправо/назад), `Blades` (радиус, хорда, число), `Rotation clockwise`.
  - `DesignRPM`, `groundEffectFactor` (влияние земли), таблицы подъёма и сопротивления. **Углы атаки от -180 до 180, число Маха с 0.**
- **Двигатель** `ConstantRPMEngine`: сам держит обороты через ПИД.

```
Pmax = emergencyPower × плотность воздуха / 1,22406
Tmax = наименьшее из maxTorque и Pmax / обороты
```

- **Управление с винтами автоматически не связано.** Нужен компонент `GenericControlSystem`, который пишет в `MainRotor/theta0` (общий шаг), `A1`, `B1` (циклический), `TailRotor/theta0`. Значения **в радианах**.

| Орган | Диапазон из примера |
|---|---|
| Общий шаг | 6,5…20° |
| Поперечный | -13…9° |
| Продольный | -12…16° |
| Педали | 30…-30° |

- `FCSRotationDamper` гасит вращение: пример рыскание P=2, тангаж P=2, крен P=0,4.
- `FCSHelicopterAutoTrim` упрощает полёт для джойстика.
- Компоненты идут цепочкой: выход одного = вход следующего.
- **Колёса** `FGGroundContact200`: `springConstant` (Н/м), `damperConstant`, `maxCompression` (не больше длины подвески), `thresholdLoad` (Н, выше повреждение). Заднее управляемое: `inverseRotation = true`.

---

## 8. Этап 8. Башни и оружие

### 8.1 Параметры башни `[W]`

| Параметр | По умолчанию | Смысл |
|---|---|---|
| `body` / `gun` | `mainTurret` / `mainGun` | Классы анимаций поворота / подъёма |
| `animationSourceBody` / `animationSourceGun` | те же | Источники для них |
| `gunBeg` / `gunEnd` | пусто | Передняя / задняя точка ствола, **заполнить самому** |
| `missileBeg` / `missileEnd` | пример `spice rakety` / `konec rakety` | Передняя / задняя точка ракеты |
| `memoryPointGun` | пусто | Точка вылета для пулемёта |
| `memoryPointGunnerOptics` | пусто | Точка прицела |
| `minElev` / `maxElev` | -4 / 20 | Углы подъёма |
| `minTurn` / `maxTurn` | -360 / 360 | Углы поворота |
| `stabilizedInAxes` | 3 | 0 нет, 1 подъём, 2 поворот, 3 оба, 4 с креном |

### 8.2 Наследование `[W]`

- Новая башня: `class MainTurret: NewTurret {}`.
- Изменить унаследованную: `class MainTurret: MainTurret {}`, только если у родителя она есть.
- Башен нет: явно написать `class Turrets {};`.

### 8.3 Ловушки `[W]`

- `primaryGunner = 1` только у **одной** башни, иначе возможны вылеты.
- Командир: башня с наибольшим `commanding`.
- Ручные пулемёты нельзя скрывать до уничтожения всей машины: IK может уронить игру.
- IK рук: неверное имя кости или её скрытие роняет игру.

### 8.4 Цепочка вооружения `[W]`

```
CfgVehicles: weapons[], magazines[]
  → CfgWeapons: magazines[]
    → CfgMagazines: ammo, count
      → CfgAmmo
```

### 8.5 Откуда вылетает снаряд `[W]`

- `shotFromTurret = 1`: `gunBeg` / `gunEnd` башни. При 0: `memoryPointGun[]`.
- Ракеты башни: `missileBeg` / `missileEnd`.
- Уровень техники: `memoryPointLRocket` / `RRocket`, `memoryPointLMissile` / `RMissile`.

### 8.6 Прицеливание: `ballisticsComputer` `[W]`

| Значение | Что даёт |
|---|---|
| 1 | Автоматическое упреждение по цели сенсора |
| 2 | Ручная установка дальности |
| 4 | Метка упреждения |
| 8 | Точка падения |
| 16 | Система управления огнём (по лазеру) |

Значения складываются.

### 8.7 Суббоеприпасы `[W]`

| Параметр | Смысл |
|---|---|
| `submunitionAmmo` | Класс нового боеприпаса |
| `triggerOnImpact`, `triggerDistance`, `triggerTime` | Когда создать |
| `deleteParentWhenTriggered` | Удалить исходный |
| `submunitionInitialOffset[]` | Смещение: `{0,0,-0.2}` за 20 см до удара |
| `submunitionInitSpeed` | Скорость, м/с |
| `submunitionParentSpeedCoef` | Доля скорости исходного |
| `submunitionConeType[]`, `submunitionConeAngle` | Разлёт кассет |

---

## 9. Этап 9. Сенсоры, захват, контрмеры

### 9.1 Как устроено `[W]`

- Сенсоры включает `SensorsManagerComponent` внутри `Components` техники или боеприпаса.
- Сенсор (что видно) и захват (что можно взять) настраиваются отдельно.
- ИК видит цель после **6 секунд** работы двигателя.
- Активный радар включает игрок (Ctrl+R).
- `irLock`, `laserLock`, `nvLock`, `irScan...` при новых сенсорах **не работают**.

### 9.2 Сенсор `[W]`

```cpp
class SensorTemplateIR;               // корень config.cpp

// внутри класса техники; Components объявить у родителя
class Components: Components {
  class SensorsManagerComponent {
    class Components {
      class IRSensorComponent: SensorTemplateIR {
        class AirTarget {
          minRange = 500; maxRange = 5000;
          objectDistanceLimitCoef = -1; viewDistanceLimitCoef = -1;
        };
        class GroundTarget {
          minRange = 500; maxRange = 3000;
          objectDistanceLimitCoef = -1; viewDistanceLimitCoef = -1;
        };
        angleRangeHorizontal = 60; angleRangeVertical = 60;
        animDirection = "mainTurret";
      };
    };
  };
};
```

| Параметр | Смысл |
|---|---|
| `AirTarget` / `GroundTarget` | Дальность по цели на фоне неба / земли |
| `minRange` | **Не мёртвая зона**: дальность не опустится ниже |
| `...LimitCoef` | -1: не зависит от дальности прорисовки |
| `animDirection` | За чем следует сенсор; пусто = корпус |
| `min/maxTrackableSpeed`, `min/maxTrackableATL` | Пределы скорости и высоты цели |
| `nightRangeCoef`, `maxFogSeeThrough` | Ночь и туман |
| `groundNoiseDistanceCoef` | Потеря цели у земли |

Шаблоны: `SensorTemplate` + `IR`, `Visual`, `ActiveRadar`, `PassiveRadar`, `Laser`, `Man`, `NV`, `DataLink`, `AntiRadiation`.

### 9.3 Ракета (CfgAmmo) `[W]`

| Параметр | Смысл |
|---|---|
| `airLock` | 2 только воздух, 1 воздух и земля, 0 не по воздуху |
| `missileLockCone` | Конус захвата, 50 у базовой |
| `missileLockMinDistance` / `MaxDistance` | Пределы дальности захвата |
| `missileLockMaxSpeed` | Предел скорости цели, м/с. В примере вики 42: самолёт с таким значением не захватить |
| `missileKeepLockedCone` | Конус удержания в полёте |
| `autoSeekTarget` | 0: нужен захват до пуска |
| `lockType` | 0 «выстрелил и забыл» |
| `cmImmunity` | 0–1, стойкость к ловушкам |
| `maneuvrability` | 20 базовая; **выше 30–33 ракета закручивается** |
| `trackLead`, `trackOversteer` | 1 упреждение; 1 летит прямо в цель |
| `weaponLockSystem` | Тип наведения, битовая маска (9.5) |
| `weaponType` | Группа оружия: `missileAA`, `missileAT`, `rocket`, `bomb`, `cannon` |
| `initTime`, `thrust`, `thrustTime` | Задержка двигателя, тяга (м/с²), время |
| `fuseDistance` | **Ближе этой дистанции взрыв без урона** |

### 9.4 Оружие и место `[W]`

| Параметр | Значение |
|---|---|
| `canLock` (оружие) | 2 |
| `weaponLockDelay` | Секунд до захвата, обычно 3 |
| `lockAcquire` | 1 сам берёт ближайшую; **0 игрок выбирает цель сам** |
| `lockingTargetSound[]`, `lockedTargetSound[]` | Звук; только у ракет |
| `canUseScanners` (башня) | **0: место не может пользоваться сенсорами** |
| `allowTabLock` (башня) | 1 перебор целей клавишей |
| `gunnerCanSee` | Должно включать 1 (радар): `1+4+16` |
| `radarType` | **ИИ использует сенсоры только при 1, 2 или 4** |
| `showAllTargets` | 2 показывать цели всех сенсоров |

Техника как цель: `irTarget`, `radarTarget`, `visualTarget` и `...TargetSize` (множитель дальности, до 2).

### 9.5 Контрмеры `[W]`

| Значение | Система |
|---|---|
| 1 | Визуальная |
| 2 | ИК |
| 4 | Лазер |
| 8 | Радар |
| 16 | Подлёт ракеты |

Значения складываются.

| Параметр | Где | Смысл |
|---|---|---|
| `weaponLockSystem` | боеприпас, оружие | Чем наводится |
| `lockDetectionSystem` | техника | Какой захват замечает |
| `incomingMissileDetectionSystem` | техника | Какую ракету замечает |
| `countermeasureActivationRadius` | техника | 2000 м наземная, 10000 м авиация |

### 9.6 Дымы `[W]`

| Параметр | Смысл |
|---|---|
| `smokeLauncherGrenadeCount` | Гранат за пуск |
| `smokeLauncherVelocity` | Скорость, м/с |
| `smokeLauncherAngle` | Сектор, градусы |
| `smokeLauncherOnTurret` | 1 с башни, 2 с корпуса (описано нечётко) |
| `gunnerHasFlares` | Место может пускать |

---

## 10. Этап 10. Броня и повреждения

### 10.1 Как это работает `[W]`

**Прямое попадание** должно пройти и Fire Geometry, и сферу узла. **Взрыву достаточно достать до сферы.**

| Параметр | Где | Смысл |
|---|---|---|
| `armor` | техника | Базовая броня |
| `armorStructural` | техника | Делит урон, уходящий в общий |
| `armor` | узел | Множитель базовой: 80 × 3 = 240 |
| `passThrough` | узел | Доля урона, идущая в общий, 0–1 |
| `minimalHit` | узел | Слабее этого: **не накапливается совсем** |
| `explosionShielding` | узел | **Множитель взрыва.** 0,5 = вдвое меньше, 3 = втрое больше |
| `radius` | узел | Размер сфер. **Больше = меньше урона** |
| `name` | узел | Точки в Hit-points LOD |
| `visual` | узел | Что темнеет; имя нужно и в `sections[]` |
| `depends` | узел | Зависимость от других узлов. Сбросить: `"0"`, не пустая строка |

### 10.2 Материалы Fire Geometry `[W]`

Папка `A3\Data_F\Penetration`.

| Материал | Поведение |
|---|---|
| `armour.rvmat` | Эквивалент катаной брони, толщина по геометрии |
| `armour_plate_16mm.rvmat` | Фиксированные 16 мм |
| `armour_plate.rvmat` | Фиксированные 30 мм |
| `armour_plate_medium.rvmat` | Фиксированные 80 мм |
| `armour_plate_heavy.rvmat` | Фиксированные 110 мм |

Компоненты с plate-материалами **не останавливают снаряд после пробития**. Внутри корпуса добавить пластину-ловушку.

### 10.3 Четыре правила `[W]`

1. Детали Fire Geometry не пересекаются.
2. Между разными типами (броня, двигатель, боеукладка) зазор около 25 см.
3. Узел равномерно заполнен сеткой точек Hit-points, ничего не торчит за сферы `radius`.
4. Сферы могут пересекаться, но касаются только одного типа узла.

**Точки Hit-points `[W]`:** ставить **внутри** Fire Geometry, а не на поверхности, иначе их достаёт любой взрыв. Лучше мало точек с большим радиусом: для двигателя 1×1×3 по 0,5 м вместо 3×3×9 по 0,2; для крыла ряд 1×5 по 0,2.

Нарушение даёт урон без пробития, протекание урона в соседний узел и разный урон под разными углами. Радиус лучше один для всех.

### 10.4 Пробитие `[W]`

```
мм = скорость × caliber × пробиваемость / 1000
```

Пробиваемость: катаная сталь 15, бетон 80, тело 250.

Другие параметры боеприпаса: `hit`, `indirectHit`, `indirectHitRange`, `explosive` (доля взрыва, 0–1), `fuseDistance` (ближе взрыв без урона), `warheadName` (`HE`, `AP`, `HEAT`, `TandemHEAT`) `[S]`.

### 10.5 Узлы наземной техники `[W]`

- Корпус: `HitHull` (взрыв выше 0,9), `HitEngine`, `HitLTrack`, `HitRTrack`.
- Башня, в её классе: `HitTurret` (поворот), `HitGun` (подъём).
- Авиация: раздел 7.8.

### 10.6 Решётка и ДЗ `[W]`

С ACE Vehicle Damage работает иначе: раздел 14.5.

```cpp
class HitSLAT_left_1 {
  simulation = "Armor_SLAT";       // или Armor_ERA_Heavy
  armorComponent = "cage_left_1";  // Fire Geometry: пробитие
  name = "cage_left_1_point";      // Hit-points LOD: взрыв
  armor = -200;                    // минус = абсолютное значение
  minimalHit = 0.3; passThrough = 0;
  explosionShielding = 2; radius = 0.25; visual = "-";
};
```

Множители `Armor_ERA_Heavy`, целый блок → разрушенный:

| Боеприпас | Урон | Скорость |
|---|---|---|
| AP | 1 | 0,65 → 1 |
| HE | 0,1 → 1 | 1 |
| HEAT | 1 | 0,25 → 1 |
| TandemHEAT | 1 | 0,65 → 1 |

Эффект подрыва: подкласс `DestructionEffects`, у хитпоинта `type = "ARMOR_ERA"`.

### 10.7 Материалы повреждений `[W]`

```cpp
class Damage {
  tex[] = {};
  mat[] = {
    "ach\vehicle\data\hull.rvmat",          // 0-50 %
    "ach\vehicle\data\hull_damage.rvmat",   // 50-99 %
    "ach\vehicle\data\hull_destruct.rvmat"  // 100 %
  };
};
```

- `mat[]` **строго тройками**. Сбитая тройка сдвигает все следующие.
- Нет среднего материала: повторить первый.
- Имя `zbytek` из старых уроков: весь корпус. После правок модели переназначать.

### 10.8 Обломки `[W]`

1. В модели обломков те же имена выделений (`camo1`).
2. Своя запись в model.cfg с `sections[]`.
3. Прокси:

```cpp
class CfgNonAIVehicles {
  class ProxyRetex;
  class ProxyACH_Vehicle_wreck: ProxyRetex {   // Proxy + имя p3d
    model = "\ach\vehicle\ACH_Vehicle_wreck.p3d";
    hiddenSelections[] = {"camo1"};
  };
};
```

---

## 11. Этап 11. Свет и экраны

### 11.1 Фары `[W]`

| Параметр | Где лежит имя |
|---|---|
| `position`, `direction` | Memory: `LightCarHeadL01`, `LightCarHeadL01_end` |
| `hitpoint` | Hit-points LOD |
| `selection` | Визуальные LOD, нужно для блика |

Числа из примера вики, для машины подбирать:

```cpp
class Reflectors {
  class Left {
    position = "LightCarHeadL01"; direction = "LightCarHeadL01_end";
    hitpoint = "Light_L"; selection = "Light_L";
    color[] = {7000,7500,10000}; ambient[] = {70,75,100}; // тысячи, не 0-1
    intensity = 50; size = 1;
    innerAngle = 15; outerAngle = 65; coneFadeCoef = 10;  // полный угол, до 180
    useFlare = 1; flareSize = 0.1; flareMaxDistance = 250; dayLight = 0;
    class Attenuation {
      start = 0; constant = 0; linear = 1; quadratic = 1;
      hardLimitStart = 100; hardLimitEnd = 200;           // дальность, м
    };
  };
  class Right: Left {
    position = "LightCarHeadR01"; direction = "LightCarHeadR01_end";
    hitpoint = "Light_R"; selection = "Light_R";
  };
};
aggregateReflectors[] = {{"Left","Right"}}; // объединить ради FPS
```

Фара не светит: проверить, не стоят ли в `color[]` старые значения 0–1.

### 11.2 Зеркала и экраны `[W]`

- Текстура в модели: `#(argb,256,512,1)r2t(rendertarget0,1.0)`.
- config.cpp: `class RenderTargets` → `renderTarget = "rendertarget0"`, внутри `class CameraView1` с `pointPosition`, `pointDirection`, `fov`.
- `renderVisionMode`: 0 обычный, 1 ПНВ, 2 тепловизор, 3 цвет, 4 зеркало.

### 11.3 UV-анимации `[W]`

Двигают текстуру (цепи, экраны). Задаются в **config.cpp**, работают с **секциями**, а не костями.

```cpp
class UVAnimations {
  class Screen_01 {
    type = "translation";      // ещё rotate (center, angle0/1) и scale (center, scale0/1)
    source = "Screen_src";     // AnimationSources или встроенный
    sourceAddress = "loop";
    section = "camo1";         // из sections[]
    minValue = 0; maxValue = 1;
    offset0[] = {0,0}; offset1[] = {0,1};
  };
};
```

- Из скрипта: `animateSource` и `animationSourcePhase`. **`animate` не работает.**
- Несколько анимаций одной секции складываются, порядок важен.
- Привязка к колесу: источник `source = "wheel"; wheel = "RR";`.
- Гусеницам обычно достаточно `selectionLeftOffset` / `selectionRightOffset` (выделению нужен rvmat) и `tracksSpeed`.

### 11.4 Номера `[W]`

Секция `spz` в model.cfg и грань в визуальном LOD. Формат в `class PlateInfos`, до 15 символов.

---

## 12. Этап 12. Сборка

`[W]`:

- Каждое выделение из `CfgModels` становится **отдельной секцией**.
- Модели прокси, текстуры и rvmat должны быть доступны при бинаризации.
- Несколько `#include`-файлов допустимы, но `CfgModels` и `CfgSkeletons` держать в `model.cfg` или `<имя p3d>.cfg`, в папке p3d или выше `[S]`.
- 30 и более LOD могут уронить binarize `[S]`.
- Правка model.cfg требует пересборки.

---

## 13. Этап 13. Проверка

### 13.1 Команды

```sqf
// Оружие и магазины
[cursorObject weaponsTurret [0], magazinesAllTurrets cursorObject]
// Выделения по LOD
copyToClipboard str (cursorObject selectionNames "Memory")
copyToClipboard str (cursorObject selectionNames "HitPoints")
// Фазы анимаций
copyToClipboard str (animationNames cursorObject apply {[_x, cursorObject animationPhase _x]})
// Узлы и урон
copyToClipboard str getAllHitPointsDamage cursorObject
// Случайное навесное, в том числе унаследованное
copyToClipboard str getArray (configOf cursorObject >> "animationList")
// Пилоны
copyToClipboard str getPylonMagazines cursorObject
// Просмотр конфигов
[] call BIS_fnc_configViewer
```

### 13.2 Чек-лист

**Модель**
- [ ] Geometry замкнутая, выпуклая, с массой; Geometry PhysX без массы
- [ ] Fire Geometry: материал на каждом компоненте, меньше 3500 точек, прокси экипажа
- [ ] Memory и Hit-points: все имена из config.cpp
- [ ] Edit LOD удалены, LOD меньше 30

**Материалы**
- [ ] Суффиксы верны, имена латиницей, одна точка
- [ ] Пути в rvmat существуют, нормали DirectX

**model.cfg**
- [ ] Имя класса = имя p3d
- [ ] `sections[]` содержит все `hiddenSelections`
- [ ] У каждой `selection` есть кость, у каждой оси две точки

**config.cpp**
- [ ] Магазины подходят к оружию, `weapon` в AnimationSources совпадает
- [ ] Один `primaryGunner`
- [ ] Унаследованный `animationList[]` проверен

**В игре: вся техника**
- [ ] Каждое оружие, башня на 0° и 90°
- [ ] Обстрел каждой стороны, вид повреждений и обломков
- [ ] 60 секунд после спавна без изменений вида
- [ ] День, ночь, тепловизор; посадка на все места
- [ ] RPT без ошибок; повтор на выделенном сервере

**Наземная**
- [ ] Максимальная скорость, поворот на месте, склон, вода

**Авиация**
- [ ] Взлёт, посадка, висение; уборка шасси
- [ ] Каждый пилон: подвеска, пуск, вид пустого
- [ ] Ловушки, предупреждение о ракете, катапульта
- [ ] Повреждение каждого руля, двигателя, бака, авионики
- [ ] ИИ взлетает и садится

### 13.3 Симптомы

| Симптом | Где смотреть | Раздел |
|---|---|---|
| Анимация не работает | Имя кости, `source`, AnimationSources | 4, 5.2 |
| Снаряд вылетает не оттуда | Точки в Memory | 8.5 |
| Оружие не стреляет | Цепочка магазинов | 8.4 |
| Цель не видна | Сенсор, двигатель цели | 9.1, 9.2 |
| Цель видна, нет захвата | `canLock`, `airLock`, `missileLock...`, `lockAcquire` | 9.3, 9.4 |
| ИИ не использует сенсоры | `radarType` | 9.4 |
| Ракета крутится | `maneuvrability` выше 30 | 9.3 |
| Попадание в упор без урона | `fuseDistance` | 10.4 |
| Урон без пробития | Пересечения Fire Geometry и сфер | 10.3 |
| Узел ломается от взрывов рядом | `explosionShielding` | 10.1 |
| Экипаж неуязвим | Прокси в Fire Geometry | 2.2 |
| Машину подбрасывает | Ствол в Geometry PhysX | 2.2 |
| Танк едет 10 км/ч | Размер и линия колёс | 6.2 |
| Раскачка, переворот | Подвеска | 6.3 |
| Тормозит на переключениях | `latency` | 6.4 |
| Винт не крутится | `rotorH`, `loop` | 7.3 |
| Самолёт летит не так | Таблица настройки | 7.5 |
| `stallSpeed` не действует | `stallSpeedForced` | 7.5 |
| Подбитый руль двигается | Источники `...Damaged` | 7.8 |
| Экраны горят при разбитой авионике | Анимация `HitAvionics` | 7.8 |
| Вертолёт RTD не слушается | `GenericControlSystem` | 7.9 |
| Шасси наоборот | `gear`: 0 выпущено | 7.2 |
| Магазин не ставится на пилон | `hardpoints[]`, `maxweight` | 7.6 |
| Ракета не сходит из отсека | Створка и пилон в фазе 1 | 7.6 |
| Часть корпуса невидима | `hiddenSelections` без текстуры | 5.3 |
| Камуфляж не меняется | `sections[]` | 5.3 |
| Выпуклое выглядит вогнутым | Нормали не DirectX | 3.3 |
| Неправильный блеск | Каналы SMDI, френель | 3.2, 3.4 |
| Фара не светит | `color[]` в значениях 0–1 | 11.1 |
| Вылет игры | Два `primaryGunner`, IK, пустое выделение | 8.3, 2.2 |

---

## 14. Поддержка ACE3 `[A]`

### 14.1 Принцип: мод работает и без ACE

| Что добавляем | Куда |
|---|---|
| Простые параметры `ace_... = число` или массив | В основной конфиг. Без ACE их никто не читает |
| Наследование от классов ACE | **Отдельный PBO** |

```cpp
// ach_vehicle_ace\config.cpp
class CfgPatches {
  class ACH_Vehicle_ACE {
    name = "ACH Vehicle - ACE"; author = "ACH";
    requiredVersion = 2.14;
    requiredAddons[] = {"ACH_Vehicle", "ace_missileguidance"};
    skipWhenMissingDependencies = 1;  // нет ACE: PBO молча пропускается
    units[] = {}; weapons[] = {};
  };
};
```

В `requiredAddons[]` указывать только те модули ACE, от которых наследуем. Имя: `ace_` + папка модуля.

### 14.2 Что меняет ACE

| Модуль | Что вносит | По умолчанию | Нужно от нас |
|---|---|---|---|
| Vehicle Damage | Урон по узлам и типу боеприпаса вместо «полоски здоровья» | **выключен** | Имена узлов, решётки, ДЗ |
| Cook-off | Пожар двигателя, детонация боекомплекта | включён | Вероятности |
| Missile Guidance | Своё наведение ракет | для ракет с его классом | Класс в CfgAmmo |
| FCS | Ручной замер дальности, упреждение | для башен с параметром | Параметры башни |
| Overpressure | Реактивная струя и дульная волна | - | Параметры оружия |
| Cargo | Погрузка ящиков, колёс | включён | Вместимость |
| Repair | Замена колёс и гусениц, ремонт узлов | включён | Точки Hit-points |
| Refuel, Rearm | Заправка шлангом, перевооружение | включён | Объёмы |
| Hearing | Оглушение | включён | Тип шумоизоляции |
| Fastroping | Спуск по тросам | для вертолётов с параметром | Точки тросов |

Перегрев стволов ACE описан для ручного оружия, к технике не относится.

### 14.3 Урон: на кого действует

| Базовый класс | Vehicle Damage |
|---|---|
| Наследник `Tank` | Да |
| Наследник `Wheeled_APC_F` | Да |
| Наследник `Car` (грузовики, MRAP) | Только с настройкой «урон для машин», она выключена |
| Авиация | Нет |

**Колёсный БТР наследовать от `Wheeled_APC_F`**, а не от `Car_F`: иначе ACE его не увидит.

При включённом модуле движок урон не применяет: ACE считает его сам. Пробитие Fire Geometry по-прежнему считает движок, поэтому раздел 10 остаётся в силе. **Свой обработчик `HandleDamage` на технике не ставить.**

### 14.4 Урон: имена узлов

ACE узнаёт узлы **по имени**:

| Узел | Имена |
|---|---|
| Корпус | `HitHull`, `HitBody` |
| Двигатель | `HitEngine` |
| Топливо | `HitFuel` |
| Гусеницы | `HitLTrack`, `HitRTrack` |
| Колёса | `HitLFWheel`, `HitLF2Wheel`, `HitLMWheel`, `HitLBWheel`; справа `HitRFWheel`, `HitRF2Wheel`, `HitRMWheel`, `HitRBWheel` |
| Башня, орудие | `HitTurret`, `HitGun` или узел с `isTurret = 1` / `isGun = 1` |
| Решётка, ДЗ | Любые, перечислить в массивах |
| Нестандартные | `ace_vehicle_damage_hitpointAlias[] = {{"hull", {"HitAmmo"}}};` |

Узел с другим именем ACE **игнорирует**.

### 14.5 Решётка и ДЗ в ACE

```cpp
ace_vehicle_damage_slatHitpoints[] = {"HitSLAT_left_1", "HitSLAT_left_2"};
ace_vehicle_damage_eraHitpoints[]  = {"HitERA_front_1"};
```

Что происходит с целой секцией (по коду):

| Боеприпас | Решётка | ДЗ |
|---|---|---|
| HEAT | Разрушена, **машина цела** | Разрушена, **машина цела** |
| TandemHEAT | Разрушена, снаряд прошёл | Разрушена, снаряд прошёл |
| AP | Разрушена, снаряд прошёл | Разрушена, снаряд прошёл |
| HE | Повреждена от 50 %, снаряд прошёл | Почти не страдает |

- Прочность `armor` узла на это **не влияет**: секция держит один HEAT.
- Тип берётся из `warheadName` боеприпаса. **Не указан: защита не сработает как надо.**
- Нужны все требования раздела 10.6: попадание сначала должно зарегистрировать движок.

### 14.6 Пожар и боекомплект

| Параметр | Умолчание |
|---|---|
| `ace_vehicle_damage_hullDetonationProb` | 0,2 |
| `ace_vehicle_damage_turretDetonationProb` | 0,2 |
| `ace_vehicle_damage_engineDetonationProb` | 0,2 |
| `ace_vehicle_damage_hullFireProb` | 0,5 |
| `ace_vehicle_damage_turretFireProb` | 0,2 |
| `ace_vehicle_damage_engineFireProb` | 0,5 |
| `ace_vehicle_damage_detonationDuringFireProb` | 0,2 |
| `ace_vehicle_damage_canHaveFireRing` | 0: кольцо огня |
| `ace_cookoff_canHaveFireJet` | 1: столб огня |
| `ace_vehicle_damage_turret[]` | Класс отлетающей башни и смещение |

Диапазон вероятностей 0–1. Наследникам `Tank_F` и `Wheeled_APC_F` уже заданы.

**Подбор:** боекомплект в башне без перегородки: башня 0,4–0,7. Вынесенный боевой модуль: башня 0. ЗСУ в ACE: детонация 0,4, пожар 0,7–0,8.

Боеприпас: `ace_vehicle_damage_incendiary` 0–1 (HEAT 1, HE 0,3, AP 0,1).

### 14.7 Ракеты

```cpp
class ace_missileguidance_type_Stinger;   // корень, отдельный PBO
class CfgAmmo {
  class M_70mm_SAAMI;
  class ACH_Missile_AA: M_70mm_SAAMI {
    maneuvrability = 0;             // рулит ACE, а не движок
    missileLockMaxSpeed = 2000;
    missileLockCone = 3; missileKeepLockedCone = 45;
    missileLockMinDistance = 250; missileLockMaxDistance = 5000;
    class ace_missileguidance: ace_missileguidance_type_Stinger {
      enabled = 1;
    };
  };
};
```

- `class ace_missileguidance` писать **в каждом классе боеприпаса**: унаследованный ACE не принимает.
- `maneuvrability = 0` без ACE даст **неуправляемую** ракету. Поэтому только в отдельном PBO.
- Для ручного наведения (TOW): `manualControl = 0`.

| Тип | Готовые классы `ace_missileguidance_type_...` |
|---|---|
| ЗУР | `Stinger`, `Igla`, `Strela`, `Redeye`, `RBS70`, `RAM`, `ESSM`, `Patriot`, `S400` |
| ПТУР | `TOW`, `Milan`, `Hot`, `Javelin`, `Nlaw`, `Dragon`, `Kornet`, `Konkurs`, `Fagot`, `Metis`, `Malyutka`, `Shturm`, `Ataka`, `Refleks`, `Vikhr` |
| Авиация | `Sidewinder`, `AMRAAM`, `ASRAAM`, `R73`, `R77`, `Hellfire`, `Maverick`, `Dagr`, `KH25`, `KH29` |
| Бомбы | `Paveway`, `Jdam`, `KAB` |

ИИ пользуется этим наведением, только если так выставлена настройка сервера.

### 14.8 Прицел и оружие

**СУО ACE**, в классе башни:

```cpp
ace_fcs_Enabled = 1;
ace_fcs_MinDistance = 200; ace_fcs_MaxDistance = 5500; ace_fcs_DistanceInterval = 5;
discreteDistance[] = {}; discreteDistanceInitIndex = 0; // отключить ванильную шкалу
```

Вместе с `discreteDistance[] = {}` без ACE пропадёт установка дальности, поэтому **в отдельный PBO**. Снаряд с подрывом на дальности: `ace_fcs_Airburst = 1` в CfgAmmo.

**Дульная волна и струя**, в классе оружия:

| | Угол | Дальность | Урон | Доп. |
|---|---|---|---|---|
| Пушка `ace_overpressure_...` | `angle = 90` | `range = 50` | `damage = 0.85` | `offset = 1` |
| ПТУР | `angle = 60` | `range = 15` | `damage = 0.8` | `backblast = 1` |

Открытая машина с РСЗО: `ace_overpressure_noReflection = 1`, иначе струя ранит наводчика.

**Командир берёт управление башней:** `ace_hunterkiller = 1;`, места нестандартные: `ace_hunterkiller[] = {{{0},1},{{0,0},3}};` (1 смотреть, 2 перехватывать, 3 оба).

**Громкость скорострельной пушки:** `ace_hearing_maxLoudness = 2` в CfgMagazines.

### 14.9 Груз, ремонт, снабжение

```cpp
// Груз
ace_cargo_space = 4;             // вместимость; hasCargo уже есть у машин и танков
class ace_cargo {                // груз с завода
  class cargo { class wheels { type = "ACE_Wheel"; amount = 2; }; };
};
// Ремонт
ace_repair_spareWheels = 2;      // запасные колёса, по умолчанию 1
ace_repair_spareTracks = 1;
ace_repair_canRepair = 1;        // только ремонтная машина
// Топливо
ace_refuel_fuelCapacity = 300;   // бак, литры
ace_refuel_fuelCargo = 3000;     // только заправщик
ace_refuel_hooks[] = {{0.38,-3.17,-0.7}};
// Боекомплект
ace_rearm_defaultSupply = 1200;  // только машина снабжения
```

Ориентиры `ace_cargo_space`: легковая и танк 4, грузовик 8, большой кузов 25–30, фургон 50.

**Ремонт берёт точки из Hit-points LOD.** Колесо: выделение колеса должно стоять **на самом колесе**, там появится действие. Своё положение: `ace_repair_hitpointPositions[]`.

Свой боеприпас для перевооружения: `ace_rearm_caliber` в CfgAmmo, если не наследуется от ванильного.

### 14.10 Экипаж

**Слух** зависит от ванильного `attenuationEffectType`:

| Значение | Доля шума, доходящая до экипажа |
|---|---|
| `TankAttenuation` | 0,1 |
| `MrapAttenuation` | 0,2 |
| `HeliAttenuation` | 0,3 |
| `CarAttenuation` | 0,3–0,5 по броне |
| `SemiOpenCarAttenuation`, `SemiOpenHeliAttenuation` | 0,6 |
| `OpenHeliAttenuation` | 0,9 |
| `OpenCarAttenuation` или **не задано** | 1 |

Не задано: экипаж глохнет от собственной пушки. Для места: `soundAttenuationTurret`, `disableSoundAttenuation`.

**Прочее:**

- Санитарная машина: `attendant = 1`.
- Запуск двигателя: `ace_vehicles_engineStartDelay = 2` секунды.
- Смотровые приборы для десанта: `class ace_viewports` (камера `camLocation`, направление `camAttach`, роли `roles[]`).

**Снимаемое навесное.** Игрок снимает рюкзак или запаску с машины:

```cpp
class ace_interaction_anims {
  class hide_bags_src {                 // имя из AnimationSources
    phase = 1;                          // фаза после действия
    selections[] = {"bags"};            // где действие
    items[] = {"B_AssaultPack_khk"};    // что выдать
    name = "Снять рюкзаки"; duration = 10;
  };
};
```

### 14.11 Авиация

```cpp
// Спуск по тросам
ace_fastroping_enabled = 1;             // 2 = нужна навесная балка FRIES
ace_fastroping_ropeOrigins[] = {"ropeOriginLeft", "ropeOriginRight"}; // точки Memory
ace_fastroping_onPrepare = "ace_fastroping_fnc_onPrepareCommon";
ace_fastroping_onCut     = "ace_fastroping_fnc_onCutCommon";
// Балка: ещё ace_fastroping_friesType = "ACE_friesAnchorBar"; и friesAttachmentPoint[]
// Кто сбрасывает груз в полёте
ace_cargo_loadmasterTurrets[] = {{1}};
```

- Готовые функции открывают двери с **ванильными именами анимаций**. Называть так же.
- Перегрузки, предупреждение о захвате, смена подвесок работают без наших параметров. Подвески: правила раздела 7.6.
- Vehicle Damage на авиацию не действует: повреждения по разделу 7.8.

### 14.12 Проверка с ACE

- [ ] Мод запускается **без ACE** без ошибок
- [ ] С ACE: Vehicle Damage включён и выключен
- [ ] HEAT и тандем в решётку, ДЗ, голый борт
- [ ] Пробитие корпуса, башни, двигателя: пожар, детонация
- [ ] Ракета: захват, пуск, ИИ
- [ ] Замена каждого колеса и гусеницы
- [ ] Погрузка, заправка, перевооружение
- [ ] Выстрел пушки: экипаж не глохнет, пехота рядом страдает
- [ ] Вертолёт: тросы, двери, сброс груза

| Симптом | Причина |
|---|---|
| Машину не берёт Vehicle Damage | Базовый класс (14.3) |
| Решётка не работает с ACE | Массив, `warheadName` (14.5) |
| Узел не ломается | Имя узла (14.4) |
| Ракета летит прямо | `ace_missileguidance` унаследован (14.7) |
| Ракета неуправляема без ACE | `maneuvrability = 0` не в том PBO (14.7) |
| Нет действия у колеса | Точки Hit-points (14.9) |
| Экипаж глохнет | `attenuationEffectType` (14.10) |
| Нет тросов | `ropeOrigins[]` (14.11) |

---

## Приложение А. Правила для линтера

1. Точки башен есть в Memory.
2. `weapon` в AnimationSources есть у машины; имя не совпадает со встроенным источником.
3. У каждой анимации есть `source`, кость и ось из двух точек.
4. Магазины подходят к оружию; `pylonWeapon` есть у магазинов пилонов.
5. `hiddenSelections[]` есть в `sections[]` и p3d; число текстур совпадает.
6. `armorComponent` есть в Fire Geometry, `name` в Hit-points.
7. `Damage.mat[]` делится на 3, файлы существуют.
8. Super: стадия 1 `_no`/`_nohq`, стадия 5 `_smdi`, пути существуют.
9. Имена текстур: латиница, одна точка, известный суффикс.
10. Одинаковые файлы по разным путям: предупреждение.
11. LOD меньше 30, граней меньше с каждым визуальным LOD.
12. `model.cfg` и `<папка>.cfg` в одной папке: ошибка.
13. `animationList[]` вместе с унаследованным: вывести.
14. Управляемые ракеты: `canLock = 2`, нужный `airLock`, сенсоры.
15. `carx`: `boneName` = колесо; `tankx`: подвеска.
16. Сумма `sprungMass` = масса; `latency` больше `switchTime`; передачи по убыванию.
17. Прокси пилонов: число и номера = `class pylons`.
18. Класс прокси обломков = `Proxy` + имя p3d.
19. `section` из UVAnimations есть в `sections[]`.
20. Один `primaryGunner`.
21. Самолёт: нет `stallSpeed` без `stallSpeedForced`, нет `driveOnComponent`, нет узла `HitGear`.
22. `depends` не пустая строка; каждое `visual` есть в `sections[]`.
23. Узлы рулей есть: анимации используют источники `...Damaged`.
24. ACE: основной PBO не наследует классы `ace_`; PBO поддержки имеет `skipWhenMissingDependencies = 1`.
25. ACE: имена в `slatHitpoints[]` и `eraHitpoints[]` есть в HitPoints; все узлы с `Armor_SLAT` и `Armor_ERA...` перечислены.
26. ACE: `class ace_missileguidance` объявлен прямо в боеприпасе; `maneuvrability = 0` и пустой `discreteDistance[]` только в PBO поддержки.
27. ACE: задан `attenuationEffectType`; у кумулятивных боеприпасов есть `warheadName`.
28. ACE: колёсный БТР наследует `Wheeled_APC_F`; имена узлов из таблицы 14.4.

---

## Приложение Б. Источники и пробелы

**По PDF:** [Model Config](https://community.bistudio.com/wiki/Model_Config), [Sensors](https://community.bistudio.com/wiki/Arma_3:_Sensors_Config_Reference), [Targeting](https://community.bistudio.com/wiki/Arma_3:_Targeting_Config_Reference), [CfgAmmo](https://community.bistudio.com/wiki/CfgAmmo_Config_Reference), [CfgVehicles](https://community.bistudio.com/wiki/CfgVehicles_Config_Reference), [Cars](https://community.bistudio.com/wiki/Arma_3:_Cars_Config_Guidelines), [Vehicle Handling](https://community.bistudio.com/wiki/Arma_3:_Vehicle_Handling_Configuration), [Weapon Guidelines](https://community.bistudio.com/wiki/Arma_3:_Weapon_Config_Guidelines), [RVMAT basics](https://community.bistudio.com/wiki/RVMAT_basics), [Vehicle Customisation](https://community.bistudio.com/wiki/Arma_3:_Vehicle_Customisation), [Named Properties](https://community.bistudio.com/wiki/Arma_3:_Named_Properties), [UVAnimations](https://community.bistudio.com/wiki/Arma_3:_UVAnimations), [Plane class config](https://community.bistudio.com/wiki/Arma_3:_CfgVehicles_Plane_class_config_reference), [Jets Hitpoints](https://community.bistudio.com/wiki/Arma_3:_Jets_Hitpoint_Configuration), [Helicopter Flight Model XML](https://community.bistudio.com/wiki/Helicopter_Flight_Model_Config_(XML)).

**По пересказу сохранённых копий:** [Damage Enhancement](https://community.bistudio.com/wiki/Arma_3_Damage_Enhancement), [Turret](https://community.bistudio.com/wiki/Turret_Config_Reference), [LOD](https://community.bistudio.com/wiki/LOD), [Tanks](https://community.bistudio.com/wiki/Arma_3:_Tanks_Config_Guidelines), [Vehicle Hitpoint Creation](https://community.bistudio.com/wiki/Arma_3:_Vehicle_Hitpoint_Creation), [CfgWeapons](https://community.bistudio.com/wiki/CfgWeapons_Config_Reference), [Super shader](https://community.bistudio.com/wiki/Super_shader), [TexView 2](https://community.bistudio.com/wiki/TexView_2_Manual), [HQ Normal Maps](https://community.bistudio.com/wiki/HQ_Normal_Maps), [Multimaterial](https://community.bistudio.com/wiki/Multimaterial), [Vehicle Damage, 2008](https://community.bistudio.com/wiki/Vehicle_Damage), [Wrecks](https://community.bistudio.com/wiki/Arma_3:_Setting_Textures_for_Wrecks), [Section Count](https://community.bistudio.com/wiki/Section_Count), [Binarize](https://community.bistudio.com/wiki/Binarize), [Oxygen 2](https://community.bistudio.com/wiki/Oxygen_2_-_Manual), [Megalist](https://community.bistudio.com/wiki/Config_Properties_Megalist), [Countermeasures](https://community.bistudio.com/wiki/Arma_3:_Countermeasures), [Vehicle Loadouts](https://community.bistudio.com/wiki/Arma_3_Vehicle_Loadouts), [Plane Ejection](https://community.bistudio.com/wiki/BIS_fnc_PlaneEjection), [CfgNonAIVehicles](https://community.bistudio.com/wiki/CfgNonAIVehicles_Config_Reference), [Howto Model Config](https://community.bistudio.com/wiki/ArmA:_Howto_Model_Config).

**ACE3 3.21.4:** [документация](https://ace3.acemod.org/wiki/framework/), [исходный код](https://github.com/acemod/ACE3). Где они расходятся (решётка и AP), взят код.

**Дочитать, только фрагменты:**

| Страница | Зачем |
|---|---|
| [Missile flight profiles](https://community.bistudio.com/wiki/Arma_3:_Missile_flight_profiles) | Атака сверху, захват после пуска |
| [Advanced Helicopter Flight Model](https://community.bistudio.com/wiki/Arma_3:_Advanced_Helicopter_Flight_Model) | Отличия RTD 4.1.1 |
| [MFD config](https://community.bistudio.com/wiki/A3_MFD_config_reference) | HUD и приборы |
| [Damage Description](https://community.bistudio.com/wiki/Arma_3:_Damage_Description) | Формулы урона |

**Осторожно, старое:** CfgVehicles, CfgAmmo, Vehicle Damage и Howto Model Config частично описывают Operation Flashpoint и Arma 1–2. При споре верить Config Viewer.

**Не охвачено:** звук, эффекты, интерьеры, HUD, тепловизорные карты, подвеска груза, катера и статика.
