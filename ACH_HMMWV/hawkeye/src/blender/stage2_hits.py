# Общие функции проверок этапов 2 и 3: пересечения с точками касания, шарниры, висящие тела (Blender).
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri

import stage0_scene as S

def bvh(v, faces):
    """Как stage0_scene.bvh, но только по вершинам этих граней: у всей модели их десятки тысяч."""
    tris = [(f[2][0], f[2][i], f[2][i + 1]) for f in faces for i in range(1, len(f[2]) - 1)]
    ids = sorted({i for t in tris for i in t})
    remap = {i: k for k, i in enumerate(ids)}
    return BVHTree.FromPolygons([Vector(v[i]) for i in ids], [[remap[i] for i in t] for t in tris])


def tri_owner(faces):
    return [f for f in faces for _ in range(1, len(f[2]) - 1)]


def tris_of(v, faces):
    return [[Vector(v[i]) for i in (f[2][0], f[2][k], f[2][k + 1])] for f in faces for k in range(1, len(f[2]) - 1)]


def contact(a, b):
    """Точка касания: середина точек, где рёбра одного треугольника протыкают другой (иначе середина между центрами)."""
    pts = []
    for x, y in ((a, b), (b, a)):
        for k in range(3):
            o, e = x[k], x[(k + 1) % 3] - x[k]
            L = e.length
            if L < 1e-9:
                continue
            h = intersect_ray_tri(y[0], y[1], y[2], e / L, o, True)
            if h is not None and (h - o).length <= L + 1e-6:
                pts.append(h)
    if not pts:
        pts = [(a[0] + a[1] + a[2]) / 3, (b[0] + b[1] + b[2]) / 3]
    return np.array(sum(pts, Vector()) / len(pts))


def hits(va, fa, tree, b, skip=None):
    """Пары пересекающихся треугольников -> [(узел a, узел b, точка касания)]; b — (вершины, грани) цели tree."""
    vb, fb = b
    ta, ob, A, B = tri_owner(fa), tri_owner(fb), tris_of(va, fa), None
    res = []
    for i, j in bvh(va, fa).overlap(tree):
        B = B or tris_of(vb, fb)
        c = contact(A[i], B[j])
        if not (skip and skip(S.node(ta[i]), S.node(ob[j]), c)):
            res.append((S.node(ta[i]), S.node(ob[j]), c))
    return res


def near_line(c, p, axis, r, reach=0.85):
    d = c - p
    t = float(d @ axis)
    return abs(t) < reach and np.linalg.norm(d - axis * t) < r


def ranges(blocked, lo=-5, hi=72):
    free, start = [], None
    for e in range(lo, hi + 2):
        ok = e <= hi and e not in blocked
        if ok and start is None:
            start = e
        if not ok and start is not None:
            free.append([start, e - 1])
            start = None
    return free


def pairs(h):
    d = {}
    for a, b, c in h:
        k = a + '>' + b
        d.setdefault(k, [0, c.round(2).tolist()])
        d[k][0] += 1
    return d


def islands(v, faces):
    par = {}

    def find(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    key = lambda i: tuple(np.round(v[i], 4))
    for f in faces:
        for i in f[2][1:]:
            par[find(key(i))] = find(key(f[2][0]))
    comp = {}
    for f in faces:
        comp.setdefault(find(key(f[2][0])), []).append(f)
    return list(comp.values())


def floating(m, v, tol=0.006):
    """Группы тел, не доходящие до корпуса RHS ни напрямую, ни через другие."""
    held = m.of('rhs')
    rest = islands(v, [f for f in m.faces if S.node(f) != 'rhs'])
    while True:
        tree = bvh(v, held)
        ok = [c for c in rest if bvh(v, c).overlap(tree) or any(tree.find_nearest(Vector(p), tol)[0] is not None for p in S.used(v, c))]
        if not ok:
            break
        held = held + [f for c in ok for f in c]
        rest = [c for c in rest if not any(c is o for o in ok)]
    return [{'node': S.node(c[0]), 'box': S.box(v, c)} for c in rest]
