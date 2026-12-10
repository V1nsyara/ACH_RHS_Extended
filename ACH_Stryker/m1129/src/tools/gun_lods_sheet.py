# Лист сравнения LOD'ов M240B из RHS из рендеров blender/details/gun_lods_render.py.
# python gun_lods_sheet.py <папка рендеров> <выход.jpg>     (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
BG, TXT, SUB, YELLOW, ORANGE = (18, 19, 22), (235, 236, 238), (185, 188, 195), (255, 205, 60), (255, 150, 40)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
COLS = (('full', 'полный (res 0) — 23 тыс.'), ('vg', 'вариант для стрелка — 16 тыс.'), ('r2', 'дальний res 2 — 8 тыс.'))
ROWS = (('right', 'справа'), ('left', 'слева, подача ленты'), ('eye', 'глазами командира'), ('far', 'другой игрок, ~6 м'))
W = 620


def load(name, text):
    i = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    c = Image.new('RGBA', i.size, (40, 43, 50, 255))
    c.alpha_composite(i)
    c = c.resize((W, round(c.height * W / c.width)), Image.LANCZOS).convert('RGB')
    ImageDraw.Draw(c).text((10, 6), text, font=font(19, True), fill=YELLOW, stroke_width=3, stroke_fill=BG)
    return c


rows = [[load('%s_%s' % (k, r), '%s · %s' % (t, rt)) for k, t in COLS] for r, rt in ROWS]
top = 120
cv = Image.new('RGB', (3 * W + 40, top + sum(r[0].height + 10 for r in rows)), BG)
d = ImageDraw.Draw(cv)
d.text((10, 8), 'M240B из RHS на нашем кронштейне: три варианта детализации', font=font(29, True), fill=TXT)
d.text((10, 54), 'Треугольники — без сошек. Серые рендеры, ракурсы одинаковые.', font=font(19), fill=SUB)
d.text((10, 82), 'У варианта «для стрелка» в RHS нет крышки приёмника и патронной ленты: слева в подаче пусто.', font=font(19), fill=ORANGE)
y = top
for r in rows:
    x = 10
    for i in r:
        cv.paste(i, (x, y))
        x += W + 10
    y += r[0].height + 10
cv.save(out, quality=90)
print(out, cv.size)
