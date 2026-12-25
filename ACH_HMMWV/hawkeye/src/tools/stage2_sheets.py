# Листы этапа 2 Hawkeye: общий вид, узлы, наводка, опоры, оси, расчёт и таблица проверок.
# python stage2_sheets.py <папка рендеров blender/stage2_render.py> <check.json> <axes.json> <выход>   (Pillow)
import json, os, sys
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont

src, check, axes, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
C = json.load(open(check, encoding='utf-8'))
A = json.load(open(axes, encoding='utf-8'))
BG, FG, ACC = (44, 48, 46), (235, 235, 235), (255, 205, 60)
FONT = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
W, GAP = 1800, 10
# цвета как в blender/stage2_render.py
LEGEND = [('RHS M1152', (.56, .58, .55)), ('корпус, этап 1', (.82, .66, .28)), ('тумба и кронштейны', (.55, .40, .24)),
          ('поворотная часть', (.25, .45, .78)), ('люлька', (.45, .72, .9)), ('ствол (откат)', (.50, .36, .70)),
          ('цилиндры', (.82, .22, .20)), ('домкраты', (.30, .62, .34)), ('сошники', (.70, .42, .70)),
          ('подкосы', (.88, .35, .55)), ('площадка', (.95, .55, .15)), ('подножки', (.10, .55, .55))]


def picture(name):
    """Рендер с прозрачным фоном на фоне листа; слой осей <name>_axes кладётся поверх."""
    shot = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    im = Image.alpha_composite(Image.new('RGBA', shot.size, BG + (255,)), shot)
    over = os.path.join(src, name + '_axes.png')
    if os.path.exists(over):
        im = Image.alpha_composite(im, Image.open(over).convert('RGBA'))
    return im.convert('RGB')


def tile(name, caption, w):
    im = picture(name)
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, d.textlength(caption, font=FONT(22)) + 20, 34), fill=BG)
    d.text((10, 3), caption, font=FONT(22), fill=FG)
    return im


def legend():
    im = Image.new('RGB', (W, 36), BG)
    d = ImageDraw.Draw(im)
    x = 10
    for text, c in LEGEND:
        d.rectangle((x, 9, x + 18, 27), fill=tuple(int(v * 255) for v in c))
        d.text((x + 24, 4), text, font=FONT(19), fill=FG)
        x += 24 + d.textlength(text, font=FONT(19)) + 18
    return im


