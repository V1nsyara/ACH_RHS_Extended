# Листы этапа 6. python stage6_sheets.py <папка кадров> <выход: src/renders/stage6>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/%s' % ('segoeuib.ttf' if b else 'segoeui.ttf'), s)
W, G, HEAD = 1800, 12, 96
SHEETS = {
    '01_lods': ('виды модели', 'Кадры из декомпиляции ODOL, то есть после Binarize. Колёса на месте, текстуры в Blender без игрового освещения.', [
        [('res1_front', 'res 1'), ('res1_rear', 'res 1, сзади')],
        [('res2_front', 'res 2'), ('res2_rear', 'res 2, сзади')],
        [('res3_front', 'res 3'), ('res3_rear', 'res 3, сзади')]]),
    '02_views': ('виды изнутри', 'View Gunner из декомпиляции.', [
        [('vgunner_in', 'глазами наводчика'), ('vgunner_rear', 'от аппарели')],
        [('vgunner_cmdr', 'из-за спины командира')]]),
    '03_service': ('тени и тела', 'Тела башни — простые выпуклые блоки.', [
        [('shadow', 'теневой объём'), ('geometry', 'Geometry')],
        [('fire', 'Fire Geometry'), ('geophys', 'Geometry PhysX')]]),
}
for name, (title, sub, rows) in SHEETS.items():
    laid = []
    for r in rows:
        ims = [(Image.open(os.path.join(src, f + '.png')).convert('RGBA'), t) for f, t in r]
        h = (W - G * (len(ims) + 1)) / sum(i.width / i.height for i, _ in ims)
        laid.append([(i.resize((int(h * i.width / i.height), int(h)), Image.LANCZOS), t) for i, t in ims])
    sheet = Image.new('RGB', (W, HEAD + sum(r[0][0].height + G for r in laid)), (18, 19, 24))
    d = ImageDraw.Draw(sheet)
    d.text((G, 8), 'Этап 6 · ' + title, font=F(30, True), fill=(235, 235, 235))
    d.text((G, 54), sub, font=F(18), fill=(170, 170, 175))
    y = HEAD
    for r in laid:
        x = G
        for im, text in r:
            sheet.paste(im, (x, y), im)
            box = d.textbbox((x + 10, y + 6), text, font=F(19, True))
            d.rectangle((box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4), fill=(18, 19, 24))
            d.text((x + 10, y + 6), text, font=F(19, True), fill=(240, 240, 240))
            x += im.width + G
        y += r[0][0].height + G
    sheet.save(os.path.join(out, name + '.jpg'), quality=87)
    print(name, sheet.size)
