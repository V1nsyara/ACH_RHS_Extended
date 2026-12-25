# Листы этапа 6 Hawkeye. python stage6_sheets.py <s6> <выход> [check]   Берёт s6/r, s6/{model,kin,avenger}.json. Код 1 — есть провал.
import json, os, sys
from PIL import Image, ImageDraw
from sheet_lib import ACC, BG, W, Sheets, font, table

s6, out = sys.argv[1:3]
load = lambda n: json.load(open(os.path.join(s6, n + '.json'), encoding='utf-8'))
M, K, AV = load('model'), load('kin'), load('avenger')
move = max(v['max_mm'] for k, v in K.items() if k != 'cylinder')
checks = M['checks'] + [
    {'name': 'движение по ODOL', 'ok': move < 1.5, 'detail': '%d LOD, 129 положений: расхождение с расчётом не больше %.2f мм' % (len(K) - 1, move)},
    {'name': 'шток в цилиндре', 'ok': K['cylinder']['max_mm'] < 2, 'detail': 'от −5° до +72° шток уходит от оси корпуса не дальше %.2f мм' % K['cylinder']['max_mm']},
    {'name': 'Avenger не изменился', 'ok': AV['avenger_same'], 'detail': 'модель из общей сборки побайтно совпадает с моделью из нынешнего аддона'}]
bad = [c['name'] for c in checks if not c['ok']]
print('провалы:', ', '.join(bad) or 'нет')
if len(sys.argv) > 3:
    sys.exit(bool(bad))

S = Sheets(os.path.join(s6, 'r'), out, ('Модель прочитана обратно из ODOL после пробной сборки. Рендер Blender, в игре не проверено.',))
num = lambda v: f'{v:,}'.replace(',', ' ')
L = {x['lod']: x for x in M['lods']}
tris = lambda n: '%s, %s тыс. треуг.' % (n, ('%.1f' % (L[n]['tris'] / 1000)).replace('.', ','))
S.save('01_lod.jpg', 'Этап 6. Четыре LOD крупно', [S.row([('res_%d_%s' % (k, v), tris('res %d' % k)) for v in ('near', 'front')]) for k in range(4)]
       + [S.row([('res_1_travel_des', 'поход, пустыня, res 1'), ('res_3_travel_des', 'res 3')])])


def small(name, px):
    """рендер, уменьшенный до игрового размера: машина примерно px пикселей в длину, пиксели увеличены до ширины плитки."""
    im = S.render(name)
    k = px / 900
    s = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    z = max(1, 590 // s.width)
    tile = Image.new('RGB', (593, 396), BG)
    s = s.resize((s.width * z, s.height * z), Image.NEAREST)
    tile.paste(s, ((593 - s.width) // 2, max(0, (396 - s.height) // 2)))
    return tile


S.save('02_lod_izdali.jpg', 'Этап 6. Те же LOD издали', [
    S.row([(small('res_%d_near' % k, px), 'res %d, машина %d точек' % (k, px)) for k in g]) for px, g in ((400, (0, 1, 2)), (200, (1, 2, 3)), (90, (1, 2, 3)))],
    ('Размер в точках экрана, как в игре на разном расстоянии; мелкие картинки увеличены без сглаживания.',))
S.save('03_vidy_ekipazha.jpg', 'Этап 6. Что видит экипаж', [
    S.row([('gunner_fwd', 'наводчик, вперёд'), ('gunner_gun', 'наводчик, на орудие')]),
    S.row([('loader_fwd', 'заряжающий, вперёд'), ('loader_gun', 'заряжающий, на орудие')]),
    S.row([('optic_0_0', 'прицел, ствол +1°'), ('optic_0_10', 'прицел +10°, ствол +30°'), ('optic_30_5', 'азимут 30° влево')]),
    S.row([('gunner_seat', 'наводчик на скамье в походе'), ('driver_fwd_fire', 'водитель, вперёд')])],
    ('Глаза — по голове манекена. Наводчик и заряжающий видят LOD View Gunner, водитель и командир — View Pilot.',
     'Назад из кабины орудия не видно: задняя стенка кабины M1152 глухая.'))
trio = lambda lod, c: [S.row([('%s_%s_%s' % (lod, t, v), '%s, %s' % (c, n)) for t, n in (('travel', 'поход'), ('fire', 'бой'))]) for v in ('l',)]
S.save('04_ten_i_tela.jpg', 'Этап 6. Тень и тела столкновений',
       trio('res_1', 'видимая модель') + trio('Shadow_10000', 'тень') + trio('Geometry', 'Geometry') + trio('Geometry_PhysX', 'PhysX') + trio('Fire_Geometry', 'Fire Geometry'),
       ('Серое — кузов RHS, цветное — свои детали и орудие. PhysX: опоры только в сложенном виде, в бою машина на них физически не стоит.',))
S.save('05_dvizhenie.jpg', 'Этап 6. Возвышение, откат и цилиндры по model.cfg из ODOL',
       [S.row([('kin_-5_0', '−5°'), ('kin_+20_0', '+20°'), ('kin_+20_1', '+20°, откат 0,2 м')]), S.row([('kin_+45_0', '+45°'), ('kin_+72_0', '+72°'), ('kin_+72_1', '+72°, откат')])])


def points(view):
    im = S.render('points_' + view)
    d = ImageDraw.Draw(im)
    used = []
    for n, (x, y) in sorted(json.load(open(os.path.join(s6, 'r', 'points.json')))[view].items(), key=lambda q: -q[1][1]):
        px, py = x * im.width, (1 - y) * im.height
        w = d.textlength(n, font=font(22))
        tx, ty = min(px + 16, im.width - w - 8), min(max(40, py - 34), im.height - 34)
        while any(abs(ty - b) < 28 and tx < a + v and a < tx + w for a, b, v in used):
            ty += 28
        used.append((tx, ty, w))
        d.line((px, py, tx, ty + 15), fill=ACC, width=2)
        d.rectangle((tx - 4, ty, tx + w + 4, ty + 29), fill=BG)
        d.text((tx, ty), n, font=font(22), fill=ACC)
    return im


S.save('06_tochki.jpg', 'Этап 6. Точки Memory', [S.row([(points('left'), 'слева сзади')]), S.row([(points('top'), 'сверху')])],
       ('Возвышение 15°. usti hlavne — дуло, konec hlavne — казённик, gunnerview — прицел, ejector — выброс гильзы, pos_ — где садиться.',))
lods = [('LOD', 'Граней', 'Треугольников', 'У M1152 (RHS)', 'Точек', 'Прокси')] + [
    (x['lod'], num(x['faces']), num(x['tris']), num(x['rhs']) if x['rhs'] else '—', num(x['points']), num(x['proxies'])) for x in M['lods']]
rows = [('Проверка', 'Итог', 'Подробности')] + [(c['name'], 'да' if c['ok'] else 'НЕТ', c['detail']) for c in checks]
S.save('07_proverki.jpg', 'Этап 6. Проверки и размеры LOD', [table(rows, (470, 80, 1230)), table(lods, (400, 260, 280, 300, 260, 200), 'LOD')])
sys.exit(bool(bad))
