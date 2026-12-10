# Листы этапа 5 из кадров blender/stage5_render.py.
# python stage5_sheets.py <папка кадров> <выход: src/renders/stage5>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/%s' % ('segoeuib.ttf' if b else 'segoeui.ttf'), s)
W, G, HEAD = 1800, 12, 96
CREW = 'Манекены: водитель — оранжевый, наводчик — зелёный, командир — синий. Позы RHS.'

# лист: заголовок, подзаголовок, ряды [(кадр, подпись), ...] — кадры ряда делят ширину по своим пропорциям
SHEETS = {
    '01_layout': ('разрезы', CREW, [
        [('cut_left', 'слева: наводчик, боеукладка в корме')],
        [('cut_right', 'справа: командир стоит на площадке')],
        [('cut_top', 'сверху, крыша и башня сняты (нос вверху)'), ('cut_rear', 'поперёк, вид сзади'), ('cut_front', 'поперёк, вид спереди')]]),
    '02_gunner': ('пост наводчика', 'Кресло, монитор и рукоятки — из RHS; прицел, пульт, щиток и стойки свои.', [
        [('gunner_view', 'глазами наводчика')],
        [('gunner_side', 'сзади справа'), ('gunner_back', 'спереди справа')]]),
    '03_commander': ('место командира', 'Поза пулемётчика RHS M1127. Пулемёт сдвинут вперёд на 14 см, крышка люка открыта назад.', [
        [('ext_cmdr', 'снаружи сзади справа'), ('ext_top', 'сверху сзади')],
        [('commander_in', 'изнутри сзади'), ('commander_front', 'изнутри спереди')]]),
    '04_interior': ('корзина башни и боеукладка', 'Манекены на месте. 18 выстрелов: по 9 с борта, верхние ряды — кумулятивные (6), остальные подкалиберные (12).', [
        [('rear_to_front', 'от аппарели вперёд'), ('rack', 'укладка левого борта')],
        [('ceiling', 'потолок корзины, вид сзади'), ('ceiling_front', 'потолок корзины, вид спереди')]]),
    '05_checks': ('проверка щелей', 'Пурпурным было бы всё, что видно сквозь модель. Единственное такое место — открытый люк командира. Манекены убраны.', [
        [('gaps_rear', 'назад'), ('gaps_front', 'вперёд'), ('gaps_up', 'вверх')],
        [('gaps_left', 'левый борт'), ('gaps_right', 'правый борт'), ('gaps_floor', 'пол')]]),
    '06_vehicle': ('машина с экипажем', 'Текстуры башни перезапечены после правок.', [[('ext_right', 'спереди справа')]]),
}

for name, (title, sub, rows) in SHEETS.items():
    if not all(os.path.isfile(os.path.join(src, f + '.png')) for r in rows for f, _ in r):
        print('пропущен', name)
        continue
    laid = []
    for r in rows:
        ims = [(Image.open(os.path.join(src, f + '.png')).convert('RGB'), t) for f, t in r]
        h = (W - G * (len(ims) + 1)) / sum(i.width / i.height for i, _ in ims)
        laid.append([(i.resize((int(h * i.width / i.height), int(h)), Image.LANCZOS), t) for i, t in ims])
    sheet = Image.new('RGB', (W, HEAD + sum(r[0][0].height + G for r in laid)), (18, 19, 24))
    d = ImageDraw.Draw(sheet)
    d.text((G, 8), 'Этап 5 · ' + title, font=F(30, True), fill=(235, 235, 235))
    d.text((G, 54), sub, font=F(18), fill=(170, 170, 175))
    y = HEAD
    for r in laid:
        x = G
        for im, text in r:
            sheet.paste(im, (x, y))
            box = d.textbbox((x + 10, y + 6), text, font=F(19, True))
            d.rectangle((box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4), fill=(18, 19, 24))
            d.text((x + 10, y + 6), text, font=F(19, True), fill=(240, 240, 240))
            x += im.width + G
        y += r[0][0].height + G
    sheet.save(os.path.join(out, name + '.jpg'), quality=87)
    print(name, sheet.size)
