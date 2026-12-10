# Этап 5: общее для проверки и рендеров экипажа — манекены, их постановка и наборы препятствий.
# Координаты замеров: X влево, Y вверх, Z вперёд.
import json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, turret as T

ROLES = ('gunner', 'commander')
VARIANTS = ('stinger', 'hydra')
DECK_Y = 2.052                      # верх палубы у погона: ниже — «под палубой»
AX = np.array((T.AXIS[0], 0.0, T.AXIS[1]))
PROXY = {r: np.array(T.PROXY[r]) for r in ROLES}
PROXY_OUT = {r: np.array(T.PROXY_OUT[r]) for r in ROLES}
# прокси в люке до этапа 5: от них считаются варианты подъёма и листы сравнения
PROXY_OUT_STAGE2 = {'gunner': np.array((0.775, 2.485, -0.690)), 'commander': np.array((-0.430, 2.485, -0.690))}


def load_crew(obj, meta):
    """{(поза, 'body'|'rifle'): (вершины вокруг начала прокси, грани)}, суставы."""
    man = {tuple(n.split('|')): x for n, x in rig.read_obj(obj).items()}
    info = json.load(open(meta, encoding='utf-8'))
    return man, {k: v['joints'] for k, v in info['poses'].items()}


def yaw(p, deg):
    """поворот тела вокруг вертикали через начало прокси; + — лицом влево."""
    a = math.radians(deg)
    return np.stack([p[:, 0] * math.cos(a) + p[:, 2] * math.sin(a), p[:, 1],
                     -p[:, 0] * math.sin(a) + p[:, 2] * math.cos(a)], 1)


def pitch(p, deg, joints, rigid=False):
    """наклон верха тела с винтовкой вокруг поперечной оси у таза; + — вверх. Приближение: в игре гнётся позвоночник."""
    if not deg:
        return p
    y0, z0 = joints['pelvis'][1] + 0.05, joints['pelvis'][2]
    w = np.ones(len(p)) if rigid else np.clip((p[:, 1] - y0) / 0.28, 0.0, 1.0)
    a = np.radians(deg * w)
    y, z = p[:, 1] - y0, p[:, 2] - z0
    return np.stack([p[:, 0], y0 + y * np.cos(a) + z * np.sin(a), z0 + z * np.cos(a) - y * np.sin(a)], 1)


def stand(man, joints, pose, proxy, turn=0.0, aim=0.0):
    """{'body': (v, f), 'rifle': (v, f)} в позе pose на прокси."""
    out = {}
    for kind in ('body', 'rifle'):
        if (pose, kind) in man:
            v, f = man[(pose, kind)]
            out[kind] = (yaw(pitch(v, aim, joints[pose], rigid=kind == 'rifle'), turn) + proxy, f)
    return out


def tris(f):
    return [(a[0], a[i], a[i + 1]) for a in f for i in range(1, len(a) - 1)]


def bvh(v, f):
    return BVHTree.FromPolygons([Vector(p) for p in v], tris(f))


class World:
    """набор тел {имя: (v, f)} с общим деревом."""

    def __init__(self, items):
        self.items = dict(items)
        V, F, self.owner, base = [], [], [], 0
        for name, (v, f) in self.items.items():
            t = tris(f)
            V.append(v)
            F += [tuple(i + base for i in x) for x in t]
            self.owner += [name] * len(t)
            base += len(v)
        self.v = np.concatenate(V)
        self.f = F
        self.tree = BVHTree.FromPolygons([Vector(p) for p in self.v], F)
        self._trees = {}

    def own(self, name):
        if name not in self._trees:
            self._trees[name] = bvh(*self.items[name])
        return self._trees[name]


RAYS = (Vector((0.5774, 0.5775, 0.5771)), Vector((-0.6123, 0.3536, 0.7071)))


def inside(tree, p):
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


def hits(mesh, world, depth=True):
    """{тело: (пересекающихся пар треугольников, глубина вершин манекена внутри, м, точка)}."""
    v, f = mesh
    found = {}
    for i, j in bvh(v, f).overlap(world.tree):
        found.setdefault(world.owner[j], []).append(j)
    out = {}
    for name, js in found.items():
        deep = 0.0
        if depth:
            bv = world.items[name][0]
            lo, hi = bv.min(0), bv.max(0)
            tree = world.own(name)
            for p in v[np.all((v > lo) & (v < hi), axis=1)]:
                if inside(tree, p):
                    deep = max(deep, tree.find_nearest(Vector(p))[3])
        at = np.round(world.v[list(world.f[js[0]])].mean(0), 3).tolist()
        out[name] = (len(js), deep, at)
    return out


def turret_world(P, variant, el=0.0, lids=1.0, which='all'):
    """which: static — неподвижные относительно башни и крышки; gun — орудие с пусковыми; lids — только крышки."""
    Q = rig.posed(P, el=el, hg=T.OPEN_G * lids, hc=T.OPEN_C * lids, variant=variant)
    keep = {}
    for n, x in Q.items():
        b = n.split('|')[0]
        gun = b in ('otochlaven', 'ad_barrels', 'ad_link', 'ad_rod') or rig.is_gun_tube(b)
        lid = b in ('hatch_gunner', 'hatch_commander')
        if which == 'all' or (which == 'gun' and gun) or (which == 'static' and not gun) or (which == 'lids' and lid):
            keep[n.split('|', 1)[1]] = x
    return World(keep)


def hull_seen(path):
    """грани корпуса, видимые вместе с башней: всё выше палубы и внутренняя обшивка (как в stage3_check)."""
    v, faces, name, mat = [], {}, '', ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mat = line.split()[1].lower()
        elif line.startswith('f '):
            fc = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            if 'int' in mat or max(v[i][1] for i in fc) > 2.03:
                faces.setdefault(name, []).append(fc)
    v = np.array(v)
    out = {}
    for n, fs in faces.items():
        used = sorted({i for f in fs for i in f})
        m = {i: k for k, i in enumerate(used)}
        out[n] = (v[used], [[m[i] for i in f] for f in fs])
    return out


def ranges(vals, step):
    vals = sorted(set(vals))
    o = []
    for a in vals:
        if o and a - o[-1][1] <= step:
            o[-1][1] = a
        else:
            o.append([a, a])
    return ', '.join('%g' % a if a == b else '%g..%g' % (a, b) for a, b in o)
