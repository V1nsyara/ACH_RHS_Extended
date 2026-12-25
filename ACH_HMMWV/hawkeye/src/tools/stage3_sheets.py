# Листы этапа 3 Hawkeye: ход раскладывания, подкосы, малые узлы, фазы и оси, таблица подкосов и проверки.
# python stage3_sheets.py <папка рендеров blender/stage3_render.py> <check.json> <axes.json> <odol.json> <выход>   (Pillow)
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont

src, check, axes, odol, out = sys.argv[1:6]
os.makedirs(out, exist_ok=True)
C = json.load(open(check, encoding='utf-8'))
A = json.load(open(axes, encoding='utf-8'))
O = json.load(open(odol, encoding='utf-8')) if os.path.exists(odol) else None
BG, FG, ACC, DIM = (44, 48, 46), (235, 235, 235), (255, 205, 60), (90, 96, 93)
FONT = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
W, GAP = 1800, 10
T = A['period']
D = A['deploy']
# цвета как в blender/stage2_kin.py
LEGEND = [('RHS M1152', (.56, .58, .55)), ('корпус', (.82, .66, .28)), ('орудие', (.45, .72, .9)), ('откидной верх опоры ствола', (.9, .42, .18)),
          ('домкраты', (.30, .62, .34)), ('сошники', (.70, .42, .70)), ('подкосы', (.88, .35, .55)), ('площадка', (.95, .55, .15)), ('подножки', (.10, .55, .55))]
SEQ = (0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0)                     # как в blender/stage3_render.py


def num(v, d=3):
    s = ('%.*f' % (d, v))
    s = s.rstrip('0').rstrip('.') if '.' in s else s
    return '0' if s in ('-0', '') else s.replace('-', '−').replace('.', ',')


def at(f):
    return '%s с (%d %%)' % (num(f * T, 1), round(f * 100))


def picture(name):
    """Рендер с прозрачным фоном на фоне листа; слой осей <name>_axes кладётся поверх."""
    im = Image.new('RGBA', (1, 1))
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


