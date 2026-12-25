# Расчётные проверки своей башни (этапы 2 и 3).
# blender -b --factory-startup -P turret_check.py -- <turret.obj> <корпус res 1.obj> <выход.json>
# closed — замкнутость тел; hull — башня против корпуса по всем азимутам и возвышениям; self — качающаяся часть
# (орудие и ракеты) против неподвижной (вместе с антеннами); loose — тела, не касающиеся остальных.
# Экипаж — stage5_check.py.
import json, math, os, re, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'turret'))
import turret as T

turret_obj, hull_obj, out = sys.argv[sys.argv.index('--') + 1:][:3]
AX = np.array((0.0, 0.0, T.AZ))
EL = np.array((0.0, T.EL[0], T.EL[1]))
# пары, которые по конструкции входят друг в друга (имена тел, регулярные выражения)
JOINT = [(r'axle', r'hub_.*|wall_.*|rear_wall|wall_(top|low|rear)_.*'),   # ось проходит сквозь опоры и стенки
         (r'mg_bridge', r'chute')]                                        # рукав подаёт ленту в переходник
ELS = [-10, -8, -5, 0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 68, 70]
moves = lambda bone: bone == 'otochlaven' or bone.startswith('av_stg')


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
    out_ = {}
    for n, faces in objs.items():
        used = sorted({i for f in faces for i in f})
        m = {i: k for k, i in enumerate(used)}
        out_[n] = (v[used], [[m[i] for i in f] for f in faces])
    return out_


tris = lambda f: [(a[0], a[i], a[i + 1]) for a in f for i in range(1, len(a) - 1)]


class Merged:
    """несколько тел одним деревом; owner[i] — имя тела треугольника i."""

    def __init__(self, parts):
        V, self.F, self.owner, base = [], [], [], 0
        for name, (v, f) in parts.items():
            t = tris(f)
            V.append(v)
            self.F += [tuple(i + base for i in x) for x in t]
            self.owner += [name.split('|')[1]] * len(t)
            base += len(v)
        self.V = np.concatenate(V)

    def tree(self, pts=None):
        return BVHTree.FromPolygons([Vector(p) for p in (self.V if pts is None else pts)], self.F)


def elevate(p, deg):
    a, q = math.radians(deg), p - EL
    y, z = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)
    return np.stack([q[:, 0], y, z], 1) + EL


def traverse(p, deg):
    a, q = math.radians(deg), p - AX
    return np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + AX


P = read(turret_obj)
H = read(hull_obj)
static = Merged({n: m for n, m in P.items() if not moves(n.split('|')[0])})
moving = Merged({n: m for n, m in P.items() if moves(n.split('|')[0])})
R = {}

# ---------- замкнутость ----------
bad = []
for n, (v, f) in P.items():
    edges = {}
    for a in f:
        for i in range(len(a)):
            e = (min(a[i], a[(i + 1) % len(a)]), max(a[i], a[(i + 1) % len(a)]))
            edges[e] = edges.get(e, 0) + 1
    if any(c != 2 for c in edges.values()):
        bad.append(n)
R['closed'] = {'bodies': len(P), 'triangles': sum(len(a) - 2 for _, f in P.values() for a in f), 'open': bad}

# ---------- корпус ----------
trees = {n.split('|')[1]: BVHTree.FromPolygons([Vector(p) for p in v], tris(f)) for n, (v, f) in H.items()}


def hull_hits(m, pts):
    t = m.tree(pts)
    return sorted({'%s-%s' % (m.owner[i], h) for h, k in trees.items() for i, _ in t.overlap(k)})


base, minel = {}, {}
for az in range(0, 360, 5):
    h = hull_hits(static, traverse(static.V, az))
    if h:
        base[az] = h[:6]
    free = None
    for el in ELS:
        if not hull_hits(moving, traverse(elevate(moving.V, el), az)):
            free = el
            break
    if free != ELS[0]:
        minel[az] = [free, hull_hits(moving, traverse(elevate(moving.V, ELS[0]), az))[:6]]
R['hull'] = {'static_hits': base, 'min_elev_above_floor': minel}

# ---------- качающаяся часть против неподвижной ----------
st = static.tree()
pairs = {}
for k in range(int((T.ELEV[1] - T.ELEV[0]) / 2) + 1):
    el = T.ELEV[0] + 2 * k
    for i, j in moving.tree(elevate(moving.V, el)).overlap(st):
        n, m = moving.owner[i], static.owner[j]
        if not any(re.fullmatch(a, n) and re.fullmatch(b, m) for a, b in JOINT):
            pairs.setdefault('%s-%s' % (n, m), set()).add(el)
R['self'] = {k: [min(v), max(v), len(v)] for k, v in sorted(pairs.items())}


# ---------- висящие тела ----------
def loose(eps=0.006):
    names = list(P)
    T_ = {n: BVHTree.FromPolygons([Vector(p) for p in P[n][0]], tris(P[n][1])) for n in names}
    box = {n: (P[n][0].min(0) - eps, P[n][0].max(0) + eps) for n in names}
    par = {n: n for n in names}

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if find(a) == find(b) or (box[a][0] > box[b][1]).any() or (box[b][0] > box[a][1]).any():
                continue
            near = bool(T_[a].overlap(T_[b]))
            for x, y in ((a, b), (b, a)):
                if not near:
                    near = any(T_[y].find_nearest(Vector(p), eps)[0] is not None for p in P[x][0])
            if near:
                par[find(a)] = find(b)
    groups = {}
    for n in names:
        groups.setdefault(find(n), []).append(n)
    g = sorted(groups.values(), key=len, reverse=True)
    return g[1:]


R['loose'] = loose()

json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in R.items():
    print('CHK', k, json.dumps(v, ensure_ascii=False)[:2500])
