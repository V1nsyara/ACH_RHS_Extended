# Склейка листов этапа 0 из рендеров src/blender/stage0_*.py.
# python stage0_sheets.py <папка рендеров (body, wheels, turret)> <выход>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
PPM = 150
BG = (62, 64, 58, 255)
FB = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 28)


def img(sub, n):
    return Image.open(os.path.join(src, sub, n + '.png')).convert('RGBA')


def tint(im, c, a):
    g = im.convert('L')
    r = Image.merge('RGB', [g.point(lambda v, k=k: min(255, int(v * k / 170))) for k in c]).convert('RGBA')
    r.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    return r


def label(p, text):
    d = ImageDraw.Draw(p)
    d.rectangle([0, 0, d.textlength(text, font=FB) + 24, 44], fill=(0, 0, 0, 255))
    d.text((12, 7), text, font=FB, fill=(255, 255, 255, 255))


def panel(layers, text, size, grid=True, at=(0, 0)):
    p = Image.new('RGBA', size, BG)
    d = ImageDraw.Draw(p)
    if grid:                                     # сетка 1 м от центра кадра
        for x in range(size[0] // 2 % PPM, size[0], PPM):
            d.line([(x, 0), (x, size[1])], fill=(82, 85, 77, 255))
        for y in range(size[1] // 2 % PPM, size[1], PPM):
            d.line([(0, y), (size[0], y)], fill=(82, 85, 77, 255))
    for l in layers:
        p.alpha_composite(l, at)
    label(p, text)
    return p


def stack(panels, name, cols=1):
    w, h = panels[0].size
    rows = (len(panels) + cols - 1) // cols
    s = Image.new('RGB', (w * cols + 6 * (cols - 1), h * rows + 6 * (rows - 1)), (20, 20, 20))
    for i, p in enumerate(panels):
        s.paste(p.convert('RGB'), ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    s.save(os.path.join(out, name), quality=90)
    print(name, s.size)


for view, file, cols in (('side', '01_side.jpg', 1), ('top', '02_top.jpg', 4), ('front', '03_front.jpg', 4), ('rear', '04_rear.jpg', 4)):
    size = img('body', view + '_rhs').size
    stack([panel([img('body', view + '_rhs')], 'RHS «Спрут-СД» (донор)', size),
           panel([img('body', view + '_sdm')], 'образец СДМ', size),
           panel([img('body', view + '_sdm_arm')], 'образец СДМ + навесная броня', size),
           panel([tint(img('body', view + '_rhs'), (255, 90, 70), 1.0), tint(img('body', view + '_sdm'), (60, 220, 255), 0.55)],
                 'совмещение: донор красный, СДМ голубой', size)], file, cols)

for view, file in (('q_front', '05_view_front.jpg'), ('q_rear', '06_view_rear.jpg'), ('q_top', '07_view_top.jpg')):
    size = img('body', view + '_rhs').size
    stack([panel([img('body', view + '_%s' % k)], t, size, grid=False) for k, t in
           (('rhs', 'RHS «Спрут-СД» (донор)'), ('sd', 'образец СД'), ('sdm', 'образец СДМ'),
            ('sdm_arm', 'образец СДМ + навесная броня'))], file, 2)

s = Image.new('RGB', (1480 + 740 + 6, 3 * 426), (20, 20, 20))
for i, (k, t) in enumerate((('sprut', 'RHS «Спрут-СД»'), ('bmd4m', 'RHS БМД-4М'), ('sdm', 'образец СДМ'))):
    a = panel([img('wheels', 'run_' + k)], t, (1480, 420), grid=False, at=(0, 60))
    s.paste(a.convert('RGB'), (0, i * 426))
    b = Image.new('RGBA', (740, 420), BG)
    b.alpha_composite(img('wheels', 'runq_' + k))
    s.paste(b.convert('RGB'), (1486, i * 426))
s.save(os.path.join(out, '08_running_gear.jpg'), quality=90)

stack([panel([img('turret', 't_%s_%s' % (v, k))], t, (900, 640), grid=False)
       for v in ('front', 'rear')
       for k, t in (('rhs', 'башня донора RHS'), ('sdm', 'башня СДМ (образец)'), ('arm', 'СДМ + навесная броня'))],
      '09_turret.jpg', 3)
