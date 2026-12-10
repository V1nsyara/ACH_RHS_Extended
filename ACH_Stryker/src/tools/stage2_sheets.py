# Листы этапа 2 из рендеров blender/stage2_render.py и проверок blender/stage2_check.py.
# python stage2_sheets.py <папка рендеров> <check.json> <папка листов>     (нужен Pillow)
import json, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

src, check, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
META = json.load(open(os.path.join(src, 'meta.json')))
R = json.load(open(check, encoding='utf-8'))
BG, TXT, SUB = (18, 19, 22), (235, 236, 238), (185, 188, 195)
ORANGE, BLUE, GREEN = (255, 140, 20), (110, 170, 255), (125, 225, 140)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)


def load(name, width=None, back=(40, 43, 50)):
    i = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    c = Image.new('RGBA', i.size, (*back, 255))
    c.alpha_composite(i)
    if width:
        c = c.resize((width, round(c.height * width / c.width)), Image.LANCZOS)
    return c.convert('RGB')


def sheet(file, title, notes, rows, gap=12, heads=None):
    W = max(sum(i.width for i in r) + gap * (len(r) + 1) for r in rows)
    top = 56 + 27 * len(notes) + (34 if heads else 0)
    H = top + sum(max(i.height for i in r) + gap for r in rows)
    cv = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(cv)
    d.text((gap, 6), title, font=font(30, True), fill=TXT)
    for k, (t, c) in enumerate(notes):
        d.text((gap, 50 + 27 * k), t, font=font(19), fill=c)
    if heads:
        x = gap
        for (t, c), im in zip(heads, rows[0]):
            d.text((x, top - 34), t, font=font(22, True), fill=c)
            x += im.width + gap
    y = top
    for r in rows:
        x = gap
        for i in r:
            cv.paste(i, (x, y))
            x += i.width + gap
        y += max(i.height for i in r) + gap
    cv.save(os.path.join(out, file), quality=92)
    print(file, cv.size)


def label(img, text):
    ImageDraw.Draw(img).text((10, 6), text, font=font(20, True), fill=TXT)
    return img


sheet('01_compare.jpg', 'Этап 2 · форма башни: образец и своя', [('Своя геометрия, смоделирована по размерам образца. Фаски, болты и мелочь — этап 3, цвет — этап 4.', SUB)],
      [[load('turret_%s_ref' % v, 900), load('turret_%s_our' % v, 900)] for v in ('fl', 'rr', 'fr', 'rl')],
      heads=[('Образец', BLUE), ('Своя башня', ORANGE)])

# ---------- наложение: своя серым, контуры образца оранжевым, сетка 0,5 м ----------
rows = []
for view, text in (('left', 'Слева'), ('right', 'Справа'), ('top', 'Сверху'), ('front', 'Спереди'), ('rear', 'Сзади')):
    m = META['ortho_%s_our' % view]
    our = Image.open(os.path.join(src, 'ortho_%s_our.png' % view)).convert('RGBA')
    ref = Image.open(os.path.join(src, 'ortho_%s_ref.png' % view)).convert('RGBA')
    S, W, H = m['S'], our.width, our.height
    cx, cy, cz = m['c']
    U = {'left': (-1, cz), 'right': (1, cz), 'top': (-1, cz), 'front': (1, cx), 'rear': (-1, cx)}[view]
    V = {'left': (1, cy), 'right': (1, cy), 'top': (-1, cx), 'front': (1, cy), 'rear': (1, cy)}[view]
    cv = Image.new('RGBA', our.size, (32, 34, 40, 255))
    d = ImageDraw.Draw(cv)
    for k in range(-12, 13):
        a = k * 0.5
        p = W / 2 + (a - U[1]) * U[0] * S
        q = H / 2 - (a - V[1]) * V[0] * S
        d.line([(p, 0), (p, H)], fill=(62, 66, 76))
        d.line([(0, q), (W, q)], fill=(62, 66, 76))
    cv.alpha_composite(our)
    g = ref.convert('L').filter(ImageFilter.FIND_EDGES)
    a = ref.getchannel('A').filter(ImageFilter.FIND_EDGES)
    mask = ImageChops.lighter(g.point(lambda v: 255 if v > 20 else 0), a.point(lambda v: 255 if v > 40 else 0))
    edge = Image.new('RGBA', ref.size, (*ORANGE, 0))
    edge.putalpha(mask)
    cv.alpha_composite(edge)
    rows.append(label(cv.convert('RGB'), text))
