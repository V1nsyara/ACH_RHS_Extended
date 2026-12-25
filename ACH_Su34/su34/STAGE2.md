# Этап 2: окраски, номера и звёзды (2026-12-24)

Сделан и **принят 2026-12-24**. В игре ничего не проверено. `config.cpp`, сборка и установка не делались — это этап 3.

## Что сделано

| Узел | Результат |
|---|---|
| Штатная голубая | `body1_co` — донор плюс 4 крыльевые звезды; `body2_co` — донорская, не менялась |
| Тёмно-серая | `body1_grey_*` и `body2_grey_*` (`co`, `smdi`, `nohq`), 2048×2048; развёртка та же |
| Материалы серой | `su34_01_grey.rvmat`, `su34_02_grey.rvmat` и их `_damage` / `_destruct` |
| Звёзды | кили (внешние стороны) и крылья сверху и снизу, на обеих окрасках |
| Бортовые номера | механизм и цифры RHS `AviaRed`: красные с белой окантовкой |
| Модель | геометрия и развёртка донора не менялись; изменены только UV граней номера |

## Окраски

**Тёмно-серая** получена из донорской текстуры: пятна трёх тонов выровнены по яркости, расшивка, клёпка, копоть и потёртости сохранены, сверху положен серый (80, 83, 86). Обтекатель носа и законцовки килей — светло-серые (142, 145, 147). Металл сопел и белый датчик перед номером не красились.

Камуфляж донора сидел не только в цвете:

- в `_smdi` — тёмные пятна блестели слабее; карта блеска на краске построена заново;
- в `body1_nohq` — контуры пятен выдавлены рельефом; вдоль них рельеф оставлен только на расшивке и заклёпках.

**Блеск.** У донора `specular` 1 и `specularPower` 160. У серой — 0,4 и 60, чтобы краска не выглядела пластиковой (для сравнения у RHS: Т-50 — 0,15 и 50, Су-25 — степень 90). Подбиралось по числам и рендеру, **в игре не смотрелось**. `_damage` и `_destruct` серой отличаются от донорских только картой нормалей.

## Звёзды

У донора они были только на внешних сторонах килей, на крыльях не было.

- Крылья: 4 новые звезды радиусом 0,55 м, посередине хорды между узлами подвески, луч вперёд.
- Кили штатной окраски: донорские, без изменений.
- Кили серой: перерисованы на том же месте и в том же размере.

## Бортовые номера

Механизм RHS (`rhs_decals`) подходит без своих скриптов и текстур.

- `number_l1` / `number_r1` — первая цифра, `number_l2` / `number_r2` — вторая; на обоих бортах номер читается одинаково.
- Без атрибута номер случайный, один на оба борта; атрибутом Eden задаётся свой, `0` убирает номер.
- Цифры RHS нарисованы в квадрате, а клетка на модели узкая (0,32×0,46 м). Поэтому на гранях номера берётся средняя полоса картинки (u 0,152–0,848), иначе цифры сжимались по ширине. Правка в `stage1_build.js`; сверка моделей: изменились 1152 значения UV на гранях номера, больше ничего.
- Из RHS в PBO ничего не копируется, в `requiredAddons` нужен `rhs_decals`.

## Листы

На каждом сверху штатная, снизу серая. Это рендер Blender, а не шейдер Arma: по нему видно рисунок, но не точный цвет и блеск. Номер «37» пробный.

| Лист | Что смотреть |
|---|---|
| [front34](src/renders/stage2/front34.png) | спереди-сбоку |
| [rear34](src/renders/stage2/rear34.png) | сзади-сбоку |
| [top](src/renders/stage2/top.png) | сверху |
| [bottom](src/renders/stage2/bottom.png) | снизу |
| [number](src/renders/stage2/number.png), [number_right](src/renders/stage2/number_right.png) | борт с номером крупно |
| [fin](src/renders/stage2/fin.png) | киль крупно |

## Проверки

