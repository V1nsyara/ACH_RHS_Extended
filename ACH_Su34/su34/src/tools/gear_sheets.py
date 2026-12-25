# Этап 5: шасси нашей модели рядом с образцом (слева наша, справа Broken Arrow).
# python gear_sheets.py <ours.obj> <su34.obj образца> <папка png наших текстур> <рабочая папка> <blender.exe> <имя набора> [tail|nose|pylon]
# pylon — виды подвесных узлов (этап 8, renders/stage8).
# tail — вместо шасси виды сопел (этап 6, renders/stage6); nose — виды носа (этап 7, renders/stage7).
# ours.obj — из gear_obj.js (стойки в положении стоянки). Образец — только картинка для сравнения, в мод не идёт.
# Совмещение по фюзеляжу (крыло, мотогондолы, стабилизаторы), а не по низу колёс, как в overlay.py этапа 0.
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ours, ba, tex, work, blender, tag = sys.argv[1:7]
TAIL = sys.argv[7:8] == ['tail']
NOSEPART = sys.argv[7:8] == ['nose']
PYLON = sys.argv[7:8] == ['pylon']
here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, '..', 'renders', 'stage8' if PYLON else 'stage7' if NOSEPART else 'stage6' if TAIL else 'stage5')
os.makedirs(OUT, exist_ok=True)
DY, DZ = -3.27, -0.86
GROUND = {'ours': -3.106, 'ba': -3.29}      # низ колёс на стоянке в координатах донора

# образец: старший LOD корпуса и выпущенное шасси, без разрушенных вариантов
lines, keep = [], False
for line in open(ba, encoding='utf-8'):
    if line.startswith('v '):
        x, y, z = map(float, line.split()[1:4])
        lines.append('v %f %f %f\n' % (x, y + DY, z + DZ))
    elif line.startswith(('vt ', 'vn ')):
        lines.append(line)
    elif line.startswith('o '):
        keep = '|01|SU_34|' in line or '|01|Open|' in line
    elif line.startswith('f ') and keep:
        lines.append(line)
ba_obj = os.path.join(work, 'ba_cut.obj')
open(ba_obj, 'w', encoding='utf-8').write(''.join(lines))

NOSE, MAIN = [0, -2.35, 4.7], [2.0, -2.55, -2.25]
VIEWS = {
    'nose_side': {'pos': [30, NOSE[1], NOSE[2]], 'target': NOSE, 'ortho': 3.4},
    'nose_front34': {'pos': [4.5, -2.4, 10.5], 'target': NOSE, 'lens': 70},
    'main_side': {'pos': [30, MAIN[1], MAIN[2]], 'target': MAIN, 'ortho': 3.8},
    'main_front34': {'pos': [8.5, -2.6, 4.0], 'target': MAIN, 'lens': 70},
}
if TAIL:
    VIEWS = {
        'rear': {'pos': [0, -1.0, -40], 'target': [0, -1.0, -8.0], 'ortho': 4.4},
        # разрез по оси левого сопла: камера слева, всё ближе x = 1,17 отрезано
        'section': {'pos': [30, -1.0, -7.7], 'target': [0, -1.0, -7.7], 'ortho': 3.0, 'clip': 30 - 1.17},
        'rear34': {'pos': [4.6, 0.3, -15.5], 'target': [0.9, -1.0, -7.9], 'lens': 70},
        'below34': {'pos': [3.6, -4.6, -13.5], 'target': [0.5, -1.1, -7.6], 'lens': 60},
    }
if NOSEPART:
    VIEWS = {
        'side': {'pos': [30, -0.45, 8.0], 'target': [0, -0.45, 8.0], 'ortho': 7.4},
        'top': {'pos': [0, 30, 8.0], 'target': [0, 0, 8.0], 'ortho': 7.4},
        'front': {'pos': [0, -0.4, 40], 'target': [0, -0.4, 8.0], 'ortho': 4.2},
        'front34': {'pos': [6.0, 0.7, 16.5], 'target': [0.1, -0.5, 8.6], 'lens': 70},
        'below34': {'pos': [4.6, -4.0, 14.5], 'target': [0.1, -0.7, 8.6], 'lens': 60},
    }
if PYLON:
    VIEWS = {
        'front': {'pos': [4.2, -0.8, 40], 'target': [4.2, -0.8, -3.0], 'ortho': 7.4},
        'bottom': {'pos': [3.7, -30, -3.0], 'target': [3.7, 0, -3.0], 'ortho': 9.0},
        'below34': {'pos': [10.0, -5.0, 6.0], 'target': [3.6, -1.0, -2.8], 'lens': 50},
    }
shots = [dict(s, name=f'_{g}_{v}', size=[900, 800], groups=[g]) for v, s in VIEWS.items() for g in ('ours', 'ba')]
spec = os.path.join(work, 'gear.json')
json.dump({'out': work, 'tex': tex, 'shots': shots, 'cavity': False,
           'objs': [{'file': ours, 'group': 'ours'}, {'file': ba_obj, 'group': 'ba'}]}, open(spec, 'w'))
subprocess.run([blender, '-b', '--factory-startup', '-P', os.path.join(here, '..', 'blender', 'render.py'), '--', spec],
               check=True, stdout=subprocess.DEVNULL)

font = ImageFont.truetype('arialbd.ttf', 26)
for v in VIEWS:
    sheet = Image.new('RGB', (1800, 800), (105, 112, 122))
    for i, (g, title) in enumerate((('ours', 'наша модель'), ('ba', 'образец Broken Arrow'))):
        im = Image.open(os.path.join(work, f'_{g}_{v}.png')).convert('RGBA')
        sheet.paste(im, (900 * i, 0), im)
        d = ImageDraw.Draw(sheet)
        d.text((900 * i + 14, 10), title, fill=(255, 255, 255), font=font)
        if 'ortho' in VIEWS[v] and not (TAIL or NOSEPART or PYLON):
            y = 400 - (GROUND[g] - VIEWS[v]['target'][1]) * 900 / VIEWS[v]['ortho']
            d.line([(900 * i + 20, y), (900 * i + 880, y)], fill=(235, 200, 80), width=2)
            d.text((900 * i + 24, y + 4), 'земля', fill=(235, 200, 80), font=font)
    ImageDraw.Draw(sheet).line([(900, 0), (900, 800)], fill=(40, 40, 40), width=3)
    sheet.save(os.path.join(OUT, f'{tag}_{v}.png'))
    print(os.path.join(OUT, f'{tag}_{v}.png'))
