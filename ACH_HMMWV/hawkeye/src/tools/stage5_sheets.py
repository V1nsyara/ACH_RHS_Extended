# Листы этапа 5 Hawkeye. python stage5_sheets.py <s5> <выход>   Берёт s5/r, s5/tex, s5/check/{table,stand}.json.
import json, os, sys
from PIL import Image
from sheet_lib import Sheets, table

s5, out = sys.argv[1:3]
FLAT = 'Люди — манекены по скелету Arma 3; боец в игре толще на жилет и каску. Рендер Blender, в игре не проверено.'
KEY = 'Зелёный — наводчик, синий — заряжающий, коричневый — водитель, лиловый — командир.'
S = Sheets(os.path.join(s5, 'r'), out, (FLAT, KEY))
load = lambda n: json.load(open(os.path.join(s5, 'check', n + '.json'), encoding='utf-8'))
NAMES = {'wdl': 'лес', 'des': 'пустыня'}
pair = lambda v, c: S.row([('%s_%s' % (v, s), '%s, %s' % (c, NAMES[s])) for s in NAMES])

S.save('01_pohod_i_boy.jpg', 'Этап 5. Расчёт в походе и в бою',
       [pair('p_travel_rear', 'поход, сзади справа'), pair('p_travel_left', 'поход, сзади слева'),
        pair('p_fire_left', 'бой, слева'), pair('p_fire_right', 'бой, справа')])
S.save('02_navodchik.jpg', 'Этап 5. Наводчик крупно: руки, глаз, ступни',
       [S.row([('hands_right', 'правая рука — штурвал поворота (ствол и заряжающий скрыты)'), ('fire_handL', 'левая рука — штурвал подъёма')]),
        S.row([('fire_eye', 'глаз у окуляра'), ('fire_eyeside', 'то же сбоку: 30 мм от торца')]),
        S.row([('fire_feet', 'ступни на настиле, азимут 0'), ('fire_feettop', 'настил сверху')])])
S.save('03_zaryazhayushchiy_i_kabina.jpg', 'Этап 5. Заряжающий, скамьи, водитель и командир',
       [S.row([('fire_left', 'расчёт у орудия, слева'), ('fire_right', 'справа')]),
        S.row([('fire_loader', 'заряжающий у казённика'), ('cut_travel_bed', 'поход: скамьи в кузове')]),
        S.row([('cut_travel_cab', 'поход: кабина, крыша и двери срезаны'), ('cut_fire_cab', 'бой: кабина под стволом, возвышение 5°')]),
        S.row([('cut_fire_side', 'бой: водитель и орудие, вид слева'), ('el-5_left', 'бой: возвышение −5°')])])
deck = load('stand')['deck']
part = lambda a: 'опора ступней: наводчик %d %%, заряжающий %d %%' % (deck['gunner stand'][str(a)], deck['loader stand'][str(a)])
S.save('04_krayniye_azimuty.jpg', 'Этап 5. Крайние азимуты и возвышения',
       [S.row([('az%+d_%s' % (a, v), 'азимут %s°%s' % ('%+d' % a if a else 0, ', ' + part(a) if v == 'top' else '')) for a in g]) for g in ((-20, 0, 20), (-45, 45)) for v in ('back', 'top')]
       + [S.row([('el-5_right', 'возвышение −5°'), ('el+72_right', 'возвышение +72°')])],
       (FLAT, KEY, 'Плюс — влево. До ±20° касаний нет. Дальше ноги уходят в опоры и борт: люди поворачиваются с орудием, настил неподвижен.'))
S.save('05_smert.jpg', 'Этап 5. Смерть: готовые позы RHS и ванили',
       [S.row([('dead_fire_back', 'бой: оба убиты'), ('dead_fire_top', 'то же сверху')]),
        S.row([('dead_g_back', 'убит наводчик'), ('dead_l_back', 'убит заряжающий')]),
        S.row([('dead_az-20_top', 'азимут −20°'), ('dead_az+20_top', 'азимут +20°')]),
        S.row([('dead_travel_bed', 'поход: скамьи, RHS_HMMWV_KIA_Cargo'), ('dead_travel_cab', 'поход: кабина, позы RHS')])])
half = lambda n, uv=None: over(n, uv).resize((895, 895), Image.LANCZOS)


def over(n, uv):
    im = Image.open(os.path.join(s5, 'tex', n + '.png')).convert('RGBA')
    if uv:
        im.alpha_composite(Image.open(os.path.join(s5, 'tex', uv + '.png')).convert('RGBA').resize(im.size, Image.LANCZOS))
    return im.convert('RGB')


S.save('06_boyeukladka.jpg', 'Этап 5. Боеукладка: 14 выстрелов в трёх стойках',
       [pair('p_ammo_front', 'передняя стойка, 6'), pair('p_ammo_left', 'левая арка, 4'), pair('p_ammo_right', 'правая арка, 4'),
        S.row([(half('ach_hmmwv_hk_ammo_wdl_co'), 'атлас 1024, wdl_co'), (half('ach_hmmwv_hk_ammo_des_co', 'ammo_uv'), 'des_co и развёртка')])],
       ('Рендер Blender, не игра: карты _as и _smdi не учтены. Текстуры и форма свои, гильза обмерена по RHS.',))
CAP = {0: 'сидят', 80: 'площадка готова', 84: 'подняты над бортом', 88: 'сидя, летят назад над бортом', 90: 'смена позы: встали', 94: 'над площадкой', 100: 'на месте'}
mv = [('mv%03d_q' % d, ('ход %.2f' % (d / 100)).replace('.', ',') + ': ' + c) for d, c in CAP.items()]
S.save('07_pereezd.jpg', 'Этап 5. Переезд прокси со скамьи на площадку',
       [S.row(mv[:3]), S.row(mv[3:5]), S.row(mv[5:])],
       (FLAT, KEY, 'Переезд идёт с 9,6-й по 12-ю секунду раскладывания. Клипа перехода нет: люди летят, потом меняют позу.'))
rows = [('Проверка', 'Итог', 'Подробности')] + [(r['name'], 'да' if r['ok'] else 'НЕТ', r['detail']) for r in load('table')]
S.save('08_proverki.jpg', 'Этап 5. Проверки', [table(rows, (470, 80, 1230))], ('Пересечения считаются точно, по треугольникам манекена и машины.',))
