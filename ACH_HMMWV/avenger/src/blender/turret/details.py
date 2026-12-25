# Avenger: этап 3, детали башни поверх крупных форм этапа 2. Координаты замеров (X влево, Y вверх, Z вперёд).
# build(T) вызывается из turret.py; T — модуль turret. Помощники крепежа — hw.py LAV-AD.
import math
from mathutils import Vector
import shapes as S
import hw

T = None
AERIALS = {}                                 # кость -> (низ, верх) штыря
B, G = 'otocvez', 'otochlaven'


def V3(*a):
    return Vector(a)


def part(name):
    return next(o for _, n, o in S.PARTS if n == name)


def rect(a0, a1, b0, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def face(point, normal):
    """плоскость: point(a, b) -> точка в замерах."""
    n = Vector(normal).normalized()
    return hw.Surface(lambda a, b: (Vector(point(a, b)), n))


def side(x, s):
    return face(lambda z, y: (x, y, z), (s, 0, 0))


def back(z):
    return face(lambda x, y: (x, y, z), (0, 0, -1))


def front(z):
    return face(lambda x, y: (x, y, z), (0, 0, 1))


def top(y):
    return face(lambda x, z: (x, y, z), (0, 1, 0))


def panel(surf, bone, name, a0, a1, b0, b1, h=0.007, inset=0.020, r=0.0065):
    """накладная крышка с болтами по углам."""
    surf.plate(bone, name, rect(a0, a1, b0, b1), -0.004, h)
    surf.bolts(bone, name, [(a, b) for a in (a0 + inset, a1 - inset) for b in (b0 + inset, b1 - inset)], h=h, r=r)


def hinge(bone, name, a, b, r=0.009):
    """петля: три колена на одной оси."""
    A, E = Vector(a), Vector(b)
    for i, (u, v) in enumerate(((0.0, 0.32), (0.34, 0.66), (0.68, 1.0))):
        S.cyl(bone, 'tube_hinge_%s_%d' % (name, i), tuple(A.lerp(E, u)), tuple(A.lerp(E, v)), r if i == 1 else r * 0.92, seg=10)


def latch(surf, bone, name, a, b, w=0.030, l=0.052):
    """замок-защёлка: основание, язычок и ось."""
    surf.plate(bone, name + '_base', rect(a - w / 2, a + w / 2, b - l / 2, b), -0.003, 0.009)
    surf.plate(bone, name + '_tongue', rect(a - w * 0.32, a + w * 0.32, b - l * 0.12, b + l / 2), -0.003, 0.014)
    S.cyl(bone, name + '_tube', surf.point(a - w * 0.6, b - l * 0.12, 0.012), surf.point(a + w * 0.6, b - l * 0.12, 0.012), 0.0055, seg=8)


# ---------- остекление ----------
def canopy():
    path = T.TOP[1:]                                       # верх рамы по скосу и крыше
    for k in range(len(path) - 1):
        (z0, y0), (z1, y1) = path[k], path[k + 1]
        d = Vector((z1 - z0, y1 - y0))
        n = Vector((d.y, -d.x)).normalized()
        if n.y < 0:
            n = -n
        count = max(1, int(round(d.length / 0.115)))
        for i in range(count):
            t = (i + 0.5) / count
            z, y = z0 + d.x * t, y0 + d.y * t
            for s in (-1, 1):
                hw.bolt(B, 'canopy_%d_%d_%d' % (k, i, s > 0), (s * 0.529, y - n.y * 0.002, z - n.x * 0.002), (0, n.y, n.x), r=0.0075)
    for i, x in enumerate((-0.42, -0.28, -0.14, 0.0, 0.14, 0.28, 0.42)):
        hw.bolt(B, 'canopy_low_%d' % i, (x, 2.2075, -0.6075), (0, 0.862, 0.506), r=0.0075)
        hw.bolt(B, 'canopy_top_%d' % i, (x, 2.734, -1.685), (0, 1, 0), r=0.0075)
    for s, tag in ((1, 'l'), (-1, 'r')):
        # петли откидного фонаря спереди и замки сзади
        hinge(B, 'canopy_' + tag, (s * 0.395, 2.183, -0.553), (s * 0.482, 2.183, -0.553), r=0.012)
        S.box(B, 'canopy_leaf_' + tag, sorted((s * 0.405, s * 0.472)), (2.150, 2.184), (-0.556, -0.532))
        S.box(B, 'canopy_catch_' + tag, sorted((s * 0.500, s * 0.548)), (2.730, 2.752), (-1.700, -1.648))
        hw.handle(B, 'canopy_' + tag, (s * 0.545, 2.404, -0.945), (s * 0.545, 2.572, -1.233), 0.035, up=(0, 0.862, 0.506))
    # стеклоочиститель
    S.cyl(B, 'wiper_pivot', (0.110, 2.210, -0.615), (0.110, 2.248, -0.625), 0.016, seg=10)
    hw.sweep(B, 'wire_wiper_arm', [(0.110, 2.240, -0.624), (0.100, 2.262, -0.668), (0.020, 2.386, -0.892)], 0.0055, seg=8)
    hw.sweep(B, 'wire_wiper_blade', [(-0.130, 2.379, -0.892), (0.170, 2.379, -0.892)], 0.0075, seg=8)


# ---------- борта кабины ----------
def walls():
    for s, tag in ((1, 'l'), (-1, 'r')):
        w = side(s * T.WALL, s)
        # крепёж вдоль верха по скосу, вдоль пола и по кормовому углу
        line = [(z, y - 0.048) for z, y in T.TOP[1:]]
        for k in range(len(line) - 1):
            (z0, y0), (z1, y1) = line[k], line[k + 1]
            count = max(1, int(round(math.dist(line[k], line[k + 1]) / 0.15)))
            w.bolts(B, 'wall_top_%s_%d' % (tag, k), [(z0 + (z1 - z0) * (i + 0.5) / count, y0 + (y1 - y0) * (i + 0.5) / count)
                                                    for i in range(count)])
        w.bolts(B, 'wall_low_' + tag, [(-0.580 - 0.160 * i, 1.385) for i in range(10)])
        w.bolts(B, 'wall_rear_' + tag, [(-2.058, 1.480 + 0.180 * i) for i in range(7)])
        # косынки крепления у пола
        for k, (za, zb) in enumerate(((-0.490, -0.585), (-2.085, -1.985))):
            S.side(B, 'gusset_%s_%d' % (tag, k), [(za, 1.338), (zb, 1.338), (za, 1.465)], *sorted((s * 0.566, s * 0.588)))
            w.bolts(B, 'gusset_%s_%d' % (tag, k), [((za * 2 + zb) / 3, 1.385)], h=0.018)
    # дверь наводчика на левом борту
    d = side(T.WALL, 1)
    d.plate(B, 'door', rect(-1.345, -0.675, 1.470, 2.050), -0.004, 0.006)
    d.frame(B, 'door_frame_', rect(-1.368, -0.652, 1.447, 2.073), 0.024, -0.004, 0.012, step=1.0)
    d.bolts(B, 'door', [(z, y) for z in (-1.356, -1.010, -0.664) for y in (1.458, 2.062)], h=0.012)
    for k, y in enumerate((1.570, 1.950)):
        hinge(B, 'door_%d' % k, (0.590, y - 0.055, -1.345), (0.590, y + 0.055, -1.345), r=0.012)
    hw.handle(B, 'door', (0.576, 1.700, -0.735), (0.576, 1.860, -0.735), 0.045, up=(1, 0, 0))
    latch(d, B, 'latch_door', -0.800, 1.780, w=0.040, l=0.070)
    # лючок на правом борту и разъём
    r = side(-T.WALL, -1)
    panel(r, B, 'access_right', -0.980, -0.660, 1.870, 2.070)
    S.cyl(B, 'plug_right', (-0.566, 1.970, -1.130), (-0.598, 1.970, -1.130), 0.030, seg=12)
    S.cyl(B, 'plug_right_cap', (-0.594, 1.970, -1.130), (-0.610, 1.970, -1.130), 0.022, seg=8, exact=True)
    hw.sweep(B, 'wire_right', [(-0.588, 1.970, -1.155), (-0.590, 1.960, -1.300), (-0.588, 1.900, -1.450), (-0.580, 1.850, -1.640),
                               (-0.566, 1.840, -1.700)], 0.009)


# ---------- нос ----------
def nose_z(x):
    pts = T.NOSE
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0), (z1 - z0) / (x1 - x0)
    raise ValueError(x)


