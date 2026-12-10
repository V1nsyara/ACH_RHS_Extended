# Этап 3: боеукладка 120 мм в отсеке (решение пользователя): вертикальные стойки в обоих задних углах и лежачие
# тубусы на обеих бортовых полках вместо ящиков RHS с прорезью. Свои мины и крепления; кость stow (неподвижна).
# Координаты замеров (X влево, Y вверх, Z вперёд).
import math
from mathutils import Vector

import hw
from roof import band
S = hw.S

LEN = 0.660                                            # мина с хвостовиком и взрывателем
FLOOR, SHELF = 0.815, 1.257                            # пол отсека и верх бортовой полки RHS
# задние углы: 3 × 3 мины стоя на стабилизаторах
CORNER_X = (0.453, 0.581, 0.709)
CORNER_Z = (-2.972, -2.844, -2.716)
# борта: тубусы вдоль машины, открыты вперёд; ряды 3 + 3 + 2
TUBE_X = (0.885, 1.035, 1.185)
TUBE_Y = (SHELF + 0.086, SHELF + 0.235, SHELF + 0.384)
TUBE_Z = (-2.310, -1.690)
TUBE_RO, TUBE_RI = 0.072, 0.0645

CHAMFERS = []
PLAIN = r'^(corner_(socket|clip)|ammo_(collar|foot))_'     # кольца обойм и обечайки тубусов без фасок
ROUNDS = []                                            # (имя, хвост, ось) — для проверок и конфига


def tubes():
    """места тубусов одного борта: [(|x|, y)]."""
    return [(x, y) for j, y in enumerate(TUBE_Y) for i, x in enumerate(TUBE_X) if not (j == 2 and i == 2)]


def mina(bone, name, tail, axis, full=True):
    """120-мм мина: хвостовик со стабилизатором и дополнительными зарядами, корпус, поясок, взрыватель.
    full=False — только то, что торчит из тубуса."""
    d = Vector(axis).normalized()
    T = Vector(tail)
    p = lambda s: tuple(T + d * s)
    ROUNDS.append((name, tuple(tail), tuple(d)))
    if full:
        S.cyl(bone, name + '_primer', p(0.0), p(0.020), 0.0195, seg=12, exact=True)
        S.cyl(bone, name + '_boom', p(0.016), p(0.168), 0.0205, seg=12, exact=True)
        S.cyl(bone, name + '_charge', p(0.092), p(0.142), 0.0325, seg=12, exact=True)
        u = d.orthogonal().normalized()
        v = d.cross(u)
        for k in range(8):
            a = 2 * math.pi * k / 8
            r, q = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
            prof = ((0.018, 0.001), (0.057, 0.001), (0.057, 0.055), (0.018, 0.094))
            S.loft(bone, '%s_fin%d' % (name, k), [[tuple(T + d * s + r * x + q * w) for x, s in prof] for w in (-0.0022, 0.0022)])
        S.stack(bone, name + '_body', tuple(T), d, [(0.150, 0.022), (0.178, 0.040), (0.232, 0.055), (0.285, 0.060), (0.405, 0.060),
                                                     (0.468, 0.0545), (0.536, 0.041), (0.580, 0.0285)], seg=20, exact=True)
        S.stack(bone, name + '_band', tuple(T), d, [(0.322, 0.0612), (0.338, 0.0612)], seg=20, exact=True)
    else:
        S.stack(bone, name + '_body', tuple(T), d, [(0.500, 0.0495), (0.538, 0.0405), (0.580, 0.0285)], seg=20, exact=True)
    S.stack(bone, name + '_fuze', tuple(T), d, [(0.574, 0.0265), (0.598, 0.0235), (0.606, 0.0190), (0.648, 0.0118), (LEN, 0.0058)], seg=16, exact=True)


