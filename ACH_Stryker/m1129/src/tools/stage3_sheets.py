# Листы этапа 3 из рендеров blender/details/stage3_render.py и проверок stage3_check.py + stage2_check.py (повтор).
# python stage3_sheets.py <папка рендеров> <check.json> <check_stage2.json> <details.json> <папка листов>     (нужен Pillow)
import json, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

src, check, check2, details, out = sys.argv[1:6]
os.makedirs(out, exist_ok=True)
META = json.load(open(os.path.join(src, 'meta.json')))
R = json.load(open(check, encoding='utf-8'))
R2 = json.load(open(check2, encoding='utf-8'))
P = json.load(open(details, encoding='utf-8'))
BG, TXT, SUB = (18, 19, 22), (235, 236, 238), (185, 188, 195)
ORANGE, BLUE, GREEN, YELLOW = (255, 140, 20), (110, 170, 255), (125, 225, 140), (255, 205, 60)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
num = lambda v, k=2: ('%.*f' % (k, v)).replace('.', ',').replace('-', '−')
deg = lambda v: ('%+d°' % v).replace('-', '−') if v else '0°'


def load(name, width=None, back=(40, 43, 50), caption=None, colour=YELLOW):
    i = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    c = Image.new('RGBA', i.size, (*back, 255))
    c.alpha_composite(i)
    if width:
        c = c.resize((width, round(c.height * width / c.width)), Image.LANCZOS)
    c = c.convert('RGB')
    return label(c, caption, colour) if caption else c


def label(img, text, colour=YELLOW):
    ImageDraw.Draw(img).text((10, 6), text, font=font(20, True), fill=colour, stroke_width=3, stroke_fill=BG)
    return img


def pair(tag, width, text):
    return [load(tag + '_ref', width, caption='образец · ' + text, colour=BLUE),
            load(tag + '_our', width, caption='своё · ' + text, colour=ORANGE)]


def sheet(file, title, notes, rows, gap=10):
    W = max(sum(i.width for i in r) + gap * (len(r) + 1) for r in rows)
    top = 56 + 27 * len(notes) + 6
    H = top + sum(max(i.height for i in r) + gap for r in rows)
    cv = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(cv)
    d.text((gap, 6), title, font=font(30, True), fill=TXT)
    for k, (t, c) in enumerate(notes):
        d.text((gap, 50 + 27 * k), t, font=font(19), fill=c)
    y = top
    for r in rows:
        x = gap
        for i in r:
            cv.paste(i, (x, y))
            x += i.width + gap
        y += max(i.height for i in r) + gap
    cv.save(os.path.join(out, file), quality=90)
    print(file, cv.size)


def table(width, height, title, lines):
    img = Image.new('RGB', (width, height), (32, 34, 40))
    d = ImageDraw.Draw(img)
    d.text((16, 10), title, font=font(21, True), fill=TXT)
    y = 48
    for cells, c in lines:
        for x, t in zip((16, 130, 320), cells):
            d.text((x, y), t, font=font(17), fill=c)
        y += 25
    return img


sheet('01_sight_drives.jpg', 'Этап 3 · прицел, приводы наведения и штурвалы: образец и своё',
      [('Прицел: к панели с кнопками, как в образце, добавлены окуляр с наглазником, объектив с блендой, маховички, уровень и кабель.', SUB),
       ('Штурвалы получили ручки и гайки, редуктор — крышку, валы и стопор; цапфы и щёки — крепёж и фаски.', SUB)],
      [pair('sight_a', 620, 'прицел спереди справа') + pair('sight_b', 620, 'прицел сверху'),
       pair('drive_a', 620, 'приводы спереди') + pair('drive_b', 620, 'приводы сзади')])

sheet('02_mortar.jpg', 'Этап 3 · казённик, опора, ступень, миномёт целиком',
      [('Своя геометрия; образец только замерялся. Серые рендеры без цвета (этап 4). Ракурсы одинаковые.', SUB),
       ('Верхней площадки образца слева нет (решение этапа 2: низкая ступень). Настил с насечкой и болтами, в ящике ступени — крышка.', SUB)],
      [pair('breech', 620, 'казённик') + pair('strut', 620, 'опора ствола'),
       pair('deck', 620, 'ступень заряжающего') + pair('right', 620, 'правый борт'),
       pair('whole', 620, 'спереди справа') + pair('whole_r', 620, 'сзади слева')])