def nose():
    def project(x, y):
        z, k = nose_z(x)
        return V3(x, y, z), V3(-k, 0, 1).normalized()
    f = hw.Surface(project)
    for s, tag in ((1, 'l'), (-1, 'r')):
        x0, x1 = sorted((s * 0.085, s * 0.385))
        f.frame(B, 'nose_panel_frame_' + tag, rect(x0, x1, 1.500, 1.900), 0.016, -0.004, 0.007, step=0.05)
        f.bolts(B, 'nose_panel_' + tag, [(x, y) for x in (x0 + 0.030, x1 - 0.030) for y in (1.530, 1.870)])
    f.bolts(B, 'nose_low', [(-0.500 + 0.125 * i, 1.385) for i in range(9)])
    f.bolts(B, 'nose_top', [(-0.480 + 0.160 * i, 2.000) for i in range(7)])
    # лючок на капоте носа
    n = V3(0, 0.183, 0.100).normalized()
    hatch = face(lambda x, t: (x, 2.081 + 0.100 * t, -0.352 - 0.183 * t), (0, n.y, n.z))
    hatch.bolts(B, 'nose_hatch', [(x, t) for x in (-0.205, 0.205) for t in (0.14, 0.86)])
    for s, tag in ((1, 'l'), (-1, 'r')):
        hinge(B, 'nose_' + tag, (s * 0.085, 2.190, -0.538), (s * 0.185, 2.190, -0.538), r=0.009)
    hw.handle(B, 'nose_hatch', hatch.point(-0.080, 0.22, 0.0), hatch.point(0.080, 0.22, 0.0), 0.028, up=tuple(n))


