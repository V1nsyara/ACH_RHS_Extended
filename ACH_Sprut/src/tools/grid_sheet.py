# Лист ортовидов с сеткой и подписями координат (метры донора).
# python grid_sheet.py <папка> <узел> <выход.jpg> <вид> [<вид> ...] [--step 0.1]
import json, sys
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
step = 0.1
if '--step' in args:
    i = args.index('--step')
    step = float(args[i + 1])
    del args[i:i + 2]
src, node, out, views = args[0], args[1], args[2], args[3:]
font = ImageFont.truetype('arial.ttf', 14)
bold = ImageFont.truetype('arialbd.ttf', 18)
NAMES = ('x', 'y', 'z')
tiles = []
for view in views:
    meta = json.load(open('%s/%s_%s.json' % (src, node, view)))
    im = Image.open('%s/%s_%s.png' % (src, node, view)).convert('RGBA')
    W, H = im.size
    tile = Image.new('RGBA', (W, H), (52, 54, 50, 255))
    tile.alpha_composite(im)
    d = ImageDraw.Draw(tile, 'RGBA')
    for key, horizontal in (('right', False), ('up', True)):
        axis, sign = meta[key]
        size = meta['w'] if key == 'right' else meta['h']
        lo, hi = meta['centre'][axis] - size / 2, meta['centre'][axis] + size / 2
        k = int(lo / step) - 1
        while k * step <= hi + 1e-9:
            v = k * step
            k += 1
            if v < lo:
                continue
            off = (v - meta['centre'][axis]) * sign * meta['ppm']
            major = abs(v / (step * 5) - round(v / (step * 5))) < 1e-6
            colour = (255, 255, 255, 110 if major else 45)
            if horizontal:
                y = H / 2 - off
                d.line([(0, y), (W, y)], fill=colour)
                d.text((3, y - 15), '%.2f' % v, font=font, fill=(255, 230, 140, 255))
            else:
                x = W / 2 + off
                d.line([(x, 0), (x, H)], fill=colour)
                d.text((x + 2, H - 17), '%.2f' % v, font=font, fill=(150, 220, 255, 255))
    title = '%s %s: по горизонтали %s, по вертикали %s' % (node, view, NAMES[meta['right'][0]], NAMES[meta['up'][0]])
    d.rectangle([W - d.textlength(title, font=bold) - 16, 0, W, 26], fill=(0, 0, 0, 220))
    d.text((W - d.textlength(title, font=bold) - 8, 3), title, font=bold, fill=(255, 255, 255, 255))
    tiles.append(tile)
cols = 2 if len(tiles) > 1 else 1
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
width = max(sum(t.width for t in r) + 6 * (len(r) - 1) for r in rows)
height = sum(max(t.height for t in r) for r in rows) + 6 * (len(rows) - 1)
sheet = Image.new('RGB', (width, height), (15, 15, 15))
y = 0
for r in rows:
    x = 0
    for t in r:
        sheet.paste(t, (x, y))
        x += t.width + 6
    y += max(t.height for t in r) + 6
sheet.save(out, quality=88)
print(out, sheet.size)
