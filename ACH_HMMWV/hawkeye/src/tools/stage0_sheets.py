# Листы этапа 0 Hawkeye: наложение, сечения, что снимается, орудие, расчёт, M119, таблица размеров.
# python stage0_sheets.py <папка obj> <папка ba/obj> <папка замеров: measure.json, fit.json, ortho/> <выход>   (numpy, Pillow)
# Система замеров: X влево, Y вверх от земли, Z вперёд, метры.
import json, os, shutil, sys
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../blender'))
import stage0_geom as G

obj_dir, ba_dir, data, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
J = lambda p: json.load(open(p, encoding='utf-8'))
R, F = J(os.path.join(data, 'measure.json')), J(os.path.join(data, 'fit.json'))
BG, FG, ACC, DIM = (44, 48, 46), (235, 235, 235), (255, 205, 60), (255, 225, 130)
C_RHS, C_DROP, C_BA, C_GUN, C_MOUNT, C_SUP = (225, 228, 222), (235, 80, 60), (110, 150, 190), (60, 150, 255), (220, 175, 80), (80, 200, 115)
FONT = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
ORTHO, ZC = 6.9, -0.45                                    # как в stage0_scene.py

# ---------- геометрия ----------
rv, rf = G.load(os.path.join(obj_dir, 'm1152.obj'))
mv, mf = G.load(os.path.join(obj_dir, 'm119.obj'))
bv, bf = G.ba_parts(os.path.join(ba_dir, 'hull_hawkeye.obj'))
bv = bv + np.array(R['shift_ba'])
hull, dropped, _ = G.split_hull(rv, rf)
TURRET, TRUN, MT = (np.array(R['gun'][k]) for k in ('turret_axis', 'trunnion', 'm119_trunnion'))
RECOIL = R['gun']['m119_recoil']


def tris(v, faces):
    return v[np.array([(f[2][0], f[2][i], f[2][i + 1]) for f in faces for i in range(1, len(f[2]) - 1)])]


B = lambda *n: [f for f in bf if G.node(f) in n]
T_RHS, T_DROP = tris(rv, hull), tris(rv, dropped)
T_BA = tris(bv, B('body', 'L002', 'L003', 'LR002', 'R002', 'R003', 'RR002'))
T_GUN = tris(bv, B('weapon_0', 'recoil_0', 'turret_special', 'turret_special1', 'turret_special4', 'turret_special5', 'weapon_holder'))
T_MOUNT = tris(bv, B('anim_turret_0', 'turret_special2', 'turret_special3'))
T_SUP = tris(bv, B('opora_pered_L', 'opora_pered_R', 'Special1', 'Special10', 'Special_opora_L', 'Special_opora_R', 'Special_opora1_1_L',
                   'Special_opora1_1_R', 'Special_opora2_L', 'Special_opora2_R', 'Special7', 'Special6', 'Special11'))
m119_gun = tris(mv - MT + TRUN, [f for f in mf if G.node(f) == 'recoil'])


def m119(az, elev, kick=RECOIL, lift=0.0):
    p = G.rot_x(m119_gun.reshape(-1, 3) - np.array([0, 0, kick]), TRUN, elev) + np.array([0, lift, 0])
    return G.rot_y(p, TURRET, az).reshape(-1, 3, 3)


# ---------- холст сечения: вид = (ось по горизонтали, знак, ось по вертикали, знак) ----------
VIEWS = {'side': (2, -1, 1, -1), 'rear': (0, -1, 1, -1), 'plan': (2, -1, 0, 1)}
AXIS = 'XYZ'


