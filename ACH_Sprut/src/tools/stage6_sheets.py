# Этап 6: листы из серых рендеров stage6_render.py (JPEG, подписи с числами граней).
# python -I stage6_sheets.py <папка рендеров> <папка листов> <report.json (stage6_build.js)> <выгрузка stage6_dump.js модели этапа 1>
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

R, OUT, REP, BASE = sys.argv[1:5]
rep = json.load(open(REP, encoding='utf-8'))
base = {k: v['faces'] for k, v in json.load(open(BASE, encoding='utf-8'))['lods'].items()} if os.path.exists(BASE) else {}   # выгрузка stage6_dump.js модели этапа 1
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 26)
SMALL = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
BG = (74, 76, 70)


def tile(name, label, w=820):
    im = Image.open(os.path.join(R, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    im = bg.convert('RGB')
    h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    tw = d.textlength(label, font=FONT)
    d.rectangle([0, 0, tw + 20, 40], fill=(10, 10, 10))
    d.text((10, 6), label, fill=(255, 255, 255), font=FONT)
    return im


def sheet(file, rows, cols, w=820, gap=6):
    tiles = [[tile(n, l, w) for n, l in row] for row in rows]
    h = max(t.height for row in tiles for t in row)
    W = cols * w + (cols - 1) * gap
    H = len(tiles) * h + (len(tiles) - 1) * gap
    im = Image.new('RGB', (W, H), (20, 20, 20))
    for r, row in enumerate(tiles):
        for c, t in enumerate(row):
            im.paste(t, (c * (w + gap), r * (h + gap)))
    im.save(os.path.join(OUT, file), quality=88)
    print(file, im.size)


def n(lod):
    return rep['lods'][lod]['faces']


def donor(lod):
    return base.get(lod)


def lbl(prefix, lod):
    s = '%s: %d граней' % (prefix, n(lod))
    if donor(lod):
        s += ' (донор + этап 1: %d)' % donor(lod)
    return s


sheet('01_lods_whole.jpg', [[('lod_res%s_a' % k, lbl('res ' + k, 'res ' + k)), ('lod_res%s_b' % k, 'res ' + k + ', сзади справа')] for k in ('1', '2', '4', '8')], 2)
sheet('02_lods_turret.jpg', [[('zoom_res%s_a' % k, 'res ' + k + ', башня сзади справа'), ('zoom_res%s_b' % k, 'res ' + k + ', башня спереди слева')] for k in ('1', '2', '4', '8')], 2)
sheet('03_shadows.jpg', [[('sh_Shadow10000_a', lbl('Shadow 10000', 'Shadow 10000')), ('sh_Shadow10000_b', 'Shadow 10000, сзади справа')],
                         [('shz_Shadow10000_a', 'Shadow 10000, башня'), ('shz_Shadow10000_b', 'Shadow 10000, башня спереди слева')],
                         [('sh_Shadow10010_a', lbl('Shadow 10010', 'Shadow 10010')), ('sh_Shadow10010_b', 'Shadow 10010, сзади справа')],
                         [('shz_Shadow10010_a', 'Shadow 10010, башня'), ('shz_Shadow10010_b', 'Shadow 10010, башня спереди слева')]], 2)
sheet('04_geometry.jpg', [[('geo_Geometry_a', lbl('Geometry', 'Geometry')), ('geo_Geometry_b', 'Geometry, сзади справа')],
                          [('geoz_Geometry_a', 'Geometry, башня сзади'), ('geot_Geometry_t', 'Geometry, сверху')],
                          [('geo_GeometryPhysX_a', lbl('Geometry PhysX', 'Geometry PhysX')), ('geot_GeometryPhysX_t', 'Geometry PhysX, сверху')]], 2)
sheet('05_fire_geometry.jpg', [[('geo_FireGeometry_a', lbl('Fire Geometry', 'Fire Geometry')), ('geo_FireGeometry_b', 'Fire Geometry, сзади справа')],
                               [('geoz_FireGeometry_a', 'Fire Geometry, башня сзади'), ('geoz_FireGeometry_b', 'Fire Geometry, башня спереди слева')],
                               [('geot_FireGeometry_t', 'Fire Geometry, сверху'), ('geot_Geometry_t', 'Geometry, сверху (для сравнения)')]], 2)
sheet('06_memory_hitpoints.jpg', [[('pts_a', 'Memory и HitPoints, сзади справа'), ('pts_b', 'спереди слева')], [('pts_c', 'сверху'), ('zoom_res1_a', 'res 1 для сравнения')]], 2)
sheet('07_close_antenna_mast.jpg', [[('close_res1_ant', 'корень правой антенны (штырь RHS вырезан), res 1'), ('close_res1_antl', 'левая антенна RHS для сравнения, res 1')],
                                    [('close_res1_mast', 'тумба панорамы, res 1'), ('close_res4_ant', 'корень правой антенны, res 4')]], 2)
