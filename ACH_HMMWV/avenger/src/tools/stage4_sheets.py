# Листы этапа 4. python stage4_sheets.py <рендеры> <PNG своих текстур> <выход>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, tex, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
NOTE = 'Рендер Blender, не игра: карты _as и _smdi не учтены, свет один на всех.'


def sheet(name, title, rows, w=900, note=NOTE):
    """rows: [[(картинка или путь, подпись)]]."""
    cells = []
    for r in rows:
        line = []
        for im, cap in r:
            im = Image.open(os.path.join(src, im + '.png')).convert('RGB') if isinstance(im, str) else im
            line.append((im.resize((w, round(im.height * w / im.width)), Image.LANCZOS), cap))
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


NAMES = {'wdl': 'лес', 'des': 'пустыня'}
sheet('01_pair.jpg', 'Avenger рядом с RHS M1097A2',
      [[('%s_%s' % (v, s), '%s, %s: слева %s' % (c, NAMES[s], l)) for s in NAMES]
       for v, c, l in (('pairf', 'спереди', 'Avenger'), ('pairr', 'сзади', 'Avenger'))], w=900)
for n, s in (('02_wdl.jpg', 'wdl'), ('03_des.jpg', 'des')):
    sheet(n, 'Avenger, окраска: %s' % NAMES[s],
          [[('front_' + s, 'спереди слева'), ('rear_' + s, 'сзади справа')],
           [('left_' + s, 'слева'), ('raised_' + s, 'возвышение 35°')]])
sheet('04_close.jpg', 'Крупно: башня',
      [[('c_%s_%s' % (v, s), '%s, %s' % (c, NAMES[s])) for s in NAMES]
       for v, c in (('weapons', 'вооружение и трафареты'), ('pod', 'пусковая и оптика'), ('cab', 'кабина наводчика'), ('rear', 'корма'))],
      w=800)
sheet('05_hull_inside.jpg', 'Свои детали корпуса и изнанка',
      [[('c_%s_%s' % (v, s), '%s, %s' % (c, NAMES[s])) for s in NAMES]
       for v, c in (('roof', 'крыша кабины'), ('wall', 'задняя стенка снаружи'))]
      + [[('in_%s_%s' % (v, s), '%s, %s' % (c, NAMES[s])) for s in NAMES]
         for v, c in (('driver', 'кабина машины: стенка и стойки изнутри'), ('gunner_f', 'кабина наводчика вперёд'),
                      ('gunner_b', 'кабина наводчика назад'))], w=700)


def atlas(name, mode='RGB'):
    return Image.open(os.path.join(tex, name + '.png')).convert(mode).resize((1400, 1400), Image.LANCZOS)


wire = atlas('ach_hmmwv_av_des_co', 'RGBA')
wire.alpha_composite(Image.open(os.path.join(tex, 'uv.png')).resize((1400, 1400), Image.LANCZOS))
sheet('06_atlas.jpg', 'Атлас 4096: окраски, нормали, развёртка',
      [[(atlas('ach_hmmwv_av_wdl_co'), 'wdl_co'), (atlas('ach_hmmwv_av_des_co'), 'des_co')],
       [(atlas('ach_hmmwv_av_nohq'), 'nohq'), (wire.convert('RGB'), 'развёртка: розовое — башня, голубое — корпус')]],
      w=1100, note='')