# ---------- крыша ----------
def roof():
    t = top(2.735)
    panel(t, B, 'roof_vent', -0.300, -0.110, -1.990, -1.860)
    for i in range(4):
        S.box(B, 'roof_vent_slat_%d' % i, (-0.280, -0.130), (2.740, 2.752), (-1.975 + 0.030 * i, -1.963 + 0.030 * i))
    for s in (-1, 1):
        hw.lug(B, 'lug_roof_%d' % (s > 0), (s * 0.470, 2.733, -1.840), (0, 1, 0), (0, 0, 1), r=0.030, th=0.014)
    # датчик ветра на стойке
    S.cyl(B, 'sensor_cap', (0.0, 2.732, -1.810), (0.0, 2.752, -1.810), 0.070)
    hw.bolt_ring(B, 'sensor_cap', (0.0, 2.752, -1.810), (0, 1, 0), 0.052, 6, r=0.0065, h=0.0045)
    S.cyl(B, 'sensor_mast', (0.0, 2.748, -1.810), (0.0, 2.875, -1.810), 0.010, seg=8, exact=True)
    S.stack(B, 'sensor_head', (0.0, 2.870, -1.810), (0, 1, 0), [(0, 0.018), (0.030, 0.026), (0.055, 0.018)], seg=10)
    t.bolts(B, 'roof_edge', [(x, -2.050) for x in (-0.42, -0.21, 0.0, 0.21, 0.42)])


