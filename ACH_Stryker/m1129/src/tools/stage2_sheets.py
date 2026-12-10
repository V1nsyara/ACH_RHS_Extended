# Листы этапа 2 из рендеров blender/mortar/stage2_render.py и проверок blender/mortar/stage2_check.py.
# python stage2_sheets.py <папка рендеров> <check.json> <pivots.json> <папка листов>     (нужен Pillow)
import json, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

src, check, pivots, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
META = json.load(open(os.path.join(src, 'meta.json')))
R = json.load(open(check, encoding='utf-8'))
P = json.load(open(pivots, encoding='utf-8'))
BG, TXT, SUB = (18, 19, 22), (235, 236, 238), (185, 188, 195)
ORANGE, BLUE, GREEN, YELLOW = (255, 140, 20), (110, 170, 255), (125, 225, 140), (255, 205, 60)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
num = lambda v, k=2: ('%.*f' % (k, v)).replace('.', ',').replace('-', '−')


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


sheet('01_mortar.jpg', 'Этап 2 · миномёт и поворотный круг: образец и свой',
      [('Своя геометрия по замерам образца: объёмы без фасок и мелочи (этап 3), без цвета (этап 4). Ракурсы одинаковые.', SUB),
       ('Отличия: верхней площадки слева у нас нет (выбрана низкая ступень +21 см); прицел и штурвалы пока крупными объёмами.', SUB)],
      [pair('m_fl', 590, 'спереди слева') + pair('m_fr', 590, 'спереди справа'),
       pair('m_rl', 590, 'сзади слева') + pair('m_rr', 590, 'сзади справа'),
       pair('m_left', 590, 'слева') + pair('m_high', 590, 'сверху сзади')])

# ---------- наложение: своё серым, контуры образца оранжевым, сетка 0,25 м ----------
over = []
for view, text in (('left', 'слева'), ('rear', 'сзади'), ('top', 'сверху, нос влево')):
    m = META['ov_%s_our' % view]
    our = Image.open(os.path.join(src, 'ov_%s_our.png' % view)).convert('RGBA')
    ref = Image.open(os.path.join(src, 'ov_%s_ref.png' % view)).convert('RGBA')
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
    over.append(label(cv.convert('RGB'), text))
sheet('02_overlay.jpg', 'Этап 2 · наложение',
      [('Серое — своё. Оранжевые линии — контуры образца, сдвинутого вместе с нашим узлом на 7 см назад. Сетка 0,25 м.', SUB),
       ('Пьедестал под кругом — свой (до пола отсека RHS); в образце он не входит в узел миномёта.', SUB)],
      [over[:2], over[2:]])

sheet('03_open.jpg', 'Этап 2 · створки раскрыты, расчёт стоит',
      [('Фигуры — манекены образца в его позах, увеличены до роста Армы (×1,06); позы свои — этап 5.', SUB),
       ('Створки раскрыты на 135°: на 45° выше горизонта. Командирский пулемёт (справа в образце) и укладка отсека — этап 3.', SUB)],
      [pair('v_rear', 900, 'сзади'), pair('v_front', 900, 'спереди'), pair('v_side', 900, 'слева')])
sheet('04_top.jpg', 'Этап 2 · раскрытые створки: сверху и сзади (без перспективы)',
      [('Нос слева на видах сверху. Изнанка своих створок пока гладкая: рёбра и ручки — этап 3.', SUB)],
      [pair('v_top', 900, 'сверху'), pair('v_back', 900, 'сзади')])

top = R['5_походная_верх']
sheet('05_closed.jpg', 'Этап 2 · створки закрыты, миномёт по-походному',
      [('Под закрытыми створками стоит неподвижная копия: стволом назад, возвышение 15°. Рабочий миномёт в это время скрыт.', SUB),
       ('Верх копии %s м, низ створки %s м. Копия не задевает корпус и створки на всём их ходу (расчёт).'
        % (num(top['y'], 3), num(top['низ закрытой створки'], 3)), GREEN)],
      [[load('c_rear', 900, caption='снаружи сзади'), load('c_front', 900, caption='снаружи спереди')],
       [load('s_side', 900, caption='разрез по оси, вид слева'), load('s_rear', 900, caption='разрез поперёк, вид сзади')],
       [load('c_top', 900, caption='снаружи сверху, нос слева'), load('s_in', 900, caption='разрез, сзади слева')]])

gap = R['2_ствол_наименьший_зазор']
free = R['2_ствол_против_корпуса']['свободно по всему кругу с, град']
sheet('06_elevation.jpg', 'Этап 2 · возвышение 47 / 64 / 85° (разрез, вид слева)',
      [('Ствол, люлька, прицел и опора не задевают корпус и раскрытые створки по всему кругу с %s°; диапазон 47–85°.' % num(free, 0), GREEN),
       ('Наименьший зазор: на 47° — %s см (ствол и передняя кромка проёма), на 55° — %s см.'
        % (num(gap['47']['зазор, м'] * 100, 1), num(gap['55']['зазор, м'] * 100, 1)), GREEN),
       ('Руки манекенов образца на части углов проходят сквозь люльку, прицел и ствол: позы переделываются на этапе 5.', SUB)],
      [[load('e_%d' % e, 640, caption='%d°' % e) for e in (47, 64, 85)],
       [load('e_crew_%d' % e, 640, caption='%d° с расчётом' % e) for e in (47, 64, 85)]])

