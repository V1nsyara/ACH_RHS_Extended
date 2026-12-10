# Этап 3: листы из рендеров blender/stage3_render.py.
# python stage3_sheets.py <папка рендеров> <папка ba obj> <count.json> <выход src/renders/stage3>   (нужны Pillow и numpy)
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import ref_ba as ref
import stage3_views as V

src, ba, count, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
BG, INK, TAG, BACK = (52, 56, 56), (240, 240, 240), (245, 200, 70), (28, 31, 31)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
FWD = 0.14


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
    sh = Image.new('RGB', (width, total), BACK)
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


sheet('01_hull', 'Этап 3: корпус до (этап 1) и после; отсечение задних граней, как в игре',
      [[('hull_before_q', 'до: палуба с воротником LAV-25'), ('hull_after_q', 'после: вырез и отделение под башней')],
       [('hull_before_left', 'до, левый борт'), ('hull_after_left', 'после: воротник под погон')],
       [('hull_before_top', 'до, сверху'), ('hull_after_top', 'после, сверху')],
       [('inner_before_%d' % i, 'View Gunner до, изнутри') for i in range(4)],
       [('inner_after_%d' % i, 'после (розовое — видно наружу)') for i in range(4)]])

PAIRS = (('02_close_front', 'нос, 2 × 4 Stinger', 'ref', 'our', (('front', 'спереди'), ('front_l', 'спереди слева'), ('front_r', 'спереди справа'),
                                                              ('under_gun', 'под стволами'))),
         ('03_close_top_side', 'крыша и борта', 'ref', 'our', (('roof', 'крыша'), ('side_l', 'левый борт'), ('side_r', 'правый борт'),
                                                                ('cradle', 'люлька'))),
         ('04_close_rear', 'корма и оптика', 'ref', 'our', (('rear', 'корма'), ('rear_l', 'корма слева'), ('rear_r', 'корма справа'),
                                                             ('optic', 'блок оптики'))),
         ('05_close_hydra', '4 Stinger + блок 70-мм НАР', 'refhy', 'ourhy', (('front', 'спереди'), ('front_r', 'спереди справа'), ('roof', 'крыша'),
                                                                             ('rear', 'корма'), ('cradle', 'люлька'))))
for name, title, a, b, views in PAIRS:
    sheet(name, 'Этап 3: крупные планы — %s (слева образец, справа наша)' % title,
          [[('%s_%s' % (a, v), 'образец, ' + c), ('%s_%s' % (b, v), 'наша, ' + c)] for v, c in views])

sheet('06_whole', 'Этап 3: машина с деталями, корпус этапа 3',
      [[('whole_qf', '2 × 4 Stinger'), ('whole_qr', 'сзади')], [('whole_hy', 'с блоком НАР, сзади'), ('whole_hf', 'спереди справа')],
       [('on_qf', 'Stinger, спереди слева'), ('on_qfr', 'спереди справа'), ('on_qr', 'сзади справа'), ('on_qrl', 'сзади слева')],
       [('onhy_qf', 'НАР, спереди слева'), ('onhy_qfr', 'спереди справа'), ('onhy_qr', 'сзади справа'), ('onhy_qrl', 'сзади слева')]])


# ---------- контуры образца поверх наших ортовидов ----------
def feature_edges(variant):
    v, objs = ref.load(ba, 'turret_' + variant)
    v = v.copy()
    faces = []
    for (m, b), f in objs.items():
        if m.startswith('lod'):
            continue
        if b in ('Stinger', 'M261') or m == '8Stinger':
            for i in {i for fc in f for i in fc}:
                v[i, 2] += FWD
        faces += f
    key, remap = {}, {}
    for f in faces:
        for i in f:
            remap[i] = key.setdefault(tuple(np.round(v[i] / 0.001).astype(int)), i)
    edges = {}
    for f in faces:
        for k in range(1, len(f) - 1):
            t = [remap[f[0]], remap[f[k]], remap[f[k + 1]]]
            n = np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])
            length = np.linalg.norm(n)
            if length < 1e-10:
                continue
            for j in range(3):
                edges.setdefault((min(t[j], t[(j + 1) % 3]), max(t[j], t[(j + 1) % 3])), []).append(n / length)
    return v, [e for e, ns in edges.items() if len(ns) != 2 or np.dot(ns[0], ns[1]) < 0.82]


def overlay(tag, view, v, edges):
    im = img('%s_%s' % (tag, view))
    d = ImageDraw.Draw(im)
    W, H = im.size
    t = V.ORTHO[view][0]
    S = V.S

    def P(p):
        x, y, z = p
        if view == 'o_left':
            return (W / 2 - (z - t[2]) * S, H / 2 - (y - t[1]) * S)
        if view == 'o_right':
            return (W / 2 + (z - t[2]) * S, H / 2 - (y - t[1]) * S)
        if view == 'o_front':
            return (W / 2 + (x - t[0]) * S, H / 2 - (y - t[1]) * S)
        if view == 'o_back':
            return (W / 2 - (x - t[0]) * S, H / 2 - (y - t[1]) * S)
        return (W / 2 - (z - t[2]) * S, H / 2 + (x - t[0]) * S)
    for a, b in edges:
        d.line([P(v[a]), P(v[b])], fill=(235, 70, 50), width=1)
    return im


