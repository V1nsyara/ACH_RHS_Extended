# Этап 4: листы в src/renders/stage4.
# python stage4_sheets.py <рабочая папка stage4_run.sh> <src/renders/stage4>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

work, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
J = os.path.join
BACK, GAP = (62, 64, 58), 8
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', s)


def cell(name, label, width):
    im = Image.open(J(work, 'render', name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, BACK + (255,))
    bg.alpha_composite(im)
    c = bg.convert('RGB').resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    tag(c, label)
    return c


def tag(img, label, size=22):
    d = ImageDraw.Draw(img)
    f = font(size)
    w = d.textlength(label, font=f)
    d.rectangle([0, 0, w + 18, size + 12], fill=(0, 0, 0))
    d.text((9, 4), label, font=f, fill=(255, 255, 255))


def grid(name, rows):
    """rows — списки картинок; строки по высоте самой высокой."""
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
    sheet.save(J(out, name), quality=90)
    print(name, sheet.size)


def pairs(name, shots, width=900, per=2):
    cells = [cell(n, l, width) for n, l in shots]
    grid(name, [cells[i:i + per] for i in range(0, len(cells), per)])


pairs('01_views.jpg', [('fl_arm', 'спереди слева'), ('rr_arm', 'сзади справа'), ('fr_arm', 'спереди справа'), ('rl_arm', 'сзади слева')])
pairs('02_no_armour.jpg', [('fl_bare', 'без брони, спереди'), ('rr_bare', 'без брони, сзади')])
grid('03_side.jpg', [[cell('side_arm', 'борт с бронёй', 1700)], [cell('side_bare', 'борт без брони', 1700)]])
pairs('04_turret.jpg', [('turret_rr_arm', 'башня сзади справа'), ('turret_rl_arm', 'сзади слева'), ('turret_fr_arm', 'спереди справа'),
                        ('turret_fl_arm', 'спереди слева'), ('turret_rr_bare', 'сзади справа без брони'), ('turret_rl_bare', 'сзади слева без брони')])
pairs('05_modules.jpg', [('module_bare', 'модуль сзади'), ('module_f_bare', 'модуль спереди'), ('pano_bare', 'панорама спереди'), ('pano_r_bare', 'панорама сзади')])
pairs('06_gun_mortars.jpg', [('muzzle_bare', 'датчик на дуле'), ('mask_bare', 'блок на маске'), ('mortars_bare', 'мортирки без брони'), ('mortars_arm', 'мортирки с бронёй')])
pairs('07_armour.jpg', [('side_close_arm', 'экраны борта'), ('rear_side_arm', 'экраны у кормы'), ('nose_arm', 'нос'), ('glacis_arm', 'накладной лист'),
                        ('armour_rear_arm', 'броня башни'), ('nose_clean', 'нос донора без брони (для сравнения)')])
rows = []
for key, title in (('sh_rear', 'корма'), ('sh_rr', 'сзади справа'), ('sh_box', 'грань у ящика'), ('sh_left', 'сзади слева')):
    rows.append([cell(key + '_old', title + ': краска RHS', 620), cell(key + '_clean', 'тени убраны', 620), cell(key + '_bare', 'с новыми узлами', 620)])
grid('08_turret_shadows.jpg', rows)


def flat(path, label, size, boost=1.0, channel=None, box=None):
    im = Image.open(path)
    if channel is not None:
        im = im.convert('RGBA').getchannel(channel).convert('RGB')
    else:
        im = im.convert('RGB')
    if box:
        im = im.crop(box)
    a = np.clip(np.asarray(im, np.float32) * boost, 0, 255).astype(np.uint8)
    c = Image.fromarray(a).resize((size, round(size * a.shape[0] / a.shape[1])), Image.LANCZOS)
    tag(c, label, 20)
    return c


t = J(work, 'tex')
grid('09_atlas.jpg', [[flat(J(t, 'ach_sprut_co.png'), 'ach_sprut_co (ярче в 2,5 раза)', 1000, 2.5), flat(J(t, 'ach_sprut_nohq.png'), '_nohq', 1000)],
                      [flat(J(t, 'ach_sprut_as.png'), '_as', 495), flat(J(t, 'ach_sprut_smdi.png'), '_smdi', 495),
                       flat(J(t, 'ach_sprut_ti_ca.png'), '_ti_ca: нагрев ствола (альфа)', 495, channel='A'), flat(J(t, 'shade.png'), 'затенение в краске', 495)]])
grid('10_turret_co.jpg', [[flat(J(work, 'rhs', 'sprut_turret_co.png'), 'sprut_turret_co RHS (ярче в 3 раза)', 900, 3.0),
                           flat(J(t, 'sprut_turret_clean.png'), 'ach_sprut_turret_co', 900, 3.0)],
                          [flat(J(work, 'rhs', 'sprut_turret_co.png'), 'кормовая стенка: было', 440, 3.0, box=(0, 1400, 230, 1930)),
                           flat(J(t, 'sprut_turret_clean.png'), 'стало', 440, 3.0, box=(0, 1400, 230, 1930)),
                           flat(J(work, 'rhs', 'sprut_turret_co.png'), 'ящик и лючок: было', 440, 3.0, box=(470, 30, 660, 370)),
                           flat(J(t, 'sprut_turret_clean.png'), 'стало', 440, 3.0, box=(470, 30, 660, 370))]])
