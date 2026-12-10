# Листы этапа 2 из рендеров stage2_render.py.
# python stage2_sheets.py <папка рендеров> <выход (src/renders/stage2)>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
font = ImageFont.truetype('arialbd.ttf', 24)
BG = (62, 64, 58)
TITLES = {'ours': 'наша', 'ref': 'образец СДМ', 'ours_arm': 'наша с бронёй', 'ref_arm': 'образец с бронёй'}


def tile(view, tag):
    im = Image.open(os.path.join(src, '%s_%s.png' % (view, tag))).convert('RGBA')
    t = Image.new('RGBA', im.size, BG + (255,))
    t.alpha_composite(im)
    d = ImageDraw.Draw(t)
    text = TITLES[tag]
    d.rectangle([0, 0, d.textlength(text, font=font) + 20, 36], fill=(0, 0, 0, 255))
    d.text((10, 5), text, font=font, fill=(255, 255, 255, 255))
    return t


def sheet(name, views, pair):
    rows = [[tile(v, tag) for tag in pair] for v in views]
    width = sum(t.width for t in rows[0]) + 6
    height = sum(r[0].height for r in rows) + 6 * (len(rows) - 1)
    s = Image.new('RGB', (width, height), (20, 20, 20))
    y = 0
    for r in rows:
        x = 0
        for t in r:
            s.paste(t, (x, y))
            x += t.width + 6
        y += r[0].height + 6
    s.save(os.path.join(out, name), quality=90)
    print(name, s.size)


sheet('01_views.jpg', ('fl', 'rr'), ('ref', 'ours'))
sheet('02_views_armour.jpg', ('fl', 'rr'), ('ref_arm', 'ours_arm'))
sheet('03_turret.jpg', ('tfl', 'tfr', 'trr', 'trl'), ('ref', 'ours'))
sheet('04_turret_armour.jpg', ('tfl', 'tfr', 'trr'), ('ref_arm', 'ours_arm'))
sheet('05_side.jpg', ('side',), ('ref_arm', 'ours_arm'))
sheet('06_top.jpg', ('top',), ('ref_arm', 'ours_arm'))
sheet('07_front_rear.jpg', ('front', 'rear'), ('ref_arm', 'ours_arm'))
sheet('08_nose_muzzle.jpg', ('nose', 'muz'), ('ref_arm', 'ours_arm'))
