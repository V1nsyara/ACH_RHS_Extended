# Этап 0: наложение донора (красный) и образца (синий), сбоку, сверху и спереди.
# python overlay.py prep <donor.obj> <ba.obj> <рабочая папка> <blender.exe>
# Образец сдвинут в координаты донора по колёсам (DZ, DY).
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

donor, ba, work, blender = sys.argv[1:5]
OUT = os.path.join(os.path.dirname(__file__), '..', 'renders', 'stage0')
DY, DZ = -3.50, -0.86
here = os.path.dirname(os.path.abspath(__file__))

# образец: только старший LOD корпуса и выпущенное шасси
lines, keep, name = [], False, ''
for line in open(ba, encoding='utf-8'):
    if line.startswith('v '):
        x, y, z = map(float, line.split()[1:4])
        lines.append('v %f %f %f\n' % (x, y + DY, z + DZ))
    elif line.startswith('o '):
        keep = '|01|SU_34|' in line or '|01|Open|' in line
    elif line.startswith('f ') and keep:
        lines.append('f ' + ' '.join(t.split('/')[0] + '/1' for t in line.split()[1:]) + '\n')
ba_obj = os.path.join(work, 'ba_cut.obj')
open(ba_obj, 'w', encoding='utf-8').write('vt 0 0\n' + ''.join(lines))

views = {'side': ([60, -0.5, 0.6], [0, -0.5, 0.6], 26, [1800, 620]),
         'top': ([0, 60, 0.6], [0, 0, 0.6], 27, [1800, 1000]),
         'front': ([0, -0.5, 60], [0, -0.5, 0], 16, [1500, 760])}
shots = [{'name': f'_{g}_{v}', 'pos': p, 'target': t, 'ortho': o, 'size': s, 'groups': [g]}
         for v, (p, t, o, s) in views.items() for g in ('donor', 'ba')]
spec = os.path.join(work, 'overlay.json')
json.dump({'out': work, 'tex': '', 'shots': shots,
           'objs': [{'file': donor, 'group': 'donor'}, {'file': ba_obj, 'group': 'ba'}]}, open(spec, 'w'))
subprocess.run([blender, '-b', '--factory-startup', '-P', os.path.join(here, '..', 'blender', 'render.py'), '--', spec],
               check=True, stdout=subprocess.DEVNULL)


def tint(path, rgb):
    im = Image.open(path).convert('RGBA')
    lum, a = im.convert('L'), im.getchannel('A')
    col = Image.merge('RGB', [lum.point(lambda v, c=c: int(c * (0.35 + v / 255))) if c else lum.point(lambda v: 0) for c in rgb])
    base = Image.new('RGB', im.size, (0, 0, 0))
    base.paste(col, mask=a)
    return base


font = ImageFont.truetype('arial.ttf', 24)
for v in views:
    d = tint(os.path.join(work, f'_donor_{v}.png'), (230, 40, 40))
    b = tint(os.path.join(work, f'_ba_{v}.png'), (40, 110, 255))
    from PIL import ImageChops
    im = ImageChops.add(d, b)
    ImageDraw.Draw(im).text((12, 10), 'красный: донор Arma 2; синий: образец BA; лиловый: совпадают', fill=(255, 255, 255), font=font)
    im.save(os.path.join(OUT, f'overlay_{v}.png'))
