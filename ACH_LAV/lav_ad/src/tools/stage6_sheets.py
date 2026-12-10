# Этап 6: листы из рендеров stage6_render.py.
# python stage6_sheets.py <папка рендеров> <куда>      (Pillow)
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
    """rows: [(подпись, [имена png])]; плитки строки делят ширину поровну."""
    blocks = []
    y = 70
    for label, names in rows:
        w = (WIDTH - GAP * (len(names) + 1)) // len(names)
        tiles = [tile(n, w) for n in names]
        h = max(t.size[1] for t in tiles)
        blocks.append((y, label, tiles))
        y += 34 + h + GAP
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


def tri(k):
    return ' — %d граней в LOD' % INFO[k] if k in INFO else ''


L = lambda v, n: ('lod_%s_res%d' % (v, n))
sheet('01_lods_1.jpg', 'Этап 6: видимые LOD\'ы res 1–3, Stinger (серые, без текстур; слева спереди / сзади справа)',
      [('res %d%s' % (n, tri(L('stinger', n))), [L('stinger', n) + '_a', L('stinger', n) + '_b']) for n in (1, 2, 3)])
sheet('02_lods_2.jpg', 'Этап 6: res 4–6 и набор с блоком НАР',
      [('res %d%s' % (n, tri(L('stinger', n))), [L('stinger', n) + '_a', L('stinger', n) + '_b']) for n in (4, 5, 6)] +
      [('НАР, res 1%s' % tri(L('hydra', 1)), [L('hydra', 1) + '_a', L('hydra', 1) + '_b']),
       ('НАР, res 3%s' % tri(L('hydra', 3)), [L('hydra', 3) + '_a', L('hydra', 3) + '_b'])])
sheet('03_whole.jpg', 'Этап 6: машина целиком, res 1 / res 4 / res 6',
      [('res 1, res 4, res 6', ['whole_res1_w', 'whole_res4_w', 'whole_res6_w'])])
sheet('04_shadows.jpg', 'Этап 6: теневые объёмы Shadow 10000 и 10010 (корпус серый, башня жёлтая)',
      [('Shadow 10000%s' % tri('sh_Shadow10000'), ['sh_Shadow10000_a', 'sh_Shadow10000_b']),
       ('Shadow 10010%s' % tri('sh_Shadow10010'), ['sh_Shadow10010_a', 'sh_Shadow10010_b']),
       ('целиком: 10000, 10010', ['shw_Shadow10000_w', 'shw_Shadow10010_w'])])
sheet('05_geometry.jpg', 'Этап 6: Geometry, Fire Geometry, Geometry PhysX, View Geometry (тела башни по цветам, корпус серый)',
      [(n.replace('Geometry', 'Geometry').strip() + tri('geo_' + n.replace(' ', '')), ['geo_%s_a' % n.replace(' ', ''), 'geo_%s_b' % n.replace(' ', '')])
       for n in ('Geometry', 'Fire Geometry', 'Geometry PhysX', 'View Geometry')])
sheet('06_memory.jpg', 'Этап 6: точки Memory и HitPoints',
      [('2 × 4 Stinger. Жёлтое — оси; красное — gunnerview, commanderview; зелёное — дульный срез, казённик, ось вспышки; бирюзовое — старт труб; оранжевое — дымовые; фиолетовое — HitPoints; синее — прокси экипажа', ['mem_stinger_a', 'mem_stinger_b']),
       ('Stinger + НАР', ['mem_hydra_a', 'mem_hydra_b'])])
sheet('07_pose.jpg', 'Этап 6: позы костей по точкам Memory собранной модели (знак rotationX подобран по росту дульного среза; в игре не проверено)',
      [(t, ['pose_%s_a' % k, 'pose_%s_b' % k]) for t, k in (
          ('покой', 'rest'), ('орудие +65°', 'elev65'), ('орудие −8°', 'elev-8'), ('башня 90°, люки открыты (90° и 108°)', 'az90_hatches'),
          ('после пуска: трубы 1, 2, 5, 6 скрыты; стволы повёрнуты на 36°; орудие +20°', 'fired'))])
