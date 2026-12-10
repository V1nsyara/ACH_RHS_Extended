# Лист «было / стало»: пары <имя>_before.png и <имя>_after.png из папки рендеров, строками «было | стало».
# python pair_sheet.py <папка> <выход.jpg> "<имя>:<подпись>" ... [--left <слово>] [--right <слово>]
import sys
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
words = {'--left': 'было', '--right': 'стало'}       # другие подписи половин: --left "..." --right "..."
for key in words:
    if key in args:
        i = args.index(key)
        words[key] = args[i + 1]
        del args[i:i + 2]
src, out, items = args[0], args[1], args[2:]
font = ImageFont.truetype('arialbd.ttf', 24)
BG, GAP = (62, 64, 58), 6
rows = []
for item in items:
    name, title = item.split(':', 1)
    pair = []
    for tag, word in (('before', words['--left']), ('after', words['--right'])):
        im = Image.open('%s/%s_%s.png' % (src, name, tag)).convert('RGBA')
        tile = Image.new('RGBA', im.size, BG + (255,))
        tile.alpha_composite(im)
        d = ImageDraw.Draw(tile)
        text = '%s — %s' % (title, word)
        w = d.textlength(text, font=font)
        d.rectangle([0, 0, w + 20, 36], fill=(0, 0, 0, 255))
        d.text((10, 5), text, font=font, fill=(255, 255, 255, 255))
        pair.append(tile)
    rows.append(pair)
width = max(sum(t.width for t in r) + GAP * (len(r) - 1) for r in rows)
height = sum(max(t.height for t in r) for r in rows) + GAP * (len(rows) - 1)
sheet = Image.new('RGB', (width, height), (20, 20, 20))
y = 0
for r in rows:
    x = 0
    for t in r:
        sheet.paste(t, (x, y))
        x += t.width + GAP
    y += max(t.height for t in r) + GAP
sheet.save(out, quality=90)
print(out, sheet.size)
