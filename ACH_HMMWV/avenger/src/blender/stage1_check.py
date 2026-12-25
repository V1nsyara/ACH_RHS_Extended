# Этап 1: башня донора на новом корпусе (без фильтров): поворот основания, предел склонения по азимутам.
# blender -b --factory-startup -P stage1_check.py -- <корпус.obj> <a2_res1.obj> <measure.json> <выход.json>
import json, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

hull, a2, mj, out = sys.argv[sys.argv.index('--') + 1:][:4]
M = json.load(open(mj, encoding='utf-8'))


def load(path):
    v, faces, name = [], [], ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip().split('|')[1]
        elif line.startswith('f '):
            faces.append((name, [int(c) - 1 for c in line.split()[1:]]))
    return np.array(v), faces


hv, hf = load(hull)
av, af = load(a2)
av = av + np.array(M['shift_a2'])
AX, EL = np.array(M['axes']['a2_turret']), np.array(M['axes']['a2_elevation'])
bvh = lambda v, fs: BVHTree.FromPolygons([Vector(p) for p in v], [(f[1][0], f[1][i], f[1][i + 1]) for f in fs for i in range(1, len(f[1]) - 1)])
trees = {n: bvh(hv, [f for f in hf if f[0] == n]) for n in sorted({f[0] for f in hf})}
base = [f for f in af if f[0] == 'otocvez']
gun = [f for f in af if f[0] in ('otochlaven', 'stinger_01', 'stinger_02')]


def rot(p, c, deg, i, j):
    a, q = math.radians(deg), p - c
    r = q.copy()
    r[:, i] = q[:, i] * math.cos(a) + q[:, j] * math.sin(a)
    r[:, j] = -q[:, i] * math.sin(a) + q[:, j] * math.cos(a)
    return r + c


R = {'base_hits': {}, 'min_elev': {}}
for az in range(0, 360, 5):
    t = bvh(rot(av, AX, az, 0, 2), base)
    for n, k in trees.items():
        ov = t.overlap(k)
        if ov:
            R['base_hits'].setdefault(n, {})[az] = len(ov)
for az in range(0, 360, 5):
    last = []
    for e in range(-10, 13, 2):
        t = bvh(rot(rot(av, EL, e, 1, 2), AX, az, 0, 2), gun)
        hit = [n for n, k in trees.items() if t.overlap(k)]
        if not hit:
            break
        last = hit
    else:
        e = None
    if e != -10:
        R['min_elev'][az] = [e, last]
idx = sorted({i for f in base for i in f[1]})
R['base_bottom'] = round(float(av[idx][:, 1].min()), 3)
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('RESULT', json.dumps(R, ensure_ascii=False)[:3000])
