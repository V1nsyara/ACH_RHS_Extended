# Этап 5: листы из рендеров stage5_render.py и stage5_eyes.py.
# python stage5_sheets.py <папка рендеров> <куда>      (Pillow)
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
BG, PANEL, INK, MARK = (28, 31, 32), (52, 56, 57), (232, 232, 232), (240, 200, 80)
FONT = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 20)
HEAD = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 27)
WIDTH, GAP = 1800, 12


def load(name):
    im = Image.open(os.path.join(src, name + '.png')).convert('RGBA')
    back = Image.new('RGBA', im.size, PANEL + (255,))
    back.alpha_composite(im)
    return back.convert('RGB')


def sheet(out, title, notes, rows):
    """rows: [[(рендер, подпись), ...]] — ряд растягивается на всю ширину, высоты в ряду равны."""
    blocks = []
    for row in rows:
        ims = [load(n) for n, _ in row]
        ratio = sum(i.width / i.height for i in ims)
        h = int((WIDTH - GAP * (len(row) + 1)) / ratio)
        blocks.append((h, [(i.resize((int(i.width * h / i.height), h), Image.LANCZOS), t) for i, (_, t) in zip(ims, row)]))
    top = 52 + 28 * len(notes)
    page = Image.new('RGB', (WIDTH, top + sum(h + 34 + GAP for h, _ in blocks) + GAP), BG)
    d = ImageDraw.Draw(page)
    d.text((GAP, 8), title, font=HEAD, fill=INK)
    for i, n in enumerate(notes):
        d.text((GAP, 48 + 28 * i), n, font=FONT, fill=INK)
    y = top + GAP
    for h, cells in blocks:
        x = GAP
        for im, label in cells:
            d.text((x, y), label, font=FONT, fill=MARK)
            page.paste(im, (x, y + 30))
            x += im.width + GAP
        y += h + 34 + GAP
    page.save(os.path.join(dst, out + '.jpg'), quality=90)
    print(out, page.size)


sheet('01_seated', 'Этап 5: сидят (ACH_LAV_lav25_commanderin, кадр 0)',
      ['оранжевый — наводчик, синий — командир; подошвы на 3–10 мм над верхом пола корзины, макушка 2,02 — ниже палубы (2,05)'],
      [[('in_cut_gunner', 'разрез по наводчику, вид с левого борта'), ('in_cut_commander', 'разрез по командиру'),
        ('in_cut_front', 'разрез поперёк, вид спереди')],
       [('in_top', 'сверху (половины скрыты)'), ('in_q', 'сзади-слева'), ('in_qf', 'спереди-справа')]])

for who, title in (('g', 'наводчика'), ('c', 'командира')):
    sheet('0%d_eyes_%s' % (2 if who == 'g' else 3, 'gunner' if who == 'g' else 'commander'),
          'Этап 5: салон глазами %s — View Gunner, текстуры этапа 4' % title,
          ['Blender, свет условный; задние грани прозрачны, как в игре; своя голова скрыта. Дыр из глаз нет (по 20 000 лучей).'],
          [[('eye_%s_fwd' % who, 'вперёд'), ('eye_%s_left' % who, 'влево'), ('eye_%s_right' % who, 'вправо')],
           [('eye_%s_back' % who, 'назад'), ('eye_%s_up' % who, 'вверх'), ('eye_%s_down' % who, 'вниз')]])

sheet('04_viewcargo', 'Этап 5: что осталось в View Cargo (по lodTurnedIn=1200 сидящий видит именно его)',
      ['сверху View Cargo (в нём короб и перегородка от LAV-25), снизу тот же взгляд в View Gunner'],
      [[('vc_g_left', 'наводчик влево, View Cargo'), ('vc_g_right', 'наводчик вправо'), ('vc_c_left', 'командир влево'),
        ('vc_c_right', 'командир вправо')],
       [('vg_g_left', 'View Gunner'), ('vg_g_right', 'View Gunner'), ('vg_c_left', 'View Gunner'), ('vg_c_right', 'View Gunner')]])

sheet('05_hatches', 'Этап 5: высунулись с винтовкой (vehicle_turnout_2); прокси в люке: наводчик +18 см, командир +8 см (принято)',
      ['пределы поворота тела (влево +): наводчик −12…+110°, командир −16…+32°; чёрное — винтовка манекена'],
      [[('out_aim_qf', 'прицеливаются, лицом вперёд'), ('out_aim_qr', 'то же сзади'), ('out_idle_qf', 'оружие опущено')],
       [('out_top_gunner_168', 'сверху: наводчик −12°'), ('out_top_gunner_180', '0°'), ('out_top_gunner_290', '+110°')],
       [('out_top_commander_164', 'сверху: командир −16°'), ('out_top_commander_180', '0°'), ('out_top_commander_212', '+32°')],
       [('out_over_gunner', 'за пределом: наводчик −70° (пределы LAV-25 ±100°) — тело в правой пусковой'),
        ('out_over_commander', 'за пределом: командир +80° — тело в верхней пусковой')]])

sheet('06_raise', 'Этап 5: прокси в люке — подъём (принято: наводчик +18 см, командир +8 см)',
      ['командиру +8 см нужен: опущенная винтовка перестаёт проходить сквозь край крыши',
       'наводчику +8 см почти ничего не даёт: нога всё равно видна при повороте тела влево; убирает только +18 см',
       'сдвиг наводчика к центру отвергнут: на 3 см плечи при прицеливании входят в верхний блок на 3,4 см'],
      [[('raise_rifle_now', 'командир сейчас (пусковые скрыты)'), ('raise_rifle_up', 'командир +8 см')],
       [('raise_leg_now', 'нога наводчика, тело +48°, сейчас (до 6,6 см)'), ('raise_leg_up8', '+8 см (до 5,1 см)'), ('raise_leg_up18', '+18 см (не видна)')],
       [('raise_body_now', 'тот же наводчик сейчас'), ('raise_body_up8', '+8 см'), ('raise_body_up18', '+18 см')]])

sheet('07_sights', 'Этап 5: камеры прицелов (кадр 16:9, поле по fov; столбы — для ориентира)',
      ['наводчик: у стёкол блока оптики или перед прутком у люка (предлагается); командир: на верхушке мачты'],
      [[('sight_g_glass_wide_0', 'у стёкол, fov 0,25, орудие −8°'), ('sight_g_glass_wide_13', 'у стёкол, +5°'), ('sight_g_glass_low', 'у стёкол, fov 0,2, 0°')],
       [('sight_g_ahead_wide_0', 'перед прутком, fov 0,25, −8°'), ('sight_g_ahead_wide_13', 'перед прутком, +5°'), ('sight_g_ahead_low', 'перед прутком, fov 0,2, 0°')],
       [('sight_c_0', 'командир: вперёд, −8°'), ('sight_c_1', 'влево'), ('sight_c_2', 'назад')],
       [('sight_c_3', 'вправо'), ('sight_c_up', 'орудие 65°, взгляд 32° влево, 0°'), ('sight_c_down', 'орудие 65°, взгляд вправо, −10°')]])

sheet('08_death', 'Этап 5: две проблемы поз, которые геометрией не решаются',
      ['слева: смерть сидя (ACH_LAV_stryker_cargo01_kia) поднимает тело на уровень прокси — на 31 см выше крыши',
       'справа: второй кадр сидячей позы (стоя); если игра покажет его, экипаж будет торчать сквозь закрытые крышки'],
      [[('kia_qf', 'смерть сидя'), ('kia_side', 'вид с левого борта'), ('in1_qf', 'кадр 1 сидячей позы')]])
