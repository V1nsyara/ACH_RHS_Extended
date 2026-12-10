# Этап 5: общее для проверки и рендеров экипажа — сцена «Спрута» (донор по костям, свои узлы), манекены и их постановка.
# Координаты замеров: X влево, Y вверх, Z вперёд. Азимут, поворот панорамы и модуля, поворот тела — от носа влево; возвышение — вверх.
import json, math, re
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def read_obj(path):
    """{объект: (вершины ndarray, треугольники list)} — вершины переиндексированы по объекту."""
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            objs.setdefault(name, []).extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    V = np.array(v)
    res = {}
    for n, tris in objs.items():
        used = sorted({i for t in tris for i in t})
        back = {i: k for k, i in enumerate(used)}
        res[n] = (V[used], [tuple(back[i] for i in t) for t in tris])
    return res


def yaw(v, centre, deg):
    """поворот вокруг вертикали через centre (x, z берутся из него); + — влево (нос → +X)."""
    a = math.radians(deg)
    q = v - centre
    out = q.copy()
    out[:, 0] = q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a)
    out[:, 2] = q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)
    return out + centre


def pitch(v, centre, deg):
    """поворот вокруг поперечной оси через centre (y, z); + — носом вверх."""
    a = math.radians(deg)
    q = v - centre
    out = q.copy()
    out[:, 2] = q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)
    out[:, 1] = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a)
    return out + centre


def rotate(v, p0, p1, deg):
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a = math.radians(deg)
    q = v - p0
    return p0 + q * math.cos(a) + np.cross(d, q) * math.sin(a) + np.outer(q @ d, d) * (1 - math.cos(a))


def tris_of(mesh):
    return mesh[1]


class Group:
    """набор тел с общим BVH; owner[i] — имя тела треугольника i."""

    def __init__(self, items, move=None):
        verts, tris, owner, vowner = [], [], [], []
        for n, (v, t) in items:
            if move:
                v = move(n, v)
            b = len(verts)
            verts.extend(Vector(p) for p in v)
            tris.extend(tuple(b + i for i in x) for x in t)
            owner.extend([n] * len(t))
            vowner.extend([n] * len(v))
        self.owner = owner
        self.vowner = np.array(vowner)
        self.v = np.array([tuple(p) for p in verts]) if verts else np.zeros((0, 3))
        self.tris = tris
        self.tree = BVHTree.FromPolygons(verts, tris, epsilon=0.0) if tris else None


class Crew:
    """манекен в позе: части {имя: (v, t)} вокруг начала прокси, суставы, глаза."""

    def __init__(self, obj, meta, pose):
        parts = {}
        for n, x in read_obj(obj).items():
            p, part = n.split('|')
            if p == pose:
                parts[part] = x
        info = json.load(open(meta, encoding='utf-8'))['poses'][pose]
        self.pose, self.parts, self.info = pose, parts, info
        self.eyes = np.array(info['eyes']) if info['eyes'] else None
        self.joints = {k: np.array(v) for k, v in info['joints'].items()}

    def place(self, proxy, turn=0.0, extra=None, skip=()):
        """{часть: (вершины, треугольники)} на прокси, с поворотом тела turn и общим преобразованием extra(v)."""
        out = {}
        for part, (v, t) in self.parts.items():
            if part in skip:
                continue
            w = v + proxy
            if turn:
                w = yaw(w, np.array(proxy), turn)
            if extra:
                w = extra(w)
            out[part] = (w, t)
        return out

    def point(self, p, proxy, turn=0.0, extra=None):
        w = np.array(p)[None, :] + proxy
        if turn:
            w = yaw(w, np.array(proxy), turn)
        if extra:
            w = extra(w)
        return w[0]


def crew_group(placed):
    return Group([(part, x) for part, x in placed.items()])


RAYS = (Vector((0.5774, 0.5775, 0.5771)), Vector((-0.6123, 0.3536, 0.7071)))


def inside(tree, p):
    """точка в замкнутом теле по чётности пересечений двух лучей."""
    for d in RAYS:
        o, n = Vector(p), 0
        for _ in range(64):
            h = tree.ray_cast(o, d)[0]
            if h is None:
                break
            n += 1
            o = h + d * 1e-5
        if not n & 1:
            return False
    return True


_CACHE = {}


def body_tree(name, mesh):
    if name not in _CACHE:
        v, t = mesh
        _CACHE[name] = (v.min(0), v.max(0), BVHTree.FromPolygons([Vector(p) for p in v], t, epsilon=0.0))
    return _CACHE[name]


def depth_inside(crew_g, bodies):
    """bodies [(имя, (v, t))] — замкнутые тела; {(тело, часть манекена): (вершин внутри, глубина м)}."""
    res = {}
    for n, mesh in bodies:
        lo, hi, tree = body_tree(n, mesh)
        sel = np.all((crew_g.v > lo) & (crew_g.v < hi), axis=1)
        for p, part in zip(crew_g.v[sel], crew_g.vowner[sel]):
            if inside(tree, p):
                cnt, dep = res.get((n, part), (0, 0.0))
                res[(n, part)] = (cnt + 1, max(dep, tree.find_nearest(Vector(p))[3]))
    return res
