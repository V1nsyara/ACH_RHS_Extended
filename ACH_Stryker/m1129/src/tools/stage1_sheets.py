# Листы этапа 1 «до и после» из рендеров stage1_render.py.
# python stage1_sheets.py <папка рендеров> <выход>      (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (38, 41, 40), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)


def load(name, width=None, turn=0):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGB')
    if turn:
        im = im.rotate(turn, expand=True)
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im


def sheet(name, title, rows):
    w = max(sum(i.width for i, _ in r) for r in rows)
    h = 56 + sum(max(i.height for i, _ in r) + 36 for r in rows)
    S = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 10), title, font=font(28), fill=FG)
    y = 56
    for r in rows:
        x = 0
        for im, cap in r:
            S.paste(im, (x, y + 36))
            d.text((x + 16, y + 3), cap, font=font(22), fill=ACC)
            x += im.width
        y += max(i.height for i, _ in r) + 36
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


sheet('01_outside.jpg', 'Этап 1: корпус, до и после (рендер Blender с текстурами RHS WD; изнанка граней прозрачна, как в игре)',
      [[(load('rhs_front', 900), 'RHS M1126 M2'), (load('new_front', 900), 'корпус M1129')],
       [(load('rhs_rear', 900), 'RHS M1126 M2'), (load('new_rear', 900), 'корпус M1129')]])
sheet('02_top.jpg', 'Этап 1: вид сверху, нос вправо',
      [[(load('rhs_top', 1600, 90), 'RHS M1126 M2')], [(load('new_top', 1600, 90), 'корпус M1129')]])
sheet('03_opening.jpg', 'Этап 1: проём крыши и рамка',
      [[(load('rhs_pit', 900), 'RHS: кормовая крыша'), (load('new_pit', 900), 'M1129: проём 1,68 × 1,84 м')],
       [(load('new_pit_left', 900), 'M1129: слева сверху'), (load('new_rim', 900), 'M1129: рамка проёма и люк командира')]])
sheet('04_inside.jpg', 'Этап 1: отсек изнутри (View Cargo; пурпурное — то, что видно наружу)',
      [[(load('rhs_inside_rear', 900), 'RHS: назад'), (load('new_inside_rear', 900), 'M1129: назад')],
       [(load('rhs_inside_side', 900), 'RHS: на левый борт'), (load('new_inside_side', 900), 'M1129: на левый борт')],
       [(load('new_inside_front', 900), 'M1129: вперёд, к местам командира')]])
sheet('05_benches.jpg', 'Передние скамьи, укороченные до z −1,30 (View Cargo; пурпурное — то, что видно наружу)',
      [[(load('rhs_bench_l', 900), 'RHS: левая'), (load('new_bench_l', 900), 'M1129: левая, два коротких места')],
       [(load('rhs_bench_r', 900), 'RHS: правая'), (load('new_bench_r', 900), 'M1129: правая, одно место')]])