for name, variant, tag, title in (('07_overlay_stinger', 'stinger', 'our', '2 × 4 Stinger'), ('08_overlay_hydra', 'hydra', 'ourhy', 'с блоком НАР')):
    v, e = feature_edges(variant)
    sheet(name, 'Этап 3: рёбра образца (красным) поверх нашей башни, %s; пусковые образца сдвинуты на наши +14 см' % title,
          [[(overlay(tag, 'o_left', v, e), 'слева'), (overlay(tag, 'o_right', v, e), 'справа')],
           [(overlay(tag, 'o_front', v, e), 'спереди'), (overlay(tag, 'o_back', v, e), 'сзади')],
           [(overlay(tag, 'o_top', v, e), 'сверху')]], width=2200)

sheet('09_motion', 'Этап 3: возвышение −8…+65°, тесные положения над кормовым навесным, воротник при повороте',
      [[('el_stinger_0', '−8°'), ('el_stinger_8', '0°'), ('el_stinger_43', '+35°')],
       [('el_stinger_73', '+65°, Stinger'), ('el_hydra_73', '+65°, блок НАР'), ('el65_q', '+65°, поворот 40°')],
       [('tight_261', '+65°, 261°: левая запаска'), ('tight_300', '+65°, 300°: трос'), ('tight_345', '+65°, 345°: правая запаска')],
       [('left_collar_0', 'левый борт: воротник под погоном'), ('left_collar', 'правый борт при повороте на корму'), ('el_8_q', '−8°, блок НАР')]])

sheet('10_fire', 'Этап 3: пуски — у каждой трубы Stinger и каждой ракеты НАР своя кость (цвет)',
      [[('fire_full_f', 'Stinger заряжены: головки'), ('fire_some_f', 'после четырёх пусков')],
       [('fire_full_r', 'сзади: крышки'), ('fire_some_r', 'после пусков')],
       [('rkt_full_f', 'НАР: 19 ракет'), ('rkt_some_f', 'после пусков')],
       [('bones_qf', 'кости: спереди'), ('bones_el', 'НАР, +40°, люки открыты')]])

sheet('11_crew', 'Этап 3: манекены ростом с человека Армы в люках (ванильная стрелковая поза, без винтовки)',
      [[('crew_idle_qf', 'высунулись, спереди'), ('crew_idle_qr', 'высунулись, сзади')],
       [('crew_aim_qf', 'прицеливаются, спереди'), ('crew_aim_qr', 'прицеливаются, сзади')],
       [('crew_idle_front', 'вид спереди'), ('crew_idle_top', 'сверху'), ('crew_aim_top', 'сверху, прицеливаются')]],
      legend=[((217, 140, 51), 'наводчик'), ((64, 140, 204), 'командир')])

sheet('12_salon', 'Этап 3: простой салон, разрезы по местам и вид глазами сидящих',
      [[('salon_q', 'салон без половин и корпуса, сзади'), ('salon_qf', 'спереди'), ('salon_bare_f', 'без экипажа')],
       [('cut_gunner_in', 'наводчик сидит'), ('cut_gunner_idle', 'наводчик в люке'), ('cut_commander_in', 'командир сидит'),
        ('cut_commander_idle', 'командир в люке')],
       [('cut_front_in', 'поперечный разрез, сидят'), ('cut_front_idle', 'поперечный разрез, в люках')],
       [('eye_g_%s' % k, 'наводчик: ' + c) for k, c in (('fwd', 'вперёд'), ('left', 'влево'), ('right', 'вправо'), ('back', 'назад'))],
       [('eye_c_%s' % k, 'командир: ' + c) for k, c in (('fwd', 'вперёд'), ('left', 'влево'), ('right', 'вправо'), ('back', 'назад'))]],
      legend=[((217, 140, 51), 'наводчик'), ((64, 140, 204), 'командир'), ((255, 0, 153), 'видно наружу')])

# ---------- треугольники ----------
c = json.load(open(count, encoding='utf-8'))
groups = [g for g in c['stinger'] if g != 'всего'] + [g for g in c['hydra'] if g != 'всего' and g not in c['stinger']]
groups.sort(key=lambda g: -max(c['stinger'].get(g, 0), c['hydra'].get(g, 0)))
W, line = 1200, 38
sh = Image.new('RGB', (W, 130 + line * (len(groups) + 2)), BACK)
d = ImageDraw.Draw(sh)
d.text((20, 14), 'Этап 3: треугольники башни в res 1 по группам деталей', fill=INK, font=font(28))
d.text((20, 74), 'группа', fill=TAG, font=font(21))
for x, t in ((760, 'Stinger'), (960, 'Stinger + НАР')):
    d.text((x, 74), t, fill=TAG, font=font(21))
y = 114
for g in groups + ['всего']:
    if g == 'всего':
        d.line([(20, y + 2), (W - 20, y + 2)], fill=TAG, width=1)
        y += 12
    d.text((20, y), g, fill=INK, font=font(21))
    for x, k in ((760, 'stinger'), (960, 'hydra')):
        n = c[k].get(g)
        d.text((x, y), '—' if n is None else format(n, ',').replace(',', ' '), fill=INK, font=font(21))
    y += line
sh.save(os.path.join(out, '13_triangles.jpg'), quality=92)
print('13_triangles', sh.size)