# ---------- кормовой блок ----------
def rear():
    # крышка датчика и ручки на верхнем ящике
    hw.ring(B, 'sensor_bezel', (-0.015, 2.515, -2.598), (0, 0, -1), 0.158, 0.135, 0.018, seg=40)
    hw.bolt_ring(B, 'sensor_bezel', (-0.015, 2.515, -2.616), (0, 0, -1), 0.147, 8, start=22.5, r=0.0065, h=0.0045)
    for s, x in enumerate((-0.172, 0.142)):
        hw.handle(B, 'sensor_%d' % s, (x, 2.680, -2.460), (x, 2.680, -2.230), 0.048, r=0.009)
    for s, tag in ((1, 'l'), (-1, 'r')):
        f = side(0.192 if s > 0 else -0.222, s)
        f.bolts(B, 'sensor_side_' + tag, [(z, y) for z in (-2.560, -2.130) for y in (2.400, 2.640)])
    # нижний ящик: две крышки сзади с петлями и замками, жалюзи
    bk = back(-2.610)
    for s, tag, (a, b) in ((0, 'r', (-0.470, -0.030)), (1, 'l', (0.030, 0.470))):
        panel(bk, B, 'low_lid_' + tag, a, b, 1.420, 1.875, h=0.008, inset=0.028)
        for k, x in enumerate((a + 0.090, b - 0.090)):
            hinge(B, 'low_%s_%d' % (tag, k), (x - 0.045, 1.408, -2.618), (x + 0.045, 1.408, -2.618), r=0.011)
            latch(bk, B, 'latch_low_%s_%d' % (tag, k), x, 1.884)
    for i in range(6):
        bk.plate(B, 'louvre_%d' % i, rect(0.110, 0.390, 1.500 + 0.042 * i, 1.518 + 0.042 * i), 0.004, 0.022)
    hw.handle(B, 'low_lid', (-0.330, 1.640, -2.616), (-0.170, 1.640, -2.616), 0.042, up=(0, 0, -1))
    # левый бок нижнего ящика
    panel(side(0.500, 1), B, 'low_side', -2.540, -2.230, 1.580, 1.800)
    # шестерня: крепёж ступицы
    hw.bolt_ring(B, 'gear', (-0.542, 1.600, -2.385), (-1, 0, 0), 0.042, 5, r=0.0075)
    side(-0.528, -1).bolts(B, 'gear_rim', [(-2.385 + 0.100 * math.cos(a), 1.600 + 0.100 * math.sin(a))
                                          for a in (math.radians(30 + 60 * i) for i in range(6))])
    # отверстия облегчения в раскосах
    for s, tag in ((1, 'l'), (-1, 'r')):
        o = part('strut_' + tag)
        for i in range(5):
            t = (i + 0.75) / 5.5
            z, y = -2.112 + (-2.528 + 2.112) * t, 2.372 + (1.862 - 2.372) * t
            T.carve(o, lambda: S.cyl('tool', 'h', (s * 0.50, y, z), (s * 0.62, y, z), 0.019, seg=12, exact=True))
        S.cyl(B, 'strut_top_%s' % tag, (s * 0.540, 2.372, -2.112), (s * 0.578, 2.372, -2.112), 0.024, seg=12)
    # ящики: крышки, замки, разъёмы и кабели
    rr = back(-2.440)
    panel(rr, B, 'box_r_lid', -0.505, -0.335, 2.020, 2.370)
    latch(rr, B, 'latch_box_r', -0.420, 2.385)
    hw.handle(B, 'box_r', (-0.480, 2.450, -2.300), (-0.360, 2.450, -2.300), 0.036, r=0.008)
    mid = back(-2.570)
    for i, x in enumerate((-0.235, -0.135, -0.035)):
        mid.plate(B, 'conn_flange_%d' % i, rect(x - 0.033, x + 0.033, 2.100, 2.166), -0.003, 0.006)
        S.cyl(B, 'conn_%d' % i, (x, 2.133, -2.572), (x, 2.133, -2.610), 0.024, seg=12)
        S.cyl(B, 'conn_nut_%d' % i, (x, 2.133, -2.604), (x, 2.133, -2.624), 0.017, seg=8, exact=True)
        hw.sweep(B, 'wire_conn_%d' % i, [(x, 2.133, -2.618), (x, 2.110, -2.638), (x + 0.012, 2.030, -2.636), (x + 0.018, 1.950, -2.596),
                                          (x + 0.018, 1.925, -2.570)], 0.012)
    panel(mid, B, 'box_mid_lid', -0.270, 0.055, 2.200, 2.335)
    bl = back(-2.530)
    panel(bl, B, 'box_l_lid', 0.180, 0.460, 1.995, 2.235)
    hw.sweep(B, 'wire_box_l', [(0.300, 2.262, -2.480), (0.280, 2.340, -2.500), (0.210, 2.400, -2.520), (0.185, 2.420, -2.520)], 0.012)
    top(2.270).bolts(B, 'box_l_top', [(x, z) for x in (0.190, 0.320) for z in (-2.490, -2.130)])


