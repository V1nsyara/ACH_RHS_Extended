# Что видно изнутри: рендер с отсечением задних граней, как в игре. Фон ярко-розовый — это дыра в корпусе.
# blender -b --factory-startup -P inside_view.py -- <корпус.obj> <turret.obj|-> <выход> <метка> [flip]
# Камеры в координатах замеров. Нужен OBJ из lav_obj.js (обход граней как в MLOD).
import math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, turret as T
from scene import Scene

args = sys.argv[sys.argv.index('--') + 1:]
hull_obj, turret_obj, out, tag = args[:4]
flip = 'flip' in args[4:]

sc = Scene(out, cavity=True, outline=False)
s = sc.scene
sh = s.display.shading
sh.show_backface_culling = True
s.render.film_transparent = False
w = __import__('bpy').data.worlds.new('w')
w.color = (1.0, 0.0, 0.6)
s.world = w
rng = np.random.default_rng(11)
hull = rig.read_obj(hull_obj)
for n, (v, f) in hull.items():
    f2 = [fc[::-1] for fc in f] if flip else f
    sc.mesh(n, v, f2, (0.45, 0.50, 0.46) if n.endswith('hull') else (0.38, 0.40, 0.55), smooth=False)
if turret_obj != '-':
    for n, (v, f) in rig.posed(rig.read_obj(turret_obj)).items():
        sc.mesh(n, v, f, (0.80, 0.78, 0.65), smooth=False)

# глаз сидящего наводчика / командира и взгляд сверху в погон
EYES = {'g': (0.64, 1.88, -0.70), 'c': (-0.42, 1.88, -0.70)}
LOOK = {'fwd': (0, -0.35, 1), 'back': (0, -0.35, -1), 'left': (1, -0.4, 0), 'right': (-1, -0.4, 0), 'down': (0.05, -1, 0.1)}
for who, eye in EYES.items():
    for k, d in LOOK.items():
        if turret_obj != '-' and k == 'down':
            pass
        sc.shot('%s_%s_%s' % (tag, who, k), eye, tuple(e + a for e, a in zip(eye, d)), (700, 560), lens=14)
# сверху в вырез погона без башни
sc.shot('%s_hole_a' % tag, (1.3, 4.1, 0.9), (0.12, 1.5, -0.75), (900, 700), lens=45)
sc.shot('%s_hole_b' % tag, (-1.2, 4.1, -2.4), (0.12, 1.5, -0.75), (900, 700), lens=45)
print('done')
