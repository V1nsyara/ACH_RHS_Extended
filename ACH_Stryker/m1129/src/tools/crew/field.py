# Геометрия вокруг расчёта для подбора поз: поле расстояний на сетке и «профиль вращения» для круга.
# Всё в пространстве S (замеры с обратным Z). Нужны numpy и scipy.
import os, sys
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(SRC, 'blender', 'mortar'))
sys.path.insert(0, os.path.join(SRC, 'blender', 'details'))
import motion as K
import scene as C
import rig as R

F = R.FLIP
ELS = (47.0, 55.0, 64.0, 75.0, 85.0)
INSIDE = 2.08                   # выше — крыша и всё, что видно снаружи


class World:
    def __init__(self, tmp):
        self.rig = K.Rig(os.path.join(SRC, 'models', 'mortar', 'mortar.obj'), os.path.join(SRC, 'models', 'mortar', 'pivots.json'))
        self.D = C.Details(os.path.join(SRC, 'models', 'details'), os.path.join(tmp, 'm240', 'pintle.obj'))
        self.hull = K.read(os.path.join(tmp, 's1', 'hull_nolid.obj'), lambda n: 'muzzleflash' not in n)
        self.lids_path = os.path.join(tmp, 's1', 'lids.obj')
        self.P = self.rig.P
        self.axis = self.rig.axis

    def lids(self, which=None):
        return C.lids(self.lids_path, which)

    def bones(self, *b):
        return {n: self.rig.M[n] for n in self.rig.bone(*b)}


def merged(*sets):
    res = {}
    for k, s in enumerate(sets):
        for n, m in s.items():
            res['%d|%s' % (k, n)] = m
    return res


def sample(v, tris, step):
    """точки по поверхности треугольников с шагом не грубее step."""
    T = v[np.asarray(tris)]
    e = np.max([np.linalg.norm(T[:, i] - T[:, (i + 1) % 3], axis=1) for i in range(3)], axis=0)
    n = np.clip(np.ceil(e / step).astype(int), 1, 400)
    out = [T.reshape(-1, 3)]
    for k in np.unique(n):
        sel = T[n == k]
        ij = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)], float) / k
        w = np.column_stack([1 - ij.sum(1), ij])
        out.append(np.einsum('pk,tkc->tpc', w, sel).reshape(-1, 3))
    return np.vstack(out)


class Field:
    """расстояние до геометрии (замеры) в коробке lo..hi; у замкнутых тел — отрицательное внутри."""

    def __init__(self, meshes, lo, hi, h=0.008, solid=lambda n: True):
        self.lo, self.h = np.array(lo, float), h
        shape = np.ceil((np.array(hi) - self.lo) / h).astype(int) + 1
        occ = np.zeros(shape, bool)
        fill = np.zeros(shape, bool)
        for name, (v, t) in meshes.items():
            T = np.asarray(t)
            c = v[T]
            near = np.all((c.max(1) > self.lo - 0.01) & (c.min(1) < np.array(hi) + 0.01), axis=1)
            if not near.any():
                continue
            pts = sample(v, T[near], h * 0.7)
            ij = np.round((pts - self.lo) / h).astype(int)
            ij = ij[np.all((ij >= 0) & (ij < shape), axis=1)]
            if not len(ij):
                continue
            occ[tuple(ij.T)] = True
            if solid(name) and near.all():
                a, b = ij.min(0), ij.max(0) + 1
                block = np.zeros(b - a, bool)
                block[tuple((ij - a).T)] = True
                block = ndimage.binary_fill_holes(block)
                fill[a[0]:b[0], a[1]:b[1], a[2]:b[2]] |= block
        full = occ | fill
        out = ndimage.distance_transform_edt(~full) * h
        inside = ndimage.distance_transform_edt(fill) * h
        self.d = np.where(fill, -inside, out).astype(np.float32)

    def __call__(self, s_pts):
        """расстояние для точек в пространстве S."""
        m = s_pts * F
        ij = ((m - self.lo) / self.h).T
        return ndimage.map_coordinates(self.d, ij, output=np.float64, order=1, mode='constant', cval=0.3)


class Revolve:
    """неподвижный мир вокруг вращающегося расчёта: на каждой высоте — наименьший радиус от оси круга."""

    def __init__(self, meshes, axis, y0=0.9, y1=3.2, h=0.01):
        self.axis, self.y0, self.h = axis, y0, h
        n = int((y1 - y0) / h) + 1
        rmin = np.full(n, 9.0)
        for _, (v, t) in meshes.items():
            T = np.asarray(t)
            c = v[T]
            r = np.hypot(c[:, :, 0] - axis[0], c[:, :, 2] - axis[2])
            near = (r.min(1) < 1.6) & (c[:, :, 1].max(1) > y0) & (c[:, :, 1].min(1) < y1)
            if not near.any():
                continue
            p = sample(v, T[near], 0.012)
            i = ((p[:, 1] - y0) / h).astype(int)
            ok = (i >= 0) & (i < n)
            rr = np.hypot(p[ok, 0] - axis[0], p[ok, 2] - axis[2])
            np.minimum.at(rmin, i[ok], rr)
        self.r = ndimage.minimum_filter1d(rmin, 3)

    def __call__(self, s_pts):
        """запас до мира: положительный — свободно."""
        m = s_pts * F
        r = np.hypot(m[:, 0] - self.axis[0], m[:, 2] - self.axis[2])
        i = np.clip(((m[:, 1] - self.y0) / self.h).astype(int), 0, len(self.r) - 1)
        return self.r[i] - r