def whip(bone, base, top_y):
    """штырь антенны: пружинное основание и прут; кость aerial_*."""
    a, d = Vector(base), Vector((0, 1, 0))
    length = top_y - a.y
    S.stack(bone, bone + '_spring', tuple(a - d * 0.006), tuple(d), [(0, 0.013), (0.012, 0.018), (0.075, 0.012), (0.100, 0.009)], seg=10)
    S.cyl(bone, bone + '_wire_low', tuple(a + d * 0.095), tuple(a + d * 0.42), 0.0070, seg=8, exact=True)
    S.cyl(bone, bone + '_wire', tuple(a + d * 0.414), tuple(a + d * length), 0.0048, 0.0032, seg=6, exact=True)
    S.cyl(bone, bone + '_wire_tip', tuple(a + d * (length - 0.004)), tuple(a + d * (length + 0.018)), 0.0080, seg=8, exact=True)
    AERIALS[bone] = (tuple(a), tuple(a + d * length))


def antennas():
    AERIALS.clear()
    for bone, (x, y, z), top_y in (('aerial_1', (-0.500, 2.610, -2.500), 5.80), ('aerial_2', (0.400, 2.820, -2.149), 6.00)):
        hw.ring(B, 'antenna_nut_' + bone, (x, y - 0.052, z), (0, 1, 0), 0.030, 0.015, 0.014, seg=8)
        whip(bone, (x, y, z), top_y)
    hw.bolt_ring(B, 'antenna_bracket', (-0.500, 2.452, -2.500), (0, 1, 0), 0.042, 4, start=45, r=0.0055, h=0.004)


# ---------- короб патронов ----------
def ammo_box():
    f = side(-0.765, -1)
    for k, z in enumerate((-1.200, -0.720)):
        latch(f, B, 'latch_ammo_%d' % k, z, 1.728, w=0.045, l=0.075)
        f.plate(B, 'ammo_rib_%d' % k, rect(z - 0.016, z + 0.016, 1.430, 1.660), -0.003, 0.010)
    f.bolts(B, 'ammo_face', [(z, y) for z in (-1.315, -0.960, -0.610) for y in (1.440, 1.640)])
    hinge(B, 'ammo', (-0.585, 1.750, -1.200), (-0.585, 1.750, -0.720), r=0.010)
    hw.handle(B, 'ammo', (-0.690, 1.752, -1.010), (-0.690, 1.752, -0.885), 0.032, r=0.0075)
    for z in (-1.055, -0.840):
        hw.bolt(B, 'ammo_strap_%d' % round(-z * 100), (-0.745, 1.763, z), (0, 1, 0), r=0.008)
    back(-1.340).bolts(B, 'ammo_end', [(x, y) for x in (-0.750, -0.595) for y in (1.700,)])
    front(-0.585).bolts(B, 'ammo_nose', [(x, y) for x in (-0.750, -0.595) for y in (1.440, 1.710)])


