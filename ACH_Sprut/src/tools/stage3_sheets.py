# Листы этапа 3 из рендеров stage3_render.py (и текстурных рендеров пулемёта gear_render.py).
# python stage3_sheets.py <папка рендеров> <папка рендеров пулемёта> <выход (src/renders/stage3)>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, gun, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
font = ImageFont.truetype('arialbd.ttf', 22)
BG = (62, 64, 58)
TITLES = {'ours': 'этап 3', 'ref': 'образец СДМ', 'ours_arm': 'этап 3', 'ref_arm': 'образец', 'old': 'этап 2', 'old_arm': 'этап 2'}


def tile(path, text):
    im = Image.open(path).convert('RGBA')
    t = Image.new('RGBA', im.size, BG + (255,))
    t.alpha_composite(im)
    d = ImageDraw.Draw(t)
    d.rectangle([0, 0, d.textlength(text, font=font) + 18, 32], fill=(0, 0, 0, 255))
    d.text((9, 4), text, font=font, fill=(255, 255, 255, 255))
    return t


def compose(name, rows):
    width = max(sum(t.width for t in r) + 6 * (len(r) - 1) for r in rows)
    height = sum(max(t.height for t in r) for r in rows) + 6 * (len(rows) - 1)
    s = Image.new('RGB', (width, height), (20, 20, 20))
    y = 0
    for r in rows:
        x = 0
        for t in r:
            s.paste(t, (x, y))
            x += t.width + 6
        y += max(t.height for t in r) + 6
    s.save(os.path.join(out, name), quality=89)
    print(name, s.size)


def sheet(name, views, tags):
    compose(name, [[tile(os.path.join(src, '%s_%s.png' % (v, tag)), TITLES[tag]) for tag in tags] for v in views])


three, three_arm = ('ref', 'old', 'ours'), ('ref_arm', 'old_arm', 'ours_arm')
sheet('01_views.jpg', ('fl', 'rr'), ('ref_arm', 'ours_arm'))
sheet('02_turret.jpg', ('tfl', 'tfr'), ('ref_arm', 'ours_arm'))
sheet('03_turret_rear.jpg', ('trr', 'trl'), ('ref', 'ours'))
sheet('04_module.jpg', ('mod_l', 'mod_r', 'mod_back'), three)
sheet('06_panorama.jpg', ('pano', 'pano_back'), three)
sheet('07_gun_small.jpg', ('mask', 'muz', 'mortar'), three)
sheet('08_side_armour.jpg', ('side_arm', 'side_top', 'under_slats', 'rear_side'), three_arm)
sheet('09_nose.jpg', ('front_side', 'nose', 'glacis'), three_arm)
sheet('10_turret_armour.jpg', ('cheek', 'cheek_r', 'turret_side'), three_arm)
compose('05_pkt.jpg', [[tile(os.path.join(gun, '%s_ours.png' % v), t)] for v, t in (('g_left', 'ПКТ RHS: слева (короб, рукав под пулемётом)'), ('g_right', 'справа: подача ленты'), ('g_top', 'сверху'))])
