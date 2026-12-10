# Лист к вопросу о месте командира: слева как сейчас, справа пулемёт вперёд.
# python stage5_cmdr_sheet.py <папка рендеров> <выход.jpg>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/%s' % ('segoeuib.ttf' if b else 'segoeui.ttf'), s)
rows = [('top', 'сверху (нос вверху): красные — перископы'), ('side', 'справа'), ('quarter', 'сзади справа')]
W, H, G = 900, 700, 12
sheet = Image.new('RGB', (W * 2 + G * 3, 118 + len(rows) * (H + G)), (18, 19, 24))
d = ImageDraw.Draw(sheet)
d.text((G, 8), 'Этап 5 · место командира', font=F(30, True), fill=(235, 235, 235))
d.text((G, 52), 'Манекен в позе пулемётчика RHS M1127, кисти на рукоятках. Жёлтое — пулемёт и вертлюг, крышка люка убрана.', font=F(18), fill=(170, 170, 175))
d.text((G, 82), 'Сейчас: тело в заднем перископе', font=F(21, True), fill=(110, 170, 255))
d.text((G * 2 + W, 82), 'Пулемёт вперёд на 14 см', font=F(21, True), fill=(255, 150, 40))
for r, (name, text) in enumerate(rows):
    y = 118 + r * (H + G)
    for c, tag in enumerate(('now', 'forward')):
        x = G + c * (W + G)
        sheet.paste(Image.open(os.path.join(src, '%s_%s.png' % (name, tag))).convert('RGB'), (x, y))
        d.text((x + 10, y + 6), text, font=F(20, True), fill=(20, 20, 24))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
sheet.save(out, quality=88)
print(out, sheet.size)
