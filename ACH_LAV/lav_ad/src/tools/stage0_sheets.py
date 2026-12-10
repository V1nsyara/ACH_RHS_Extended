# Листы этапа 0 из рендеров stage0_measure.py.
# python stage0_sheets.py <папка рендеров ortho> <выход>      (нужен Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
LEGEND = (('башня образца', (217, 60, 40)), ('орудие и люлька', (230, 180, 40)),
          ('верхняя пусковая', (50, 130, 230)), ('наш LAV-25', (160, 135, 95)))


def load(name, width=None):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    im = bg.convert('RGB')
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im


def sheet(name, title, rows):
    """rows: [[(картинка, подпись), ...], ...]"""
    w = max(sum(i.width for i, _ in r) for r in rows)
    h = 96 + sum(max(i.height for i, _ in r) + 36 for r in rows)
    S = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 10), title, font=font(28), fill=FG)
    x = 16
    for text, c in LEGEND:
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


sheet('01_compare.jpg', 'Этап 0: образец LAV-AD (Broken Arrow) и наш LAV-25',
      [[(load('ad_q_front', 1000), 'образец LAV-AD, спереди'), (load('lav_q_front', 1000), 'наш LAV-25, спереди')],
       [(load('ad_q_rear', 1000), 'образец LAV-AD, сзади'), (load('lav_q_rear', 1000), 'наш LAV-25, сзади')]])
sheet('02_turrets.jpg', 'Этап 0: две башни образца (ниже палубы - корзины экипажа)',
      [[(load('stinger_front', 800), '2 x 4 Stinger'), (load('hydra_front', 800), '4 Stinger + блок 70-мм НАР')],
       [(load('stinger_rear', 800), '2 x 4 Stinger, сзади'), (load('hydra_rear', 800), 'вариант с НАР, сзади')]])
sheet('03_fit.jpg', 'Этап 0: башня образца на нашем корпусе (без навесного), поднята к нашей палубе',
      [[(load('mixA_side'), 'А: на оси башни LAV-25'), (load('mixB_side'), 'Б: на 0,30 м дальше к корме, как у образца')],
       [(load('mixA_top'), 'А, сверху'), (load('mixB_top'), 'Б, сверху')]])
sheet('04_side_top.jpg', 'Этап 0: сбоку и сверху (200 пикс/м, одно начало координат)',
      [[(load('ad_side'), 'образец LAV-AD'), (load('lav_side'), 'наш LAV-25')],
       [(load('ad_top'), 'образец, сверху'), (load('lav_top'), 'наш LAV-25, сверху')]])
