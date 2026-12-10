# Листы этапа 1 из рендеров stage1_render.py.
# python stage1_sheets.py <папка рендеров> <выход>      (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
MOVED = ('перенесено назад', (230, 140, 20))
TUR = ('башня образца (для проверки)', (205, 55, 30))


def load(name, width):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB').resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def sheet(name, title, rows, legend):
    w = max(sum(i.width for i, _ in r) for r in rows)
    h = 96 + sum(max(i.height for i, _ in r) + 36 for r in rows)
    S = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 10), title, font=font(28), fill=FG)
    x = 16
    for text, c in legend:
        d.rectangle((x, 62, x + 18, 80), fill=c)
        d.text((x + 26, 57), text, font=font(20), fill=FG)
        x += 60 + int(d.textlength(text, font=font(20)))
    y = 96
    for r in rows:
        x = 0
        for im, cap in r:
            S.paste(im, (x, y + 36))
            d.text((x + 16, y + 4), cap, font=font(22), fill=ACC)
            x += im.width
        y += max(i.height for i, _ in r) + 36
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


sheet('01_before_after.jpg', 'Этап 1: корпус LAV-AD (слева LAV-25, справа после правок)',
      [[(load('old_q_front', 1000), 'было, спереди'), (load('new_q_front', 1000), 'стало, спереди')],
       [(load('old_q_rear', 1000), 'было, сзади'), (load('new_q_rear', 1000), 'стало, сзади')],
       [(load('old_top', 1000), 'было, сверху'), (load('new_top', 1000), 'стало, сверху')]], [MOVED])
sheet('02_roof_fit.jpg', 'Этап 1: кормовая крыша и проверка вращения',
      [[(load('new_roof', 1000), 'гнёзда люков закрыты'), (load('new_fit', 1000), 'с башней образца на оси LAV-25')],
       [(load('new_vg', 1000), 'View Gunner'), (load('new_shadow', 1000), 'теневой объём')]], [MOVED, TUR])