sheet('02_overlay.jpg', 'Этап 2 · наложение', [('Серое — своя башня. Оранжевые линии — контуры образца. Сетка 0,5 м.', SUB)],
      [[rows[0]], [rows[1]], [rows[2]], [rows[3], rows[4]]])

sheet('03_vehicle.jpg', 'Этап 2 · на корпусе', [('Корпус этапа 1 (без стойки слева на крыше) и своя башня, без текстур.', SUB)],
      [[label(load('vehicle_front_our', 900), 'спереди'), label(load('vehicle_rear_our', 900), 'сзади')],
       [label(load('vehicle_side_our', 900), 'слева'), label(load('vehicle_low_our', 900), 'с высоты человека')]])

# ---------- движение ----------
g = R['gun_vs_hull']
PW, PH = 1824, 600
p = Image.new('RGB', (PW, PH), (32, 34, 40))
d = ImageDraw.Draw(p)
d.text((14, 8), 'Орудие: до какого угла не касается корпуса (азимут от носа влево)', font=font(22, True), fill=TXT)
cols = [i for i, a in enumerate(g['az']) if a % 30 == 0]
cw = (PW - 300) / len(cols)
for k, i in enumerate(cols):
    d.text((300 + k * cw, 48), '%d°' % g['az'][i], font=font(19, True), fill=SUB)
for r_, (key, name, limit) in enumerate((('depression', 'Вниз', -10), ('elevation', 'Вверх', 15))):
    y = 84 + 36 * r_
    d.text((14, y), name, font=font(19), fill=GREEN)
    for k, i in enumerate(cols):
        v = g[key][i]
        t = 'нет' if v is None else ('≥' if abs(v) >= abs(limit) else '') + ('%g°' % abs(v))
        d.text((300 + k * cw, y), t, font=font(19), fill=GREEN)
m2 = R['m2_turn']['0']
lines = [
    'Вращающиеся части башни (основание и вертлюг M2) за корпус не задевают: %s.' % ('да' if not R['base_vs_hull'] else 'есть касания'),
    'Свои части качающегося блока касаются стоек цапф с %g° возвышения и палубы башни с %g°.' % (
        min(v for k, v in R['self_new'].items() if 'deck' not in k), R['self_new'].get('spine / deck', 0)),
    'Пулемёт командира при горизонтальном орудии поворачивается на %d° вправо и на %d° влево (дальше ствол задевает дымовые мортирки).' % (m2['right'], m2['left']),
    'Голова водителя в люке (верх %.2f м): до орудия при 0° — %.2f м, при −5° — %.2f м, при −7,5° — касание (поза из прежней компоновки).' % (
        R['head_top'], R['head_distance']['0']['distance'], R['head_distance']['-5']['distance']),
    'Проверка: пересечение треугольников, без запаса; антенны и диффузор выхлопа не учитываются; лоток под орудием (внутри корпуса) — этап 5.',
]
for k, t in enumerate(lines):
    d.text((14, 196 + 44 * k), t, font=font(19), fill=TXT if k < 4 else SUB)
p = p.crop((0, 0, PW, 196 + 44 * len(lines) + 10))
sheet('04_motion.jpg', 'Этап 2 · движение', [('Три положения башни на корпусе и результаты расчёта.', SUB)],
      [[label(load('turn_060', 600), '60° влево'), label(load('turn_135', 600), '135°'), label(load('turn_260', 600), '260° (вправо)')], [p]])
