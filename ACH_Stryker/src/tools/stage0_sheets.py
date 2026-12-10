# Этап 0: чертёжные листы из замеров и рендеров blender/stage0_measure.py.
# python stage0_sheets.py <папка замеров> <папка листов>     (нужны Pillow и numpy)
import json, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

data, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
R = json.load(open(os.path.join(data, 'measure.json'), encoding='utf-8'))
META = json.load(open(os.path.join(data, 'ortho', 'meta.json')))
MAPS = np.load(os.path.join(data, 'maps.npz'))

BG, GRID, AXIS, TXT, DIM = (28, 29, 32), (58, 60, 66), (110, 114, 124), (225, 227, 230), (120, 220, 255)
ORANGE, BLUE = (255, 140, 20), (110, 170, 255)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
F, FS, FB = font(20), font(16), font(30, True)
RING = R['nodes']['turret_0']
TRUN = R['nodes']['weapon_0_1']


def img(name):
    return Image.open(os.path.join(data, 'ortho', name + '.png')).convert('RGBA')


def mapper(key):
    """мир (x, y, z) -> пиксель вида key."""
    m = META[key]
    view = key.split('_')[-1]
    S, (cx, cy, cz), W, H = m['S'], m['c'], m['w'] * m['S'], m['h'] * m['S']
    uv = {'side': lambda x, y, z: (-z + cz, y - cy), 'top': lambda x, y, z: (-z + cz, -x + cx),
          'front': lambda x, y, z: (x - cx, y - cy), 'rear': lambda x, y, z: (-x + cx, y - cy)}[view]

    def f(x=0.0, y=0.0, z=0.0):
        u, v = uv(x, y, z)
        return W / 2 + u * S, H / 2 - v * S
    return f


def outline(src, color):
    """контуры рендера (силуэт и перепады яркости) цветным слоем."""
    g = src.convert('L').filter(ImageFilter.FIND_EDGES)
    a = src.getchannel('A').filter(ImageFilter.FIND_EDGES)
    m = ImageChops.lighter(g.point(lambda v: 255 if v > 22 else 0), a.point(lambda v: 255 if v > 40 else 0))
    layer = Image.new('RGBA', src.size, (*color, 0))
    layer.putalpha(m)
    return layer


def grid(key, base_layers, title):
    """кадр вида: сетка 0,5 м, слои, подписи."""
    size = img(key if key in META else base_layers[0][0]).size
    f = mapper(key)
    m = META[key]
    view = key.split('_')[-1]
    cv = Image.new('RGBA', size, (*BG, 255))
    d = ImageDraw.Draw(cv)
    cx, cy, cz = m['c']
    hz = 'z' if view in ('side', 'top') else 'x'
    vt = 'x' if view == 'top' else 'y'
    for k in range(-12, 13):
        a = k * 0.5
        major = k % 2 == 0
        p = f(**{hz: a, vt: (cy if vt == 'y' else cx)})
        if 0 <= p[0] < size[0]:
            d.line([(p[0], 0), (p[0], size[1])], fill=AXIS if a == 0 else GRID, width=2 if a == 0 else 1)
            if major:
                d.text((p[0] + 4, size[1] - 22), '%s %g' % (hz, a), font=FS, fill=AXIS)
        q = f(**{vt: a, hz: (cz if hz == 'z' else cx)})
        if 0 <= q[1] < size[1] - 24:
            d.line([(0, q[1]), (size[0], q[1])], fill=AXIS if a == 0 else GRID, width=2 if a == 0 else 1)
            if major:
                d.text((4, q[1] - 20), '%s %g' % (vt, a), font=FS, fill=AXIS)
    for name, mode in base_layers:
        s = img(name)
        cv.alpha_composite(s if mode is None else outline(s, mode))
    ImageDraw.Draw(cv).text((12, 8), title, font=F, fill=TXT)
    return cv


def dim(cv, f, a, b, label, off=(0, 0), color=DIM):
    """размерная линия между точками мира a и b со смещением в пикселях."""
    d = ImageDraw.Draw(cv)
    p, q = f(**a), f(**b)
    p2, q2 = (p[0] + off[0], p[1] + off[1]), (q[0] + off[0], q[1] + off[1])
    for s, e in ((p, p2), (q, q2)):
        d.line([s, e], fill=(*color,), width=1)
    d.line([p2, q2], fill=color, width=2)
    v = np.subtract(q2, p2)
    v = v / (np.linalg.norm(v) or 1)
    n = np.array([-v[1], v[0]])
    for tip, s in ((np.array(p2), 1), (np.array(q2), -1)):
        d.polygon([tuple(tip), tuple(tip + s * v * 11 + n * 4), tuple(tip + s * v * 11 - n * 4)], fill=color)
    mid = (np.array(p2) + np.array(q2)) / 2
    w = d.textlength(label, font=FS)
    box = (mid[0] - w / 2 - 4, mid[1] - 11, mid[0] + w / 2 + 4, mid[1] + 11)
    d.rectangle(box, fill=(*BG, 255))
    d.text((box[0] + 4, box[1]), label, font=FS, fill=color)


