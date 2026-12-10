# Этап 6: листы из рендеров декомпилированного ODOL.
# python stage6_sheets.py <папка рендеров> <check.json> <выход>
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

src, check, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
C = json.load(open(check, encoding='utf-8'))
F = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 24)
H = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 30)
tris = {r['lod']: r['треугольников'] for r in C['lods']}
k = lambda n: '{:,}'.format(tris[n]).replace(',', ' ')


def sheet(name, title, cells, cols=2):
    pics = [(Image.open(os.path.join(src, f + '.png')).convert('RGB'), t) for f, t in cells]
    w, h = pics[0][0].size
    rows = (len(pics) + cols - 1) // cols
    img = Image.new('RGB', (cols * w + (cols + 1) * 12, 60 + rows * (h + 44) + 12), (32, 34, 36))
    d = ImageDraw.Draw(img)
    d.text((16, 12), title, font=H, fill=(235, 235, 235))
    for i, (p, t) in enumerate(pics):
        x, y = 12 + (i % cols) * (w + 12), 60 + (i // cols) * (h + 44)
        img.paste(p, (x, y))
        d.text((x + 4, y + h + 6), t, font=F, fill=(215, 215, 215))
    img.save(os.path.join(out, name + '.jpg'), quality=88)


sheet('01_hatches', 'Створки: из декомпилированного ODOL, анимации model.cfg', [
    ('open64_rear', 'раскрыты (1): боевой миномёт'), ('half_rear', 'в ходу (0,5): уже походная копия'),
    ('closed_rear', 'закрыты (0)'), ('open64_top', 'раскрыты, сверху')])
sheet('02_motion', 'Наведение: возвышение, опора ствола, круг, M240B', [
    ('open85_rear', '85°, круг +135°, M240B повёрнут и поднят'), ('open47_rear', '47°, круг −90°, M240B вправо'),
    ('open85_side', '85°, сбоку'), ('open47_side', '47°, сбоку')])
sheet('03_lods', 'Виды из ODOL (треугольников в LOD); цвета условные, в View Pilot колёс нет', [
    ('lod_open64', 'res 1 — ' + k('res 1')), ('lod_res2', 'res 2 — ' + k('res 2')),
    ('lod_res3', 'res 3 — ' + k('res 3')), ('lod_pilot', 'View Pilot — ' + k('View Pilot'))])
sheet('04_shadow_armour', 'Тень и броня', [
    ('lod_shadow', 'Shadow 10000 — ' + k('Shadow 10000')), ('lod_fire', 'Fire Geometry; красным — зоны миномёта, M240B и створки')])
print('SHEETS DONE')
