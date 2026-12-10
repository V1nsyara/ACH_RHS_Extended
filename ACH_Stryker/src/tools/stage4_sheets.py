# Листы этапа 4 из рендеров blender/stage4_render.py.
# python stage4_sheets.py <рендеры> <папка листов>     (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, TXT, SUB = (18, 19, 22), (235, 236, 238), (185, 188, 195)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
CAMOS = (('wd', 'WD — зелёный (RHS Olive)'), ('d', 'D — песочный (RHS Tan)'), ('od', 'OD — грязный оливковый (RHS Olive Dirty)'))
GAP = 12


def load(name, width):
    i = Image.open(os.path.join(src, name + '.png')).convert('RGB')
    return i.resize((width, round(i.height * width / i.width)), Image.LANCZOS)


def label(img, text, x=12):
    d = ImageDraw.Draw(img)
    w = d.textlength(text, font=font(22, True))
    d.rectangle((x - 6, 6, x + w + 8, 40), fill=(18, 19, 22))
    d.text((x, 7), text, font=font(22, True), fill=TXT)
    return img


def sheet(file, title, note, rows):
    W = max(sum(i.width for i in r) + GAP * (len(r) + 1) for r in rows)
    H = 90 + sum(r[0].height + GAP for r in rows)
    cv = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(cv)
    d.text((GAP, 6), title, font=font(30, True), fill=TXT)
    d.text((GAP, 50), note, font=font(19), fill=SUB)
    y = 90
    for r in rows:
        x = GAP
        for i in r:
            cv.paste(i, (x, y))
            x += i.width + GAP
        y += r[0].height + GAP
    cv.save(os.path.join(out, file), quality=92)
    print(file, cv.size)


NOTE = 'Рендер Blender с текстурами; не игра. Диффузор выхлопа скрыт.'
rows = []
for camo, name in CAMOS:
    i = load('pair_' + camo, 1800)
    label(i, 'M1128 — ' + name)
    label(i, 'M1126 RHS — для сравнения', 1500)
    rows.append([i])
sheet('01_compare.jpg', 'Этап 4 · окраски рядом с M1126 RHS', NOTE, rows)
sheet('02_vehicle.jpg', 'Этап 4 · M1128 спереди и сзади', NOTE,
      [[label(load('front_' + c, 900), n), load('rear_' + c, 900)] for c, n in CAMOS])
sheet('03_close.jpg', 'Этап 4 · крупно: стык с корпусом и башня', 'Корпус и кольцо погона — текстуры RHS, башня — свои.',
      [[label(load('seam_' + c, 900), n), load('turret_' + c, 900)] for c, n in CAMOS])