def mark(cv, f, p, label, off=(40, -40)):
    d = ImageDraw.Draw(cv)
    s = f(**p)
    e = (s[0] + off[0], s[1] + off[1])
    d.ellipse([s[0] - 5, s[1] - 5, s[0] + 5, s[1] + 5], outline=(255, 235, 90), width=2)
    d.line([s, e], fill=(255, 235, 90), width=1)
    w = d.textlength(label, font=FS)
    x = e[0] if off[0] >= 0 else e[0] - w
    d.rectangle((x - 3, e[1] - 11, x + w + 3, e[1] + 11), fill=(*BG, 255))
    d.text((x, e[1] - 11), label, font=FS, fill=(255, 235, 90))


def sheet(name, title, notes, rows):
    """rows: список строк, строка — список картинок."""
    gap = 14
    W = max(sum(i.width for i in r) + gap * (len(r) - 1) for r in rows) + 2 * gap
    top = 56 + 26 * len(notes)
    H = top + sum(max(i.height for i in r) + gap for r in rows) + gap
    cv = Image.new('RGB', (W, H), (16, 17, 19))
    d = ImageDraw.Draw(cv)
    d.text((gap, 8), title, font=FB, fill=TXT)
    for k, (text, color) in enumerate(notes):
        d.text((gap, 52 + 26 * k), text, font=F, fill=color)
    y = top
    for r in rows:
        x = gap
        for i in r:
            cv.paste(i.convert('RGB'), (x, y))
            x += i.width + gap
        y += max(i.height for i in r) + gap
    cv.save(os.path.join(out, name))
    print(name, cv.size)


def roof(z, which):
    xs, zs = MAPS['xs'], MAPS['zs']
    i = int(np.argmin(abs(zs - z)))
    b = MAPS[which][max(i - 2, 0):i + 3][:, abs(xs) <= 0.9]
    b = b[~np.isnan(b)]
    return float(np.median(b)) if b.size else None


r_rhs, r_ba = roof(-0.87, 'rhs_skin'), roof(-0.87, 'ba')
muzzle = R['muzzle_z']
tb = R['turret_bounds']
rr = R['ring_radius']
LEG = [('Серое — RHS M1126 (основа). Оранжевые контуры — образец M1128. Сетка 0,5 м; y — от земли, z — вперёд от начала модели.', TXT)]

# ---------- 1. бок ----------
a = grid('rhs_side', [('rhs_side', None), ('ba_side', ORANGE)], 'Совмещение, вид слева')
f = mapper('rhs_side')
dim(a, f, {'y': 0, 'z': -2.9}, {'y': r_rhs, 'z': -2.9}, 'крыша RHS %.2f' % roof(-2.9, 'rhs_skin'), (-150, 0), BLUE)
dim(a, f, {'y': 0, 'z': -1.4}, {'y': r_ba, 'z': -1.4}, 'крыша образца %.2f' % r_ba, (0, 0), ORANGE)
dim(a, f, {'y': 0.53, 'z': 1.80}, {'y': 0.53, 'z': -1.96}, 'колёсная база RHS 3,76', (0, 135))
b = grid('ba_side', [('ba_side', None)], 'Образец (только для справки)')
g = mapper('ba_side')
dim(b, g, {'y': 0, 'z': -3.2}, {'y': tb[1][1], 'z': -3.2}, 'верх %.2f' % tb[1][1], (-90, 0))
dim(b, g, {'y': 0, 'z': TRUN[2]}, {'y': TRUN[1], 'z': TRUN[2]}, 'ось цапф %.2f' % TRUN[1], (0, 0))
dim(b, g, {'y': TRUN[1], 'z': muzzle}, {'y': TRUN[1], 'z': tb[0][2]}, 'ствол и башня %.2f' % (muzzle - tb[0][2]), (0, -170))
sheet('01_side.png', 'Этап 0 · вид сбоку', LEG, [[a], [b]])