class Canvas:
    def __init__(self, view, hr, vr, title, px=270, grid=0.5):
        self.h, self.hs, self.v, self.vs = VIEWS[view]
        self.hr, self.vr, self.px = hr, vr, px
        self.im = Image.new('RGBA', (round((hr[1] - hr[0]) * px), round((vr[1] - vr[0]) * px) + 40), BG + (255,))
        self.d = ImageDraw.Draw(self.im)
        for axis, rng, horiz in ((self.h, hr, True), (self.v, vr, False)):
            for k in range(int(np.ceil(rng[0] / grid)), int(np.floor(rng[1] / grid)) + 1):
                val = k * grid
                a = self.pt(**{('h' if horiz else 'v'): val, ('v' if horiz else 'h'): vr[0] if horiz else hr[0]})
                b = self.pt(**{('h' if horiz else 'v'): val, ('v' if horiz else 'h'): vr[1] if horiz else hr[1]})
                self.d.line((a, b), fill=(68, 74, 72) if k else (105, 112, 108), width=1)
                if not horiz and a[1] < 70:
                    continue
                self.d.text((a[0] + 3, self.im.height - 22) if horiz else (4, a[1] - 18), f'{AXIS[axis]} {val:g}', font=FONT(15), fill=(150, 158, 154))
        self.d.text((10, 6), title, font=FONT(24), fill=ACC)

    def pt(self, h, v):
        u = (h - self.hr[0]) if self.hs > 0 else (self.hr[1] - h)
        w = (v - self.vr[0]) if self.vs > 0 else (self.vr[1] - v)
        return (u * self.px, w * self.px + 40)

    def p3(self, q):
        return self.pt(q[self.h], q[self.v])

    def cut(self, T, axis, c, color, width=2):
        k = 'XYZ'.index(axis)
        d = T[:, :, k] - c
        for t, dd in zip(T[(d.min(1) < 0) & (d.max(1) >= 0)], d[(d.min(1) < 0) & (d.max(1) >= 0)]):
            seg = []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if (dd[i] < 0) != (dd[j] < 0):
                    seg.append(self.p3(t[i] + (t[j] - t[i]) * (dd[i] / (dd[i] - dd[j]))))
            self.d.line(seg, fill=color, width=width)

    def fill(self, T, color, alpha=90):
        layer = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for t in T:
            d.polygon([self.p3(q) for q in t], fill=color + (alpha,))
        d.rectangle((0, 0, self.im.width, 40), fill=(0, 0, 0, 0))
        self.im.alpha_composite(layer)
        self.d = ImageDraw.Draw(self.im)

    def dim(self, a, b, text, off=(0, 0), color=DIM):
        dim(self.d, self.pt(*a), self.pt(*b), text, off, color)

    def note(self, at, text, color=FG, size=18):
        self.d.text(self.pt(*at), text, font=FONT(size), fill=color)


def dim(d, a, b, text, off=(0, 0), color=DIM, size=20):
    text = text.replace('.', ',')
    d.line((a, b), fill=color, width=2)
    n = np.array([b[1] - a[1], a[0] - b[0]], float)
    n = n / (np.linalg.norm(n) or 1) * 8
    for p in (a, b):
        d.line((p[0] - n[0], p[1] - n[1], p[0] + n[0], p[1] + n[1]), fill=color, width=2)
    f = FONT(size)
    w = d.textlength(text, font=f)
    x, y = (a[0] + b[0]) / 2 - w / 2 + off[0], (a[1] + b[1]) / 2 - size - 6 + off[1]
    d.rectangle((x - 3, y + 2, x + w + 3, y + size + 5), fill=BG)
    d.text((x, y), text, font=f, fill=color)


def stack(name, title, rows, legend=(), notes=()):
    """rows: списки картинок; сверху заголовок и легенда, снизу пояснения."""
    W = max(sum(i.width for i in r) + 12 * (len(r) - 1) for r in rows) + 32
    head = 64 + (34 if legend else 0)
    H = head + sum(max(i.height for i in r) + 14 for r in rows) + len(notes) * 30 + 16
    S = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 10), title, font=FONT(32), fill=FG)
    x = 16
    for text, c in legend:
        d.rectangle((x, 68, x + 18, 86), fill=c)
        d.text((x + 26, 62), text, font=FONT(20), fill=FG)
        x += 56 + int(d.textlength(text, font=FONT(20)))
    y = head
    for r in rows:
        x = 16
        for im in r:
            S.paste(im.convert('RGB'), (x, y))
            x += im.width + 12
        y += max(i.height for i in r) + 14
    for n in notes:
        d.text((16, y), n, font=FONT(21), fill=FG)
        y += 30
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