sheet('03_hatches.jpg', 'Этап 3 · изнанка раскрытых створок: окантовка, рёбра, ручки, защёлки',
      [('Раскладка по образцу: три ребра, запорная тяга с шайбой, слева угловой кронштейн с поручнем, справа накладка с двумя скобами и круглая крышка.', SUB),
       ('Добавлены две ручки у свободной кромки и защёлки. Шпилька на переднем торце, как в образце, цепляла крышу на 6–9° — не ставится.', SUB)],
      [pair('under_l', 760, 'левая'), pair('under_r', 760, 'правая'), pair('under_l_near', 760, 'левая крупно'), pair('under_r_near', 760, 'правая крупно'),
       [load('under_in', 1140, caption='створки закрыты, вид изнутри отсека (походная копия и боеукладка)')]])

rounds = P['rounds']
room = R['4_боеукладка']['запас']
tail = rounds['total'] % 10, rounds['total'] % 100
word = 'мина' if tail[0] == 1 and tail[1] != 11 else 'мины' if tail[0] in (2, 3, 4) and tail[1] not in (12, 13, 14) else 'мин'
sheet('04_ammo.jpg', 'Этап 3 · боеукладка 120 мм: %d %s' % (rounds['total'], word),
      [('По вашему решению: стойки в задних углах (%d мин) и тубусы на обеих бортовых полках вместо ящиков RHS с прорезью (%d мин).'
        % (rounds['corners'], rounds['sides']), SUB),
       ('Круг, ствол по всему кругу, стоящий расчёт, походная копия и створки на всём ходу укладку не задевают; ближе всего к оси круга — %s м (круг %s, расчёт до %s).'
        % (num(room['ближайшая точка до оси круга, м'], 3), num(room['круг R']), num(room['расчёт стоя до'], 3)), GREEN),
       ('Скамьи начинаются с z −1,30, укладка кончается на z %s. Мины своей формы, длина %s м.' % (num(room['передний край (скамьи начинаются с z -1,30)']), num(rounds['length'])), GREEN)],
      [pair('bay_rl', 760, 'отсек сзади слева'), pair('bay_rr', 760, 'отсек сзади справа'), pair('bay_f', 760, 'отсек спереди'),
       [load('rack_corner', 505, caption='стойка в заднем углу'), load('rack_side', 505, caption='тубусы, левый борт'), load('rack_side_r', 505, caption='тубусы, правый борт, с кормы')],
       [load('rack_ramp', 760, caption='задние углы у аппарели'), load('bay_top_crew', 360, caption='сверху с расчётом, нос слева'),
        load('mina_ref', 190, caption='образец', colour=BLUE), load('mina_our', 190, caption='своё', colour=ORANGE)]])

mg = P['mg']
sheet('05_mg.jpg', 'Этап 3 · поворотный кронштейн M240B у люка командира: образец и своё',
      [('Пулемёт — M240B из RHS (m240B_vehiclepintle) без сошек; кронштейн, рельс на подкове RHS, короб с лентой и полка — свои.', SUB),
       ('Крышка люка командира на видах рядом с образцом закрыта; на крупных планах — открыта на 120°, как в игре.', SUB)],
      [pair('mg_left', 620, 'слева') + pair('mg_right', 620, 'справа'),
       pair('mg_rear', 620, 'сзади') + pair('mg_front', 620, 'спереди'),
       [load('mg_detail_a', 620, caption='башмак, коробка, короб с лентой'), load('mg_detail_b', 620, caption='поворотная коробка справа'),
        load('el_-15', 620, caption='возвышение −15°'), load('el_20', 620, caption='возвышение +20°')]])

arc = mg['traverse']
elev = mg['elevation']
free = R['6_пулемёт_свободная_дуга']
lines = [(('Свободно вокруг курса 0, влево «+»',), TXT),
         (('возвышение', 'левый люк закрыт', 'левый люк открыт'), SUB)]
a = free['расчёт стоя на любом курсе, левый люк закрыт']
b = free['то же, левый люк открыт']
fmt = lambda v: 'помеха на курсе 0' if v is None else '%s … %s' % (deg(v[0]), deg(v[1]))
for el in a:
    lines.append(((deg(int(el)), fmt(a[el]), fmt(b[el])), TXT if elev[0] <= int(el) <= elev[1] else (110, 112, 120)))
