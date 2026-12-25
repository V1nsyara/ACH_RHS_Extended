# Этап 0: геометрия без Blender — загрузка OBJ замеров (X влево, Y вверх, Z вперёд), узлы, повороты, что снимается с RHS.
import math
import numpy as np


def load(path):
    """-> вершины, грани [(имя объекта, материал, [индексы])]"""
    v, faces, name, mtl = [], [], '', ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif line.startswith('f '):
            faces.append((name, mtl, [int(c.split('/')[0]) - 1 for c in line.split()[1:]]))
    return np.array(v), faces


def node(f):
    """Узел: у RHS — «модель|узел», у образца — «префаб|лод|меш|кость[|off]»."""
    p = f[0].split('|')
    return p[1] if len(p) == 2 else p[3]


def ba_parts(path):
    """Образец: только видимый лод 01 без брони, фигур расчёта и боеприпасов."""
    v, faces = load(path)
    out = [f for f in faces if f[0].split('|')[1] == '01' and f[0].split('|')[2] == 'Chassis' and not f[0].endswith('|off')]
    return v, out


def ba_crew(path, lod='lod_0'):
    v, faces = load(path)
    return v, [f for f in faces if f[0].split('|')[2] == lod and not f[0].endswith('|off')]


def used(v, faces):
    return v[sorted({i for f in faces for i in f[2]})]


def box(v, faces):
    p = used(v, faces)
    return [[round(float(a), 3) for a in p.min(0)], [round(float(a), 3) for a in p.max(0)]]


def rot_y(p, c, deg):                      # азимут: положительный угол уводит нос влево (+X)
    a = math.radians(deg)
    q = p - c
    return np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + c


def rot_x(p, c, deg):                      # положительный угол поднимает нос
    a = math.radians(deg)
    q = p - c
    return np.stack([q[:, 0], q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), -q[:, 1] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + c


# ---------- что на RHS M1152 снимается под орудийную установку ----------
DROP = ('m1152_tent', 'm1152_top', 'm1152_bench', 'supply', 'sparewheel', 'iff_kit2', 'dwf_kit',
        'antennas', 'antena1', 'antena1_2', 'antena1_3', 'antena1_4', 'antena2', 'antena2_2', 'antena2_3', 'antena2_4')


def carrier_faces(v, faces):
    """Кронштейн запаски за бортом кузова не отделён костью: связные куски hull за кормой выше 1 м."""
    key = lambda i: tuple(np.round(v[i], 3))
    par = {}

    def find(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    own = [f for f in faces if node(f) == 'hull']
    for f in own:
        for i in f[2][1:]:
            par[find(key(i))] = find(key(f[2][0]))
    comp = {}
    for f in own:
        comp.setdefault(find(key(f[2][0])), []).append(f)
    out = set()
    for fs in comp.values():
        p = used(v, fs)
        if p[:, 2].min() < -2.44 and p[:, 1].max() > 1.0:
            out |= {id(f) for f in fs}
    return out


def split_hull(v, faces):
    """-> остаётся, снимается, грани кронштейна запаски."""
    carrier = carrier_faces(v, faces)

    def whip(f):                            # средние звенья антенн остались в hull
        if node(f) != 'hull':
            return False
        c = used(v, [f]).mean(0)
        return c[1] > 1.5 and c[2] < -2.3 and abs(c[0]) > 0.9

    gone = lambda f: node(f) in DROP or id(f) in carrier or whip(f)
    return [f for f in faces if not gone(f)], [f for f in faces if gone(f)], [f for f in faces if id(f) in carrier]