# ---------- рендеры ----------
def render(name):
    im = Image.open(os.path.join(data, 'ortho', name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    return bg


def cap(im, text, width=None):
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    c = Image.new('RGBA', (im.width, im.height + 34), BG + (255,))
    c.paste(im, (0, 34))
    ImageDraw.Draw(c).text((6, 2), text, font=FONT(22), fill=ACC)
    return c


def overlay(view, alpha=0.55):
    base = render('rhs_' + view)
    top = Image.open(os.path.join(data, 'ortho', 'ba_' + view + '.png')).convert('RGBA')
    top.putalpha(top.getchannel('A').point(lambda a: int(a * alpha)))
    base.alpha_composite(top)
    return base


# пиксель ортокадра по точке замеров
S_W = 1600 / ORTHO
side_px = lambda z, y: (800 - (z - ZC) * S_W, 450 - (y - 1.5) * S_W)
top_px = lambda z, x: (800 - (z - ZC) * S_W, 450 + x * S_W)

LEG = (('RHS M1152', C_RHS), ('снимается', C_DROP), ('кузов образца', C_BA), ('орудие образца', C_GUN), ('установка', C_MOUNT), ('опоры, площадка', C_SUP))
box, wh, gun = R['rhs_box'], R['wheels'], R['gun']
sup = R['supports']

# ---------- 01: наложение ----------
side = overlay('side')
d = ImageDraw.Draw(side)
fz, rz = wh['rhs']['front_z'], wh['rhs']['rear_z']
dim(d, side_px(fz, -0.12), side_px(rz, -0.12), f'база RHS {wh["rhs"]["base"]:.3f}')
dim(d, side_px(wh['ba']['front_z'] - 0.078, -0.33), side_px(rz, -0.33), f'база образца {wh["ba"]["base"]:.3f}')
dim(d, side_px(box[1][2], 2.85), side_px(box[0][2], 2.85), f'длина RHS без навесного {box[1][2] - box[0][2]:.2f}')
dim(d, side_px(0.3, 0), side_px(0.3, 1.842), 'крыша 1,842', off=(-70, 0))
dim(d, side_px(-1.0, 0), side_px(-1.0, R['bed']['floor']), f'пол {R["bed"]["floor"]:.2f}', off=(0, 20))
dim(d, side_px(TRUN[2], 0), side_px(TRUN[2], TRUN[1]), f'цапфы {TRUN[1]:.2f}', off=(0, -40))
top = overlay('top')
d = ImageDraw.Draw(top)
dim(d, top_px(2.5, -1.8), top_px(2.5, 1.8), 'передние опоры 3,60', off=(95, 0))
dim(d, top_px(-3.3, -1.75), top_px(-3.3, 1.75), 'сошники ±2,04', off=(-75, 40))
dim(d, top_px(box[0][2], -1.6), top_px(TURRET[2], -1.6), f'ось орудия от кормы {TURRET[2] - box[0][2]:.2f}')
stack('01_nalozhenie.jpg', 'Hawkeye, этап 0: образец Broken Arrow поверх RHS M1152 (задние оси совмещены)',
      [[cap(side, 'слева: RHS и поверх него образец (полупрозрачный)'), cap(top, 'сверху')],
       [cap(overlay('rear'), 'сзади'), cap(overlay('front'), 'спереди'), cap(render('z_fit'), 'установка на RHS', 1100)]],
      notes=('Образец длиннее базой на 0,18 м и открыт без дверей. В PBO из него ничего не идёт.',))

# ---------- 02: сечения ----------
def section(view, hr, vr, axis, c, title, px=270):
    cv = Canvas(view, hr, vr, title, px)
    cv.cut(T_BA, axis, c, C_BA, 1)
    cv.cut(T_DROP, axis, c, C_DROP, 1)
    cv.cut(T_RHS, axis, c, C_RHS, 2)
    cv.cut(T_MOUNT, axis, c, C_MOUNT, 2)
    cv.cut(T_SUP, axis, c, C_SUP, 2)
    cv.cut(T_GUN, axis, c, C_GUN, 2)
    return cv


a = section('side', (-3.9, 2.6), (0, 2.5), 'X', 0.05, 'А. Продольное сечение X = 0,05 (ось орудия)')
a.dim((-0.157, 0.70), (-2.295, 0.70), 'кузов 2,14')
a.dim((TURRET[2], 0), (TURRET[2], TURRET[1]), f'основание {TURRET[1]:.2f}')
b = section('side', (-3.9, 2.6), (0, 2.5), 'X', 0.85, 'Б. Продольное сечение X = 0,85 (колёсные арки)')
b.dim((-1.0, R['bed']['floor']), (-1.0, 1.217), 'арка 0,31', off=(55, 10))
c = section('rear', (-1.8, 1.8), (0, 2.5), 'Z', float(TURRET[2]), f'В. Поперечное по оси орудия Z = {TURRET[2]:.2f} (вид сзади)')
c.dim((0.69, 1.05), (-0.69, 1.05), 'между арками 1,38')
e = section('rear', (-1.8, 1.8), (0, 2.5), 'Z', -0.47, 'Г. Поперечное у скамей Z = −0,47 (вид сзади)')
e.dim((1.072, 1.0), (-1.072, 1.0), 'кузов 2,14')
p = section('plan', (-3.9, 2.6), (-1.8, 1.8), 'Y', 1.0, 'Д. План Y = 1,00 (над полом кузова)')
q = section('plan', (-3.9, 2.6), (-1.8, 1.8), 'Y', float(TRUN[1]), f'Е. План Y = {TRUN[1]:.2f} (высота цапф)')
stack('02_secheniya.jpg', 'Hawkeye, этап 0: сечения с наложением образца', [[a.im, b.im], [c.im, e.im], [p.im, q.im]], legend=LEG)

# ---------- 03: что снимается ----------
stack('03_snyat.jpg', 'Hawkeye, этап 0: что снимается с RHS M1152 (красным)',
      [[cap(render('cut_side'), 'слева'), cap(render('cut_top'), 'сверху')],
       [cap(render('cut_q_rear'), 'сзади-справа', 1400), cap(render('z_rhs'), 'остаётся: кузов без навесного', 1400)]],
      notes=('Узлы: m1152_tent, m1152_top, m1152_bench, supply, sparewheel, iff_kit2, dwf_kit, antennas, antena1*, antena2*.',
             'Кронштейн запаски и средние звенья антенн своей кости не имеют (лежат в hull): отрезаются по координатам.'))

# ---------- 04: орудие ----------
def profile(lift, elevs, title):
    cv = Canvas('side', (-3.9, 1.4), (0, 5.0), title, px=190)
    cv.cut(T_RHS, 'X', 0.05, C_RHS, 2)
    cv.cut(T_RHS, 'X', 0.85, (150, 155, 150), 1)
    for e_, col in zip(elevs, ((90, 160, 255), (255, 170, 60), (240, 90, 90))):
        cv.fill(m119(0, e_, lift=lift), col, 120)
    cv.note((1.3, 4.85), 'M119 с откатом 0,255: возвышение ' + ', '.join(f'{v}°' for v in elevs))
    return cv.im


def across(lift, elevs, title):
    cv = Canvas('rear', (-1.8, 3.4), (0, 5.0), title, px=190)
    cv.cut(T_RHS, 'Z', float(TURRET[2]), C_RHS, 2)
    for e_, col in zip(elevs, ((90, 160, 255), (240, 90, 90))):
        cv.fill(m119(90, e_, lift=lift), col, 120)
    return cv.im


def table():
    lifts, kicks = (0.0, 0.1, 0.2, 0.3), (0.10, 0.15, 0.20, 0.255)
    cw, ch = 215, 66
    im = Image.new('RGBA', (170 + cw * len(kicks) + 10, 110 + ch * len(lifts)), BG + (255,))
    d = ImageDraw.Draw(im)
    d.text((6, 4), 'Свободные возвышения в секторе ±90°', font=FONT(24), fill=ACC)
    d.text((6, 40), 'строки: подъём цапф над образцом; столбцы: ход отката, м. Азимуты 0, +30, ±45, +60, ±90', font=FONT(18), fill=FG)
    for k, kick in enumerate(kicks):
        d.text((180 + k * cw, 74), f'откат {kick:.3f}', font=FONT(20), fill=FG)
    for j, lift in enumerate(lifts):
        d.text((6, 126 + j * ch), f'+{lift:.1f} м ({TRUN[1] + lift:.2f})', font=FONT(20), fill=FG)
        for k, kick in enumerate(kicks):
            row = next(r for r in F['trade'] if abs(r['lift'] - lift) < 1e-6 and abs(r['recoil'] - kick) < 0.003)
            low = row['free']['0'][0][0]
            high = min(v[0][1] for v in row['free'].values())
            col = (60, 130, 80) if high >= 72 else (150, 120, 40) if high >= 55 else (140, 65, 55)
            x, y = 170 + k * cw, 108 + j * ch
            d.rectangle((x, y, x + cw - 6, y + ch - 6), fill=col)
            d.text((x + 10, y + 4), f'до {high}°', font=FONT(24), fill=FG)
            d.text((x + 10, y + 34), f'над кабиной от {low:+d}°', font=FONT(17), fill=FG)
    return im


stack('04_orudie.jpg', 'Hawkeye, этап 0: орудие против кабины и кузова — откат и высота цапф',
      [[profile(0.0, (5, 45, 72), f'Вперёд, цапфы как у образца ({TRUN[1]:.2f})'), profile(0.2, (5, 45, 72), f'Вперёд, цапфы +0,2 ({TRUN[1] + 0.2:.2f})')],
       [across(0.0, (29, 72), 'Поперёк (азимут 90°), как у образца: 29° и 72°'), across(0.2, (29, 72), 'Поперёк, цапфы +0,2: 29° и 72°')],
       [table()]],
      notes=('Без отката орудие проходит весь круг и −5…+72°; только в секторе ±30° от носа нужно не меньше +5° (крыша кабины, двери).',
             'С откатом M119 (0,255 м) на цапфах образца казённик на больших углах бьёт в арки, борта и пол кузова.'))

# ---------- 05: расчёт, боеукладка, сектор ----------
def sector_plan():
    PAD = 270
    src = render('fire_top')
    im = Image.new('RGBA', (src.width, src.height + 2 * PAD), BG + (255,))
    im.paste(src, (0, PAD))
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def at(az, r):
        x, y = top_px(TURRET[2] + r * np.cos(np.radians(az)), TURRET[0] + r * np.sin(np.radians(az)))
        return (x, y + PAD)

    wedge = lambda a0, a1, r, col: d.polygon([at(0, 0)] + [at(x, r) for x in np.linspace(a0, a1, 60)], fill=col)
    wedge(-30, 30, 2.75, (255, 80, 60, 55))
    wedge(-20, 20, 1.9, (80, 210, 110, 110))
    for az, col in ((-90, (255, 255, 255)), (90, (255, 255, 255)), (-45, ACC), (45, ACC)):
        d.line((at(az, 0), at(az, 2.754)), fill=col + (255,), width=3)
    d.line([at(x, 2.754) for x in np.linspace(-90, 90, 90)], fill=C_GUN + (255,), width=3)
    d.line([at(x + 180, 0.89) for x in np.linspace(-90, 90, 60)], fill=C_DROP + (255,), width=3)
    im.alpha_composite(layer)
    d = ImageDraw.Draw(im)
    for az, text in ((-90, '−90°'), (90, '+90°'), (-45, '−45°'), (45, '+45°'), (0, '0°')):
        x, y = at(az, 3.0)
        d.text((x - 22, y - 16), text, font=FONT(26), fill=FG)
    return im


def text_panel(lines, w, h):
    im = Image.new('RGBA', (w, h), BG + (255,))
    d = ImageDraw.Draw(im)
    for k, (text, c) in enumerate(lines):
        if c:
            d.rectangle((20, 70 + k * 46, 44, 94 + k * 46), fill=c)
        d.text((60, 64 + k * 46), text, font=FONT(28), fill=FG)
    return im


plan = cap(sector_plan(), 'Сектор наводки (ось поворота в кузове)')
legend = text_panel([
    ('синяя дуга: вылет дула M119, 2,75 м', C_GUN), ('красная дуга: казённик, 0,89 м', C_DROP),
    ('белые лучи: ±90° (реальная машина)', (255, 255, 255)), ('жёлтые лучи: ±45°', ACC),
    ('розовый клин ±30°: ниже +5° ствол в кабину', (150, 80, 70)), ('зелёный клин ±20°: расчёт не входит в борта', (70, 150, 90)),
    ('', None),
    ('Зелёный клин получен для расчёта, который', None), ('стоит на площадке и поворачивается с орудием:', None),
    ('наводчик X 0,45 Z −2,85; заряжающий X −0,5 Z −3,2.', None),
    ('Стоящий на месте расчёт орудие задевает', None), ('уже на 5–10° поворота.', None),
], 1327, plan.height)
stack('05_raschet.jpg', 'Hawkeye, этап 0: расчёт из четырёх, боеукладка и сектор наводки',
      [[cap(render('travel_side'), 'Поход: двое в кабине, двое на скамьях; фиолетовые ящики — выстрелы'), cap(render('travel_top'), 'Поход сверху (опоры не показаны)')],
       [cap(render('fire_side'), 'Стрельба: наводчик и заряжающий стоят на задней площадке'), cap(render('fire_q_rear'), 'Стрельба, вид сзади', 1327)],
       [plan, legend]])

# ---------- 06: донор M119 ----------
ms = render('m119_side')
d = ImageDraw.Draw(ms)
m_mz, m_tr = mt_z = (MT[2] + R['gun']['m119_muzzle_from_trunnion'], MT[2])
dim(d, side_px(m_mz, 2.0), side_px(m_tr, 2.0), f'дуло от цапф {m_mz - m_tr:.3f}')
dim(d, side_px(m_tr, 2.0), side_px(m_tr - gun['m119_breech_behind_trunnion'], 2.0), f'{gun["m119_breech_behind_trunnion"]:.2f}', off=(30, 0))
dim(d, side_px(m_tr, 0), side_px(m_tr, MT[1]), f'цапфы {MT[1]:.2f}', off=(0, 30))
stack('06_m119.jpg', 'Hawkeye, этап 0: RHS M119 с расчётом в позах RHS (донор орудия, конфига и поз)',
      [[cap(ms, 'слева'), cap(render('m119_top'), 'сверху')],
       [cap(render('m119_q_front'), 'спереди-слева', 1327), cap(render('m119_q_rear'), 'сзади-справа', 1327)]],
      notes=(f'Откат в model.cfg RHS: {RECOIL:.3f} м. Прицел, штурвалы и ствол — отдельные кости; станины и колёса на Hawkeye не идут.',))

# ---------- 07: таблица размеров ----------
ba_nose = 'Special_opora1_1_L'
rows = [
    ('Шасси', 'RHS M1152', 'образец BA', 'реальная машина'),
    ('колёсная база', f'{wh["rhs"]["base"]:.3f}', f'{wh["ba"]["base"]:.3f}', '3,30'),
    ('радиус колеса', f'{wh["rhs"]["radius"]:.3f}', f'{wh["ba"]["radius"]:.3f}', ''),
    ('ширина по наружным краям колёс', f'{2 * wh["rhs"]["outer_x"]:.2f}', f'{2 * wh["ba"]["outer_x"]:.2f}', ''),
    ('высота оси колеса', f'{wh["rhs"]["axis_y"]:.3f}', f'{wh["ba"]["axis_y"]:.3f}', ''),
    ('длина без навесного (бампер — корма)', f'{box[1][2] - box[0][2]:.2f}', '', ''),
    ('корпус по ширине / с зеркалами', f'2,39 / {box[1][0] - box[0][0]:.2f}', '', ''),
    ('крыша кабины', '1,842', '', ''),
    ('Кузов', '', '', ''),
    ('пол / верх колёсных арок', '0,91 / 1,22', '', ''),
    ('длина (стенка кабины — задний борт)', '2,14', '', ''),
    ('ширина спереди / между арками', '2,14 / 1,38', '', ''),
    ('Орудие (система замеров)', 'M119 RHS', 'образец BA', 'M20'),
    ('цапфы: высота', f'{MT[1]:.2f} от земли', f'{TRUN[1]:.2f}', ''),
    ('цапфы: Z / ось поворота: Z', '', f'{TRUN[2]:.2f} / {TURRET[2]:.2f}', ''),
    ('дуло от цапф / казённик за цапфами', f'{gun["m119_muzzle_from_trunnion"]:.2f} / {gun["m119_breech_behind_trunnion"]:.2f}', f'{gun["ba_muzzle_from_trunnion"]:.2f} / 0,33', ''),
    ('ход отката', f'{RECOIL:.3f}', '', 'мягкий откат'),
    ('горизонт / возвышение', '±180 / −9…+80 (конфиг)', f'ствол в походе {gun["ba_travel_elev"]}°', '±90 / −5…+72'),
    ('Опоры образца', 'X (±)', 'Y', 'Z'),
    ('передние домкраты', f'{sup["front_jacks"]["box"][1][0]:.2f}', f'0…{sup["front_jacks"]["box"][1][1]:.2f}', '{:.2f}…{:.2f}'.format(sup['front_jacks']['box'][0][2], sup['front_jacks']['box'][1][2])),
    ('задние сошники', f'{sup["rear_spades"]["box"][1][0]:.2f}', f'0…{sup["rear_spades"]["box"][1][1]:.2f}', '{:.2f}…{:.2f}'.format(sup['rear_spades']['box'][0][2], sup['rear_spades']['box'][1][2])),
    ('задняя площадка', f'{sup["platform"]["box"][1][0]:.2f}', '{:.2f}…{:.2f}'.format(sup['platform']['box'][0][1], sup['platform']['box'][1][1]), '{:.2f}…{:.2f}'.format(sup['platform']['box'][0][2], sup['platform']['box'][1][2])),
    ('боковые подножки', f'{sup["side_steps"]["box"][1][0]:.2f}', '{:.2f}…{:.2f}'.format(sup['side_steps']['box'][0][1], sup['side_steps']['box'][1][1]), '{:.2f}…{:.2f}'.format(sup['side_steps']['box'][0][2], sup['side_steps']['box'][1][2])),
]
HEADS = {0, 8, 12, 18}
W, H = 1500, 80 + 38 * len(rows) + 20
im = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(im)
d.text((16, 12), 'Hawkeye, этап 0: таблица размеров, метры', font=FONT(32), fill=FG)
for k, r in enumerate(rows):
    y = 72 + 38 * k
    if k in HEADS:
        d.rectangle((10, y, W - 10, y + 36), fill=(70, 76, 72))
    for x, text in zip((20, 560, 870, 1180), r):
        d.text((x, y + 4), text.replace('.', ',') if k not in HEADS else text, font=FONT(22), fill=ACC if k in HEADS else FG)
    d.line((10, y + 37, W - 10, y + 37), fill=(80, 86, 82))
im.save(os.path.join(out, '07_razmery.jpg'), quality=92)
print('07_razmery.jpg', im.size)

for n in ('measure.json', 'fit.json'):
    shutil.copyfile(os.path.join(data, n), os.path.join(out, n))
