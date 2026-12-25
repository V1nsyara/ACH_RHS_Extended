# Листы этапа 0 из рендеров stage0_measure.py.
# python stage0_sheets.py <папка рендеров ortho> <выход>      (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
LEGEND = (('основание башни', (204, 71, 51)), ('качающаяся часть', (50, 110, 210)), ('тент кабины RHS', (160, 135, 90)))


def load(name, width):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB').resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def sheet(name, title, rows, w=640):
    rows = [[(load(n, w), cap) for n, cap in r] for r in rows]
    W = max(len(r) for r in rows) * w
    S = Image.new('RGB', (W, 96 + sum(max(i.height for i, _ in r) + 34 for r in rows)), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 8), title, font=font(26), fill=FG)
    x = 16
    for text, c in LEGEND:
        d.rectangle((x, 62, x + 18, 80), fill=c)
        d.text((x + 26, 57), text, font=font(18), fill=FG)
        x += 60 + int(d.textlength(text, font=font(18)))
    y = 96
    for r in rows:
        for k, (im, cap) in enumerate(r):
            S.paste(im, (k * w, y + 34))
            d.text((k * w + 14, y + 4), cap, font=font(20), fill=ACC)
        y += max(i.height for i, _ in r) + 34
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


V = ('q_front', 'q_rear')
T = (('ba', 'образец Broken Arrow'), ('a2', 'донор Arma 2'), ('fit', 'башня Arma 2 на RHS M1097A2'))
sheet('01_compare.jpg', 'Avenger, этап 0: образец, донор Arma 2 и посадка на RHS', [[(k + '_' + v, c) for k, c in T] for v in V])
sheet('02_side_top.jpg', 'Avenger, этап 0: сбоку и сверху, один масштаб', [[(k + '_' + v, c) for k, c in T] for v in ('side', 'top')])
sheet('03_turrets.jpg', 'Avenger, этап 0: детализация башен',
      [[('t_a2_' + v, 'Arma 2 (донор)'), ('t_ba_' + v, 'Broken Arrow (образец)'), ('t_lav_' + v, 'наш LAV-AD (цель по уровню)')] for v in ('front', 'rear')])
