# Сборка листов превью. python kit_sheets_pack.py <spec.json> <папка рендеров> <выход>
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

spec, d, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
font = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 20)
W, H = 640, 420


def label(dr, x, y, text):
    w = dr.textlength(text, font=font)
    dr.rectangle([x, y, x + w + 16, y + 30], fill=(0, 0, 0))
    dr.text((x + 8, y + 4), text, fill=(255, 255, 255), font=font)


def tile(v, i):
    p = os.path.join(d, '%s__%d.png' % (v, i))
    return Image.open(p).convert('RGB') if os.path.exists(p) else None


for name, items in json.load(open(spec, encoding='utf-8')).items():
    items = [v for v in items if os.path.exists(os.path.join(d, v['id'] + '.json'))]
    if not items:
        continue
    if any(len(v['variants']) > 1 for v in items):         # комплектации: строка = машина, столбец = вариант
        cols = max(len(v['variants']) for v in items)
        s = Image.new('RGB', (cols * W, len(items) * H), (32, 33, 35))
        dr = ImageDraw.Draw(s)
        for y, v in enumerate(items):
            for x, var in enumerate(v['variants']):
                t = tile(v['id'], x)
                if t:
                    s.paste(t, (x * W, y * H))
                    label(dr, x * W, y * H, v['title'] + ':  ' + var[0])
    else:                                                   # новые машины: сетка по 4
        cols = 4
        rows = (len(items) + cols - 1) // cols
        s = Image.new('RGB', (cols * W, rows * H), (32, 33, 35))
        dr = ImageDraw.Draw(s)
        for n, v in enumerate(items):
            t = tile(v['id'], 0)
            if t:
                s.paste(t, ((n % cols) * W, (n // cols) * H))
                label(dr, (n % cols) * W, (n // cols) * H, v['title'])
    s.save(os.path.join(out, name), quality=86)
    print(name, s.size, len(items))
