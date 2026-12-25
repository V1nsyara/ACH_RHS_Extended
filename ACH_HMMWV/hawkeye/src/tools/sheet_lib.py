# Листы для показа: ряды рендеров с подписями и таблицы. Общее для этапов с пятого (Pillow).
import os
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
BG, FG, ACC, DIM, BAD = (44, 48, 46), (235, 235, 235), (255, 205, 60), (90, 96, 93), (240, 110, 90)
BACK = (92, 98, 96)                                            # фон рендеров без неба
W, GAP = 1800, 10
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)


class Sheets:
    def __init__(self, renders, out, note):
        self.r, self.out, self.note = renders, out, note
        os.makedirs(out, exist_ok=True)

    def render(self, name):
        im = Image.open(os.path.join(self.r, name + '.png')).convert('RGBA')
        back = Image.new('RGBA', im.size, (*BACK, 255))
        back.alpha_composite(im)
        return back.convert('RGB')

    def row(self, cells):
        """[(имя рендера или картинка, подпись)] -> ряд шириной W."""
        w = (W - GAP * (len(cells) - 1)) // len(cells)
        tiles = []
        for n, caption in cells:
            im = self.render(n) if isinstance(n, str) else n
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            d = ImageDraw.Draw(im)
            size = 20
            while d.textlength(caption, font=font(size)) > w - 20 and size > 13:
                size -= 1
            d.rectangle((0, 0, d.textlength(caption, font=font(size)) + 20, 32), fill=BG)
            d.text((10, 3), caption, font=font(size), fill=FG)
            tiles.append(im)
        im = Image.new('RGB', (W, max(t.height for t in tiles)), BG)
        for k, t in enumerate(tiles):
            im.paste(t, (k * (w + GAP), 0))
        return im

    def save(self, name, title, parts, note=None):
        note = self.note if note is None else note
        top = 56 + 30 * len(note)
        im = Image.new('RGB', (W, top + sum(p.height + GAP for p in parts)), BG)
        d = ImageDraw.Draw(im)
        d.text((10, 6), title, font=font(32), fill=ACC)
        for k, line in enumerate(note):
            d.text((10, 56 + 30 * k), line, font=font(20), fill=FG)
        y = top
        for p in parts:
            im.paste(p, (0, y))
            y += p.height + GAP
        im.save(os.path.join(self.out, name), quality=90)
        print(name, im.size)


def wrap(d, text, f, w):
    lines, line = [], ''
    for word in str(text).split():
        if line and d.textlength(line + ' ' + word, font=f) > w:
            lines.append(line)
            line = word
        else:
            line = (line + ' ' + word).strip()
    return lines + [line]


def table(rows, widths, title=None):
    """длинные ячейки переносятся; 'НЕТ' — красным."""
    f, d = font(19), ImageDraw.Draw(Image.new('RGB', (8, 8)))
    cells = [[wrap(d, c, f, w - 12) for c, w in zip(r, widths)] for r in rows]
    heights = [10 + 25 * max(len(c) for c in r) for r in cells]
    top = 36 if title else 0
    im = Image.new('RGB', (W, top + sum(heights) + 8), BG)
    d = ImageDraw.Draw(im)
    if title:
        d.text((10, 0), title, font=font(25), fill=ACC)
    y = top
    for k, (r, h) in enumerate(zip(cells, heights)):
        x = 10
        for lines, w in zip(r, widths):
            for n, t in enumerate(lines):
                d.text((x, y + 3 + 25 * n), t, font=f, fill=ACC if k == 0 else BAD if t == 'НЕТ' else FG)
            x += w
        y += h
        d.line((10, y - 1, W - 10, y - 1), fill=DIM)
    return im