def sheet(name, title, rows, note=(), extra=None):
    built = [[tile(n, c, (W - GAP * (len(r) - 1)) // len(r)) for n, c in r] for r in rows]
    h = 56 + 30 * len(note) + 40 + sum(max(t.height for t in r) + GAP for r in built) + (extra.height + GAP if extra else 0)
    im = Image.new('RGB', (W, h), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 6), title, font=FONT(32), fill=ACC)
    y = 56
    for line in note:
        d.text((10, y), line, font=FONT(21), fill=FG)
        y += 30
    im.paste(legend(), (0, y))
    y += 40
    for r in built:
        x = 0
        for t in r:
            im.paste(t, (x, y))
            x += t.width + GAP
        y += max(t.height for t in r) + GAP
    if extra:
        im.paste(extra, (0, y))
    im.save(os.path.join(out, name), quality=90)
    print(name, im.size)


def table(rows, widths):
    im = Image.new('RGB', (W, 36 * len(rows) + 10), BG)
    d = ImageDraw.Draw(im)
    for k, row in enumerate(rows):
        x = 10
        for cell, w in zip(row, widths):
            d.text((x, 36 * k + 4), cell, font=FONT(21), fill=ACC if k == 0 else FG)
            x += w
        d.line((10, 36 * k + 38, W - 10, 36 * k + 38), fill=(90, 96, 93))
    return im


NOTE = ('Только видимый res 1; краска временная (этап 4), костей и анимаций ещё нет (этап 3). В игре не проверено.',)

sheet('01_obshchiy_vid.jpg', 'Этап 2. Орудийная установка на корпусе: поход и боевое положение',
      [[('t_q_rear', 'Поход'), ('d_q_rear', 'Боевое, возвышение 20°')], [('t_q_front', 'Поход'), ('d_q_front', 'Боевое')],
       [('t_side', 'Поход, левый борт'), ('d_side', 'Боевое, левый борт')], [('t_top', 'Поход, сверху'), ('d_top', 'Боевое, сверху')],
       [('t_rear', 'Поход, сзади'), ('d_rear', 'Боевое, сзади')], [('t_front', 'Поход, спереди'), ('d_front', 'Боевое, спереди')]], NOTE)

sheet('02_uzly.jpg', 'Этап 2. Узлы: тумба, поворотная часть, люлька, цилиндры подъёма',
      [[('u_left', 'Слева: цилиндр, штурвалы'), ('u_right', 'Справа: цилиндр')],
       [('u_rear', 'Сзади-справа: казённик'), ('u_front', 'Спереди-слева')],
       [('u_side', 'Установка без корпуса, сбоку'), ('u_bed', 'Тумба в кузове')]],
      ('Из M119: лафет с прицелом и штурвалами, люлька, ствол с казёнником. Свои: тумба, кольцо погона, проушины, цилиндры.',))

sheet('03_navodka.jpg', 'Этап 2. Наводка: возвышение, откат, сектор ±45°',
      [[('e_6', 'Возвышение +1° (минимум прямо по носу)'), ('e_35', '+30°'), ('e_77', '+72°')],
       [('r_0', 'Ствол впереди'), ('r_1', 'Откат 0,2 м')],
       [('az_0', 'Азимут −45° (вправо), возвышение 5°'), ('az_90', 'Азимут +45° (влево)')]], NOTE)

sheet('04_opory.jpg', 'Этап 2. Опоры: сложенные и выпущенные',
      [[('s_jack_t', 'Домкраты: поход'), ('s_jack_d', 'Домкраты: выпущены')],
       [('s_spade_t', 'Сошники и площадка: поход'), ('s_spade_d', 'Сошники и площадка: боевое')],
       [('s_under_t', 'Корма: поход'), ('s_under_d', 'Корма: боевое')],
       [('s_step_t', 'Подножка: поход'), ('s_step_d', 'Подножка: боевое')],
       [('s_mid_rear', 'Половина хода'), ('s_mid_front', 'Половина хода, спереди')]], NOTE)


def num(v):
    return ('%.3f' % v).rstrip('0').rstrip('.').replace('-', '−').replace('.', ',') if v else '0'


NAMES = {'otocvez': 'поворот', 'otochlaven': 'возвышение', 'recoil': 'откат', 'cyl_body': 'корпус цилиндра', 'cyl_rod': 'шток цилиндра',
         'jack_': 'балка домкрата', 'jack_leg_': 'стойка домкрата', 'spade_yaw_': 'разворот сошника', 'spade_': 'опускание сошника',
         'brace_yaw_': 'разворот подкоса', 'brace_tilt_': 'наклон подкоса', 'gun_rest': 'верх опоры ствола', 'brace_': 'корпус подкоса', 'brace_rod_': 'шток подкоса', 'platform': 'площадка', 'platform_legs': 'ноги площадки',
         'step_': 'стойки подножки', 'step_plate_': 'настил подножки'}
rows = [('Кость', 'Узел', 'Родитель', 'Ось или ход', 'Точка на оси (походное положение)', 'Размах')]
vec = lambda p: '(' + '; '.join(num(x) for x in p) + ')'


def row(n, b, span):
    key = n if n in NAMES else n[:-1]                                  # парные: без буквы борта
    rows.append((n, NAMES[key], b.get('parent') or '—', vec(b['axis'] if b['kind'] == 'rot' else b['shift']),
                 vec(b['pivot']) if b['kind'] == 'rot' else '—', span))


g = A['gun']
row('otocvez', g['otocvez'], '−45…+45°')
row('otochlaven', g['otochlaven'], '−5…+72°')
row('recoil', g['recoil'], '0,2 м')
T = A['cylinder']['table']
for n, k in (('cyl_body', 'body'), ('cyl_rod', 'rod')):
    a = [r[k] for r in T]
    row(n, g[n], '%s…%s°' % (num(round(min(a), 1)), num(round(max(a), 1))))
for n, b in A['deploy'].items():
    if n.endswith('_r'):
        continue
    if n.endswith('_l'):
        n2 = n + ' / _r'
    span = '%s°' % num(round(b['angle'], 1)) if b['kind'] == 'rot' else '%s м' % num(sum(x * x for x in b['shift']) ** 0.5)
    row(n, b, span)
    if n.endswith('_l'):
        rows[-1] = (n2,) + rows[-1][1:]
sheet('05_osi.jpg', 'Этап 2. Оси всех подвижных частей (красные)',
      [[('x_side_t', 'Поход, сбоку'), ('x_side_d', 'Боевое, сбоку')], [('x_top_t', 'Поход, сверху'), ('x_top_d', 'Боевое, сверху')]],
      ('Координаты (X влево; Y вверх от земли; Z вперёд), м. Правые части (_r) зеркальны левым. Источник: src/models/axes.json.',),
      table(rows, (240, 260, 170, 300, 520, 200)))

deg = lambda v: ('%+d' % v).replace('-', '−') if v else '0'
low = lambda a: ', '.join('%s…%s°' % (deg(r[0]), deg(r[1])) for r in C['sweep'][str(a)])
cyl = C['cylinder']


def crew(role):
    r = C['standing'][role]
    gun = {low_ for low_ in (', '.join('%s…%s°' % (deg(x[0]), deg(x[1])) for x in v['free']) for v in r.values())}
    feet = sorted(int(a) for a, v in r.items() if v['fixed'])
    return ', '.join(sorted(gun)), feet


g_free, g_hit = crew('gunner')
l_free, l_hit = crew('loader')
count = lambda d: sum(v[0] for v in d.values()) if d else 0
rows = [('Проверка', 'Итог'),
        ('Наводка по орудию и корпусу, откат 0 и 0,2: азимут 0…±25°', 'свободно ' + ', '.join(sorted({low(a) for a in range(-25, 26) if str(a) in C['sweep']}))),
        ('Наводка: ±30° / ±35° / ±40° и ±45°', ' / '.join([low(30), low(35), low(45)]) + ' (как на этапе 1)'),
        ('Качающаяся часть против своей поворотной', 'свои детали: 0; касания внутри самой M119 есть (люлька в лафете, казённик с +64°)'),
        ('Цилиндры подъёма: длина, соосность, перекрытие половин', ('%.3f…%.3f м, %.2f мм, не меньше %.0f мм' % (*cyl['length'], cyl['off_axis_mm'], cyl['min_overlap_mm'])).replace('.', ',')),
        ('Опоры: поход / боевое / 7 промежуточных положений', 'пересечений %d / %d / %d' % (count(C['support_travel']), count(C['support_deployed']), sum(count(v) for v in C['support_mid'].values()))),
        ('Поход: орудие против корпуса и опор', ('пересечений %d, между стволом и ложементом %.1f мм' % (count(C['travel_hits']), C['barrel_over_saddle_mm'])).replace('.', ',')),
        ('Боевое: пяты домкратов и ног площадки / лемех сошника', 'на уровне земли / %.0f мм в грунт' % (-1000 * C['ground']['spade_l'])),
        ('Колёса: ход задней подвески 0,12 и поворот передних 38°', 'деталей в объёме колеса 0'),
        ('Сидящие в походе', 'пересечений с орудием, тумбой и опорами 0'),
        ('Наводчик на площадке, поворот с орудием ±20°', 'орудие не задевает: ' + g_free + ('; ногой в подкос при %s°' % ', '.join(deg(a) for a in g_hit) if g_hit else '')),
        ('Заряжающий на площадке, поворот с орудием ±20°', 'орудие не задевает: ' + l_free + ('; ногой в подкос при %s°' % ', '.join(deg(a) for a in l_hit) if l_hit else '')),
        ('Объёмы боеукладки этапа 0 (ящик перед установкой и на арках)', 'свободны во всём секторе и в походе' if not C['ammo'] and not C['ammo_travel'] else 'заняты: %s' % (sorted(C['ammo']) + C['ammo_travel'])),
        ('Висящие детали: поход / боевое', '%d / %d' % (len(C['floating']['travel']), len(C['floating']['deployed']))),
        ('Высота в походе по сложенным сошникам', ('%.2f м' % C['height_travel']).replace('.', ','))]
sheet('06_raschet_i_proverki.jpg', 'Этап 2. Расчёт и таблица проверок',
      [[('m_q', 'Расчёт на площадке'), ('m_side', 'Вид сбоку')], [('m_top', 'Сверху, прямо'), ('m_az20', 'Сверху, поворот +20°')],
       [('m_seat', 'Расчёт на скамьях в походе'), ('t_rear', 'Поход, сзади')]],
      ('Позы манекенов — из замеров этапа 0, настоящие позы расчёта — этап 5.',), table(rows, (720, 1070)))
