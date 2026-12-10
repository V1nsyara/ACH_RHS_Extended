# Листы этапа 3: крупные планы «образец / своя» и машина целиком.
# python stage3_sheets.py <крупные планы> <рендеры stage2_render.py> <папка листов>     (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

close, veh, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
BG, TXT, SUB, ORANGE, BLUE = (18, 19, 22), (235, 236, 238), (185, 188, 195), (255, 140, 20), (110, 170, 255)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
W, GAP = 900, 12


def load(folder, name):
    i = Image.open(os.path.join(folder, name + '.png')).convert('RGBA')
    c = Image.new('RGBA', i.size, (40, 43, 50, 255))
    c.alpha_composite(i)
    return c.resize((W, round(c.height * W / c.width)), Image.LANCZOS).convert('RGB')


def label(img, text):
    ImageDraw.Draw(img).text((10, 6), text, font=font(22, True), fill=TXT)
    return img


def sheet(file, title, note, rows, heads=None):
    top = 88 + (34 if heads else 0)
    H = top + sum(r[0].height + GAP for r in rows)
    cv = Image.new('RGB', (2 * W + 3 * GAP, H), BG)
    d = ImageDraw.Draw(cv)
    d.text((GAP, 6), title, font=font(30, True), fill=TXT)
    d.text((GAP, 50), note, font=font(19), fill=SUB)
    if heads:
        for k, (t, c) in enumerate(heads):
            d.text((GAP + k * (W + GAP), top - 34), t, font=font(22, True), fill=c)
    y = top
    for r in rows:
        for k, i in enumerate(r):
            cv.paste(i, (GAP + k * (W + GAP), y))
        y += r[0].height + GAP
    cv.save(os.path.join(out, file), quality=92)
    print(file, cv.size)


HEADS = [('Образец', BLUE), ('Своя башня', ORANGE)]
NOTE = 'Серое без текстур; тёмно-синее — стёкла. Цвет и развёртка — этап 4.'
for file, title, shots in (
        ('01_front.jpg', 'Этап 3 · детали: перед и борта',
         (('gunner', 'прицел и люк наводчика'), ('cupola', 'башенка командира'), ('m2', 'щит и пулемёт M2'),
          ('mantlet', 'маска и спаренный пулемёт'), ('smoke_r', 'дымовые мортирки'))),
        ('02_rear.jpg', 'Этап 3 · детали: крыша и корма',
         (('roof_front', 'крыша спереди'), ('roof_rear', 'крыша сзади и панорамный прицел'), ('left_rear', 'левый борт у кормы'),
          ('rear', 'корма'), ('right_side', 'ящики на правом борту')))):
    sheet(file, title, NOTE, [[label(load(close, tag + '_ref'), text), label(load(close, tag + '_our'), text)] for tag, text in shots], HEADS)

sheet('03_vehicle.jpg', 'Этап 3 · на корпусе', 'Своя башня с деталями и пулемётом RHS на корпусе этапа 1, без текстур.',
      [[label(load(veh, 'vehicle_front_our'), 'спереди'), label(load(veh, 'vehicle_rear_our'), 'сзади')],
       [label(load(veh, 'vehicle_side_our'), 'слева'), label(load(veh, 'vehicle_low_our'), 'с высоты человека')]])
