# Листы этапа 1. python stage1_sheets.py <папка рендеров> <выход>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC, NEW = (52, 56, 54), (235, 235, 235), (255, 205, 60), (230, 173, 46)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)


def sheet(name, title, rows, w=640, legend=True):
    cells = []
    for r in rows:
        line = []
        for n, cap in r:
            im = Image.open(os.path.join(src, n + '.png')).convert('RGBA')
            bg = Image.new('RGBA', im.size, BG + (255,))
            bg.alpha_composite(im)
            line.append((bg.convert('RGB').resize((w, round(im.height * w / im.width)), Image.LANCZOS), cap))
        cells.append(line)
    S = Image.new('RGB', (max(len(r) for r in cells) * w, 96 + sum(max(i.height for i, _ in r) + 34 for r in cells)), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 8), title, font=font(26), fill=FG)
    if legend:
        d.rectangle((16, 62, 34, 80), fill=NEW)
        d.text((42, 57), 'новые детали', font=font(18), fill=FG)
        d.rectangle((200, 62, 218, 80), fill=(184, 84, 64))
        d.text((226, 57), 'башня донора (для проверки, не входит в этап)', font=font(18), fill=FG)
    y = 96
    for r in cells:
        for k, (im, cap) in enumerate(r):
            S.paste(im, (k * w, y + 34))
            d.text((k * w + 14, y + 4), cap, font=font(20), fill=ACC)
        y += max(i.height for i, _ in r) + 34
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


C = (('old', 'было: RHS M1097A2'), ('new', 'стало: корпус этапа 1'), ('tur', 'с башней донора'))
sheet('01_before_after.jpg', 'Avenger, этап 1: корпус до и после', [[(k + '_' + v, c) for k, c in C] for v in ('front', 'rear')])
sheet('02_side_top.jpg', 'Avenger, этап 1: сбоку и сверху', [[(k + '_' + v, c) for k, c in C] for v in ('side', 'top')])
sheet('03_details.jpg', 'Avenger, этап 1: новые детали крупно',
      [[('d_cabrear', 'задняя стенка кабины'), ('d_box', 'кормовой ящик'), ('d_bed', 'площадка и погон')],
       [('d_under', 'ящик и борт сбоку'), ('d_cab_in', 'из кабины назад'), ('d_cab_in2', 'из кабины вперёд')]])
