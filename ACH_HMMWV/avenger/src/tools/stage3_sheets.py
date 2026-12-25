# Листы этапа 3. python stage3_sheets.py <папка рендеров> <выход>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)


def sheet(name, title, rows, w=640, note=''):
    cells = []
    for r in rows:
        line = []
        for n, cap in r:
            im = Image.open(os.path.join(src, n + '.png')).convert('RGBA')
            bg = Image.new('RGBA', im.size, BG + (255,))
            bg.alpha_composite(im)
            line.append((bg.convert('RGB').resize((w, round(im.height * w / im.width)), Image.LANCZOS), cap))
        cells.append(line)
    S = Image.new('RGB', (max(len(r) for r in cells) * w, 84 + sum(max(i.height for i, _ in r) + 34 for r in cells)), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 8), title, font=font(26), fill=FG)
    d.text((16, 48), note, font=font(18), fill=(190, 195, 192))
    y = 84
    for r in cells:
        for k, (im, cap) in enumerate(r):
            S.paste(im, (k * w, y + 34))
            d.text((k * w + 14, y + 4), cap, font=font(20), fill=ACC)
        y += max(i.height for i, _ in r) + 34
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


note = 'Зелёное — неподвижная часть, синее — качающаяся, рыжее — ракеты и крышки труб (свои кости). Красок нет: это этап 4.'
sheet('01_vehicle.jpg', 'Avenger, этап 3: машина с деталями', [[('v_front', 'спереди слева'), ('v_rear', 'сзади справа')],
                                                             [('v_rearl', 'сзади слева'), ('v_up', 'возвышение 35°')]], w=900, note=note)
sheet('02_turret.jpg', 'Avenger, этап 3: башня рядом с образцом', [[('own_' + v, 'своя башня'), ('ba_' + v, 'образец Broken Arrow')]
                                                               for v in ('qfl', 'qfr', 'qbl', 'qbr')], w=900, note=note)
sheet('03_cab.jpg', 'Avenger, этап 3: кабина и кормовой блок', [[('d_canopy', 'остекление'), ('d_door', 'дверь наводчика'), ('d_nose', 'нос')],
                                                            [('d_top', 'крыша'), ('d_rear', 'кормовой блок'), ('d_rearside', 'сбоку от блока')]],
      note=note)
sheet('04_weapons.jpg', 'Avenger, этап 3: вооружение', [[('d_ammo', 'короб и рукав'), ('d_mg', '12,7-мм M3P'), ('d_optics', 'тепловизор и дальномер')],
                                                     [('d_podf', 'пусковая, заряжена'), ('d_pode', 'после пуска'), ('d_podr', 'корма пусковой')]],
      note=note)
sheet('05_hull.jpg', 'Avenger, этап 3: свои детали корпуса', [[('h_wall', 'задняя стенка кабины'), ('h_box', 'кормовой ящик'), ('h_roof', 'крыша')]],
      note='Жёлтое — свои детали корпуса. Крепёж и фурнитура только в ближнем LOD.')
