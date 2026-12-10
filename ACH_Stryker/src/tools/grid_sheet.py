# Наложить на ортогональные виды сетку с подписями (по meta.json рендера).
# python grid_sheet.py <папка с meta.json> <выход> [шаг, м]      (нужен Pillow)
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.1
os.makedirs(out, exist_ok=True)
meta = json.load(open(os.path.join(src, 'meta.json')))
font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
for tag, m in meta.items():
    img = Image.open(os.path.join(src, tag + '.png')).convert('RGBA')
    W, H, S = img.width, img.height, m['S']
    cx, cy, cz = m['c']
    view = m['view']
    # u вправо, v вверх на листе; (имя оси, знак, центр)
    U = {'left': ('z', -1, cz), 'right': ('z', 1, cz), 'top': ('z', -1, cz), 'bottom': ('z', -1, cz),
         'front': ('x', 1, cx), 'rear': ('x', -1, cx)}[view]
    V = {'left': ('y', 1, cy), 'right': ('y', 1, cy), 'top': ('x', -1, cx), 'bottom': ('x', 1, cx),
         'front': ('y', 1, cy), 'rear': ('y', 1, cy)}[view]
    cv = Image.new('RGBA', img.size, (26, 27, 31, 255))
    d = ImageDraw.Draw(cv)
    lines = []
    for axis, sign, c, horiz in ((*U, False), (*V, True)):
        for k in range(-60, 61):
            a = k * step
            off = (a - c) * sign * S
            pos = H / 2 - off if horiz else W / 2 + off
            if 0 <= pos < (H if horiz else W):
                major = abs(round(a / 0.5) * 0.5 - a) < 1e-6
                lines.append((horiz, pos, major, axis, a, k))
    for horiz, pos, major, axis, a, k in lines:
        col = (105, 110, 125) if abs(a) < 1e-6 else (80, 84, 96) if major else (46, 48, 56)
        d.line([(0, pos), (W, pos)] if horiz else [(pos, 0), (pos, H)], fill=col, width=1)
    cv.alpha_composite(img)
    d = ImageDraw.Draw(cv)
    for horiz, pos, major, axis, a, k in lines:
        if k % 2 == 0:
            d.text((3, pos - 18) if horiz else (pos + 2, H - 19), '%s %.1f' % (axis, a), font=font, fill=(150, 156, 175))
    d.text((8, 4), tag, font=font, fill=(255, 255, 255))
    cv.convert('RGB').save(os.path.join(out, tag + '.png'))
print(len(meta), 'листов')
