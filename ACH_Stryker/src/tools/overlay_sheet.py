# Склейка видов из blender/overlay.py: BA — оранжевый, RHS — синий, совпадение — серо-лиловый.
# python overlay_sheet.py <папка видов>
import os, sys
from PIL import Image, ImageDraw

d = sys.argv[1]
for view in ('side', 'top', 'front'):
    layers = []
    for tag, tint in (('ba', (255, 140, 20)), ('rhs', (40, 120, 255))):
        im = Image.open(os.path.join(d, '%s_%s.png' % (view, tag))).convert('RGBA')
        gray = im.convert('L')
        colored = Image.merge('RGB', [gray.point(lambda v, c=c: v * c // 255) for c in tint])
        layers.append((colored, im.getchannel('A')))
    size = layers[0][1].size
    out = Image.new('RGB', size, (28, 28, 30))
    a, b = (Image.composite(c, Image.new('RGB', size, (28, 28, 30)), m) for c, m in layers)
    out = Image.blend(a, b, 0.5)
    dr = ImageDraw.Draw(out)
    dr.text((10, 8), '%s   orange = Broken Arrow MGS, blue = RHS M1126, 200 px = 1 m' % view, fill=(255, 255, 255))
    out.save(os.path.join(d, 'overlay_%s.png' % view))