# ---------- 2. сверху ----------
a = grid('rhs_top', [('rhs_top', None), ('ba_top', ORANGE)], 'Совмещение, вид сверху (нос влево, левый борт внизу)')
f = mapper('rhs_top')
d = ImageDraw.Draw(a)
c = f(x=RING[0], z=RING[2])
s = META['rhs_top']['S']
d.ellipse([c[0] - rr * s, c[1] - rr * s, c[0] + rr * s, c[1] + rr * s], outline=(255, 235, 90), width=3)
mark(a, f, {'x': RING[0], 'z': RING[2]}, 'ось погона z %.2f, диаметр %.2f' % (RING[2], 2 * rr), (-330, -150))
b = grid('ba_top', [('ba_top', None)], 'Образец')
g = mapper('ba_top')
w = next(i for i in R['width'] if i['y'] == 1.5)
dim(b, g, {'x': 1.325, 'z': 2.4}, {'x': -1.325, 'z': 2.4}, 'корпус %.2f' % w['ba'], (-30, 0))
dim(b, g, {'x': tb[1][0], 'z': -2.2}, {'x': tb[0][0], 'z': -2.2}, 'башня %.2f' % (tb[1][0] - tb[0][0]), (175, 0))
sheet('02_top.png', 'Этап 0 · вид сверху', LEG, [[a], [b]])

# ---------- 3. спереди и сзади ----------
row = []
for view, label in (('front', 'Спереди (левый борт справа)'), ('rear', 'Сзади (левый борт слева)')):
    row.append(grid('rhs_' + view, [('rhs_' + view, None), ('ba_' + view, ORANGE)], label))
row2 = [grid('ba_front', [('ba_front', None)], 'Образец спереди'), grid('ba_rear', [('ba_rear', None)], 'Образец сзади')]
f = mapper('ba_front')
dim(row2[0], f, {'x': -1.325, 'y': 0.35}, {'x': 1.325, 'y': 0.35}, 'корпус %.2f' % w['ba'], (0, 45))
sheet('03_front_rear.png', 'Этап 0 · виды спереди и сзади', LEG, [row, row2])

# ---------- 4. башня ----------
N = R['nodes']
a = grid('turret_side', [('turret_side', None)], 'Башня слева')
f = mapper('turret_side')
mark(a, f, {'y': TRUN[1], 'z': TRUN[2]}, 'ось цапф: y %.2f, z %.2f' % (TRUN[1], TRUN[2]), (110, 150))
mark(a, f, {'y': RING[1], 'z': RING[2]}, 'погон: y %.2f, z %.2f' % (RING[1], RING[2]), (-60, 110))
mark(a, f, {'y': N['recoil_0_0'][1], 'z': N['recoil_0_0'][2]}, 'узел отката z %.2f' % N['recoil_0_0'][2], (40, -110))
mark(a, f, {'y': TRUN[1], 'z': muzzle}, 'дуло z %.2f' % muzzle, (-20, 90))
dim(a, f, {'y': TRUN[1], 'z': muzzle}, {'y': TRUN[1], 'z': TRUN[2]}, 'от цапф до дула %.2f' % (muzzle - TRUN[2]), (0, -185))
dim(a, f, {'y': r_ba, 'z': -3.0}, {'y': tb[1][1], 'z': -3.0}, '%.2f' % (tb[1][1] - r_ba), (0, 0))
for z, dia in R['barrel']:
    if dia:
        p = f(y=TRUN[1] - dia / 2, z=z)
        ImageDraw.Draw(a).text((p[0] - 24, p[1] + 14), 'Ø %.2f' % dia, font=FS, fill=DIM)
b = grid('turret_top', [('turret_top', None)], 'Башня сверху')
g = mapper('turret_top')
mark(b, g, {'x': N['turret_0_0'][0], 'z': N['turret_0_0'][2]}, 'ось люка командира x %.2f, z %.2f' % tuple(N['turret_0_0'][i] for i in (0, 2)), (-90, -80))
mark(b, g, {'x': N['weapon_0'][0], 'z': N['weapon_0'][2]}, 'вертлюг M2', (-120, 40))
mark(b, g, {'x': N['M240C_coax_clean'][0], 'z': N['M240C_coax_clean'][2]}, 'спаренный M240', (80, 130))
mark(b, g, {'x': N['scope_00'][0], 'z': N['scope_00'][2]}, 'перископ', (60, -110))
dim(b, g, {'x': tb[1][0], 'z': -2.95}, {'x': tb[0][0], 'z': -2.95}, '%.2f' % (tb[1][0] - tb[0][0]), (0, 0))
row = [grid('turret_front', [('turret_front', None)], 'Башня спереди'), grid('turret_rear', [('turret_rear', None)], 'Башня сзади')]
f = mapper('turret_front')
dim(row[0], f, {'x': -0.728, 'y': 3.3}, {'x': 0.772, 'y': 3.3}, 'качающийся блок 1,50', (0, 0))
sheet('04_turret.png', 'Этап 0 · башня образца (по этим размерам моделируется своя)',
      [('Координаты в метрах в системе модели RHS. Диаметр погона %.2f м.' % (2 * rr), TXT)], [[a], [b], row])

