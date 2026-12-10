# Листы этапа 5 из рендеров blender/crew/stage5_render.py и проверок blender/crew/stage5_check.py; таблица касаний contacts.md.
# python stage5_sheets.py <папка рендеров> <check.json> <папка листов>     (нужен Pillow)
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

src, check, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
R = json.load(open(check, encoding='utf-8'))
BG, TXT, SUB = (18, 19, 22), (235, 236, 238), (185, 188, 195)
ORANGE, BLUE, GREEN, YELLOW, PURPLE = (255, 160, 60), (130, 180, 255), (135, 225, 140), (255, 205, 60), (200, 150, 230)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
num = lambda v, k=1: ('%.*f' % (k, v)).replace('.', ',').replace('-', '−')


def load(name, width=None, caption=None, colour=YELLOW, back=(40, 43, 50)):
    i = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    c = Image.new('RGBA', i.size, (*back, 255))
    c.alpha_composite(i)
    if width:
        c = c.resize((width, round(c.height * width / c.width)), Image.LANCZOS)
    c = c.convert('RGB')
    if caption:
        ImageDraw.Draw(c).text((10, 6), caption, font=font(20, True), fill=colour, stroke_width=3, stroke_fill=BG)
    return c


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


def table(title, head, rows, widths, size=17):
    W = sum(widths) + 32
    img = Image.new('RGB', (W, 52 + 27 * (len(rows) + 1) + 8), (32, 34, 40))
    d = ImageDraw.Draw(img)
    d.text((16, 10), title, font=font(21, True), fill=TXT)
    y = 48
    for cells, c, b in [(head, SUB, True)] + [(r, TXT, False) for r in rows]:
        x = 16
        for t, w in zip(cells, widths):
            f = font(size, b)
            t = str(t)
            while t and d.textlength(t, font=f) > w - 10:
                t = t[:-2] + '…'
            d.text((x, y), t, font=f, fill=c)
            x += w
        y += 27
    return img


K = R['контроль']
eye = K['глаз наводчика']['от окуляра, см (возвышение)']
wheels = K['руки наводчика']
roles = [('синий — наводчик', BLUE), ('зелёный — заряжающий', GREEN), ('оранжевый — командир', ORANGE), ('фиолетовый — пятый номер', PURPLE)]
LEGEND = ('Манекен Армы в записанных RTM. Синий — наводчик, зелёный — заряжающий, оранжевый — командир, фиолетовый — пятый номер; кисти — телесные (пальцев у манекена нет).', SUB)

sheet('01_top.jpg', 'Этап 5 · расчёт сверху, створки раскрыты', [LEGEND, ('Курс круга 180° — ствол назад (как построено). Пятый номер — ванильная стойка из левого переднего люка.', SUB)],
      [[load('top_%d' % h, 640, 'курс ствола %d°' % h) for h in (180, 90)], [load('top_%d' % h, 640, 'курс ствола %d°' % h) for h in (0, 270)]])

sheet('02_vehicle.jpg', 'Этап 5 · расчёт в машине', [LEGEND],
      [[load('all_rear', 960, 'сзади'), load('all_front', 960, 'спереди')],
       [load('head_%d' % h, 475, 'курс %d°' % h) for h in (180, 90, 0, 270)]])

sheet('03_gunner.jpg', 'Этап 5 · наводчик: полуприсед к прицелу', [
    ('Глаз — у окуляра: %s см на 64°; на 47° — %s, на 55° — %s, на 75° — %s, на 85° — %s см (окуляр качается, поза статичная).' %
     tuple(num(eye[k]) for k in ('64', '47', '55', '75', '85')), TXT),
    ('Центр ладони от обода штурвала: правая (горизонтальный) %s см, левая (боковой) %s см. Ступни на верхней грани круга (1,043) — расхождение меньше 1 мм.' %
     (num(wheels['правая на горизонтальном']['центр ладони от обода, см']), num(wheels['левая на боковом']['центр ладони от обода, см'])), TXT)],
      [[load('gun_sight', 640, 'прицел и штурвалы'), load('gun_front', 640, 'спереди справа'), load('gun_wheels', 560, 'сзади')],
       [load('gun_side', None, 'спереди, без корпуса'), load('gun_top', None, 'сверху')]])

sheet('04_loader.jpg', 'Этап 5 · заряжающий: стоит на ступени, без мины, наготове', [
    ('Ладони перед грудью у раструба, не ближе x 0,22 от оси машины — вне хода ствола 47–85° и отката. Ступни на верхней грани ступени (1,25).', TXT)],
      [[load('load_a', 640, 'сзади слева'), load('load_b', 576, 'спереди'), load('load_rear', None, 'сзади, возвышение 85°')], [load('load_feet', None, 'ступни на ступени, сверху')]])

sheet('05_elevation.jpg', 'Этап 5 · крайние возвышения и откат', [('Позы расчёта статичные: меняется только миномёт.', SUB)],
      [[load('el_%d' % e, 600, '%d°, сбоку' % e) for e in (47, 64, 85)],
       [load('elr_47', 450, '47°, сзади'), load('el_47_recoil', 450, '47°, откат 0,12'), load('elr_64', 450, '64°, сзади'), load('elr_85', 450, '85°, сзади')]])