# ---------- пусковые ----------
def pods():
    z0, z1 = T.POD_Z
    for s, tag, first in ((1, 'l', 1), (-1, 'r', 5)):
        cx, cy = s * sum(T.POD_X) / 2, sum(T.POD_Y) / 2
        holes = T.tube_centres(s)
        for n, (x, y) in enumerate(holes):
            hw.ring(G, 'collar_front_%s_%d' % (tag, n), (x, y, z1 - 0.002), (0, 0, 1), 0.083, T.TUBE_R - 0.001, 0.009, seg=32)
            hw.ring(G, 'collar_rear_%s_%d' % (tag, n), (x, y, z0 + 0.002), (0, 0, -1), 0.083, T.TUBE_R - 0.001, 0.009, seg=32)
            hw.ring(G, 'liner_%s_%d' % (tag, n), (x, y, z1 - 0.034), (0, 0, 1), T.TUBE_R + 0.001, 0.056, 0.008, seg=32)
        # торцы: крепёж по углам, средние накладки, разъём сзади
        for f, t in ((front(z1), 'f'), (back(z0), 'b')):
            f.bolts(G, 'pod_end_%s_%s' % (tag, t), [(cx + a * 0.214, cy + b * 0.196) for a in (-1, 1) for b in (-1, 1)], r=0.0100)
            f.bolts(G, 'pod_mid_%s_%s' % (tag, t), [(cx + a, cy + b) for a, b in ((-0.212, 0), (0.212, 0), (0, 0.208), (0, -0.208))],
                    r=0.0085)
        f = front(z1)
        f.plate(G, 'pod_badge_%s' % tag, rect(cx - 0.015, cx + 0.015, cy - 0.050, cy + 0.050), -0.003, 0.006)
        b = back(z0)
        panel(b, G, 'pod_socket_%s' % tag, cx - 0.026, cx + 0.026, cy - 0.052, cy + 0.052, h=0.012, inset=0.012, r=0.0055)
        S.cyl(G, 'pod_plug_%s' % tag, (cx, cy, z0 - 0.008), (cx, cy, z0 - 0.034), 0.018, seg=12)
        # борт: лючки в трёх секциях с замками
        outer = side(s * (T.POD_X[1] - 0.008), s)
        for k, (a, e) in enumerate(((-2.265, -1.855), (-1.725, -1.275), (-1.145, -0.735))):
            panel(outer, G, 'pod_lid_%s_%d' % (tag, k), a, e, 2.405, 2.665, h=0.006)
            latch(outer, G, 'latch_pod_%s_%d' % (tag, k), (a + e) / 2, 2.684, w=0.040, l=0.056)
            hinge(G, 'pod_%s_%d' % (tag, k), (s * 1.134, 2.392, a + 0.070), (s * 1.134, 2.392, e - 0.070), r=0.009)
        # ручки и крепёж сверху
        for k, z in enumerate((-2.040, -0.960)):
            hw.handle(G, 'pod_%s_%d' % (tag, k), (cx, 2.762, z - 0.085), (cx, 2.762, z + 0.085), 0.040, r=0.009)
        t = top(2.762)
        t.bolts(G, 'pod_top_%s' % tag, [(s * x, z) for x in (0.700, 1.070) for z in (-2.250, -1.870, -1.710, -1.290, -1.130, -0.750)])
        # щека: крышка оси и крепёж
        S.cyl(G, 'axle_cap_%s' % tag, (s * 0.630, T.EL[0], T.EL[1]), (s * 0.652, T.EL[0], T.EL[1]), 0.052)
        hw.bolt_ring(G, 'axle_%s' % tag, (s * 0.634, T.EL[0], T.EL[1]), (s, 0, 0), 0.040, 6, r=0.0060, h=0.0045)
        side(s * 0.634, s).bolts(G, 'mount_%s' % tag, [(z, y) for z in (-2.060, -1.780) for y in (1.930, 2.200)], r=0.0085)
        # содержимое труб: головка спереди, поршень и крышка сзади — на своей кости
        for n, (x, y) in enumerate(holes):
            bone = 'av_stg%d' % (first + n)
            tg = '%s_%d' % (tag, n)
            S.cyl(bone, 'missile_body_' + tg, (x, y, z1 - 0.150), (x, y, z1 - 0.055), 0.050, 0.047, seg=20, exact=True)
            S.cyl(bone, 'missile_sabot_' + tg, (x, y, z1 - 0.140), (x, y, z1 - 0.125), T.TUBE_R + 0.0005, seg=32, exact=True)
            S.stack(bone, 'glass_seeker_' + tg, (x, y, z1 - 0.058), (0, 0, 1),
                    [(0, 0.043), (0.018, 0.038), (0.032, 0.026), (0.040, 0.008)], seg=16, exact=True)
            S.cyl(bone, 'cap_' + tg, (x, y, z0 + 0.004), (x, y, z0 + 0.014), 0.065, seg=32, exact=True)
            S.stack(bone, 'cap_boss_' + tg, (x, y, z0 + 0.005), (0, 0, -1), [(0, 0.026), (0.006, 0.026), (0.011, 0.016)], seg=10, exact=True)
            for k, (w, h) in enumerate(((0.116, 0.010), (0.010, 0.116))):
                S.box(bone, 'cap_web_%s_%d' % (tg, k), (x - w / 2, x + w / 2), (y - h / 2, y + h / 2), (z0 - 0.001, z0 + 0.006))


