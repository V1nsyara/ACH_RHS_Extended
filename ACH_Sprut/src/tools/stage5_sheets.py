# Этап 5: листы в src/renders/stage5.
# python stage5_sheets.py <папка рендеров stage5_render.py> <src/renders/stage5>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
J = os.path.join
GAP = 8
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', s)


def cell(name, label, width):
    im = Image.open(J(src, name + '.png')).convert('RGB')
    c = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    f = font(20)
    w = d.textlength(label, font=f)
    d.rectangle([0, 0, w + 16, 32], fill=(0, 0, 0))
    d.text((8, 4), label, font=f, fill=(255, 255, 255))
    return c


def grid(name, rows):
    width = max(sum(c.width for c in r) + GAP * (len(r) - 1) for r in rows)
    height = sum(max(c.height for c in r) for r in rows) + GAP * (len(rows) - 1)
    sheet = Image.new('RGB', (width, height), (22, 22, 22))
    y = 0
    for r in rows:
        x = 0
        for c in r:
            sheet.paste(c, (x, y))
            x += c.width + GAP
        y += max(c.height for c in r) + GAP
    sheet.save(J(out, name), quality=88)
    print(name, sheet.size)


def sheet(name, shots, width, per):
    cells = [cell(n, l, width) for n, l in shots]
    grid(name, [cells[i:i + per] for i in range(0, len(cells), per)])


sheet('01_top_hatches_open.jpg', [('top_out_mod000', 'все высунуты, панорама и модуль 0°'), ('top_out_mod090', 'модуль 90°'), ('top_out_mod180', 'модуль 180°'),
                                  ('top_out_mod235', 'модуль 235°'), ('top_out_mod270', 'модуль 270°')], 620, 3)
sheet('02_top_body_turn.jpg', [('top_rifle_turn-090', 'тело −90° (вправо)'), ('top_rifle_turn+000', 'тело 0°'), ('top_rifle_turn+090', 'тело +90° (влево)')], 620, 3)
sheet('03_cmd_sections.jpg', [('cut_cmd_out_mod000', 'командир в люке, панорама 0°'), ('cut_cmd_out_mod180', 'панорама 180°'),
                              ('cut_cmd_in_mod000', 'командир сидит, люк закрыт, 0°'), ('cut_cmd_in_mod180', 'сидит, 180°')], 760, 2)
sheet('04_gun_sections.jpg', [('cut_gun_out_mod000', 'наводчик в люке, модуль 0°'), ('cut_gun_out_mod235', 'модуль 235° (ящик у спины)'),
                              ('cut_gun_in_mod000', 'наводчик сидит, модуль 0°'), ('cut_gun_in_mod235', 'сидит, модуль 235°')], 760, 2)
sheet('05_driver.jpg', [('cut_drv_out_el-05', 'водитель в люке, орудие −5°'), ('cut_drv_out_el+16', 'орудие +16°'), ('cut_drv_in_el-05', 'водитель сидит, −5°'), ('cut_drv_in_el+16', 'сидит, +16°'),
                        ('driver_az+000', 'сверху, башня 0°, орудие −5°'), ('driver_az+040', 'башня +40°'), ('driver_az-040', 'башня −40°'),
                        ('close_driver_az130', 'башня 130°, орудие −5°'), ('close_driver_az135', 'башня 135°')], 620, 2)
sheet('06_inside.jpg', [('inside_mod000', 'срез палубы y 2,12, сидят, модуль 0°'), ('inside_mod090', 'модуль 90°'), ('inside_mod180', '180°'), ('inside_mod270', '270°')], 620, 2)
sheet('07_eyes_commander.jpg', [('eye_cmd_turn+000_look+180_mod000', 'глаза командира, взгляд назад, панорама 0°'), ('eye_cmd_turn+000_look-135_mod150', 'взгляд назад-вправо, панорама 150°'),
                                ('eye_cmd_turn+000_look+150_mod200', 'взгляд назад-влево, модуль 200°'), ('eye_cmd_turn-090_look+180_mod000', 'тело вправо на предел, взгляд назад'),
                                ('eye_cmd_turn-090_look+120_mod150', 'тело вправо на предел, взгляд назад-влево')], 620, 2)
sheet('08_gunner_vs_module.jpg', [('close_gun_barrel_head_top', 'ПКТ в голову: модуль 20°, −10° (поза с винтовкой)'), ('close_gun_barrel_head_side', 'то же сбоку'),
                                  ('close_gun_grips_head_top', 'рукоятки в голову: 200°, 0°'), ('close_gun_grips_head_side', 'то же сбоку'),
                                  ('close_gun_box_arms_top', 'ящик в руки: 245°, 0°'), ('close_gun_box_arms_side', 'то же сбоку'),
                                  ('close_gun_pkt_arm_top', 'ПКТ в предплечье: 5°, 0° (поза с оружием машины)'), ('close_gun_pkt_arm_side', 'то же сбоку')], 620, 2)
sheet('09_commander_antenna.jpg', [('close_cmd_antenna_turn-090', 'командир повёрнут на −90°: бедро у основания антенны'), ('close_cmd_antenna_turn-075', 'на −75°: чисто')], 620, 2)