H = (('000', 'вперёд'), ('090', 'влево'), ('180', 'назад'), ('270', 'вправо'))
sheet('07_heading.jpg', 'Этап 2 · круговой поворот',
      [('Сверху: 47° без расчёта. В середине: 64° с расчётом. Снизу: 47° с расчётом, вид сверху, нос слева.', SUB),
       ('Круг и стоящие фигуры не задевают корпус и раскрытые створки ни на одном курсе (шаг 3°).', GREEN),
       ('Запас фигур до передней кромки проёма — около 1 см: это предел для поз этапа 5.', SUB)],
      [[load('h_%s' % h, 560, caption='ствол %s, 47°' % t) for h, t in H],
       [load('hc_%s' % h, 560, caption='ствол %s, 64°' % t) for h, t in H],
       [load('ht_%s' % h, 560, caption='ствол %s' % t) for h, t in H]])

# ---------- точки осей ----------
mid = lambda k: [(a + b) / 2 for a, b in zip(P[k]['a'], P[k]['b'])]
LINES = {1: ('turret_axis', 'ось поворота круга'), 2: ('trunnion_axis', 'ось цапф (возвышение)'),
         3: ('recoil_axis', 'ось отката, ход %s м' % num(P['recoil_travel'])), 4: ('strut_low_axis', 'нижняя ось опоры'),
         5: ('strut_up_axis', 'верхняя ось опоры'), 6: ('hatch_l_axis', 'петли левой створки'), 7: ('hatch_r_axis', 'петли правой створки')}
DOTS = {8: ('gun_beg', 'дульный срез (начало луча выстрела)'), 9: ('gun_end', 'задняя точка ствола'), 10: ('sight_eye', 'окуляр прицела')}
RED, CYAN = (255, 80, 60), (70, 220, 240)
views = []
for view, text in (('left', 'слева'), ('rear', 'сзади'), ('top', 'сверху, нос влево')):
    m = META['p_' + view]
    img = load('p_' + view)
    d = ImageDraw.Draw(img)
    S, (cx, cy, cz) = m['S'], m['c']

    def at(p):
        x, y, z = p
        u = {'left': -(z - cz), 'rear': -(x - cx), 'top': -(z - cz)}[view]
        v = {'left': y - cy, 'rear': y - cy, 'top': -(x - cx)}[view]
        return (img.width / 2 + u * S, img.height / 2 - v * S)

    def tag(p, n, colour, offset):
        q = (p[0] + offset[0], p[1] + offset[1])
        d.line([p, q], fill=colour, width=1)
        d.ellipse([q[0] - 13, q[1] - 13, q[0] + 13, q[1] + 13], fill=BG, outline=colour, width=2)
        d.text(q, str(n), font=font(16, True), fill=colour, anchor='mm')

    done = []
    for n, (key, _) in LINES.items():
        a, b = at(P[key]['a']), at(P[key]['b'])
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 6:
            d.line([a, b], fill=RED, width=3)
            p = a
        else:                                              # ось смотрит на нас
            d.ellipse([a[0] - 5, a[1] - 5, a[0] + 5, a[1] + 5], outline=RED, width=3)
            p = a
        side = -1 if n in (2, 5, 6) else 1
        off = (side * 70, -34 - 4 * n if n % 2 else 40)
        if view == 'top' and n == 1:                       # иначе метка ложится на метку 5
            off = (-60, -150)
        if not any(abs(p[0] - q[0]) + abs(p[1] - q[1]) < 8 for q in done):
            tag(p, n, RED, off)
        elif view == 'left':                               # обе петли совпадают на виде сбоку
            d.text((p[0] + off[0] + 18, p[1] - 44), '6 и 7', font=font(16, True), fill=RED)
        done.append(p)
    for n, (key, _) in DOTS.items():
        p = at(P[key])
        d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=CYAN)
        tag(p, n, CYAN, {8: (-80, -10), 9: (80, 70), 10: (-90, -60)}[n])
    views.append(label(img, text))

W = views[2].width
panel = Image.new('RGB', (W, views[2].height), (32, 34, 40))
d = ImageDraw.Draw(panel)
d.text((16, 10), 'Точки (x влево, y вверх, z вперёд), м', font=font(22, True), fill=TXT)
y = 52
for n, (key, name) in {**LINES, **DOTS}.items():
    p = mid(key) if n in LINES else P[key]
    colour = RED if n in LINES else CYAN
    d.text((16, y), '%d' % n, font=font(18, True), fill=colour)
    d.text((52, y), name, font=font(18), fill=TXT)
    d.text((52, y + 24), 'x %s · y %s · z %s' % tuple(num(v, 3) for v in p), font=font(16), fill=SUB)
    y += 56
d.text((16, y + 10), 'Створки: 0° закрыты, раскрытие %s°.' % num(P['hatch_open_deg'], 0), font=font(18), fill=TXT)
d.text((16, y + 38), 'Возвышение %s–%s°, походное %s°.' % (num(P['elevation_range'][0], 0), num(P['elevation_range'][1], 0),
                                                            num(P['elevation_stowed'], 0)), font=font(18), fill=TXT)
sheet('08_axes.jpg', 'Этап 2 · оси и точки', [('Красные — оси вращения и хода, голубые — точки Memory. Створки на картинке убраны.', SUB)],
      [views[:2], [views[2], panel]])
