# Листы этапа 4 Hawkeye. python stage4_sheets.py <папка s4> <PNG RHS> <выход>   (Pillow)
# Берёт рендеры s4/r, текстуры s4/tex, check_model.json и check_images.json из s4/check.
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

s4, rhstex, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
BG, FG, ACC, DIM, BAD = (44, 48, 46), (235, 235, 235), (255, 205, 60), (90, 96, 93), (240, 110, 90)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
NOTE = 'Рендер Blender, не игра: карты _as и _smdi не учтены, свет один на всех. В игре не проверено.'
NAMES = {'wdl': 'лес', 'des': 'пустыня'}
load = lambda *p: json.load(open(os.path.join(s4, *p), encoding='utf-8'))
R = load('tex', 'report.json')
CM, CI = load('check', 'check_model.json'), load('check', 'check_images.json')
W, GAP = 1800, 10


def render(name):
    return Image.open(os.path.join(s4, 'r', name + '.png')).convert('RGB')


def tile(im, caption, w):
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, d.textlength(caption, font=font(20)) + 20, 32), fill=BG)
    d.text((10, 3), caption, font=font(20), fill=FG)
    return im


def row(cells):
    """[(рендер или картинка, подпись)] -> ряд шириной W."""
    w = (W - GAP * (len(cells) - 1)) // len(cells)
    tiles = [tile(render(n) if isinstance(n, str) else n, c, w) for n, c in cells]
    im = Image.new('RGB', (W, max(t.height for t in tiles)), BG)
    for k, t in enumerate(tiles):
        im.paste(t, (k * (w + GAP), 0))
    return im


def sheet(name, title, parts, note=(NOTE,)):
    h = 56 + 30 * len(note) + sum(p.height + GAP for p in parts)
    im = Image.new('RGB', (W, h), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 6), title, font=font(32), fill=ACC)
    for k, line in enumerate(note):
        d.text((10, 56 + 30 * k), line, font=font(20), fill=FG)
    y = 56 + 30 * len(note)
    for p in parts:
        im.paste(p, (0, y))
        y += p.height + GAP
    im.save(os.path.join(out, name), quality=90)
    print(name, im.size)


def table(rows, widths, title=None, swatch=()):
    """swatch: номера столбцов, где ячейка — цвет (r, g, b)."""
    top = 36 if title else 0
    im = Image.new('RGB', (W, top + 34 * len(rows) + 8), BG)
    d = ImageDraw.Draw(im)
    if title:
        d.text((10, 0), title, font=font(25), fill=ACC)
    for k, cells in enumerate(rows):
        x, y = 10, top + 34 * k
        for n, (cell, w) in enumerate(zip(cells, widths)):
            if n in swatch and k:
                d.rectangle((x, y + 4, x + w - 20, y + 30), fill=tuple(int(v) for v in cell))
                label = '%d %d %d' % tuple(cell)
                d.text((x + 8, y + 3), label, font=font(19), fill=(0, 0, 0) if sum(cell) > 330 else FG)
            else:
                colour = ACC if k == 0 else BAD if cell == 'НЕТ' else FG
                text = str(cell)
                while d.textlength(text, font=font(19)) > w - 8 and len(text) > 4:
                    text = text[:-2] + '…'
                d.text((x, y + 4), text, font=font(19), fill=colour)
            x += w
        d.line((10, y + 33, W - 10, y + 33), fill=DIM)
    return im


# ---------- 1. рядом с RHS ----------
sheet('01_ryadom_s_rhs.jpg', 'Этап 4. Hawkeye рядом с RHS M1152, обе окраски',
      [row([('pairf_wdl', 'лес, спереди: Hawkeye слева, RHS справа')]), row([('pairr_wdl', 'лес, сзади: Hawkeye слева, RHS справа')]),
       row([('pairf_des', 'пустыня, спереди')]), row([('pairr_des', 'пустыня, сзади')])])

# ---------- 2–3. поход и боевое ----------
for n, s in (('02_les.jpg', 'wdl'), ('03_pustynya.jpg', 'des')):
    sheet(n, 'Этап 4. Окраска: %s — поход и боевое' % NAMES[s],
          [row([('front_' + s, 'поход: спереди слева'), ('rear_' + s, 'поход: сзади справа')]), row([('left_' + s, 'поход: слева')]),
           row([('frontD_' + s, 'боевое: спереди слева'), ('rearD_' + s, 'боевое: сзади')]), row([('leftD_' + s, 'боевое: слева')])])

# ---------- 4. узлы ----------
NODES = (('c_gun', 'орудие в боевом, слева'), ('c_gunR', 'орудие в боевом, справа'), ('c_bed', 'кузов: ящики и тумба'),
         ('c_side', 'левый борт кузова'), ('c_stern', 'корма в походе'), ('c_deck', 'площадка и сошники'),
         ('c_nose', 'домкраты и балка'), ('c_jack', 'домкрат выпущен'))
