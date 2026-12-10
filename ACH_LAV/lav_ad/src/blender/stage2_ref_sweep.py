# Этап 2: пределы возвышения по габаритам ОБРАЗЦА на нашем корпусе (по этому расчёту выбраны -8..+65 и сдвиг пусковых).
# blender -b --factory-startup -P stage2_ref_sweep.py -- <папка ba> <hull res1.obj>
# Для каждого пускового блока и сдвига вперёд: до какого угла нет пересечений с корпусом ни на одном азимуте.
import math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_ba as ref
import rig

ba, hull = sys.argv[sys.argv.index('--') + 1:][:2]
AXIS = np.array((0.126, 0.0, -0.758))
EL = (0.173, 2.473, -1.024)


def tris(f):
    return [(a[0], a[i], a[i + 1]) for a in f for i in range(1, len(a) - 1)]


H = []
for n, (v, f) in rig.read_obj(hull).items():
    g = n.split('|')[1]
    for t in tris(f):
        p = v[list(t)]
        if p[:, 1].max() < 1.75:
            continue
        if g == 'hull' and np.hypot(p[:, 0] - AXIS[0], p[:, 2] - AXIS[2]).max() < 1.0 and p[:, 1].max() < 2.075:
            continue                                    # площадка погона
        H.append((g, p))
HT = BVHTree.FromPolygons([Vector(q) for _, p in H for q in p], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(H))])

SETS = {}
v, objs = ref.load(ba, 'turret_stinger')
SETS['верхняя пусковая'] = (v, objs[('8Stinger', 'weapon_0_1')])
SETS['правая пусковая'] = (v, objs[('Turret', 'Stinger')])
v, objs = ref.load(ba, 'turret_hydra')
SETS['блок НАР'] = (v, objs[('Main', 'M261')])


def run(p, t, el):
    hits = {}
    for az in range(0, 360, 3):
        q = rig.traverse(rig.rot_x(p, EL, el), az)
        for _, j in BVHTree.FromPolygons([Vector(a) for a in q], t).overlap(HT):
            hits.setdefault(H[j][0], set()).add(az)
    return hits


for name, (v, f) in SETS.items():
    t = tris(f)
    used = sorted({i for x in t for i in x})
    m = {i: k for k, i in enumerate(used)}
    p, t = v[used], [tuple(m[i] for i in x) for x in t]
    for fwd in (0.0, 0.09, 0.14):
        q = p + np.array((0.0, 0.0, fwd))
        last, what = None, {}
        for el in range(30, 67):
            what = run(q, t, el)
            if what:
                break
            last = el
        print('%-18s вперёд %.2f: чисто до %s; дальше задевает %s' % (name, fwd, last, sorted(what)), flush=True)
