# Листы этапа 0 из рендеров stage0_measure.py.
# python stage0_sheets.py <папка рендеров ortho> <maps.npz> <выход>      (нужны Pillow и numpy)
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

src, maps_path, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)


def load(name, width=None):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    im = bg.convert('RGB')
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im


def sheet(name, title, rows, legend=True):
    """rows: [[(картинка, подпись), ...], ...]"""
    w = max(sum(i.width for i, _ in r) for r in rows)
    head = 96 if legend else 56
    h = head + sum(max(i.height for i, _ in r) + 36 for r in rows)
    S = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 10), title, font=font(28), fill=FG)
    if legend:
        x = 16
        for text, c in (('миномёт и поворотный круг', (217, 60, 40)), ('створки крыши', (230, 180, 40)),
                        ('M240 командира', (50, 130, 230)), ('расчёт образца', (70, 170, 90))):
            d.rectangle((x, 62, x + 18, 80), fill=c)
            d.text((x + 26, 57), text, font=font(20), fill=FG)
            x += 60 + int(d.textlength(text, font=font(20)))
    y = head
    for r in rows:
        x = 0
        for im, cap in r:
            d.text((x + 16, y + 4), cap, font=font(22), fill=ACC)
            S.paste(im, (x, y + 36))
            x += im.width
        y += max(i.height for i, _ in r) + 36
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


sheet('01_compare.jpg', 'Этап 0: образец M1129 (Broken Arrow) и RHS M1126',
      [[(load('ba_q_rear', 1000), 'образец, сзади'), (load('rhs_q_rear', 1000), 'RHS M1126 M2, сзади')],
       [(load('ba_q_front', 1000), 'образец, спереди'), (load('rhs_q_front', 1000), 'RHS M1126 M2, спереди')]])
sheet('02_side_top.jpg', 'Этап 0: сбоку и сверху (200 пикс/м, одно начало координат)',
      [[(load('ba_side'), 'образец, слева'), (load('rhs_side'), 'RHS, слева')],
       [(load('ba_top'), 'образец, сверху'), (load('rhs_top'), 'RHS, сверху')]])
sheet('03_mortar.jpg', 'Этап 0: миномётный отсек образца',
      [[(load('ba_mortar_top', 1100), 'сверху сзади'), (load('ba_mortar_side', 760), 'без корпуса, слева')]])

# продольный профиль крыши и проём
d_ = np.load(maps_path)
xs, zs = d_['xs'], d_['zs']
S = 170
W, H = int(7.9 * S) + 120, int(3.3 * S) + 120
im = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(im)
px = lambda z, y: (60 + (3.9 - z) * S, H - 50 - y * S)        # нос влево
for y in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
    d.line([px(3.9, y), px(-4.0, y)], fill=(80, 86, 82))
    d.text((8, px(0, y)[1] - 11), '%.1f' % y, font=font(16), fill=FG)
for z in (3, 2, 1, 0, -1, -2, -3):
    d.text((px(z, 0)[0] - 6, H - 34), str(z), font=font(16), fill=FG)
for key, col in (('rhs_skin', (120, 200, 255)), ('ba_body', (255, 150, 60))):
    h = d_[key]
    band = np.where(np.abs(xs) <= 0.4)[0]
    pts = []
    for i, z in enumerate(zs):
        v = h[i, band]
        v = v[~np.isnan(v)]
        if v.size:
            pts.append(px(z, float(np.median(v))))
    d.line(pts, fill=col, width=3)
# миномёт образца (после сдвига)
T, M, A = (-1.865, 1.579), (-2.41, 2.684), (-1.829, 0.975)
d.line([px(*T), px(*M)], fill=(230, 70, 50), width=14)
d.line([px(-1.15, A[1]), px(-2.51, A[1])], fill=(230, 70, 50), width=8)
for (z, y), t in ((T, 'цапфы z −1,87; y 1,58'), (M, 'дульный срез y 2,68; возвышение 64°'), (A, 'ось круга z −1,83; y 0,98')):
    x, yy = px(z, y)
    d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=(255, 255, 255))
    d.text((x + 14, yy - 12), t, font=font(18), fill=FG)
for z in (-1.21, -3.01):
    d.line([px(z, 1.9), px(z, 2.45)], fill=ACC, width=2)
d.text((px(-1.21, 2.55)[0], px(-1.21, 2.55)[1] - 14), 'проём крыши образца: z −1,21…−3,01; x ±0,84', font=font(18), fill=ACC)
d.text((60, 12), 'Профиль по центру (|x| ≤ 0,4): синий — RHS M1126, оранжевый — образец. Нос влево, метры.', font=font(22), fill=FG)
im.save(os.path.join(out, '04_profile.png'))
print('04_profile.png', im.size)
