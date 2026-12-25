# Этап 1: листы — подвески с номерами пилонов, бортовые номера, экипаж.
# python stage1_sheets.py <рабочая папка с OBJ от stage1_obj.js> <папка png донора> <blender.exe>
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

work, tex, blender = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, '..', 'renders', 'stage1')
os.makedirs(OUT, exist_ok=True)
points = json.load(open(os.path.join(here, '..', 'stage1_points.json'), encoding='utf-8'))
font = lambda s: ImageFont.truetype('arialbd.ttf', s)


def solid(name, rgb, text=None):
    im = Image.new('RGBA', (128, 196), rgb)
    if text:
        ImageDraw.Draw(im).text((64, 98), text, anchor='mm', font=font(170), fill=(200, 20, 20, 255))
    im.save(os.path.join(tex, name + '.png'))


# пробные цифры: «3» — первая, «7» — вторая, чтобы было видно порядок и зеркальность
solid('NUM1', (225, 225, 225, 255), '3')
solid('NUM2', (225, 225, 225, 255), '7')
solid('none', (90, 100, 110, 255))
solid('KH', (235, 235, 225, 255))
solid('FAB', (110, 130, 70, 255))
solid('AAM', (240, 180, 40, 255))
solid('PILOT', (225, 140, 40, 255))
solid('NAV', (40, 160, 225, 255))

o = lambda n: os.path.join(work, n + '.obj')
objs = [{'file': o(n), 'group': n} for n in ('ext', 'stores', 'cab_side', 'cab_top', 'cab_full', 'pilot', 'navigator')]
BOTTOM = {'cx': 0.0, 'cz': 0.5, 'ortho': 26.0, 'size': [1900, 1150]}
shots = [
    {'name': 'loadout_front34', 'pos': [17, -1.5, 25], 'target': [0, -1.3, 0.5], 'lens': 60, 'groups': ['ext', 'stores'], 'size': [1600, 900]},
    {'name': '_bottom', 'pos': [BOTTOM['cx'], -60, BOTTOM['cz']], 'target': [BOTTOM['cx'], 0, BOTTOM['cz']], 'ortho': BOTTOM['ortho'],
     'groups': ['ext', 'stores'], 'size': BOTTOM['size']},
    {'name': 'numbers_left', 'pos': [40, -0.6, 6.5], 'target': [0, -0.6, 6.5], 'ortho': 9, 'groups': ['ext', 'stores'], 'size': [1500, 700]},
    {'name': 'numbers_right', 'pos': [-40, -0.6, 6.5], 'target': [0, -0.6, 6.5], 'ortho': 9, 'groups': ['ext', 'stores'], 'size': [1500, 700]},
    {'name': 'crew_side', 'pos': [20, 0.3, 5.9], 'target': [0, 0.3, 5.9], 'ortho': 3.6, 'groups': ['cab_side', 'pilot'], 'size': [1400, 900]},
    {'name': 'crew_top', 'pos': [0, 20, 5.9], 'target': [0, 0, 5.9], 'ortho': 3.4, 'groups': ['cab_top', 'pilot', 'navigator'], 'size': [1400, 1000]},
    {'name': 'crew_front', 'pos': [0, 1.5, 9.6], 'target': [0, 0.25, 5.4], 'lens': 50, 'groups': ['cab_full', 'pilot', 'navigator'], 'size': [1400, 900]},
]
spec = os.path.join(work, 'stage1.json')
json.dump({'out': OUT, 'tex': tex, 'objs': objs, 'shots': shots}, open(spec, 'w', encoding='utf-8'))
subprocess.run([blender, '-b', '--factory-startup', '-P', os.path.join(here, '..', 'blender', 'render.py'), '--', spec],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def caption(name, text):
    im = Image.open(os.path.join(OUT, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (24, 26, 30, 255))
    bg.alpha_composite(im)
    ImageDraw.Draw(bg).text((14, 10), text, font=font(26), fill=(255, 255, 255, 255))
    return bg


# вид снизу: нос вправо, левый борт внизу
im = caption('_bottom', 'Вид снизу, нос вправо: пилоны 1–12 (номер = порядок в конфиге)')
d = ImageDraw.Draw(im)
W, H = BOTTOM['size']
k = W / BOTTOM['ortho']
for i, p in enumerate(points['pylons']):
    x, fz = p[0], -p[2]
    u = W / 2 + (fz - BOTTOM['cz']) * k
    v = H / 2 + (x - BOTTOM['cx']) * k
    d.ellipse([u - 20, v - 20, u + 20, v + 20], fill=(210, 30, 30, 255), outline=(255, 255, 255, 255), width=3)
    d.text((u, v), str(i + 1), anchor='mm', font=font(24), fill=(255, 255, 255, 255))
im.convert('RGB').save(os.path.join(OUT, 'pylons_bottom.png'))
os.remove(os.path.join(OUT, '_bottom.png'))

for name, text in (('loadout_front34', 'Пробные подвески: жёлтые — по размеру Р-73, белые — Х-38 RHS, зелёные — ФАБ-500 RHS'),
                   ('numbers_left', 'Левый борт, пробные цифры «37»'), ('numbers_right', 'Правый борт, пробные цифры «37»'),
                   ('crew_side', 'Пилот (левое кресло), левая стенка снята'), ('crew_top', 'Сверху: пилот (оранжевый) и штурман (синий)'),
                   ('crew_front', 'Спереди, без остекления')):
    caption(name, text).convert('RGB').save(os.path.join(OUT, name + '.png'))
print(sorted(os.listdir(OUT)))
