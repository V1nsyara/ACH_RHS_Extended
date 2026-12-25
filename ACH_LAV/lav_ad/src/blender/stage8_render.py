# Этап 8: рендеры интерьера башни (выгрузки stage8_dump.js). Задние грани отсекаются, как в игре.
# blender -b --factory-startup -P stage8_render.py -- <выход> <метка> <layers.json> <views.json>
# layers.json: [{ "file": "x.json", "color": [r,g,b], "groups": ["имя", ...] | null, "skip": ["имя", ...], "dx": 0, "dy": 0, "dz": 0 }]  (смещение в координатах замеров)
# views.json: { "имя": { "pos": [x,y,z], "target": [x,y,z], "size": [w,h], "lens": 24, "ortho": null, "clip": [0.05, 200] } }
# Координаты — замеров (X влево, Y вверх, Z вперёд).
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scene import Scene

out, tag, layers_f, views_f = sys.argv[sys.argv.index('--') + 1:][:4]
layers = json.load(open(layers_f))
views = json.load(open(views_f))
sc = Scene(out, cavity=True, outline=False)
s = sc.scene
s.display.shading.show_backface_culling = True
s.render.film_transparent = False
import bpy
w = bpy.data.worlds.new('w')
w.color = (0.92, 0.45, 0.80)       # розовый фон — дыра в корпусе
s.world = w
PAL = [(0.62, 0.64, 0.60), (0.40, 0.55, 0.70), (0.75, 0.62, 0.35), (0.55, 0.70, 0.45), (0.70, 0.45, 0.50), (0.45, 0.65, 0.65), (0.78, 0.76, 0.70)]
for li, ly in enumerate(layers):
    d = json.load(open(ly['file']))
    v = np.array(d['v'], dtype=float)
    v += np.array([ly.get('dx', 0), ly.get('dy', 0), ly.get('dz', 0)])
    for gi, (g, faces) in enumerate(d['groups'].items()):
        if ly.get('groups') and g not in ly['groups']:
            continue
        if g in ly.get('skip', []):
            continue
        col = tuple(ly['color']) if ly.get('color') else PAL[(gi + li) % len(PAL)]
        sc.mesh('%d_%s' % (li, g), v, [f for f in faces if len(f) >= 3], col, smooth=False)
for name, vw in views.items():
    sc.shot('%s_%s' % (tag, name), tuple(vw['pos']), tuple(vw['target']), tuple(vw.get('size', (900, 700))), ortho=vw.get('ortho'), lens=vw.get('lens', 24), clip=tuple(vw['clip']) if vw.get('clip') else None)
print('done')