| Проверка | Результат |
|---|---|
| Перепад яркости через старые границы пятен, серая | +1,5 % (`body1`), +1,2 % (`body2`); у донора +63,5 % и +47,1 % |
| Голубые пиксели (R/G < 0,9) во всей текстуре | 0,42 % и 0,44 %; у донора 85,5 % и 81,3 % |
| PAA обратно в PNG | все 2048×2048; среднее расхождение до 0,91 уровня из 255, 99 % пикселей — не больше 4 |
| `body2_co.paa` | совпадает с донорской побайтно |

`vkit check`, Binarize и сборка PBO на этом этапе не запускались.

## Заготовка для этапа 3

Атрибут Eden повторяет `rhs_decalNumber` у самолётов и вертолётов RHS. `textureSources` с `materials[]` применяет ванильная `fn_initVehicle`.

```cpp
// CfgPatches: requiredAddons[] += {"rhs_decals"};

// в классе машины
hiddenSelections[] = {"camo1","camo2","number_l1","number_l2","number_r1","number_r2"};
hiddenSelectionsTextures[] = {"ACH_Su34\data\body1_co.paa","ACH_Su34\data\body2_co.paa","","","",""};
hiddenSelectionsMaterials[] = {"ACH_Su34\data\su34_01.rvmat","ACH_Su34\data\su34_02.rvmat"};

class textureSources
{
    class Standard
    {
        displayName = "Голубая (штатная)";
        textures[]  = {"ACH_Su34\data\body1_co.paa","ACH_Su34\data\body2_co.paa"};
        materials[] = {"ACH_Su34\data\su34_01.rvmat","ACH_Su34\data\su34_02.rvmat"};
        factions[]  = {"rhs_faction_vvs"};
    };
    class Grey
    {
        displayName = "Тёмно-серая";
        textures[]  = {"ACH_Su34\data\body1_grey_co.paa","ACH_Su34\data\body2_grey_co.paa"};
        materials[] = {"ACH_Su34\data\su34_01_grey.rvmat","ACH_Su34\data\su34_02_grey.rvmat"};
        factions[]  = {"rhs_faction_vvs"};
    };
};
textureList[] = {"Standard",1};

rhs_decalParameters[] = {"['Number',[[2,3],[4,5]],'AviaRed']"};   // числа — индексы в hiddenSelections
class EventHandlers: EventHandlers
{
    init = "_this call rhs_fnc_decalsReadParams";
};

class Attributes
{
    class rhs_decalNumber
    {
        displayName = "Бортовой номер";
        tooltip = "Две цифры; 0 — без номера, -1 — случайный";
        property = "rhs_decalNumber";
        control = "Edit";
        validate = "Number";
        typeName = "Number";
        defaultValue = "-1";
        expression = "if (_value >= 0) then {if (_value == 0) then {{_this setObjectTextureGlobal [_x,'a3\data_f\clear_empty.paa']} forEach [2,3,4,5]} else {[_this,[['Number',[[2,3],[4,5]],'AviaRed',_value]]] call rhs_fnc_decalsInit}};";
    };
};
```

Что ещё учесть на этапе 3:

- `camo1` и `camo2` уже есть в `sections[]` донорского `model.cfg`; `number_*` нужно добавить.
- В `class Damage` перечислить тройки материалов обеих окрасок: `su34_01` / `_damage` / `_destruct` и `su34_01_grey` / `_grey_damage` / `_grey_destruct`, так же для `su34_02`.
- **Не проверено:** меняет ли движок материал повреждения там, где материал уже подменён окраской. Проверить в игре на серой.

## Пересборка

```
node ACH_Su34/su34/src/tools/stage1_build.js                        # модель
node ACH_Su34/su34/src/tools/stage1_data.js                         # текстуры и rvmat из Air3.pbo
cd ACH_Su34/su34/src/tools
uv run --no-project stage2_textures.py <рабочая папка>              # окраски и звёзды
uv run --no-project stage2_sheets.py <та же папка> [номер]          # листы
```

`stage1_data.js` возвращает `body1_co` донорскую, без крыльевых звёзд, поэтому после него всегда запускать `stage2_textures.py`.