def sheet(name, title, parts, note=(), with_legend=True):
    """parts: ряды [(рендер, подпись), ...] или готовые картинки."""
    built = [p if isinstance(p, Image.Image) else [tile(n, c, (W - GAP * (len(p) - 1)) // len(p)) for n, c in p] for p in parts]
    height = lambda r: r.height if isinstance(r, Image.Image) else max(t.height for t in r)
    h = 56 + 30 * len(note) + (40 if with_legend else 0) + sum(height(r) + GAP for r in built)
    im = Image.new('RGB', (W, h), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 6), title, font=FONT(32), fill=ACC)
    y = 56
    for line in note:
        d.text((10, y), line, font=FONT(21), fill=FG)
        y += 30
    if with_legend:
        im.paste(legend(), (0, y))
        y += 40
    for r in built:
        if isinstance(r, Image.Image):
            im.paste(r, (0, y))
        else:
            x = 0
            for t in r:
                im.paste(t, (x, y))
                x += t.width + GAP
        y += height(r) + GAP
    im.save(os.path.join(out, name), quality=90)
    print(name, im.size)


def table(rows, widths, title=None):
    top = 36 if title else 0
    im = Image.new('RGB', (W, top + 36 * len(rows) + 10), BG)
    d = ImageDraw.Draw(im)
    if title:
        d.text((10, 0), title, font=FONT(25), fill=ACC)
    for k, row in enumerate(rows):
        x = 10
        for cell, w in zip(row, widths):
            d.text((x, top + 36 * k + 4), cell, font=FONT(21), fill=ACC if k == 0 else FG)
            x += w
        d.line((10, top + 36 * k + 38, W - 10, top + 36 * k + 38), fill=DIM)
    return im


NOTE = ('Позы посчитаны так, как их считает движок: по src/models/model.cfg и точкам Memory. Один источник ach_deploy, весь ход %d с.' % T,
        'Только видимый res 1; краска временная (этап 4). В игре не проверено.')


def seq(view, cols):
    cells = [('%s_%d' % (view, k), at(f)) for k, f in enumerate(SEQ)]
    return [cells[i:i + cols] for i in range(0, len(cells), cols)]


sheet('01_hod_szadi.jpg', 'Этап 3. Раскладывание: сзади-справа', seq('q_rear', 2), NOTE)
sheet('02_hod_speredi.jpg', 'Этап 3. Раскладывание: спереди-слева', seq('q_front', 2), NOTE)
sheet('03_hod_sboku.jpg', 'Этап 3. Раскладывание: левый борт', seq('side', 2), NOTE)

BR = (0.0, 0.2, 0.35, 0.45, 0.55, 0.65)
q = [('br_q_%d' % k, at(f)) for k, f in enumerate(BR)]
t = [('br_top_%d' % k, at(f)) for k, f in enumerate(BR)]
sheet('04_podkosy.jpg', 'Этап 3. Сошники и подкосы на ходу', [q[:3], q[3:], t[:3], t[3:]],
      ('Подкос телескопический: до 35 %% разворачивается вместе с сошником, потом шток выдвигается вслед за его пальцем. Расхождение проушины и пальца не больше %s мм.' % num(C['pin_mm'], 1),
       'Два ряда сверху — сзади-слева, два нижних — вид сверху.'))

sheet('05_uzly.jpg', 'Этап 3. Откидной верх опоры ствола, домкраты, подножки, площадка',
      [[('gr_0', 'Верх стоит: ' + at(0)), ('gr_1', at(0.89)), ('gr_2', at(0.93)), ('gr_3', 'Откинут: ' + at(1.0))],
       [('jk_0', 'Домкраты: ' + at(0)), ('jk_1', 'Балка: ' + at(0.2)), ('jk_2', 'Стойка: ' + at(0.35))],
       [('st_0', 'Подножка: ' + at(0)), ('st_1', 'Стойки: ' + at(0.15)), ('st_2', 'Настил: ' + at(0.3))],
       [('pl_0', 'Площадка: ' + at(0.55)), ('pl_1', at(0.68)), ('pl_2', 'Ноги выпущены: ' + at(0.8))]], NOTE)

# ---------- фазы ----------
PARTS = [('Подножки: стойки', 'step_l'), ('Подножки: настил', 'step_plate_l'), ('Домкраты: балки', 'jack_l'), ('Домкраты: стойки', 'jack_leg_l'),
         ('Сошники: разворот', 'spade_yaw_l'), ('Подкосы: разворот', 'brace_yaw_l'), ('Подкосы: наклон и шток', 'brace_rod_l'),
         ('Сошники: опускание', 'spade_l'), ('Площадка', 'platform'), ('Площадка: ноги', 'platform_legs'), ('Верх опоры ствола', 'gun_rest')]


def timeline():
    im = Image.new('RGB', (W, 40 + 34 * len(PARTS) + 30), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 0), 'Порядок фаз (складывание идёт в обратном порядке)', font=FONT(25), fill=ACC)
    x0, x1, y = 330, W - 140, 40
    X = lambda f: x0 + (x1 - x0) * f
    for k in range(13):
        d.line((X(k / 12), y, X(k / 12), y + 34 * len(PARTS)), fill=DIM)
        d.text((X(k / 12) - 6, y + 34 * len(PARTS) + 2), '%d с' % (k * T // 12), font=FONT(18), fill=FG)
    for label, bone in PARTS:
        a, b = D[bone]['phase']
        d.text((10, y + 3), label, font=FONT(21), fill=FG)
        d.rectangle((X(a), y + 6, X(b), y + 28), fill=(196, 150, 40))
        d.text((X(b) + 8, y + 4), '%s–%s с' % (num(a * T, 1), num(b * T, 1)), font=FONT(19), fill=FG)
        y += 34
    return im


vec = lambda p: '(' + '; '.join(num(x) for x in p) + ')'
ROWS = [('Кость', 'Родитель', 'Ось или ход, м', 'Точка на оси (походное положение)', 'Размах')]
for n, label in (('jack_', 'балка'), ('jack_leg_', 'стойка'), ('spade_yaw_', 'разворот сошника'), ('spade_', 'опускание сошника'),
                 ('brace_yaw_', 'разворот подкоса'), ('brace_tilt_', 'наклон подкоса'), ('brace_', 'крен подкоса'), ('brace_rod_', 'шток подкоса'),
                 ('platform', ''), ('platform_legs', ''), ('step_', ''), ('step_plate_', ''), ('gun_rest', '')):
    b = D[n + 'l' if n.endswith('_') else n]
    name = n + 'l / _r' if n.endswith('_') else n
    span = '%s°' % num(b['angle'], 1) if b['kind'] == 'rot' else '%s м' % num(float(np.linalg.norm(b['shift'])))
    ROWS.append((name + (' — ' + label if label else ''), b['parent'] or '—', vec(b['axis'] if b['kind'] == 'rot' else b['shift']),
                 vec(b['pivot']) if b['kind'] == 'rot' else '—', span))

sheet('06_fazy_i_osi.jpg', 'Этап 3. Фазы, кости и оси',
      [timeline(), [('x_side_t', 'Оси: поход, сбоку'), ('x_side_d', 'Оси: разложено, сбоку')], [('x_top_t', 'Поход, сверху'), ('x_top_d', 'Разложено, сверху')],
       table(ROWS, (430, 300, 290, 480, 150))],
      ('Красные отрезки — оси из Memory (ach_<кость>_axis). Координаты: X влево; Y вверх от земли; Z вперёд. Правые части (_r) зеркальны левым.',))


# ---------- подкосы: графики и таблица ----------
def track(bone, f):
    b = D[bone]
    a, c = b['phase']
    if 'track' in b:
        return float(np.interp(f, [p[0] for p in b['track']], [p[1] for p in b['track']]))
    full = b['angle'] if b['kind'] == 'rot' else float(np.linalg.norm(b['shift']))
    return full * min(1.0, max(0.0, (f - a) / (c - a)))


CURVES = [('разворот', 'brace_yaw_l', (255, 205, 60)), ('наклон', 'brace_tilt_l', (90, 170, 255)), ('крен', 'brace_l', (120, 220, 120))]


def chart(title, curves, lo, hi, step, unit):
    h, x0, x1, y0, y1 = 330, 90, W // 2 - 30, 70, 300
    im = Image.new('RGB', (W // 2 - 5, h), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 0), title, font=FONT(25), fill=ACC)
    X = lambda f: x0 + (x1 - x0) * (f - 0.1) / 0.55
    Y = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo)
    v = lo
    while v <= hi + 1e-9:
        d.line((x0, Y(v), x1, Y(v)), fill=DIM)
        d.text((10, Y(v) - 12), num(v, 2) + unit, font=FONT(18), fill=FG)
        v += step
    for f in (0.1, 0.2, 0.35, 0.45, 0.55, 0.65):
        d.text((X(f) - 18, y1 + 4), '%s с' % num(f * T, 1), font=FONT(17), fill=FG)
    x = 90
    for label, bone, color in curves:
        d.line([(X(f), Y(track(bone, f))) for f in np.linspace(0.1, 0.65, 221)], fill=color, width=3)
        d.line((x, 48, x + 30, 48), fill=color, width=4)
        d.text((x + 38, 35), label, font=FONT(19), fill=FG)
        x += 180
    return im


both = Image.new('RGB', (W, 330), BG)
both.paste(chart('Левый подкос: углы', CURVES, -120, 60, 30, '°'), (0, 0))
both.paste(chart('Левый подкос: выход штока', [('шток', 'brace_rod_l', (245, 150, 180))], 0, 0.6, 0.1, ' м'), (W // 2, 0))
rows = [('Доля хода', 'Время, с', 'Разворот (brace_yaw), °', 'Наклон (brace_tilt), °', 'Крен (brace), °', 'Шток (brace_rod), м')]
for f in sorted({p[0] for p in D['brace_tilt_l']['track']} | {0.2}):
    rows.append(('%d %%' % round(f * 100), num(f * T, 1), num(track('brace_yaw_l', f), 1), num(track('brace_tilt_l', f), 1),
                 num(track('brace_l', f), 2), num(track('brace_rod_l', f))))

# ---------- проверки ----------
empty = lambda d: 'нет' if not d else '; '.join(map(str, d))[:80]
ov = C['overlap_mm']
checks = [('Проверка (101 положение раскладывания)', 'Итог'),
          ('Анимации model.cfg против кинематики src/models/axes.json', 'расхождение %s мм' % num(C['engine_vs_axes_mm'], 1)),
          ('Опоры и откидной верх против корпуса RHS, своего корпуса и тумбы', 'пересечений ' + ('нет' if not C['body'] else empty(C['body']))),
          ('Подвижные части друг с другом (кроме шарниров и телескопов)', 'пересечений ' + empty(C['own'])),
          ('Орудие в походном положении против подвижных частей', 'пересечений ' + empty(C['gun'])),
          ('Колёса: ход задней подвески 0,12 и поворот передних ±38°', 'деталей в объёме колеса: сзади %d, спереди %d' % (C['wheels']['rear'], C['wheels']['front'])),
          ('Ниже уровня земли', 'только лемехи сошников, %d мм (так и задумано)' % round(-1000 * C['lowest']['spade_l'])),
          ('Наименьшее перекрытие телескопов: подкос / балка / стойка / подножка', '%d / %d / %d / %d мм' % (ov['brace'], ov['jack'], ov['jack_leg'], ov['step'])),
          ('Проушина штока подкоса против пальца сошника', 'не дальше %s мм' % num(C['pin_mm'], 1)),
          ('Висящие детали (21 положение)', 'нет' if not C['floating'] else empty(C['floating']))]
if O:
    checks.append(('Binarize → ODOL → разбор: кости / анимации / выделения res 1', '%d из %d / %d из %d / %d без потерь' % (O['bones'][1], O['bones'][0], O['anims'][1], O['anims'][0], O['selections'] - len(O['lost']))))
    checks.append(('Позы после бинаризации против исходных', 'расхождение %s мм' % num(O['max_mm'])))

sheet('07_podkosy_i_proverki.jpg', 'Этап 3. Таблица подкосов и проверки',
      [both, table(rows, (200, 180, 380, 380, 260, 300)), table(checks, (1000, 780))],
      ('Между точками таблицы движок идёт по прямой: каждый отрезок — отдельный класс анимации того же источника.',), with_legend=False)