sheet('06_traverse.jpg', 'Этап 3 · M240B на повороте: дуга %s … %s, возвышение %s … %s' % (deg(arc[0]), deg(arc[1]), deg(elev[0]), deg(elev[1])),
      [('Проверено BVH: корпус, открытые крышки люков, створки (раскрытые и в ходу), стоящий расчёт и миномёт на любом курсе, дымы и рельс. Курс через 3°.', SUB),
       ('В пределах выбранной дуги и возвышения пулемёт и кронштейн ничего не задевают, и при открытом левом люке тоже; белые строки таблицы — рабочий диапазон.', GREEN),
       ('Командир в люке ещё не посажен: его позу и руки проверять на этапе 5.', SUB)],
      [[load('lim_r_p', 620, caption='предел вправо %s' % deg(arc[0])), load('lim_0_p', 620, caption='вперёд'), load('lim_l_p', 620, caption='предел влево %s' % deg(arc[1]))],
       [load('lim_r_t', 450, caption='вправо, сверху, нос слева'), load('lim_0_t', 450, caption='вперёд'), load('lim_l_t', 450, caption='влево'),
        table(500, 500, 'Дуга по возвышению', lines)]])

rows = R['7_дымы']
clear = all(not r['всё открыто'] and not r['всё закрыто'] for r in rows)
az = P['smoke']
sheet('07_smoke.jpg', 'Этап 3 · свои дымовые блоки: по 4 трубы веером на передних углах крыши',
      [('По вашему решению. Курсы труб %s наружу от носа, возвышение %s°. Запуск у командира (этап 7).' % ('20 / 38 / 56 / 74°', '32'), SUB),
       ('Лучи из всех 8 труб (центр и края) не встречают корпус, люки, створки и второй блок.' if clear else 'ЕСТЬ ПЕРЕКРЫТЫЕ ЛУЧИ — см. check.json.', GREEN if clear else ORANGE),
       (('Пулемёт командира при возвышении 0° не встаёт на линию труб ни на одном курсе дуги.', GREEN)
        if not any(r['пулемёт на пути при курсах'] for r in rows)
        else ('Пулемёт командира на части курсов стоит на линии труб (см. check.json): обычная помеха турели.', SUB))],
      [[load('smoke_front', 960, caption='нос слева спереди'), load('smoke_top', 700, caption='сверху, нос слева (М240B вперёд)')],
       [load('smoke_l', 550, caption='левый блок'), load('smoke_r', 550, caption='правый блок'), load('smoke_back', 550, caption='проводка и крепление')]])


def overlay(prefix, view, text):
    m = META['%s_%s_our' % (prefix, view)]
    our = Image.open(os.path.join(src, '%s_%s_our.png' % (prefix, view))).convert('RGBA')
    ref = Image.open(os.path.join(src, '%s_%s_ref.png' % (prefix, view))).convert('RGBA')
    S, W, H = m['S'], our.width, our.height
    cv = Image.new('RGBA', our.size, (32, 34, 40, 255))
    d = ImageDraw.Draw(cv)
    for k in range(-10, 11):
        p, q = W / 2 + k * 0.25 * S, H / 2 + k * 0.25 * S
        d.line([(p, 0), (p, H)], fill=(52, 56, 66))
        d.line([(0, q), (W, q)], fill=(52, 56, 66))
    cv.alpha_composite(our)
    g = ref.convert('L').filter(ImageFilter.FIND_EDGES)
    a = ref.getchannel('A').filter(ImageFilter.FIND_EDGES)
    mask = ImageChops.lighter(g.point(lambda v: 255 if v > 24 else 0), a.point(lambda v: 255 if v > 40 else 0))
    edge = Image.new('RGBA', ref.size, (*ORANGE, 0))
    edge.putalpha(mask)
    cv.alpha_composite(edge)
    return label(cv.convert('RGB'), text)


sheet('08_overlay.jpg', 'Этап 3 · наложение контуров образца',
      [('Серое — своё, оранжевые линии — контуры образца, сдвинутого вместе с нашим узлом. Сетка 0,25 м.', SUB),
       ('Миномёт — как на этапе 2: без пары только верхняя площадка образца слева (решение этапа 2). Новые мелкие детали — свои.', SUB),
       ('Внизу M240B: пулемёт RHS длиннее образца у дула на 10 см; поворотная коробка и рука ниже образца на 6 и 4 см.', SUB)],
      [[overlay('ov', 'left', 'миномёт слева'), overlay('ov', 'rear', 'сзади')],
       [overlay('ov', 'top', 'сверху, нос влево')],
       [overlay('mgov', 'left', 'M240B слева'), overlay('mgov', 'top', 'M240B сверху')]])

sheet('09_vehicle.jpg', 'Этап 3 · машина с деталями рядом с образцом',
      [('Манекены расчёта — фигуры образца; позы свои — этап 5. Цвет — этап 4.', SUB)],
      [pair('veh_rear', 900, 'сзади'), pair('veh_front', 900, 'спереди')])
