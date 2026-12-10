# Этап 3: висящие тела. Тело опирается на другое, если их поверхности пересекаются или ближе 4 мм; группы своих
# тел, не связанные цепочкой с донором, висят в воздухе. Отдельно — тела, целиком скрытые внутри другого.
# blender -b --factory-startup -P stage3_float.py -- <donor.obj> <new.obj> <tubes.obj> <gun.obj> <выход.json>
import json, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

donor_obj, new_obj, tubes_obj, gun_obj, out = sys.argv[sys.argv.index('--') + 1:][:5]
GAP = 0.004


def read(path):
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append(Vector([float(a) for a in line.split()[1:4]]))
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            objs.setdefault(name, []).append(i)
    res = {}
    for n, faces in objs.items():
        used = sorted({i for f in faces for i in f})
        back = {i: k for k, i in enumerate(used)}
        res[n] = ([v[i] for i in used], [[back[i] for i in f] for f in faces])
    return res


class Body:
    def __init__(self, name, data, donor):
        self.name, self.donor = name, donor
        self.v, self.f = data
        self.tree = BVHTree.FromPolygons(self.v, self.f, epsilon=0.0)
        self.lo = [min(p[k] for p in self.v) for k in range(3)]
        self.hi = [max(p[k] for p in self.v) for k in range(3)]
        # точки для проверки близости: вершины и середины рёбер и граней
        pts = list(self.v)
        for f in self.f:
            pts.append(sum((self.v[i] for i in f), Vector()) / len(f))
            pts.extend((self.v[f[k]] + self.v[f[k - 1]]) / 2 for k in range(len(f)))
        self.pts = pts

    def near(self, other):
        if any(self.lo[k] > other.hi[k] + GAP or other.lo[k] > self.hi[k] + GAP for k in range(3)):
            return False
        if self.tree.overlap(other.tree):
            return True
        for a, b in ((self, other), (other, self)):
            for p in a.pts:
                if all(b.lo[k] - GAP <= p[k] <= b.hi[k] + GAP for k in range(3)) and b.tree.find_nearest(p, GAP)[0] is not None:
                    return True
        return False


bodies = [Body(n, d, True) for n, d in read(donor_obj).items()]
for path in (new_obj, tubes_obj, gun_obj):
    bodies += [Body(n, d, False) for n, d in read(path).items()]
par = list(range(len(bodies) + 1))                       # последний узел — «донор»


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


def join(a, b):
    par[find(a)] = find(b)


ground = len(bodies)
for i, b in enumerate(bodies):
    if b.donor:
        join(i, ground)
own = [i for i, b in enumerate(bodies) if not b.donor]
for i in own:
    for j in range(len(bodies)):
        if j != i and find(i) != find(j) and bodies[i].near(bodies[j]):
            join(i, j)
groups = {}
for i in own:
    if find(i) != find(ground):
        groups.setdefault(find(i), []).append(bodies[i].name)


def inside(p, tree):
    """нечётное число пересечений луча."""
    hits, q, d = 0, p, Vector((0.5771, 0.5779, 0.5769))
    while hits < 50:
        h = tree.ray_cast(q, d, 50.0)[0]
        if h is None:
            break
        hits += 1
        q = h + d * 1e-5
    return hits % 2 == 1


hidden = []
for i in own:
    a = bodies[i]
    for j in own:
        b = bodies[j]
        if i != j and all(b.lo[k] <= a.lo[k] and a.hi[k] <= b.hi[k] for k in range(3)) and not a.tree.overlap(b.tree) and all(inside(p, b.tree) for p in a.v):
            hidden.append((a.name, b.name))
            break
res = {'floating': list(groups.values()), 'hidden': hidden}
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('== висящих групп:', len(groups))
for g in groups.values():
    print('  ', len(g), g[:8])
print('== скрытых внутри других тел:', len(hidden))
for a, b in hidden[:40]:
    print('  ', a, '<', b)
