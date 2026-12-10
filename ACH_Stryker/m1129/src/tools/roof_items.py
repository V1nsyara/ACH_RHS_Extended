# Куски корпуса, стоящие в зоне хода створок: связные островки, у которых есть точки выше крыши у петель.
# python -I roof_items.py <корпус res1.obj> [x0 x1 y0 y1 z0 z1]      (нужен numpy; X влево, Y вверх, Z вперёд)
import sys
import numpy as np

path = sys.argv[1]
lim = [float(a) for a in sys.argv[2:8]] if len(sys.argv) > 7 else [0.86, 1.75, 2.12, 3.30, -3.15, -1.10]
v, f, name = [], [], ''
for line in open(path, encoding='utf-8'):
    if line.startswith('v '):
        v.append([float(a) for a in line.split()[1:4]])
    elif line.startswith('o '):
        name = line[2:].strip()
    elif line.startswith('f '):
        f.append((name, [int(c.split('/')[0]) - 1 for c in line.split()[1:]]))
v = np.array(v)
key = {}
ids = [key.setdefault(tuple(p), len(key)) for p in np.round(v, 4)]
par = list(range(len(key)))


def find(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


for _, x in f:
    for i in x[1:]:
        par[find(ids[i])] = find(ids[x[0]])
groups = {}
for n, x in f:
    groups.setdefault(find(ids[x[0]]), []).append((n, x))
found = []
for g in groups.values():
    q = v[sorted({i for _, x in g for i in x})]
    inside = ((np.abs(q[:, 0]) > lim[0]) & (np.abs(q[:, 0]) < lim[1]) & (q[:, 1] > lim[2]) & (q[:, 1] < lim[3])
              & (q[:, 2] > lim[4]) & (q[:, 2] < lim[5]))
    if inside.any():
        lo, hi = q.min(0), q.max(0)
        found.append((float(lo[2]), len(g), sorted({n.split('|')[-1] for n, _ in g}), lo, hi, q[inside].min(0), q[inside].max(0)))
for _, n, names, lo, hi, a, b in sorted(found, key=lambda e: e[0]):
    print('%5d %-30s весь x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f | в зоне x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
        n, ','.join(names)[:30], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], a[0], b[0], a[1], b[1], a[2], b[2]))
