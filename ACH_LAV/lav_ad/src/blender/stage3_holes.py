# Этап 3: дыры корпуса после выреза и то, что видно в вырез поверх собранной башни.
# blender -b --factory-startup -P stage3_holes.py -- <turret.obj> <корпус.obj> <выход.json>
import json, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, turret as T

turret_obj, hull_obj, out = sys.argv[sys.argv.index('--') + 1:][:3]


def tree(objs):
    V, F, base = [], [], 0
    for v, f in objs.values():
        V.extend(Vector(p) for p in v)
        F += [(base + a[0], base + a[i], base + a[i + 1]) for a in f for i in range(1, len(a) - 1)]
        base += len(v)
    return BVHTree.FromPolygons(V, F)


hull = tree(rig.read_obj(hull_obj))
turret = tree(rig.posed(rig.read_obj(turret_obj)))
R = {}
down = Vector((0, -1, 0))
# 1. палуба вне круга: луч сверху должен остановиться не ниже 1,9; внутри круга (без башни) — уйти в отделение
bad, inside_open, n_out, n_in = [], 0, 0, 0
for x in np.arange(-0.84, 0.845, 0.02):
    for z in np.arange(-2.40, 0.60, 0.02):
        r = np.hypot(x - T.AXIS[0], z - T.AXIS[1])
        hit = hull.ray_cast(Vector((x, 2.9, z)), down)[0]
        if r > 0.900:
            n_out += 1
            if hit is None or hit.y < 1.9:
                bad.append((round(float(x), 2), round(float(z), 2), None if hit is None else round(hit.y, 3)))
        elif r < 0.875:
            n_in += 1
            inside_open += hit is not None and hit.y < 1.2
R['палуба вне круга'] = {'лучей': n_out, 'провалов': len(bad), 'где': bad[:20]}
R['внутри круга без башни доходят до пола отделения'] = '%d из %d' % (inside_open, n_in)
# 2. с башней (люки закрыты): куда сверху видно ниже палубы
deep = []
for x in np.arange(-0.83, 1.08, 0.01):
    for z in np.arange(-1.72, 0.20, 0.01):
        if np.hypot(x - T.AXIS[0], z - T.AXIS[1]) > 0.945:
            continue
        a = turret.ray_cast(Vector((x, 4.6, z)), down)[0]
        b = hull.ray_cast(Vector((x, 4.6, z)), down)[0]
        y = max(-9.0 if a is None else a.y, -9.0 if b is None else b.y)
        if y < 2.0:
            deep.append((float(x), float(z), float(y)))
if deep:
    d = np.array(deep)
    R['сквозь башню сверху ниже палубы'] = {'площадь_см2': int(len(d)), 'x': [round(float(d[:, 0].min()), 2), round(float(d[:, 0].max()), 2)],
                                           'z': [round(float(d[:, 1].min()), 2), round(float(d[:, 1].max()), 2)],
                                           'самое_глубокое_y': round(float(d[:, 2].min()), 2)}
else:
    R['сквозь башню сверху ниже палубы'] = {'площадь_см2': 0}
print(json.dumps(R, ensure_ascii=False, indent=1))
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