sheet('04_uzly.jpg', 'Этап 4. Крупно: узлы (слева лес, справа пустыня)',
      [row([('%s_%s' % (v, s), '%s, %s' % (c, NAMES[s])) for s in NAMES]) for v, c in NODES])

# ---------- 5. трафареты ----------
SHOTS = (('s_jack', 'стакан домкрата'), ('s_spade', 'балка сошника'), ('s_locker', 'ящик-сиденье'), ('s_cheek', 'щека колонки'),
         ('s_beam', 'поперечина домкратов'))
rows = [('Где', 'Надпись', 'Текселей')] + [(x['where'], x['text'], x['texels']) for x in R['stencils']]
sheet('05_trafarety.jpg', 'Этап 4. Трафареты: всё, что нанесено',
      [row([('%s_%s' % (v, s), '%s, %s' % (c, NAMES[s])) for v, c in SHOTS[i:i + 3]]) for s in NAMES for i in (0,)]
      + [row([('%s_%s' % (v, s), '%s, %s' % (c, NAMES[s])) for s in NAMES for v, c in SHOTS[3:]])]
      + [table(rows, (560, 700, 200))],
      (NOTE, 'Чужих эмблем, номеров частей и текстур Broken Arrow нет: шрифт и надписи рисует textures.py.'))


# ---------- 6–7. атласы ----------
def atlas(path, size, over=None):
    im = Image.open(path).convert('RGBA')
    if over:
        im.alpha_composite(Image.open(over).convert('RGBA').resize(im.size, Image.LANCZOS))
    return im.convert('RGB').resize(size, Image.LANCZOS)


T = lambda n: os.path.join(s4, 'tex', n + '.png')
half = (895, 895)
sheet('06_atlas.jpg', 'Этап 4. Атлас своих деталей 2048: окраски, нормали, развёртка',
      [row([(atlas(T('ach_hmmwv_hk_wdl_co'), half), 'wdl_co'), (atlas(T('ach_hmmwv_hk_des_co'), half), 'des_co')]),
       row([(atlas(T('ach_hmmwv_hk_nohq'), half), 'nohq'), (atlas(T('ach_hmmwv_hk_des_co'), half, T('uv')), 'развёртка')])],
      ('Плотность %.0f px/м; RHS: %s px/м.' % (R['density'], ' и '.join('%.0f' % v for v in sorted(CI['report']['density']['rhs'].values()))),))
band = (895, 448)
sheet('07_orudie_m119.jpg', 'Этап 4. Орудие: перекраска атласа M119 (развёртка донора, 2048×1024)',
      [row([(atlas(os.path.join(rhstex, 'm119_co.png'), band), 'донор m119_co (тёмный, одна окраска)'),
            (atlas(T('ach_hmmwv_hk_m119_des_co'), band, T('m119_uv')), 'развёртка донора')]),
       row([(atlas(T('ach_hmmwv_hk_m119_wdl_co'), band), 'свой wdl_co'), (atlas(T('ach_hmmwv_hk_m119_des_co'), band), 'свой des_co')])],
      ('Прицел, шток накатника и штоки люльки оставлены донорскими. nohq — донорский.',))

# ---------- 8. цвет и проверки ----------
ZONE = {'bed': 'кузов', 'cab': 'кабина'}
colours = [('Что', 'Зона', 'Окраска', 'RHS M1152', 'Свой PAA', 'Расхождение')]
for c in CI['report']['colour']:
    colours.append((c['who'], ZONE[c['zone']], NAMES[c['scheme']], c['rhs'], c['got'], '%.1f' % c['diff']))
patches = [('Пятно (лес, кузов)', 'RHS', 'Свой', 'Доля своя', 'Доля RHS')]
for k, label in (('green', 'зелёное'), ('brown', 'коричневое'), ('black', 'чёрное')):
    c = R['zones']['wdl']['classes'][k]
    patches.append((label, c['rhs'], c['got'], '%d %%' % c['share'], '%d %%' % c['rhs_share']))
checks = [('Проверка', 'Итог', 'Подробности')]
checks += [(c['name'], 'да' if c['ok'] else 'НЕТ', c['detail']) for c in CM['checks'] + CI['checks']]
sheet('08_kraska_i_proverki.jpg', 'Этап 4. Замеры краски и проверки',
      [table(colours, (320, 160, 160, 360, 360, 200), 'Медиана открытой краски, уровни 0–255 (замер из готовых PAA)', swatch=(3, 4)),
       table(patches, (420, 360, 360, 200, 200), 'Три пятна леса', swatch=(1, 2)),
       table(checks, (560, 80, 1140), 'Проверки')], note=())
