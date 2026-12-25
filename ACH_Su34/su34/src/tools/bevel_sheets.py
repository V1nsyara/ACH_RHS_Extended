# /// script
# dependencies = ["pillow"]
# ///
# Этап 9: крупные планы деталей до и после фаски, с нормалями модели (как затенит игра) -> renders/stage9/.
#   uv run --no-project bevel_sheets.py <было.obj> <стало.obj> <папка png текстур> <рабочая папка> <blender.exe>
# OBJ — из gear_obj.js.
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

old, new, tex, work, blender = sys.argv[1:6]
here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, '..', 'renders', 'stage9')
os.makedirs(OUT, exist_ok=True)
VIEWS = {
    'main_gear': ([4.6, -2.3, 4.4], [1.95, -2.35, -2.1], 70),
    'nose_gear': ([2.3, -2.2, 7.6], [0.0, -2.15, 4.9], 60),
    'pylon': ([5.8, -1.9, -0.9], [4.6, -0.75, -2.9], 60),
    'wingtip': ([8.6, -1.4, -1.6], [7.05, -0.6, -4.2], 60),
}
shots = [{'name': f'{g}_{v}', 'pos': p, 'target': t, 'lens': l, 'size': [900, 800], 'groups': [g]}
         for v, (p, t, l) in VIEWS.items() for g in ('old', 'new')]
spec = os.path.join(work, 'bevel.json')
json.dump({'out': work, 'tex': tex, 'shots': shots, 'cavity': False,
           'objs': [{'file': old, 'group': 'old'}, {'file': new, 'group': 'new'}]}, open(spec, 'w'))
subprocess.run([blender, '-b', '--factory-startup', '-P', os.path.join(here, '..', 'blender', 'render.py'), '--', spec],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
font = ImageFont.truetype('arialbd.ttf', 26)
for v in VIEWS:
    sheet = Image.new('RGB', (1800, 800), (105, 112, 122))
    for i, (g, title) in enumerate((('old', 'было'), ('new', 'с фаской'))):
        im = Image.open(os.path.join(work, f'{g}_{v}.png')).convert('RGBA')
        sheet.paste(im, (900 * i, 0), im)
        ImageDraw.Draw(sheet).text((900 * i + 14, 10), title, fill=(255, 255, 255), font=font)
    ImageDraw.Draw(sheet).line([(900, 0), (900, 800)], fill=(40, 40, 40), width=3)
    sheet.save(os.path.join(OUT, v + '.png'))
    print(v)
