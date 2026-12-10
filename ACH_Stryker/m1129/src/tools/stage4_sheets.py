# Листы этапа 4 из рендеров blender/textures/stage4_render.py и текстур.
# python stage4_sheets.py <рендеры> <PNG слоёв> <check.json> <папка листов>     (нужен Pillow)
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

src, tex, check, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
C = json.load(open(check, encoding='utf-8'))
BG, TXT, SUB, GOOD = (18, 19, 22), (235, 236, 238), (185, 188, 195), (140, 220, 150)
font = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
CAMOS = (('wd', 'WD — зелёный (RHS Olive)'), ('d', 'D — песочный (RHS Tan)'), ('od', 'OD — грязный оливковый (RHS Olive Dirty)'))
GAP = 12


def load(name, width, path=None):
    i = Image.open(path or os.path.join(src, name + '.png')).convert('RGB')
    return i.resize((width, round(i.height * width / i.width)), Image.LANCZOS)


def label(img, text, x=12, y=8, colour=TXT):
    d = ImageDraw.Draw(img)
    w = d.textlength(text, font=font(20, True))
    d.rectangle((x - 6, y - 2, x + w + 8, y + 28), fill=BG)
    d.text((x, y), text, font=font(20, True), fill=colour)
    return img


def sheet(file, title, notes, rows):
    W = max(sum(i.width for i in r) + GAP * (len(r) + 1) for r in rows)
    top = 56 + 27 * len(notes) + 8
    H = top + sum(max(i.height for i in r) + GAP for r in rows)
    cv = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(cv)
    d.text((GAP, 6), title, font=font(30, True), fill=TXT)
    for k, (note, colour) in enumerate(notes):
        d.text((GAP, 52 + 27 * k), note, font=font(19), fill=colour)
    y = top
    for r in rows:
        x = GAP
        for i in r:
            cv.paste(i, (x, y))
            x += i.width + GAP
        y += max(i.height for i in r) + GAP
    cv.save(os.path.join(out, file), quality=91)
    print(file, cv.size)


NOTE = ('Рендер Blender с текстурами мода и RHS; не игра.', SUB)
col = C['colour_vs_rhs']['value']
rgb = lambda a: ', '.join('%d' % v for v in a)
colour_lines = [('%s: краска своих узлов %s против RHS %s' % (k.upper(), rgb(v['paint']['paa']), rgb(v['paint']['rhs'])), GOOD) for k, v in col.items()]
colour_lines.append(('Серые стойки %s против салона RHS %s (медианы открытой краски, замер по готовым PAA)' % (rgb(col['wd']['salon']['paa']), rgb(col['wd']['salon']['rhs'])), GOOD))

rows = []
for camo, name in CAMOS:
    a, b = load('pairf_' + camo, 1500), load('pairr_' + camo, 1500)
    label(a, 'M1129 — ' + name)
    label(a, 'M1126 RHS', 1220)
    label(b, 'M1129 сзади')
    label(b, 'M1126 RHS', 1220)
    rows.append([a, b])
sheet('01_compare.jpg', 'Этап 4 · три окраски рядом с RHS M1126', [NOTE] + colour_lines, rows)
sheet('02_vehicle.jpg', 'Этап 4 · M1129 спереди, сзади и с закрытыми створками', [NOTE],
      [[label(load('front_' + c, 900), n), label(load('rear_' + c, 900), 'створки раскрыты'), label(load('shut_' + c, 900), 'створки закрыты')] for c, n in CAMOS])
sheet('03_mortar.jpg', 'Этап 4 · миномёт, прицел, приводы',
      [NOTE, ('Ствол, раструб, казённик и прицел — тёмный металл (одинаковые во всех окрасках); лафет, люлька, круг и приводы — краска машины.', SUB)],
      [[label(load('mortar_wd', 900), 'WD'), label(load('mortar_d', 900), 'D'), label(load('mortar_od', 900), 'OD')],
       [label(load('mortar_b_wd', 900), 'с кормы'), label(load('sight_wd', 900), 'прицел и штурвалы'), label(load('screen_wd', 900), 'экран и стёкла — свои материалы')]])
sheet('04_bay.jpg', 'Этап 4 · отсек: боеукладка, мины, походная копия',
      [NOTE, ('Стойки и тубусы — серой краской салона RHS; 34 мины — осколочно-фугасные, одни и те же во всех окрасках.', SUB)],
      [[label(load('bay_wd', 900), 'отсек сверху'), label(load('rack_wd', 900), 'стойка в углу'), label(load('mine_wd', 900), 'маркировка мины')],
       [label(load('tubes_wd', 900), 'тубусы на борту'), label(load('stowed_wd', 900), 'под закрытыми створками'), label(load('bay_d', 900), 'тот же отсек, D')]])
sheet('05_roof.jpg', 'Этап 4 · изнанка створок, кронштейн M240B, дымовые блоки',
      [NOTE, ('M240B — модель и материалы RHS; кронштейн, короб, створки и дымы — краска машины.', SUB)],
      [[label(load('under_' + c, 900), 'изнанка створки, ' + c.upper()) for c, _ in CAMOS],
       [label(load('mg_' + c, 900), 'кронштейн, ' + c.upper()) for c, _ in CAMOS],
       [label(load('smoke_wd', 900), 'дымы'), label(load('smoke_d', 900), 'дымы, D'), label(load('mg_back_wd', 900), 'M240B со стороны отсека')]])


def square(path, width, channel=None):
    i = Image.open(path)
    if channel is not None:
        i = i.convert('RGBA').split()[channel]
    return i.convert('RGB').resize((width, width), Image.LANCZOS)


co = [label(square(os.path.join(tex, 'ach_m1129_%s_co.png' % c), 900), c.upper() + ' _co') for c, _ in CAMOS]
maps_ = [label(square(os.path.join(tex, 'ach_m1129_%s.png' % n), 672), t) for n, t in
         (('nohq', '_nohq (зелёный вниз)'), ('smdi', '_smdi'), ('as', '_as'))]
maps_.append(label(square(os.path.join(tex, 'ach_m1129_ti_ca.png'), 672, 3), '_ti_ca, нагрев от стрельбы (A)'))
heat = C['thermal']['value']['part: [G engine, A fire]']
sheet('06_atlas.jpg', 'Этап 4 · атлас своих узлов 4096²',
      [('Один атлас, %.0f пикс/м; мины, одинаковый крепёж и походная копия повторяют острова образцов, прочих наложений нет.' % json.load(open(os.path.join(tex, 'report.json')))['density'], SUB),
       ('Нагрев от стрельбы (A из 255): раструб %d, ствол %d, казённик %d, втулка люльки %d, круг %d, створка %d.' % tuple(
           heat[k][1] for k in ('recoil|muzzle_bell', 'recoil|barrel_tube', 'otochlaven|breech', 'otochlaven|cradle_sleeve', 'otocvez|disc', 'hatch_l|panel_l')), SUB)],
      [co, maps_])