# ---------- 5. что менять в RHS ----------
a = grid('remove_top', [('remove_top', None)], 'Сверху')
f = mapper('remove_top')
d = ImageDraw.Draw(a)
c = f(x=RING[0], z=RING[2])
s = META['remove_top']['S']
d.ellipse([c[0] - rr * s, c[1] - rr * s, c[0] + rr * s, c[1] + rr * s], outline=(255, 255, 255), width=2)
b = grid('remove_side', [('remove_side', None)], 'Слева')

PW, PH = a.width, 520
p = Image.new('RGB', (PW, PH), BG)
d = ImageDraw.Draw(p)
d.text((12, 8), 'Высота крыши по оси машины (медиана по ширине ±0,9 м)', font=F, fill=TXT)
z0, z1, y0, y1 = 3.0, -3.2, 1.5, 2.35
px = lambda z: 90 + (z0 - z) / (z0 - z1) * (PW - 130)
py = lambda y: PH - 50 - (y - y0) / (y1 - y0) * (PH - 110)
for y in np.arange(y0, y1 + 0.001, 0.1):
    d.line([(90, py(y)), (PW - 40, py(y))], fill=GRID)
    d.text((30, py(y) - 11), '%.1f' % y, font=FS, fill=AXIS)
for z in range(3, -4, -1):
    d.line([(px(z), py(y0)), (px(z), py(y1))], fill=GRID)
    d.text((px(z) - 14, PH - 40), 'z %d' % z, font=FS, fill=AXIS)
for which, color, label in (('rhs_skin', BLUE, 'RHS M1126'), ('ba', ORANGE, 'образец M1128')):
    pts = [(px(z), py(h)) for z in np.arange(z0, z1, -0.04) for h in [roof(z, which)] if h and y0 < h < y1]
    d.line(pts, fill=color, width=3)
    k = 0 if which == 'rhs_skin' else 1
    d.text((PW - 260, 44 + 24 * k), label, font=F, fill=color)
for z in (0.0, -0.87, -2.3):
    hi, lo = roof(z, 'rhs_skin'), roof(z, 'ba')
    d.line([(px(z), py(hi)), (px(z), py(lo))], fill=DIM, width=2)
    d.text((px(z) + 6, py((hi + lo) / 2) - 11), 'опустить на %.2f' % (hi - lo), font=FS, fill=DIM)

TH = 330
t = Image.new('RGB', (PW, TH), BG)
d = ImageDraw.Draw(t)
d.text((12, 8), 'Углы орудия без касания корпуса, градусы (расчёт по башне образца; азимут от носа влево)', font=F, fill=TXT)
cl = R['clearance']
cols = [i for i, az in enumerate(cl['rhs']['az']) if az % 45 == 0]
cw = (PW - 420) / len(cols)
for k, i in enumerate(cols):
    d.text((420 + k * cw, 48), '%d°' % cl['rhs']['az'][i], font=F, fill=AXIS)
fmt = lambda v, sign: 'нет' if v is None else (('≥' if abs(v) >= (10 if sign < 0 else 15) else '') + ('%g' % v))
y = 84
for kind, sign, head in (('depression', -1, 'Склонение'), ('elevation', 1, 'Возвышение')):
    for key, color, label in (('rhs', BLUE, 'RHS без переделки'), ('rhs_lowered', (120, 230, 140), 'RHS с опущенной крышей'),
                              ('ba', ORANGE, 'корпус образца')):
        d.text((12, y), '%s: %s' % (head, label), font=FS, fill=color)
        for k, i in enumerate(cols):
            d.text((420 + k * cw, y), fmt(cl[key][kind][i], sign), font=FS, fill=color)
        y += 32
    y += 16
d.text((12, TH - 30), '«нет» — ствол или корма задевают корпус уже при 0°. Проверка приближённая: сетка 2 см, детали внутри погона не учитываются.',
       font=FS, fill=AXIS)
sheet('05_changes.png', 'Этап 0 · что менять в модели RHS',
      [('Красное — убрать (CROWS, детали в круге погона).  Жёлтое — крышу опустить.  Оранжевое — переставить ниже или переделать.', TXT),
       ('Белый круг — погон башни. Разметка автоматическая: каждую деталь проверить на этапе 1.', TXT)],
      [[a], [b], [p], [t]])
