# Листы этапа 1 Hawkeye: было и стало, детали, орудие и расчёт с таблицей проверок, прочие LOD.
# python stage1_sheets.py <папка рендеров blender/stage1_render.py> <check.json от blender/stage1_check.py> <выход>   (Pillow)
import json, os, sys
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont

src, check, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
C = json.load(open(check, encoding='utf-8'))
BG, FG, ACC = (44, 48, 46), (235, 235, 235), (255, 205, 60)
FONT = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
W, GAP = 1800, 10


def tile(name, caption, w):
    shot = Image.open(os.path.join(src, name + '.png')).convert('RGBA')                # фон рендера прозрачный
    im = Image.alpha_composite(Image.new('RGBA', shot.size, BG + (255,)), shot).convert('RGB')
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, d.textlength(caption, font=FONT(22)) + 20, 34), fill=BG)
    d.text((10, 3), caption, font=FONT(22), fill=FG)
    return im


def sheet(name, title, rows, note=(), extra=None):
    """rows: [[(кадр, подпись), ...], ...]; extra: готовая картинка под кадрами."""
    built = [[tile(n, c, (W - GAP * (len(r) - 1)) // len(r)) for n, c in r] for r in rows]
    h = 56 + 30 * len(note) + sum(max(t.height for t in r) + GAP for r in built) + (extra.height + GAP if extra else 0)
    im = Image.new('RGB', (W, h), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 6), title, font=FONT(32), fill=ACC)
    y = 56
    for line in note:
        d.text((10, y), line, font=FONT(21), fill=FG)
        y += 30
    for r in built:
        x = 0
        for t in r:
            im.paste(t, (x, y))
            x += t.width + GAP
        y += max(t.height for t in r) + GAP
    if extra:
        im.paste(extra, (0, y))
    im.save(os.path.join(out, name), quality=90)
    print(name, im.size)


def table(rows, widths):
    im = Image.new('RGB', (W, 36 * len(rows) + 10), BG)
    d = ImageDraw.Draw(im)
    for k, row in enumerate(rows):
        x = 10
        for cell, w in zip(row, widths):
            d.text((x, 36 * k + 4), cell, font=FONT(22), fill=ACC if k == 0 else FG)
            x += w
        d.line((10, 36 * k + 38, W - 10, 36 * k + 38), fill=(90, 96, 93))
    return im


NOTE = ('Серое — RHS, жёлтое — новые детали, оранжевое — откидной верх опоры ствола.',
        'Краска новых деталей временная (этап 4). В игре не проверено.')

sheet('01_bylo_stalo.jpg', 'Этап 1. Корпус: слева RHS M1152, справа под Hawkeye',
      [[('old_' + n, c + ': было'), ('new_' + n, c + ': стало')] for n, c in
       (('q_rear', 'Сзади-слева'), ('q_front', 'Спереди-слева'), ('side', 'Сбоку'), ('top', 'Сверху'))], NOTE)

sheet('02_detali.jpg', 'Этап 1. Новые детали',
      [[('d_tail', 'Задняя балка: вилки сошников, петли площадки'), ('d_tail_l', 'Проушины подкосов на заднем торце')],
       [('d_under', 'Снизу-сзади'), ('d_bed', 'Кузов и скамьи сверху')],
       [('d_seat', 'Скамья-ящик с подушкой'), ('d_cab_in', 'Из кабины: задняя стенка цела')],
       [('d_rest', 'Опора ствола на крыше'), ('d_rest_front', 'Опора спереди')]], NOTE)

sweep = {int(a): r for a, r in C['sweep'].items()}
deg = lambda v: '%+d' % v if v else '0'
low = lambda a: ', '.join('%s…%s°' % (deg(r[0]), deg(r[1])) for r in sweep[a])
seat = C['seated']
T = table([
    ('Проверка', 'Итог'),
    ('Наводка, опора сложена, откат 0 и 0,2 м: азимут 0…±25°', 'свободно ' + ', '.join(sorted({low(a) for a in sweep if abs(a) <= 25}))),
    ('Наводка: ±30° / ±35° / ±40° и ±45°', ' / '.join([low(30), low(35), low(45)])),
    ('Поход: азимут 0°, возвышение %g°' % C['travel_elev'],
     'пересечений %d, между стволом и ложементом %.0f мм' % (C['travel_hits'], C['barrel_over_saddle'] * 1000)),
    ('Сидящие: пересечения с орудием', '%d и %d' % (seat['gunner_travel']['hits_gun'], seat['loader_travel']['hits_gun'])),
    ('Сидящие: пересечения с кузовом RHS', '%d и %d (ступни на рёбрах пола)' % (seat['gunner_travel']['hits_rhs'], seat['loader_travel']['hits_rhs'])),
    ('Сидящие: уход бедра в край подушки', 'до %.0f мм по кромке (подушка мягкая)' % (seat['gunner_travel']['sink_into_cushion'] * 1000)),
    ('Новые детали без опоры (res 0–3, пилот, пассажир)', 'всего %d' % sum(len(v) for v in C['floating'].values())),
], (820, 960))
sheet('03_orudie_i_raschet.jpg', 'Этап 1. Проверка корпуса орудием M119 (цапфы 1,90) и манекенами',
      [[('g_travel_side', 'Поход: ствол на опоре'), ('g_travel_q', 'Поход, сзади-слева')],
       [('g_travel_rest', 'Ствол в ложементе'), ('g_folded', 'Опора сложена: ствол проходит над ней')],
       [('m_seat_q', 'Расчёт на скамьях'), ('m_seat_rear', 'Расчёт, вид сзади')]],
      ('Орудие здесь — ствол и люлька M119 из RHS; тумба и своя поворотная часть появятся на этапе 2.',), T)

sheet('04_lody.jpg', 'Этап 1. Остальные уровни: слева было, справа стало',
      [[('lod_%s_old' % k, c + ': было'), ('lod_%s_new' % k, c + ': стало')] for k, c in
       (('res2', 'res 2'), ('res3', 'res 3'), ('pilot', 'Вид водителя'), ('cargo', 'Вид пассажира'), ('shadow', 'Тень'),
        ('geo', 'Geometry'), ('viewg', 'View Geometry'), ('fire', 'Fire Geometry'))]
      + [[('lod_physx_new', 'Geometry PhysX'), ('lod_res0_new', 'res 0')]],
      ('Балка в View Geometry кажется отдельной: бампера в этом уровне у донора нет. В Fire Geometry она сидит под бампером.',))