# ---------- M3P ----------
def jacket(x, y, z0, rows, ro, ri, n=24, hole=0.024, web=0.023):
    """перфорированный кожух одним замкнутым телом: сетка ячеек, в рядах отверстий по 6 окон шириной 2 ячейки.
    Ряды окон разделены сплошными поясами, поэтому окна не касаются углами."""
    zs, kinds = [z0, z0 + web], [None]
    for r in range(rows):
        zs += [zs[-1] + hole, zs[-1] + hole + web]
        kinds += [r, None]
    solid = lambda i, k: kinds[k] is None or (i - 2 * (kinds[k] % 2)) % 4 >= 2
    verts, faces, index = [], [], {}

    def v(i, k, outer):
        key = (i % n, k, outer)
        if key not in index:
            a, r = 2 * math.pi * (i % n) / n, ro if outer else ri
            index[key] = len(verts)
            verts.append((x + r * math.cos(a), y + r * math.sin(a), zs[k]))
        return index[key]
    for k in range(len(kinds)):
        for i in range(n):
            if not solid(i, k):
                continue
            for o in (True, False):
                faces.append([v(i, k, o), v(i + 1, k, o), v(i + 1, k + 1, o), v(i, k + 1, o)])
            # стенки на границе с окном и на торцах
            for j, edge in (((i - 1) % n, ((i, k), (i, k + 1))), ((i + 1) % n, ((i + 1, k), (i + 1, k + 1)))):
                if not solid(j, k):
                    (a0, b0), (a1, b1) = edge
                    faces.append([v(a0, b0, True), v(a1, b1, True), v(a1, b1, False), v(a0, b0, False)])
            for j, row in ((k - 1, k), (k + 1, k + 1)):
                if j < 0 or j >= len(kinds) or not solid(i, j):
                    faces.append([v(i, row, True), v(i + 1, row, True), v(i + 1, row, False), v(i, row, False)])
    S.solid(G, 'mg_jacket', verts, faces)


def mg():
    x, y = T.MG
    hw.ring(G, 'jacket_flange', (x, y, -1.415), (0, 0, 1), 0.050, 0.022, 0.042, seg=24)
    jacket(x, y, -1.375, rows=5, ro=0.036, ri=0.029)
    hw.ring(G, 'jacket_band', (x, y, -1.140), (0, 0, 1), 0.041, 0.028, 0.014, seg=24)
    # передняя стенка коробки: обойма ствола и накладка
    f = front(-1.400)
    hw.ring(G, 'mg_collar', (x, y, -1.403), (0, 0, 1), 0.066, 0.049, 0.014, seg=24)
    f.bolts(G, 'mg_face', [(a, b) for a in (-1.105, -0.755) for b in (2.005, 2.220)], r=0.0085)
    panel(f, G, 'mg_port', -0.845, -0.755, 2.050, 2.130, h=0.006, inset=0.014, r=0.0055)
    # крышка приёмника сверху с петлями и замком
    t = top(2.245)
    panel(t, G, 'mg_cover', -1.085, -0.785, -2.300, -1.580, h=0.014, inset=0.030)
    for k, z in enumerate((-2.160, -1.720)):
        hinge(G, 'mg_%d' % k, (-1.092, 2.256, z - 0.055), (-1.092, 2.256, z + 0.055), r=0.010)
    latch(t, G, 'latch_mg', -0.800, -1.960, w=0.040, l=0.060)
    t.plate(G, 'mg_sight_rib', rect(-0.945, -0.915, -2.250, -1.630), 0.010, 0.030)
    # наружный борт: рукоять перезаряжания и крепёж
    out = side(-1.130, -1)
    out.plate(G, 'mg_slot', rect(-2.140, -1.660, 2.130, 2.158), -0.003, 0.005)
    S.cyl(G, 'mg_charger_pin', (-1.126, 2.144, -1.920), (-1.162, 2.144, -1.920), 0.010, seg=8, exact=True)
    S.cyl(G, 'mg_charger_knob', (-1.158, 2.144, -1.920), (-1.190, 2.144, -1.920), 0.022, seg=12)
    out.bolts(G, 'mg_side', [(z, b) for z in (-2.350, -1.960, -1.470) for b in (2.020, 2.210)], r=0.0085)
    low = side(-1.120, -1)
    low.bolts(G, 'mg_low_side', [(z, 1.945) for z in (-2.170, -1.900, -1.620)])
    # гильзоотвод снизу и электроспуск сзади
    b = top(1.790)
    S.box(G, 'mg_eject', (-0.985, -0.865), (1.755, 1.795), (-1.930, -1.740))
    hw.ring(G, 'mg_eject_lip', (-0.925, 1.757, -1.835), (0, -1, 0), 0.062, 0.046, 0.010, seg=16)
    S.box(G, 'mg_solenoid', (-1.020, -0.850), (2.040, 2.170), (-2.475, -2.438))
    S.cyl(G, 'mg_solenoid_plug', (-0.935, 2.105, -2.470), (-0.935, 2.105, -2.500), 0.022, seg=12)
    hw.sweep(G, 'wire_mg', [(-0.935, 2.105, -2.496), (-0.915, 2.095, -2.522), (-0.860, 2.065, -2.528), (-0.800, 2.045, -2.505),
                            (-0.790, 2.040, -2.438)], 0.010)


