# Этап 6: листы из рендеров stage6_render.py.  python stage6_sheets.py <папка рендеров> <куда>   (Pillow)
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
INFO = json.load(open(os.path.join(src, 'info.json')))
BG, PANEL, INK, MARK = (28, 31, 32), (52, 56, 57), (232, 232, 232), (240, 200, 80)
FONT = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 20)
HEAD = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 27)
WIDTH, GAP = 1800, 12


def tile(name, w):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, PANEL + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB').resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)


def sheet(file, title, rows):
    blocks, y = [], 70
    for label, names in rows:
        w = (WIDTH - GAP * 3) // 2
        tiles = [tile(n, w) for n in names]
        blocks.append((y, label, tiles))
        y += 34 + max(t.size[1] for t in tiles) + GAP
    img = Image.new('RGB', (WIDTH, y), BG)
    d = ImageDraw.Draw(img)
    d.text((GAP, 14), title, font=HEAD, fill=INK)
    for y0, label, tiles in blocks:
        d.text((GAP, y0), label, font=FONT, fill=MARK)
        x = GAP
        for t in tiles:
            img.paste(t, (x, y0 + 32))
            x += t.size[0] + GAP
    img.save(os.path.join(dst, file), quality=88)
    print(file, img.size)


def row(label, tag):
    n = INFO.get(tag)
    return (label + (' — %d граней в LOD' % n if n else ''), [tag + '_a', tag + '_b'])


sheet('01_lods.jpg', "Этап 6: видимые LOD'ы (серые, без текстур; слева спереди / справа сзади). View Gunner = res 1",
      [row('res %d' % n, 'lod_res%d' % n) for n in (1, 2, 3, 4)] + [row('View Pilot (башня без салона)', 'lod_ViewPilot')])
sheet('02_shadows.jpg', 'Этап 6: теневые объёмы (корпус серый, башня жёлтая)',
      [row('Shadow 10000', 'sh_Shadow10000'), row('Shadow 10010', 'sh_Shadow10010')])
sheet('03_geometry.jpg', 'Этап 6: тела коллизии (тела башни по цветам, корпус серый)',
      [row('Geometry (столкновения; масса — только корпус)', 'geo_Geometry'), row('Fire Geometry (пули и пробитие)', 'geo_FireGeometry'),
       row('Geometry PhysX', 'geo_GeometryPhysX'), row('View Geometry (обзор ИИ)', 'geo_ViewGeometry')])
sheet('04_memory.jpg', 'Этап 6: точки Memory и HitPoints',
      [('жёлтое — оси; красное — камера наводчика; зелёное — срез и казённик M3P; бирюзовое — старт ракет; синее — вход наводчика; '
        'лиловое и оранжевое — HitPoints', ['mem_a', 'mem_b']),
       ('то же с треугольниками прокси (наводчик, вспышка)', ['mem_px_a', 'mem_px_b'])])
sheet('05_pose.jpg', 'Этап 6: позы костей по точкам Memory (знак угла возвышения подобран по росту дульного среза)',
      [row(t, 'pose_' + k) for t, k in (('покой', 'rest'), ('орудие +70°', 'elev70'), ('орудие −10°', 'elev-10'),
                                        ('башня 90°, −10°', 'az90'), ('башня 180°, −10°', 'az180'),
                                        ('после четырёх пусков (трубы 1, 5, 2, 6 пустые), +20°', 'fired'))])