def corner(side):
    t = 'l' if side > 0 else 'r'
    X = lambda x: side * x
    bx = lambda n, x, y, z: S.box('stow', n + '_' + t, tuple(sorted((X(x[0]), X(x[1])))), y, z)
    z0, z1 = -3.042, -2.646
    bx('corner_base', (0.380, 0.777), (FLOOR - 0.003, FLOOR + 0.026), (z0, z1))
    base = FLOOR + 0.026
    for i, x in enumerate(CORNER_X):
        for j, z in enumerate(CORNER_Z):
            n = '%s%d%d' % (t, i, j)
            mina('stow', 'round_c' + n, (X(x), base + 0.001, z), (0, 1, 0))
            band('stow', 'corner_socket_' + n, (X(x), base, z), (0, 1, 0), -0.002, 0.022, 0.0668, 0.0600, seg=20)
            band('stow', 'corner_clip_' + n, (X(x), 1.122, z), (0, 1, 0), 0.0, 0.032, 0.0666, 0.0608, seg=20)
    posts = [(x, z) for x in (0.385, 0.771) for z in (z0 + 0.006, z1 - 0.006)]
    for k, (x, z) in enumerate(posts):
        bx('corner_post%d' % k, (x - 0.006, x + 0.006), (base - 0.004, 1.164), (z - 0.006, z + 0.006))
        hw.bolt('stow', 'corner_post%d_%s' % (k, t), (X(x), 1.164, z), (0, 1, 0), r=0.0055)
        hw.bolt('stow', 'corner_foot%d_%s' % (k, t), (X(x + (0.022 if x < 0.5 else -0.022)), base, z), (0, 1, 0), r=0.008)
    for k, z in enumerate((z0 + 0.004, z1 - 0.004)):                    # планки обоймы проходят мимо мин
        bx('corner_side%d' % k, (0.385, 0.774), (1.126, 1.150), (z - 0.003, z + 0.003))
    for k, x in enumerate((0.387, 0.774)):
        bx('corner_end%d' % k, (x - 0.003, x + 0.003), (1.126, 1.150), (z0 + 0.004, z1 - 0.004))
    # крепление к стенке под бортовой полкой и пряжка стяжного ремня спереди
    for k, z in enumerate((z0 + 0.06, z1 - 0.06)):
        bx('corner_wall%d' % k, (0.772, 0.787), (1.118, 1.158), (z - 0.016, z + 0.016))
    bx('corner_buckle', (0.556, 0.610), (1.120, 1.156), (z1 - 0.004, z1 + 0.012))


def side_rack(side):
    t = 'l' if side > 0 else 'r'
    X = lambda x: side * x
    bx = lambda n, x, y, z: S.box('stow', n + '_' + t, tuple(sorted((X(x[0]), X(x[1])))), y, z)
    za, zb = TUBE_Z
    L = zb - za
    for k, (x, y) in enumerate(tubes()):
        n = '%s%d' % (t, k)
        a = (X(x), y, za)
        S.tube('stow', 'ammo_tube_' + n, a, (X(x), y, zb), TUBE_RO, TUBE_RI, L - 0.022, seg=24)
        band('stow', 'ammo_collar_' + n, a, (0, 0, 1), L - 0.030, L + 0.001, 0.0748, TUBE_RI + 0.0005)
        band('stow', 'ammo_foot_' + n, a, (0, 0, 1), -0.002, 0.026, 0.0748, TUBE_RO - 0.001)
        S.cyl('stow', 'ammo_cap_' + n, (X(x), y, za - 0.010), (X(x), y, za + 0.004), 0.030, seg=14)
        mina('stow', 'round_s' + n, (X(x), y, za + 0.010), (0, 0, 1), full=False)
    for j, z in enumerate((za + 0.085, zb - 0.095)):
        for i, y in enumerate(TUBE_Y):
            wide = 1.258 if i < 2 else 1.126
            bx('rack_slat%d%d' % (j, i), (0.800, wide), (y - 0.0835, y - 0.0715), (z - 0.018, z + 0.018))
        bx('rack_post%d' % j, (0.798, 0.813), (SHELF - 0.003, TUBE_Y[2] + 0.086), (z - 0.016, z + 0.016))
        bx('rack_post_in%d' % j, (1.110, 1.126), (TUBE_Y[1] + 0.073, TUBE_Y[2] + 0.086), (z - 0.016, z + 0.016))
        bx('rack_top%d' % j, (0.798, 1.126), (TUBE_Y[2] + 0.0725, TUBE_Y[2] + 0.086), (z - 0.016, z + 0.016))
        bx('rack_foot%d' % j, (0.800, 1.258), (SHELF - 0.003, SHELF + 0.004), (z - 0.026, z + 0.026))
        for i, y in enumerate((TUBE_Y[0], TUBE_Y[1], TUBE_Y[2])):
            hw.bolt('stow', 'rack%d%d_%s' % (j, i, t), (X(0.798), y - 0.0775, z), (-side, 0, 0), r=0.0085)
        hw.bolt('stow', 'rack_top%d_%s' % (j, t), (X(0.96), TUBE_Y[2] + 0.086, z), (0, 1, 0), r=0.0085)
    # продольные связи
    for i, y in enumerate((SHELF + 0.006, TUBE_Y[2] + 0.079)):
        bx('rack_tie%d' % i, (0.799, 0.809), (y - 0.006, y + 0.006), (za + 0.085, zb - 0.095))


def build():
    ROUNDS.clear()
    for side in (1, -1):
        corner(side)
        side_rack(side)


def pivots():
    return {'rounds': {'total': len(ROUNDS), 'corners': sum(n.startswith('round_c') for n, _, _ in ROUNDS),
                       'sides': sum(n.startswith('round_s') for n, _, _ in ROUNDS), 'length': LEN}}