# ---------- оптика ----------
def optics():
    for tag, (x, y), ro, z in (('flir', T.FLIR, 0.106, -1.540), ('lrf', T.LRF, 0.074, -1.540)):
        hw.ring(G, 'lens_flange_' + tag, (x, y, z), (0, 0, 1), ro + 0.016, ro - 0.004, 0.012, seg=32)
        hw.bolt_ring(G, 'lens_' + tag, (x, y, z + 0.012), (0, 0, 1), ro + 0.008, 6, start=30, r=0.0058, h=0.004)
    # козырёк тепловизора
    x, y = T.FLIR
    arc = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
           for r, angles in ((0.1155, range(35, 146, 11)), (0.1045, range(145, 34, -11))) for a in angles]
    S.section(G, 'lens_hood', arc, -1.478, -1.405)
    t = top(2.245)
    panel(t, G, 'optic_cover', 0.660, 1.090, -1.900, -1.600, h=0.010, inset=0.028)
    hw.handle(G, 'optic', (0.820, 2.253, -1.750), (0.940, 2.253, -1.750), 0.030, r=0.0075)
    panel(side(1.120, 1), G, 'optic_side', -1.900, -1.620, 1.950, 2.180)
    front(-1.540).bolts(G, 'optic_face', [(a, b) for a, b in ((0.652, 1.910), (1.100, 1.910), (0.652, 2.222), (0.880, 2.222),
                                                              (0.880, 1.910))])
    top(1.892).bolts(G, 'optic_tray', [(a, b) for a in (0.650, 0.870, 1.095) for b in (-1.440, -2.040)])
    b = back(-1.970)
    b.plate(G, 'optic_conn_base', rect(0.700, 0.820, 1.960, 2.050), -0.003, 0.008)
    S.cyl(G, 'optic_conn', (0.760, 2.005, -1.975), (0.760, 2.005, -2.012), 0.026, seg=12)
    hw.sweep(G, 'wire_optic', [(0.760, 2.005, -2.008), (0.752, 1.990, -2.045), (0.700, 1.980, -2.075), (0.640, 2.010, -2.080),
                               (0.625, 2.080, -2.060)], 0.014)


# ---------- погон ----------
def ring_bolts():
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20
        hw.bolt(B, 'ring_%02d' % i, (0.545 * math.cos(a), 1.313, T.AZ + 0.545 * math.sin(a)), (0, 1, 0), r=0.0095)


# фаски крупным телам (shapes.finalize их пропускает или ставит меньше)
CHAMFERS = [(r'rear_low', 0.014), (r'sensor_box', 0.012), (r'rear_box_(r|mid|l)', 0.009), (r'ammo_box', 0.010),
            (r'mg_housing|mg_low', 0.008), (r'optic_body', 0.008), (r'wall_(l|r)', 0.005), (r'roof', 0.006),
            (r'mount_(l|r)|saddle_(l|r)', 0.004), (r'hub_(l|r)', 0.008), (r'rear_shelf', 0.005), (r'ammo_lid', 0.003),
            (r'floor|skirt_.*', 0.005)]
# мелочь, которой фаска не нужна: удваивает треугольники и не видна; тела после вычитаний
PLAIN = (r'ring_.*|pod_(l|r)|collar_.*|liner_.*|missile_.*|cap_.*|glass_.*|wiper_.*|mg_jacket|.*_(base|tongue|tube|flange)|'
         r'latch_.*|conn_.*|louvre_.*|roof_vent_slat_.*|gusset_.*|canopy_(leaf|catch)_.*|sensor_(cap|mast|head|bezel)|'
         r'lens_.*|jacket_.*|nose_hatch|aerial_.*|strut_.*')


def build(turret):
    global T
    T = turret
    canopy()
    walls()
    nose()
    roof()
    rear()
    antennas()
    ammo_box()
    pods()
    mg()
    optics()
    ring_bolts()


def finish():
    hw.finalize(CHAMFERS, PLAIN)
