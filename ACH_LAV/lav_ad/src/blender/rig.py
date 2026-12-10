# Общее для проверки и рендеров этапа 2: чтение OBJ и постановка костей башни в позу.
# Координаты замеров (X влево, Y вверх, Z вперёд). Оси берутся из blender/turret/turret.py.
import math, os, re, sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'turret'))
import turret as T


def read_obj(path):
    """{имя объекта: (вершины Nx3, грани по этим вершинам)}."""
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            objs.setdefault(name, []).append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])
    v = np.array(v)
    out = {}
    for n, faces in objs.items():
        used = sorted({i for f in faces for i in f})
        m = {i: k for k, i in enumerate(used)}
        out[n] = (v[used], [[m[i] for i in f] for f in faces])
    return out


def rot_x(p, c, deg):
    """поворот вокруг поперечной оси через c: + — то, что впереди, идёт вверх."""
    a = math.radians(deg)
    q = p - np.array(c)
    y, z = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)
    return np.stack([q[:, 0], y, z], 1) + np.array(c)


def rot_z(p, c, deg):
    """поворот вокруг продольной оси через c: + — то, что левее (+x), идёт вверх."""
    a = math.radians(deg)
    q = p - np.array(c)
    x, y = q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a)
    return np.stack([x, y, q[:, 2]], 1) + np.array(c)


def traverse(p, deg):
    a = math.radians(deg)
    c = np.array((T.AXIS[0], 0.0, T.AXIS[1]))
    q = p - c
    return np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1],
                     -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + c


def is_gun_tube(bone):
    """кости содержимого труб пусковых: движутся вместе с орудием."""
    return bone.startswith(('ad_stg', 'ad_rkt'))


def pose_bone(p, bone, el=0.0, hg=0.0, hc=0.0):
    if is_gun_tube(bone) or bone in ('otochlaven', 'ad_barrels'):
        return rot_x(p, T.EL, el)
    if bone == 'ad_link':
        return rot_x(p, T.LINK, el)
    if bone == 'ad_rod':                       # дочерняя кость орудия: обратный поворот вокруг пальца, затем орудие
        return rot_x(rot_x(p, T.ROD, -el), T.EL, el)
    if bone == 'hatch_gunner':
        return rot_z(p, T.HATCH_G[0], hg)
    if bone == 'hatch_commander':
        return rot_x(p, T.HATCH_C[0], hc)
    return p


def in_variant(name, variant):
    part = name.split('|', 1)[1]
    if re.search(r'(^|_)st_', part):                            # и мелочь вида bolt_st_*
        return variant == 'stinger'
    if re.search(r'(^|_)hy_|hydra', part):
        return variant == 'hydra'
    return True


def posed(parts, el=0.0, az=0.0, hg=0.0, hc=0.0, variant='stinger'):
    out = {}
    for name, (v, f) in parts.items():
        if not in_variant(name, variant):
            continue
        q = pose_bone(v, name.split('|')[0], el, hg, hc)
        out[name] = (traverse(q, az) if az else q, f)
    return out