seat = K['сидящие']
sheet('06_seated.jpg', 'Этап 5 · створки закрыты: расчёт сидит на передних скамьях', [LEGEND,
    ('Таз на сиденье (сустав y 1,19–1,23; бёдра тонут в скамье на 3–5 см, как в позах RHS). Макушки: ' +
     ', '.join('%s %s' % (n, num(seat[k]['макушка y'], 2)) for k, n in (('Gunner_In', 'наводчик'), ('Loader_In', 'заряжающий'), ('Cmdr_In', 'командир'), ('Cargo5_In', 'пятый'))) +
     ' при изнанке створок 2,08.', TXT),
    ('Позы наводчика и заряжающего верны только при круге в исходном положении (ствол назад) — прокси на кости круга.', YELLOW)],
      [[load('seat_top', 830, 'сверху, крыша снята; нос слева'), load('seat_rear', 1000, 'из кормы')],
       [load('seat_a', 700, 'сзади справа'), load('seat_b', 700, 'сзади слева')],
       [load('seat_sec_l', None, 'разрез: левый борт'), load('seat_sec_r', None, 'разрез: правый борт')], [load('seat_front', None, 'поперёк, вид сзади')]])

sheet('07_commander.jpg', 'Этап 5 · командир в люке за M240B: дуга −105…+90°', [LEGEND, ('Поза на кости mg_turret: по курсу руки остаются на пулемёте точно.', SUB)],
      [[load('cmd_az%d' % a, 640, 'курс %+d°' % a if a else 'курс 0°') for a in (-105, 0, 90)],
       [load('cmd_top%d' % a, None, 'сверху, %+d°' % a if a else 'сверху, 0°') for a in (-105, 0, 90)]])

H = K['руки командира']
st, ik = H['статичная поза: ладонь от хвата, см (возвышение)'], H['с IK кистей за mg_gun (расчёт двух звеньев)']
rows = [[e.replace('-', '−') + '°', num(st[e]['right']), num(st[e]['left']),
         'дотягивается (%d %% / %d %%)' % (ik[e]['right']['рука вытянута, %'], ik[e]['left']['рука вытянута, %'])] for e in ('-15', '-10', '-5', '0', '5', '10', '15', '20')]
tb = table('Ладонь от точки хвата при возвышении, см', ['возвышение', 'правая, поза', 'левая, поза', 'с IK за mg_gun (вытянутость п / л)'], rows, [120, 130, 130, 330])
sheet('08_commander_gun.jpg', 'Этап 5 · командир: руки на M240B', [
    ('Правая — на пистолетной рукоятке, левая — под прикладом; при 0° точно. Стоит на своём сиденье (1,11).', TXT),
    ('Статичная поза за возвышением не следит; в игре это закрывает gunnerLeft/RightHandAnimName = mg_gun (в игре не проверено).', SUB)],
      [[load('cmd_el%d' % e, None, 'возвышение %+d°' % e if e else 'возвышение 0°') for e in (-15, 0)], [load('cmd_el20', None, 'возвышение +20°'), tb],
       [load('cmd_hands', 600, 'руки'), load('cmd_back', 600, 'сзади справа'), load('cmd_inside', None, 'ноги внутри (разрез слева)')]])

sheet('09_fifth_ffv.jpg', 'Этап 5 · пятый номер и стрельба заряжающего из личного оружия', [
    ('Пятый номер наружу — штатные позы RHS «Troop Commander» на прежнем прокси. M240B влево задевает высунувшегося: см. таблицу.', TXT),
    ('FFV заряжающего — ванильная vehicle_turnout_2 на прокси своей позы: подошвы на ступени (1,25). Жёлтый — ванильная стойка (манекен без оружия).', SUB)],
      [[load('five_out', 640, 'пятый высунут'), load('five_ffv', 640, 'пятый целится, M240B −45°'), load('ffv_loader', 640, 'FFV заряжающего')]])

sheet('10_dead.jpg', 'Этап 5 · позы смерти', [LEGEND],
      [[load('dead_circle', 640, 'на круге, сзади справа'), load('dead_circle_f', 640, 'на круге, спереди'), load('dead_seat', 640, 'сидящие')],
       [load('dead_cmd', 576, 'командир в люке'), load('dead_cmd_side', None, 'командир, сбоку')]])

sheet('11_transitions.jpg', 'Этап 5 · переходы «изнутри наружу», кадры 0, 5, 10, 15, 20', [
    ('«Забраться» — те же кадры в обратном порядке. Свои — с дугой ступней; пятый номер — кадры RHS. Касания на ходу — в таблице.', SUB)],
      [[load('tr_%s_%d' % (w, k), None, '%s · %d' % (n, k * 5)) for k in range(5)] for w, n in (('Gunner', 'наводчик'), ('Loader', 'заряжающий'), ('Cmdr', 'командир'), ('Cargo5', 'пятый'))])
