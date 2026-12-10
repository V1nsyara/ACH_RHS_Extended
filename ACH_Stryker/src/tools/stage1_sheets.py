# Листы этапа 1 «до и после» из рендеров blender/stage1_render.py.
# python stage1_sheets.py <папка рендеров rhs_*/new_*> <папка листов>     (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
W = 900            # ширина одной картинки на листе
GAP = 12


def load(name, crop=None):
    i = Image.open(os.path.join(src, name + '.png')).convert('RGB')
    if crop:
        i = i.crop(crop)
    return i.resize((W, round(i.height * W / i.width)), Image.LANCZOS)


def sheet(file, title, note, shots):
    rows = [(load('rhs_' + s, c), load('new_' + s, c)) for s, c in shots]
    top = 118
    H = top + sum(r[0].height + GAP for r in rows)
    cv = Image.new('RGB', (2 * W + 3 * GAP, H), (18, 19, 22))
    d = ImageDraw.Draw(cv)
    d.text((GAP, 6), title, font=font(30, True), fill=(235, 236, 238))
    d.text((GAP, 48), note, font=font(19), fill=(190, 193, 198))
    d.text((GAP, 82), 'До: RHS M1126', font=font(22, True), fill=(110, 170, 255))
    d.text((W + 2 * GAP, 82), 'После: корпус M1128', font=font(22, True), fill=(255, 150, 40))
    y = top
    for a, b in rows:
        cv.paste(a, (GAP, y))
        cv.paste(b, (W + 2 * GAP, y))
        y += a.height + GAP
    cv.save(os.path.join(out, file), quality=92)
    print(file, cv.size)


sheet('01_outside.jpg', 'Этап 1 · снаружи', 'Убраны CROWS и антенна DUKE, крыша сзади опущена, вырезан погон. Башни ещё нет.',
      [('front', None), ('rear', None)])
sheet('02_side_top.jpg', 'Этап 1 · сбоку и сверху', 'Корма ниже на 23 см; боковые корзины, антенны, люки и канистры опущены вместе с крышей.',
      [('side', None), ('top', None)])
sheet('03_roof.jpg', 'Этап 1 · погон и ступенька крыши', 'Сквозь отверстие погона виден салон RHS; его переделка — этап 5.',
      [('roof', None), ('step', None)])
sheet('04_inside.jpg', 'Этап 1 · изнутри (проверка щелей)', 'Пурпурный цвет — всё, что видно сквозь корпус. Он должен быть только в отверстии погона.',
      [('inside_rear', None), ('inside_front', None), ('inside_up', None)])