class Union:
    def __init__(self, *f):
        self.f = [x for x in f if x is not None]

    def __call__(self, s):
        return np.min([x(s) for x in self.f], axis=0)


class Cloud:
    """сосед по расчёту: поле расстояний до кожи уже подобранного манекена."""

    def __init__(self, man, G):
        p = man.skin(G) * F
        mesh = {'man': (p, [tuple(int(i) for i in t) for t in man.tris])}
        self.f = Field(mesh, p.min(0) - 0.15, p.max(0) + 0.15, h=0.012, solid=lambda n: False)

    def __call__(self, s):
        return self.f(s)


# ---------- наборы для четырёх случаев ----------
def stand_world(W):
    """стоящие на круге, круг в положении модели (ствол назад)."""
    rig, P = W.rig, W.P
    moving = [W.bones('otocvez')]
    for el in ELS:
        for rec in (0.0, P['recoil_travel']):
            moving.append(rig.elevated(el, rec))
    near = Field(merged(*moving), (-1.0, 0.95, -2.85), (0.95, 3.15, -1.05))
    static = merged(W.hull, W.lids(), W.lids({}), W.D.stow, W.bones('hinge_base'), rig.hatches(P['hatch_open_deg']))
    cut = {}
    for n, (v, t) in static.items():
        T = np.asarray(t)
        c = v[T]
        keep = c[:, :, 1].max(1) > P['disc_top'] + 0.012
        if keep.any():
            cut[n] = (v, T[keep])
    return Union(near, Revolve(cut, W.axis, y0=P['disc_top'] + 0.01))


def seat_world(W):
    """сидящие под закрытыми створками: всё неподвижно."""
    rig = W.rig
    m = merged(W.hull, W.lids({}), W.bones('stowed', 'mortar_base', 'hinge_base'), rig.hatches(0), W.D.stow)
    solid = lambda n: n.split('|')[0] in ('2', '3', '4')
    return Field(m, (-1.2, 0.78, -2.65), (1.2, 2.25, 0.25), solid=solid)          # диск походной копии целиком: иначе он «пустой»


def cmd_world(W):
    """командир за M240B: в осях кронштейна (курс 0). Выше крыши мир поворачивается навстречу по всей дуге;
    ниже (ноги внутри корпуса, снаружи не видны) — только при курсе 0: развёрнутый салон занял бы всё место."""
    D = W.D
    a = D.axis
    gun = {**D.bone('mg_turret'), **D.mg_moving(0.0)}
    still = merged(W.hull, W.lids({'rhs|hatch_commander': 120.0}), W.lids({}) if False else {k: v for k, v in W.lids({}).items() if 'front' in k},
                   {k: v for k, v in W.lids({'rhs|hatch_front': 90.0}).items() if 'front' in k}, D.bone('mg_rail', 'smoke'))
    cut = {}
    for n, (v, t) in still.items():
        T = np.asarray(t)
        c = v[T]
        r = np.hypot(c[:, :, 0] - a[0], c[:, :, 2] - a[2])
        keep = (r.min(1) < 0.95) & (c[:, :, 1].max(1) > 0.9) & (c[:, :, 1].min(1) < 3.2)
        if keep.any():
            cut[n] = (v, T[keep])
    above, below = {}, {}
    for n, (v, t) in cut.items():
        T = np.asarray(t)
        high = v[T][:, :, 1].mean(1) > INSIDE
        if high.any():
            above[n] = (v, T[high])
        if (~high).any():
            below[n] = (v, T[~high])
    turned = [D.turn(above, -az) for az in range(-105, 91, 5)]
    m = merged(gun, below, *turned)
    solid = lambda n: n.split('|')[0] == '0'
    return Field(m, (a[0] - 0.75, 0.95, a[2] - 0.75), (a[0] + 0.75, 3.2, a[2] + 0.85), solid=solid)


def cmd_gun(W, el):
    """пулемёт на возвышении el, в осях кронштейна."""
    D = W.D
    a = D.axis
    return Field(D.mg_moving(el), (a[0] - 0.75, 2.3, a[2] - 0.75), (a[0] + 0.75, 3.3, a[2] + 0.85), solid=lambda n: False)
