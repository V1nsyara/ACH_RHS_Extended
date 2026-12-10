# Этап 2: листы из рендеров blender/stage2_render.py.
# python stage2_sheets.py <папка рендеров> <папка ba obj> <выход src/renders/stage2>   (нужны Pillow и numpy)
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_ba as ref

src, ba, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
BG, INK, TAG = (52, 56, 56), (240, 240, 240), (245, 200, 70)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
CX, CZ, S = 0.126, -0.758, 300


def img(name):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def sheet(name, title, rows, width=2000, legend=()):
    """rows = [[(картинка, подпись), ...], ...]; картинки ряда — одной высоты по ширине листа."""
    gap = 12
    laid = []
    for row in rows:
        ims = [(i if isinstance(i, Image.Image) else img(i), c) for i, c in row]
        ratio = sum(i.width / i.height for i, _ in ims)
        h = (width - gap * (len(ims) + 1)) / ratio
        laid.append(([(i.resize((int(h * i.width / i.height), int(h)), Image.LANCZOS), c) for i, c in ims], int(h)))
    head = 56 + (34 if legend else 0)
    total = head + sum(h + 36 + gap for _, h in laid)
    sh = Image.new('RGB', (width, total), (28, 31, 31))
    d = ImageDraw.Draw(sh)
    d.text((gap, 10), title, fill=INK, font=font(28))
    x = gap
    for colour, text in legend:
        d.rectangle([x, 60, x + 20, 80], fill=colour)
        d.text((x + 28, 56), text, fill=INK, font=font(20))
        x += 48 + int(d.textlength(text, font=font(20)))
    y = head
    for ims, h in laid:
        x = gap
        for i, c in ims:
            d.text((x, y + 4), c, fill=TAG, font=font(21))
            sh.paste(i, (x, y + 36))
            x += i.width + gap
        y += h + 36 + gap
    sh.save(os.path.join(out, name + '.jpg'), quality=90)
    print(name, sh.size)


SIDE = [('qf', 'спереди слева'), ('qfr', 'спереди справа'), ('qr', 'сзади справа'), ('qrl', 'сзади слева')]
for n, variant, title in (('01_compare_stinger', 'stinger', '2 × 4 Stinger'), ('02_compare_hydra', 'hydra', '4 Stinger + блок 70-мм НАР')):
    sheet(n, 'Этап 2: форма башни рядом с образцом — %s (корпус этапа 1)' % title,
          [[('ref_%s_%s' % (variant, v), 'образец, ' + c), ('our_%s_%s' % (variant, v), 'наша, ' + c)] for v, c in SIDE])

sheet('03_ortho', 'Этап 2: без перспективы, один масштаб (2 × 4 Stinger)',
      [[('ref_stinger_left', 'образец, слева'), ('our_stinger_left', 'наша, слева')],
       [('ref_stinger_front', 'образец, спереди'), ('our_stinger_front', 'наша, спереди')],
       [('ref_stinger_top', 'образец, сверху'), ('our_stinger_top', 'наша, сверху')]])


# ---------- контуры образца поверх наших ортовидов ----------
def feature_edges():
    v, objs = ref.load(ba, 'turret_stinger')
    faces = [f for fs in objs.values() for f in fs]
    key, remap = {}, {}
    for f in faces:
        for i in f:
            remap[i] = key.setdefault(tuple(np.round(v[i] / 0.001).astype(int)), i)
    edges = {}
    for f in faces:
        t = [remap[i] for i in f]
        n = np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])
        l = np.linalg.norm(n)
        if l < 1e-10:
            continue
        for k in range(3):
            edges.setdefault((min(t[k], t[(k + 1) % 3]), max(t[k], t[(k + 1) % 3])), []).append(n / l)
    keep = [e for e, ns in edges.items() if len(ns) != 2 or np.dot(ns[0], ns[1]) < 0.82]
    return v, keep


def overlay(view, v, edges):
    im = img('our_stinger_' + view)
    d = ImageDraw.Draw(im)
    W, H = im.size

    def P(p):
        x, y, z = p
        if view == 'left':
            return (W / 2 - (z - CZ) * S, H / 2 - (y - 2.9) * S)
        if view == 'front':
            return (W / 2 + (x - CX) * S, H / 2 - (y - 2.9) * S)
        return (W / 2 - (z - CZ) * S, H / 2 + (x - CX) * S)
    for a, b in edges:
        d.line([P(v[a]), P(v[b])], fill=(235, 70, 50), width=1)
    return im


v, e = feature_edges()
sheet('04_overlay', 'Этап 2: рёбра образца (красным) поверх нашей башни; пусковые у нас на 14 см впереди',
      [[(overlay('left', v, e), 'слева')], [(overlay('front', v, e), 'спереди')], [(overlay('top', v, e), 'сверху')]], width=1400)

sheet('05_whole', 'Этап 2: машина целиком', [[('whole_qf', '2 × 4 Stinger'), ('whole_qr', 'сзади')],
                                              [('whole_hy', 'вариант с блоком НАР'), ('bare_our_qf', 'башня отдельно: корзины ниже палубы')]])

sheet('06_motion', 'Этап 2: возвышение −8…+65° и самые тесные положения над кормовым навесным',
      [[('el_stinger_0', '−8°'), ('el_stinger_8', '0°'), ('el_stinger_43', '+35°')],
       [('el_stinger_73', '+65°, Stinger'), ('el_hydra_73', '+65°, блок НАР'), ('el65_q', '+65°, поворот 40°')],
       [('tight_261', '+65°, поворот 261°: левая запаска'), ('tight_300', '+65°, 300°: трос'), ('tight_345', '+65°, 345°: правая запаска')]])

sheet('07_crew', 'Этап 2: манекены ростом с человека Армы в люках (ванильная стрелковая поза, без винтовки)',
      [[('crew_idle_qf', 'высунулись, спереди'), ('crew_idle_qr', 'высунулись, сзади')],
       [('crew_aim_qf', 'прицеливаются, спереди'), ('crew_aim_qr', 'прицеливаются, сзади')],
       [('crew_idle_front', 'вид спереди'), ('crew_idle_top', 'сверху'), ('crew_aim_top', 'сверху, прицеливаются')]],
      legend=[((217, 140, 51), 'наводчик'), ((64, 140, 204), 'командир')])

sheet('08_inside', 'Этап 2: разрезы по местам и простой салон (сидячая поза LAV-25)',
      [[('cut_gunner_in', 'наводчик сидит'), ('cut_gunner_idle', 'наводчик в люке'), ('cut_commander_in', 'командир сидит'),
        ('cut_commander_idle', 'командир в люке')],
       [('cut_front_in', 'поперечный разрез, сидят'), ('cut_front_idle', 'поперечный разрез, в люках')],
       [('salon_q', 'салон без половин и корпуса, сзади'), ('salon_qf', 'спереди'), ('salon_top', 'сверху')]],
      legend=[((217, 140, 51), 'наводчик'), ((64, 140, 204), 'командир')])

sheet('09_bones', 'Этап 2: что движется (цвет = кость)',
      [[('bones_qf', 'спереди'), ('bones_qr', 'сзади'), ('bones_el', 'НАР, +40°, люки открыты')]],
      legend=[((140, 145, 140), 'башня (otocvez)'), ((217, 158, 26), 'орудие и пусковые'), ((191, 51, 30), 'стволы'),
              ((51, 153, 64), 'передняя рамка'), ((26, 204, 204), 'тяги'), ((51, 102, 217), 'люк наводчика'),
              ((140, 64, 191), 'люк командира')])
