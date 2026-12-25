# Этап 5: экипаж против машины.
# blender -b --factory-startup -P stage5_check.py -- <turret.obj> <корпус res 1.obj> <men.obj> <men.json> <выход.json>
# Наводчик — против всех тел башни (качающаяся часть на всех возвышениях); водитель и командир — против корпуса.
# Глубина касания — насколько далеко вершины манекена (и середины сторон) уходят внутрь замкнутого тела.
import json, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'turret'))
import turret as T

turret_obj, hull_obj, men_obj, men_json, out = sys.argv[sys.argv.index('--') + 1:][:5]
EL = np.array((0.0, T.EL[0], T.EL[1]))
ELS = [-10, -5, 0, 10, 20, 30, 40, 50, 60, 70]
moves = lambda bone: bone == 'otochlaven' or bone.startswith('av_stg')
RAY = Vector((0.5773, 0.5771, 0.5777)).normalized()


def read(path):
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            objs.setdefault(name, []).append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])
    v = np.array(v)
    res = {}
    for n, faces in objs.items():
        used = sorted({i for f in faces for i in f})
        m = {i: k for k, i in enumerate(used)}
        res[n] = (v[used], [[m[i] for i in f] for f in faces])
    return res


def elevate(p, deg):
    a, q = np.radians(deg), p - EL
    y, z = q[:, 1] * np.cos(a) + q[:, 2] * np.sin(a), q[:, 2] * np.cos(a) - q[:, 1] * np.sin(a)
    return np.stack([q[:, 0], y, z], 1) + EL


tree = lambda v, f: BVHTree.FromPolygons([Vector(p) for p in v], f)


def inside(t, p):
    n, at = 0, Vector(p)
    for _ in range(64):
        hit = t.ray_cast(at, RAY)[0]
        if hit is None:
            break
        n += 1
        at = hit + RAY * 2e-5
    return n & 1 == 1


def dense(v, f):
    """вершины, середины сторон и центры граней манекена."""
    pts = [v]
    pts.append(np.array([(v[a] + v[b]) / 2 for q in f for a, b in zip(q, q[1:] + q[:1])]))
    pts.append(np.array([v[q].mean(0) for q in f]))
    return np.vstack(pts)


P = read(turret_obj)
H = read(hull_obj)
MEN = read(men_obj)
info = json.load(open(men_json, encoding='utf-8'))
R = {'poses': info}

# ---------- наводчик против башни ----------
for key in ('gunner', 'gunner_kia'):
    v, f = MEN['man|' + key]
    pts, mt = dense(v, f), tree(v, f)
    lo, hi = v.min(0) - 0.02, v.max(0) + 0.02
    hits = {}
    for name, (bv, bf) in P.items():
        bone, body = name.split('|')
        for el in (ELS if moves(bone) else [None]):
            q = bv if el is None else elevate(bv, el)
            if (q.min(0) > hi).any() or (q.max(0) < lo).any():
                continue
            bt = tree(q, bf)
            near = pts[np.all((pts >= q.min(0)) & (pts <= q.max(0)), axis=1)]
            depth = max((bt.find_nearest(Vector(p))[3] for p in near if inside(bt, p)), default=0.0)
            if depth > 0 or mt.overlap(bt):
                h = hits.setdefault(body, {'depth_mm': 0.0, 'elevations': []})
                h['depth_mm'] = max(h['depth_mm'], round(depth * 1000, 1))
                if el is not None:
                    h['elevations'].append(el)
    R[key] = dict(sorted(hits.items(), key=lambda a: -a[1]['depth_mm']))

# голова и стекло: расстояние по вертикали от верхних точек головы до фонаря
v, f = MEN['man|gunner']
top = v[v[:, 1] > v[:, 1].max() - 0.06]
glass = tree(*P['otocvez|glass_canopy'])
up = [glass.ray_cast(Vector(p), Vector((0, 1, 0)))[3] for p in top]
R['head_to_glass_mm'] = round(min(d for d in up if d is not None) * 1000)
R['head_to_glass_nearest_mm'] = round(min(glass.find_nearest(Vector(p))[3] for p in top) * 1000)
floor_top = float(P['otocvez|floor'][0][:, 1].max())
R['gunner_sole_minus_floor_mm'] = round((info['gunner']['sole'] - floor_top) * 1000, 1)

# ---------- водитель и командир против корпуса ----------
trees = {n.split('|')[1]: tree(bv, bf) for n, (bv, bf) in H.items()}
turret_trees = [tree(*m) for m in P.values()]
for key in ('driver', 'driver_kia', 'commander', 'commander_kia'):
    v, f = MEN['man|' + key]
    mt = tree(v, f)
    hits = {n: len({i for i, _ in mt.overlap(t)}) for n, t in trees.items()}
    crown = v[v[:, 1] > v[:, 1].max() - 0.05]
    roof = [trees['ach_hull'].ray_cast(Vector(p), Vector((0, 1, 0)))[3] for p in crown] if 'ach_hull' in trees else []
    roof = [d for d in roof if d is not None]
    R[key] = {'hull_triangles_touched': {n: c for n, c in hits.items() if c},
              'turret': sum(bool(mt.overlap(t)) for t in turret_trees),
              'head_to_own_roof_mm': round(min(roof) * 1000) if roof else None}

json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, val in R.items():
    if k != 'poses':
        print('CHK', k, json.dumps(val, ensure_ascii=False)[:2500])
