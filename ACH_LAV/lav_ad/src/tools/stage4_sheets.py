# Этап 4: листы рендеров и атласа LAV-AD.
# python stage4_sheets.py <рендеры> <PNG текстур> <выход (src/renders/stage4)>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

renders, tex, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
FONT = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 26)
BG = (44, 47, 50)
SCHEMES = {'des': 'DES — пустыня', 'wdl': 'WDL — лес', 'mdc': 'MDC — HIDF', 'oli': 'OLI — олива'}


def tile(path, caption, width):
    im = Image.open(path).convert('RGB')
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    w = d.textlength(caption, font=FONT)
    d.rectangle((0, 0, w + 22, 38), fill=BG)
    d.text((11, 5), caption, font=FONT, fill=(235, 235, 235))
    return im


def sheet(name, cells, columns, width, quality=90):
    """cells: [(имя рендера без .png, подпись)]."""
    tiles = [tile(os.path.join(renders, n + '.png'), c, width) for n, c in cells if os.path.isfile(os.path.join(renders, n + '.png'))]
    if not tiles:
        return
    rows = [tiles[i:i + columns] for i in range(0, len(tiles), columns)]
    heights = [max(t.height for t in r) for r in rows]
    page = Image.new('RGB', (columns * width + (columns - 1) * 6, sum(heights) + 6 * (len(rows) - 1)), BG)
    y = 0
    for r, h in zip(rows, heights):
        for i, t in enumerate(r):
            page.paste(t, (i * (width + 6), y))
        y += h + 6
    page.save(os.path.join(out, name + '.jpg'), quality=quality)
    print(name, page.size)


sheet('01_pair_front', [('pairf_' + s, t + ': слева LAV-AD, справа LAV-25') for s, t in SCHEMES.items()], 1, 1900)
sheet('02_pair_rear', [('pairr_' + s, t + ', сзади: слева LAV-AD, справа LAV-25') for s, t in SCHEMES.items()], 1, 1900)
sheet('03_turret', [(v + '_' + s, SCHEMES[s]) for s in SCHEMES for v in ('front', 'rear')], 2, 1200)
sheet('04_hydra', [(v + '_' + s, SCHEMES[s] + ', Stinger + НАР') for s in SCHEMES for v in ('hydra', 'c_front_r')], 2, 1200)
for i, (s, t) in enumerate(SCHEMES.items()):
    sheet('%02d_close_%s' % (5 + i, s), [('c_%s_%s' % (k, s), t) for k in ('front_l', 'side_r', 'rear', 'roof', 'optic', 'cradle')], 2, 1100)
sheet('09_collar', [(v + '_' + s, SCHEMES[s] + (', без башни' if v == 'collar_bare' else '')) for s in SCHEMES for v in ('collar', 'collar_bare')], 2, 1000)
sheet('10_interior', [('salon_r_wdl', 'салон башни сзади (половины скрыты)'), ('salon_f_wdl', 'салон башни спереди (половины скрыты)'), ('eye_g_wdl', 'глазами наводчика'),
                      ('eye_c_wdl', 'глазами командира'), ('eye_room_wdl', 'отделение под башней (половины скрыты)'), ('room_wdl', 'отделение сверху, без башни')]
      + [('hatches_' + s, SCHEMES[s] + ', люки открыты') for s in SCHEMES], 2, 1000)


def atlas(path, caption, gain=1.0, channel=None, width=1000):
    im = Image.open(path)
    if channel is not None:
        im = im.convert('RGBA').getchannel(channel).convert('RGB')
    else:
        im = im.convert('RGB')
    if gain != 1.0:
        im = im.point(lambda v: min(255, int(v * gain)))
    p = os.path.join(renders, '_a_%s.png' % caption.split()[0])
    im.resize((width, width), Image.LANCZOS).save(p)
    return (os.path.basename(p)[:-4], caption)


cells = [atlas(os.path.join(tex, 'ach_lav_ad_%s_co.png' % s), '%s_co' % s) for s in SCHEMES]
cells += [atlas(os.path.join(tex, 'ach_lav_ad_nohq.png'), 'nohq'), atlas(os.path.join(tex, 'ach_lav_ad_smdi.png'), 'smdi'),
          atlas(os.path.join(tex, 'ach_lav_ad_as.png'), 'as'), atlas(os.path.join(tex, 'ach_lav_ad_ti_ca.png'), 'ti_ca (альфа: нагрев от стрельбы)', channel='A')]
sheet('11_atlas', cells, 4, 1000, 88)
