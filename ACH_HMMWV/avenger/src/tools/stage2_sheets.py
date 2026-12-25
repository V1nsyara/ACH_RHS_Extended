# Листы этапа 2. python stage2_sheets.py <папка рендеров> <выход>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)


def sheet(name, title, rows, w=640, note=''):
    cells = []
    for r in rows:
        line = []
        for n, cap in r:
            im = Image.open(os.path.join(src, n + '.png')).convert('RGBA')
            bg = Image.new('RGBA', im.size, BG + (255,))
            bg.alpha_composite(im)
            line.append((bg.convert('RGB').resize((w, round(im.height * w / im.width)), Image.LANCZOS), cap))
        cells.append(line)
    S = Image.new('RGB', (max(len(r) for r in cells) * w, 84 + sum(max(i.height for i, _ in r) + 34 for r in cells)), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 8), title, font=font(26), fill=FG)
    d.text((16, 48), note, font=font(18), fill=(190, 195, 192))
    y = 84
    for r in cells:
        for k, (im, cap) in enumerate(r):
            S.paste(im, (k * w, y + 34))
            d.text((k * w + 14, y + 4), cap, font=font(20), fill=ACC)
        y += max(i.height for i, _ in r) + 34
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


C = (('own', 'своя башня'), ('a2', 'донор Arma 2'), ('ba', 'образец Broken Arrow'))
note = 'Своя: зелёное — неподвижная часть, синее — качающаяся, бирюзовое — стекло. Фасок и мелочей нет: это этап 3.'
sheet('01_compare.jpg', 'Avenger, этап 2: форма башни', [[(k + '_' + v, c) for k, c in C] for v in ('qfl', 'qfr', 'qbl', 'qbr')], note=note)
sheet('02_ortho.jpg', 'Avenger, этап 2: по осям', [[(k + '_' + v, c) for k, c in C] for v in ('left', 'right', 'front', 'back', 'top')], note=note)
sheet('03_on_hull.jpg', 'Avenger, этап 2: на корпусе', [[('hull_front', 'спереди слева'), ('hull_rear', 'сзади справа')],
                                                      [('hull_side', 'левый борт'), ('hull_sideR', 'правый борт')]], w=800, note=note)
sheet('04_elevation.jpg', 'Avenger, этап 2: пределы возвышения', [[('el_dn', '−10°'), ('el_own', '0°'), ('el_up', '+70°')],
                                                              [('elq_dn', '−10°'), ('elq_own', '0°'), ('elq_up', '+70°')]], note=note)
