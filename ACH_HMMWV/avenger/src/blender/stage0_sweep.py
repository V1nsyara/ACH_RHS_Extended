# Этап 0: поворот башни Arma 2 на кузове RHS без навесного; предел склонения по азимутам.
# blender -b --factory-startup -P stage0_sweep.py -- <папка obj> <measure.json> <выход.json>
import json, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

obj_dir, mj, out = sys.argv[sys.argv.index('--') + 1:][:3]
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


rv, rf = load(obj_dir + '/rhs_res1.obj')
av, af = load(obj_dir + '/a2_res1.obj')
av = av + np.array(M['shift_a2'])
AX, EL = np.array(M['axes']['a2_turret']), np.array(M['axes']['a2_elevation'])
DROP = ('2drtarp_2', 'antena1', 'antena2', 'a2_antenna', 'a2_cip')          # снимается целиком
REAR = ('2drcargocomplete', 'snorkel1', 'interior_wood', 'interior')        # снимается только позади кабины


def keep(f):
    if f[0] in DROP:
        return False
    zc = rv[f[1]][:, 2].mean()
    return not (f[0] in REAR and zc < -0.15)


kept = [f for f in rf if keep(f)]
bvh = lambda v, fs: BVHTree.FromPolygons([Vector(p) for p in v], [(f[1][0], f[1][i], f[1][i + 1]) for f in fs for i in range(1, len(f[1]) - 1)])
trees = {n: bvh(rv, [f for f in kept if f[0] == n]) for n in sorted({f[0] for f in kept})}
base = [f for f in af if f[0] == 'otocvez']
gun = [f for f in af if f[0] in ('otochlaven', 'stinger_01', 'stinger_02')]


def rot(p, c, deg, i, j):
    a, q = math.radians(deg), p - c
    r = q.copy()
    r[:, i] = q[:, i] * math.cos(a) + q[:, j] * math.sin(a)
    r[:, j] = -q[:, i] * math.sin(a) + q[:, j] * math.cos(a)
    return r + c


R = {'base_hits': {}, 'min_elev': {}, 'gun_vs_base': []}
for az in range(0, 360, 5):
    t = bvh(rot(av, AX, az, 0, 2), base)
    for n, k in trees.items():
        ov = t.overlap(k)
        if ov:
            R['base_hits'].setdefault(n, {})[az] = len(ov)
for az in range(0, 360, 10):
    for e in range(-10, 13, 2):
        t = bvh(rot(rot(av, EL, e, 1, 2), AX, az, 0, 2), gun)
        hit = [n for n, k in trees.items() if t.overlap(k)]
        if not hit:
            break
        last = hit
    else:
        e = None
    R['min_elev'][az] = [e, last if e != -10 else []]
tb = bvh(av, base)
for e in range(-10, 76, 5):
    R['gun_vs_base'].append([e, len(bvh(rot(av, EL, e, 1, 2), gun).overlap(tb))])
# самая нижняя точка пусковых при подъёме (задний срез идёт вниз)
R['pod_low'] = [[e, round(float(rot(av, EL, e, 1, 2)[sorted({i for f in gun for i in f[1]})][:, 1].min()), 3)] for e in (-10, 0, 30, 50, 65, 70)]
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('RESULT', json.dumps(R, ensure_ascii=False))
