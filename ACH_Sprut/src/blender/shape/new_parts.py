# Этап 2 «Спрут-СДМ»: крупные формы своих узлов — панорама на тумбе, модуль с ПКТМ, антенна, блок на маске,
# датчик на дуле, лапы мортирок, навесная броня корпуса и башни. Своя геометрия по размерам образца
# (замеры — ref_parts.js, ref_bars.js, ref_close.py); вершины образца не используются.
# Координаты донора: X влево, Y вверх от земли, Z вперёд, метры. Объект = «кость|имя».
# blender -b --factory-startup -P new_parts.py -- <OBJ донора этапа 1 (res 1)> <tubes.json> <выход.obj> <выход.json>
import json, math, os, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'ACH_Stryker', 'src', 'blender', 'turret'))
import shapes as S

donor_obj, tubes_json, out_obj, out_json = sys.argv[sys.argv.index('--') + 1:][:4]
S.reset()
PIVOTS = {}


# ---------- поверхность донора: куда ставить опоры ----------
def donor_tree(bones):
    verts, tris, keep = [], [], False
    for line in open(donor_obj, encoding='utf-8'):
        if line.startswith('v '):
            verts.append(Vector([float(a) for a in line.split()[1:4]]))
        elif line.startswith('o '):
            keep = line.split('|')[-1].strip() in bones
        elif line.startswith('f ') and keep:
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            tris.extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    return BVHTree.FromPolygons(verts, tris, epsilon=0.0)


TURRET = donor_tree({'otocvez'})
MANTLET = donor_tree({'autoloader'})
BARREL = donor_tree({'recoilhlaven'})
HULL = donor_tree({'hull'})


def ground(tree, p, direction=(0, -1, 0), default=None):
    """первое попадание луча из точки p по направлению; нет — default."""
    hit = tree.ray_cast(Vector(p), Vector(direction).normalized())[0]
    return hit if hit else (Vector(default) if default else None)


def bar(bone, name, p0, p1, width, thick, up=(0, 1, 0)):
    """прямоугольный пруток от p0 до p1: thick — по up, width — поперёк."""
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    u = Vector(up) - d * Vector(up).dot(d)
    u.normalize()
    w = d.cross(u)
    ring = lambda c: [tuple(c + w * sx * width / 2 + u * sy * thick / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return S.loft(bone, name, [ring(a), ring(b)])


def sheet(bone, name, points, normal, thick):
    """плоский лист: контур (точки), сдвиг на thick против нормали наружу."""
    n = Vector(normal).normalized()
    return S.loft(bone, name, [[tuple(Vector(p)) for p in points], [tuple(Vector(p) - n * thick) for p in points]])


def flat(points, normal):
    """спроецировать контур на среднюю плоскость с заданной нормалью."""
    n = Vector(normal).normalized()
    d = sum(n.dot(Vector(p)) for p in points) / len(points)
    return [tuple(Vector(p) - n * (n.dot(Vector(p)) - d)) for p in points]


def mx(p, s):
    return (p[0] * s, p[1], p[2])


# ================= панорама командира на тумбе (справа сзади) =================
PX, PZ = -0.964, -1.070
PIVOTS['pano_axis'] = [PX, 2.60, PZ]
PIVOTS['pano_camera'] = [-0.960, 3.060, -0.985]          # выше крыши головки: в окне (2,78) обзор слева закрывает модуль, на 3,02 — ручка ПКТ
# нижний корпус тумбы: сверху девятиугольник на y 2,40, низ скошен
HOUSING = [((-0.60, -0.97), 1.96), ((-0.99, -0.71), 1.96), ((-1.20, -0.98), 2.03), ((-1.21, -1.09), 2.06), ((-1.17, -1.20), 2.08),
           ((-1.10, -1.28), 2.09), ((-0.99, -1.32), 2.08), ((-0.87, -1.31), 2.06), ((-0.78, -1.25), 2.04)]
S.loft('otocvez', 'pano_housing', [[(x, y, z) for (x, z), y in HOUSING], [(x, 2.40, z) for (x, z), _ in HOUSING]])
S.stack('otocvez', 'pano_flange', (PX, 2.398, PZ), (0, 1, 0), [(0, 0.235), (0.022, 0.235)], seg=24)
S.stack('otocvez', 'pano_ring', (PX, 2.418, PZ), (0, 1, 0), [(0, 0.212), (0.140, 0.212), (0.148, 0.200), (0.162, 0.200)], seg=24)
# вращающаяся головка
S.stack('ach_pano_turret', 'pano_race', (PX, 2.581, PZ), (0, 1, 0), [(0, 0.207), (0.018, 0.207), (0.020, 0.180), (0.048, 0.180), (0.050, 0.192), (0.062, 0.192)], seg=24)
S.box('ach_pano_turret', 'pano_body', (-1.128, -0.806), (2.642, 2.915), (-1.228, -1.012))
S.box('ach_pano_turret', 'pano_window_frame', (-1.075, -0.850), (2.655, 2.900), (-1.014, -0.998))
S.box('ach_pano_turret', 'glass_pano', (-1.058, -0.866), (2.672, 2.886), (-1.000, -0.992))
for s, (x0, x1) in enumerate(((-1.130, -1.092), (-0.840, -0.802))):          # боковые козырьки окна
    S.side('ach_pano_turret', 'pano_hood_%d' % s, [(-1.014, 2.650), (-0.892, 2.650), (-0.985, 2.918), (-1.014, 2.918)], x0, x1)
S.box('ach_pano_turret', 'pano_roof', (-1.095, -0.838), (2.912, 2.940), (-1.250, -0.930))

# ================= дистанционный модуль с ПКТМ (слева сзади) =================
MX, MZ = 0.402, -1.030
PIVOTS['module_axis'] = [MX, 2.58, MZ]
PIVOTS['module_trunnion'] = [0.314, 2.930, -1.150]
PIVOTS['module_muzzle'] = [0.405, 2.970, -0.470]
# опора: клин от задней стенки башни (z около -0,96) под фланцем
S.side('otocvez', 'mod_bracket', [(-0.920, 2.432), (-1.122, 2.432), (-1.122, 2.282), (-1.020, 2.255), (-0.945, 2.195)], 0.312, 0.492)
S.stack('otocvez', 'mod_flange', (MX, 2.426, MZ), (0, 1, 0), [(0, 0.112), (0.044, 0.112)], seg=20)
S.stack('otocvez', 'mod_column', (MX, 2.468, MZ), (0, 1, 0), [(0, 0.070), (0.082, 0.070), (0.083, 0.100), (0.112, 0.100)], seg=18)
# поворотная вилка
S.stack('ach_mod_turret', 'mod_neck', (MX, 2.581, MZ), (0, 1, 0), [(0, 0.052), (0.018, 0.052)], seg=16)
S.box('ach_mod_turret', 'mod_yoke_base', (0.192, 0.520), (2.598, 2.778), (-1.108, -0.834))
S.side('ach_mod_turret', 'mod_yoke_sight', [(-1.108, 2.770), (-0.834, 2.740), (-0.880, 2.830), (-0.992, 2.975), (-1.030, 2.992), (-1.108, 2.992)], 0.192, 0.306)
S.side('ach_mod_turret', 'mod_yoke_arm', [(-1.108, 2.770), (-0.930, 2.770), (-1.050, 2.975), (-1.108, 2.975)], 0.496, 0.522)
# качающаяся часть: пулемёт (объём вместо ПКТМ RHS — этап 3), ствол, рукоятки, короб с лентой
S.loft('ach_mod_gun', 'mod_receiver', [
    [(0.330, 2.853, z), (0.486, 2.853, z), (0.470, 3.000, z), (0.350, 3.000, z)] for z in (-1.430, -0.900)] + [
    [(0.368, 2.920, -0.730), (0.444, 2.920, -0.730), (0.434, 2.996, -0.730), (0.378, 2.996, -0.730)]])
S.box('ach_mod_gun', 'mod_receiver_rear', (0.330, 0.486), (2.862, 2.992), (-1.522, -1.428))
S.cyl('ach_mod_gun', 'mod_barrel_tube', (0.406, 2.970, -0.740), (0.406, 2.970, -0.500), 0.012, seg=12)
S.cyl('ach_mod_gun', 'mod_barrel_flash_tube', (0.406, 2.970, -0.505), (0.406, 2.970, -0.470), 0.017, seg=12)
for s, x in enumerate((0.336, 0.478)):
    S.cyl('ach_mod_gun', 'mod_grip_handle_%d' % s, (x, 2.882, -1.558), (x, 2.990, -1.558), 0.010, seg=8)
    S.box('ach_mod_gun', 'mod_grip_arm_%d' % s, (x - 0.007, x + 0.007), (2.925, 2.945), (-1.556, -1.515))
S.cyl('ach_mod_gun', 'mod_trunnion', (0.300, 2.930, -1.150), (0.502, 2.930, -1.150), 0.024, seg=14)
AMMO = [(0.534, 2.585), (0.555, 2.570), (0.800, 2.580), (0.822, 2.615), (0.822, 2.885), (0.790, 2.915), (0.700, 2.992), (0.565, 2.992), (0.534, 2.965)]
S.loft('ach_mod_gun', 'mod_ammo_box', [[(x, y, z) for x, y in AMMO] for z in (-1.340, -1.105)])
S.box('ach_mod_gun', 'mod_ammo_lid', (0.560, 0.790), (2.600, 2.870), (-1.362, -1.338))
S.box('ach_mod_gun', 'mod_ammo_arm_link', (0.486, 0.540), (2.872, 2.938), (-1.330, -1.220))

# ================= толстая антенна справа (кость antena2 донора) =================
A0, A1 = Vector((-1.095, 2.395, -0.545)), Vector((-1.172, 3.560, -0.495))
ax = (A1 - A0).normalized()
foot = ground(TURRET, (A0.x, 2.8, A0.z))
fy = foot.y if foot else 2.37
S.stack('otocvez', 'antenna_mount', (A0.x, fy - 0.02, A0.z), (0, 1, 0), [(0, 0.058), (2.405 - fy + 0.02, 0.058)], seg=14)
S.stack('antena2', 'antenna_base', tuple(A0), ax, [(0, 0.052), (0.055, 0.052), (0.075, 0.036), (0.250, 0.017)], seg=14)
S.stack('antena2', 'antenna_whip_lower', tuple(A0 + ax * 0.245), ax, [(0, 0.012), (0.360, 0.012), (0.362, 0.021), (0.420, 0.021), (0.440, 0.016)], seg=10)
S.stack('antena2', 'antenna_whip_upper', tuple(A0 + ax * 0.680), ax, [(0, 0.016), (0.470, 0.014), (0.488, 0.006)], seg=10)
PIVOTS['antenna_base'] = list(A0)

# ================= блок на маске орудия (качается с орудием, кость autoloader) =================
top = max((ground(MANTLET, (x, 2.6, z)) or Vector((0, 2.17, 0))).y for x in (-0.02, 0.06) for z in (1.62, 1.75))
BY = max(2.212, top + 0.012)
S.loft('autoloader', 'mask_block', [[(x, y, z) for x, y in ((-0.032, BY), (0.090, BY), (0.090, BY + 0.095), (-0.032, BY + 0.095))] for z in (1.580, 1.862)] +
       [[(x, y, 1.908) for x, y in ((-0.020, BY + 0.004), (0.078, BY + 0.004), (0.078, BY + 0.091), (-0.020, BY + 0.091))]])
S.side('autoloader', 'mask_block_tail', [(1.540, BY + 0.062), (1.582, BY + 0.016), (1.582, BY + 0.072)], -0.006, 0.062)
for n, (z0, z1) in enumerate(((1.640, 1.690), (1.730, 1.786))):
    under = min((ground(MANTLET, (x, 2.6, z)) or Vector((0, 2.17, 0))).y for x in (-0.03, 0.08) for z in (z0, z1))
    S.box('autoloader', 'mask_block_foot_%d' % n, (-0.040, 0.092), (under - 0.012, BY + 0.003), (z0, z1))
for n, z in enumerate((1.675, 1.755, 1.832)):
    for x in (-0.042, 0.092):
        S.cyl('autoloader', 'mask_pin_bar_%d_%d' % (n, int(x > 0)), (x, BY + 0.062, z), (x, BY + 0.098, z), 0.009, seg=8)

# ================= датчик на дуле (кость recoilhlaven) =================
AXIS_Y, CZ = 2.010, 6.240                       # ось ствола и поясок донора
R0 = 0.108
S.stack('recoilhlaven', 'muzzle_band', (-0.01, AXIS_Y, CZ - 0.036), (0, 0, 1), [(0, 0.107), (0.006, 0.110), (0.066, 0.110), (0.072, 0.107)], seg=24)
S.box('recoilhlaven', 'muzzle_sensor_base', (-0.056, 0.036), (AXIS_Y + R0 - 0.012, AXIS_Y + R0 + 0.022), (CZ - 0.052, CZ + 0.040))
S.side('recoilhlaven', 'muzzle_sensor_head', [(CZ - 0.040, AXIS_Y + R0 + 0.020), (CZ + 0.034, AXIS_Y + R0 + 0.020), (CZ + 0.034, AXIS_Y + R0 + 0.058), (CZ - 0.010, AXIS_Y + R0 + 0.058)], -0.050, 0.030)
S.box('recoilhlaven', 'muzzle_sensor_foot', (-0.040, 0.020), (AXIS_Y - R0 - 0.026, AXIS_Y - R0 + 0.006), (CZ - 0.062, CZ + 0.060))
PIVOTS['muzzle_sensor'] = [-0.01, AXIS_Y + R0 + 0.04, CZ]

# ================= лапы дымовых мортирок на скулах =================
tubes = json.load(open(tubes_json, encoding='utf-8'))
NCHEEK = Vector((0.55, 0.74, 0.38)).normalized()
for k, t in tubes.items():
    mouth, axis = Vector(t['mouth']), Vector(t['axis'])
    s = 1 if mouth.x > 0 else -1
    n = Vector((NCHEEK.x * s, NCHEEK.y, NCHEEK.z))
    low = mouth - axis * (t['length'] - 0.004)          # дно трубы
    S.stack('otocvez', 'mortar%s_seat' % k, tuple(low - axis * 0.022), tuple(axis), [(0, 0.060), (0.026, 0.060)], seg=16)
    pts = []
    for along in (-0.012, 0.100):                       # две точки лапы вдоль трубы
        a = low + axis * along - Vector((0, 0.040, -0.030))
        hit = ground(TURRET, tuple(a + n * 0.15), tuple(-n))
        pts.append((a, hit - n * 0.012 if hit else a - n * 0.08))
    for side in (-0.030, 0.030):
        off = Vector((side, 0, 0))
        ring = [pts[0][0] + off, pts[1][0] + off, pts[1][1] + off, pts[0][1] + off]
        S.loft('otocvez', 'mortar%s_leg_%d' % (k, side > 0), [[tuple(p - off.normalized() * 0.006) for p in ring], [tuple(p + off.normalized() * 0.006) for p in ring]])

# ================= навесная броня корпуса (кость ach_armor) =================
H = 'ach_armor'
Z_REAR = -2.990                                          # корма донора (образец длиннее на 0,17)
SKIRT = [(Z_REAR, 1.050), (Z_REAR, 1.690), (2.510, 1.690), (3.270, 1.480), (3.270, 0.680), (-2.330, 0.680), (-2.330, 1.050)]
LOWER_Y = (0.645, 0.715, 0.787, 0.859, 0.931, 1.003, 1.075, 1.147)
UPPER_Y = (1.310, 1.372, 1.434, 1.496, 1.558, 1.620, 1.682)
SEGMENTS = [(Z_REAR, -1.880)] + [(c - 0.390, c + 0.390) for c in (-1.440, -0.610, 0.220, 1.050, 1.880, 2.695)]
JOINTS = (-2.975, -1.874, -1.830, -1.058, -1.002, -0.228, -0.172, 0.602, 0.652, 1.434, 1.484, 2.258, 2.306, 3.084)
MIDDLES = (-2.705, -2.300, -1.440, -0.610, 0.220, 1.050, 1.880, 2.695)
for s, side in ((1, 'l'), (-1, 'r')):
    S.side(H, 'skirt_%s' % side, SKIRT, *sorted((s * 1.700, s * 1.718)))
    # за ведущим колесом лист вырезан: у образца там только окантовка
    S.box(H, 'skirt_rear_bar_%s_v' % side, sorted((s * 1.704, s * 1.738)), (0.700, 1.060), (Z_REAR, Z_REAR + 0.016))
    S.box(H, 'skirt_rear_bar_%s_h' % side, sorted((s * 1.704, s * 1.738)), (0.680, 0.702), (Z_REAR, -2.300))
    # загнутый нос экрана
    nose = flat([mx(p, s) for p in ((1.712, 0.680, 3.270), (1.712, 1.480, 3.270), (1.525, 1.315, 3.870), (1.665, 0.680, 3.475))], (s * 0.95, 0.0, 0.30))
    sheet(H, 'skirt_nose_%s' % side, nose, (s * 0.95, 0.0, 0.30), 0.012)
    for n, (z0, z1) in enumerate(SEGMENTS):
        for i, y in enumerate(LOWER_Y):
            S.box(H, 'slat_bar_%s%d_lo%d' % (side, n, i), sorted((s * 1.951, s * 1.989)), (y - 0.006, y + 0.006), (z0 + 0.004, z1 - 0.004))
        for i, y in enumerate(UPPER_Y):
            S.box(H, 'slat_bar_%s%d_up%d' % (side, n, i), sorted((s * 1.891, s * 1.929)), (y - 0.006, y + 0.006), (z0 + 0.004, z1 - 0.004))
    for n, z in enumerate(JOINTS):
        S.box(H, 'slat_post_%s%d_lo' % (side, n), sorted((s * 1.953, s * 1.987)), (0.622, 1.280), (z - 0.005, z + 0.005))
        S.box(H, 'slat_post_%s%d_up' % (side, n), sorted((s * 1.893, s * 1.927)), (1.200, 1.690), (z - 0.005, z + 0.005))
        # кронштейн от листа к решётке (на этапе 3 — рамка с окном)
        high = z < -1.8 and not -1.84 < z < -1.80
        y0, y1 = (1.360, 1.640) if high else (1.200, 1.480)
        S.loft(H, 'slat_arm_%s%d' % (side, n), [[(s * x, y, zz) for x, y in ((1.716, y0), (1.716, y1), (1.915, y1), (1.915, y1 - 0.045))] for zz in (z - 0.008, z + 0.008)])
    for n, z in enumerate(MIDDLES):
        S.box(H, 'slat_mid_bar_%s%d_lo' % (side, n), sorted((s * 1.944, s * 1.976)), (0.640, 1.182), (z - 0.006, z + 0.006))
        S.box(H, 'slat_mid_bar_%s%d_up' % (side, n), sorted((s * 1.866, s * 1.894)), (1.285, 1.676), (z - 0.006, z + 0.006))
    # передняя клиновидная секция: прутья от решётки к загнутому носу экрана
    FRONT = ((0.650, 1.94, 1.82, 3.53), (0.723, 1.97, 1.77, 3.56), (0.810, 1.97, 1.76, 3.61), (0.892, 1.97, 1.74, 3.66), (0.973, 1.97, 1.72, 3.70),
             (1.050, 1.97, 1.71, 3.75), (1.118, 1.97, 1.69, 3.79), (1.186, 1.97, 1.67, 3.83), (1.253, 1.97, 1.66, 3.86), (1.318, 1.97, 1.66, 3.86),
             (1.385, 1.97, 1.66, 3.86), (1.450, 1.95, 1.69, 3.87))
    for i, (y, x0, x1, z1) in enumerate(FRONT):
        bar(H, 'slat_front_bar_%s%d' % (side, i), (s * x0, y, 3.112), (s * x1, y, z1), 0.033, 0.008)
    for i, (x, z, y0, y1) in enumerate(((1.945, 3.140, 0.650, 1.450), (1.905, 3.245, 0.650, 1.450), (1.822, 3.480, 0.650, 1.450))):
        bar(H, 'slat_front_post_bar_%s%d' % (side, i), (s * x, y0, z), (s * x, y1, z), 0.034, 0.010, up=(0, 0, 1))
    bar(H, 'slat_front_edge_bar_%s' % side, (s * 1.822, 0.645, 3.525), (s * 1.668, 1.455, 3.868), 0.034, 0.020, up=(0, 0, 1))
    for i, y in enumerate((0.695, 1.070, 1.420)):
        S.loft(H, 'slat_front_arm_%s%d' % (side, i), [[(s * x, y + dy, z) for x, z in ((1.712, 3.165), (1.715, 3.205), (1.915, 3.262), (1.915, 3.225))] for dy in (-0.010, 0.010)])
    # распорки экрана к борту корпуса
    for i, (z, y) in enumerate(((-2.975, 1.620), (-1.530, 1.620), (-0.890, 1.620), (0.565, 1.620), (1.440, 1.620), (2.355, 1.620), (2.945, 1.500), (-2.975, 1.505))):
        wall = ground(HULL, (s * 1.699, y, z), (-s, 0, 0), default=(s * 1.50, y, z))
        S.box(H, 'skirt_arm_%s%d' % (side, i), sorted((wall.x - s * 0.012, s * 1.704)), (y - 0.016, y + 0.016), (z - 0.028, z + 0.028))

# носовой лист и решётка перед ним
NOSE = [(0.000, 0.780, 3.570), (1.160, 0.780, 3.570), (1.160, 1.090, 3.780), (1.360, 1.140, 3.815), (1.330, 1.310, 3.930), (1.070, 1.332, 3.940), (0.000, 1.332, 3.940)]
NN = (0.0, -0.557, 0.830)
outline = NOSE + [(-x, y, z) for x, y, z in NOSE[-2:0:-1]]
sheet(H, 'nose_plate', flat(outline, NN), NN, 0.012)
UP = Vector((0.0, 0.830, 0.557))                      # «вверх» по плоскости носа


for i, (y, z, length) in enumerate(((0.590, 3.640, 2.18), (0.650, 3.680, 2.18), (0.710, 3.712, 2.18), (0.770, 3.750, 2.18), (0.822, 3.785, 2.18), (0.882, 3.822, 2.18),
                                    (0.942, 3.862, 2.18), (1.000, 3.892, 2.60), (1.060, 3.930, 2.60), (1.112, 3.962, 2.60), (1.172, 4.000, 2.58), (1.230, 4.040, 2.60))):
    bar(H, 'nose_bar_%d' % i, (-length / 2, y, z), (length / 2, y, z), 0.026, 0.006, up=tuple(UP))
# стойки носовой решётки: позади прутьев (к листу)
back = Vector((0.0, 0.557, -0.830)) * 0.018
for i, (x, y0, z0, y1, z1) in enumerate([(x, 0.600, 3.645, 1.235, 4.045) for x in (-1.070, -0.710, -0.355, 0.000, 0.355, 0.710, 1.070)] +
                                         [(x, 0.995, 3.890, 1.235, 4.045) for x in (-1.290, 1.290)]):
    bar(H, 'nose_post_bar_%d' % i, tuple(Vector((x, y0, z0)) + back), tuple(Vector((x, y1, z1)) + back), 0.012, 0.030, up=(0, -0.557, 0.830))
for i, (x, y) in enumerate(((-1.030, 0.850), (-0.355, 0.850), (0.355, 0.850), (1.030, 0.850), (-1.130, 1.220), (-0.355, 1.220), (0.355, 1.220), (1.130, 1.220))):
    z = 3.570 + (y - 0.780) * 0.671
    bar(H, 'nose_arm_%d' % i, (x, y, z - 0.015), (x, y - 0.025, z + 0.085), 0.050, 0.030)

# накладной лист на верхней лобовой
GLACIS = [(0.000, 1.595, 3.100), (0.190, 1.595, 3.100), (0.410, 1.652, 2.920), (0.360, 1.712, 2.710), (0.710, 1.713, 2.710), (1.500, 1.715, 2.505),
          (1.492, 1.578, 3.025), (1.180, 1.615, 2.970), (1.110, 1.556, 3.190), (0.950, 1.478, 3.505), (0.910, 1.468, 3.545), (0.000, 1.462, 3.545)]
GN = (0.0, 0.957, 0.290)
# лобовая донора на 1–3,5 см выше образца: лист приподнят клином (иначе она его прорезает)
GLACIS = [(x, y + max(0.002, 0.040 - (z - 2.700) * 0.045), z) for x, y, z in GLACIS]
half = flat(GLACIS, GN)
for s, side in ((1, 'l'), (-1, 'r')):
    sheet(H, 'glacis_plate_%s' % side, [mx(p, s) for p in half], GN, 0.016)

# ================= навесная броня башни (кость ach_armor_turret) =================
T = 'ach_armor_turret'
CHEEK = {
    1: [(0.620, 1.810, 1.650), (0.250, 2.385, 1.080), (0.400, 2.420, 0.800), (0.490, 2.345, 0.820), (0.650, 2.262, 0.760), (0.690, 2.262, 0.690), (0.712, 2.292, 0.600),
        (0.690, 2.342, 0.520), (0.662, 2.400, 0.470), (0.850, 2.260, 0.440), (0.930, 2.240, 0.370), (0.972, 2.262, 0.280), (0.980, 2.300, 0.180), (0.950, 2.380, 0.080),
        (0.890, 2.448, 0.020), (1.210, 2.410, -0.370), (1.310, 1.820, 0.640), (1.250, 1.820, 0.730), (1.140, 1.940, 0.650), (1.060, 1.990, 0.680), (0.668, 2.000, 1.210),
        (0.660, 1.990, 1.262), (0.680, 1.952, 1.300), (0.800, 1.818, 1.390)],
    -1: [(0.620, 1.810, 1.650), (0.250, 2.385, 1.080), (0.660, 2.478, 0.300), (1.210, 2.410, -0.370), (1.310, 1.820, 0.640), (1.250, 1.820, 0.730), (1.140, 1.940, 0.650),
         (1.060, 1.990, 0.680), (0.980, 1.992, 0.780), (0.668, 2.000, 1.210), (0.660, 1.990, 1.262), (0.680, 1.952, 1.300), (0.800, 1.815, 1.390)],
}
for s, side in ((1, 'l'), (-1, 'r')):
    n = (s * 0.55, 0.74, 0.38)
    sheet(T, 'cheek_plate_%s' % side, flat([mx(p, s) for p in CHEEK[s]], n), n, 0.018)
    # решётка над накладкой: восемь планок ступенями
    d = Vector((s * 0.585, 0.0, -0.811))
    for i, c in enumerate(((0.760, 2.420, 0.730), (0.798, 2.381, 0.759), (0.835, 2.340, 0.788), (0.872, 2.300, 0.817),
                           (0.910, 2.261, 0.846), (0.948, 2.221, 0.875), (0.988, 2.180, 0.903), (1.028, 2.140, 0.932))):
        c = Vector(mx(c, s))
        bar(T, 'cheek_bar_%s%d' % (side, i), tuple(c - d * 0.390), tuple(c + d * 0.390), 0.038, 0.012)
    # три ребра под планками (вдоль ската) и ножки решётки к накладке
    c0, c7 = Vector(mx((0.760, 2.420, 0.730), s)), Vector(mx((1.028, 2.140, 0.932), s))
    nn = Vector(n).normalized()
    for i, t_ in enumerate((-0.368, 0.0, 0.368)):
        a, b = c0 + d * t_, c7 + d * t_
        run = (b - a).normalized()
        bar(T, 'cheek_rib_bar_%s%d' % (side, i), tuple(a - run * 0.025 - Vector((0, 0.014, 0))), tuple(b + run * 0.025 - Vector((0, 0.014, 0))), 0.030, 0.016)
        if t_ == 0.0:
            continue
        for j, u in enumerate((0.12, 0.88)):
            top_ = a.lerp(b, u) - Vector((0, 0.016, 0))
            hit = ground(TURRET, tuple(top_ + nn * 0.05), tuple(-nn), default=tuple(top_ - nn * 0.2))
            bar(T, 'cheek_arm_%s%d%d' % (side, i, j), tuple(top_), tuple(hit + nn * 0.012), 0.050, 0.016, up=(0, 0, 1))
    # нижняя ограда по передней кромке
    F0, F1 = Vector(mx((1.488, 0, 0.665), s)), Vector(mx((0.702, 0, 1.740), s))
    for i, y in enumerate((1.806, 1.873, 1.935)):
        bar(T, 'fence_bar_%s%d' % (side, i), (F0.x, y, F0.z), (F1.x, y, F1.z), 0.033, 0.007)
    for i, (x, z) in enumerate(((1.470, 0.672), (1.400, 0.780), (1.280, 0.948), (1.030, 1.308), (0.900, 1.488), (0.722, 1.730))):
        S.rbox(T, 'fence_post_bar_%s%d' % (side, i), (s * x, 1.872, z), (0.036, 0.145, 0.008), yaw=s * 36.2)
    for i, (a, b) in enumerate((((1.350, 0.855), (1.205, 0.752)), ((0.935, 1.425), (0.790, 1.322)))):   # крепление ограды к накладке
        for y in (1.835, 1.915):
            bar(T, 'fence_arm_%s%d_%d' % (side, i, int(y > 1.87)), (s * a[0], y, a[1]), (s * b[0], y, b[1]), 0.022, 0.022)
    # боковой экран: лист у борта башни и наружная решётка
    side_x = lambda y: 1.320 - (y - 1.790) * 0.175
    # низ экрана на 2–4 см выше образца: у донора справа сзади на палубе выступ до 1,814
    SIDE = ((-0.686, 1.822), (-0.630, 2.250), (-0.530, 2.250), (-0.530, 2.360), (-0.390, 2.360), (0.540, 1.822))
    S.loft(T, 'side_plate_%s' % side, [[(s * (side_x(y) + t), y, z) for z, y in SIDE] for t in (0.0, -0.015)])
    for i, (y, z0, z1) in enumerate(((1.828, -0.875, 0.495), (1.873, -0.875, 0.495), (1.935, -0.880, 0.500), (2.002, -0.620, 0.180), (2.070, -0.620, 0.080),
                                     (2.135, -0.618, -0.022), (2.205, -0.618, -0.145), (2.275, -0.618, -0.265), (2.348, -0.620, -0.400))):
        S.box(T, 'side_bar_%s%d' % (side, i), sorted((s * 1.444, s * 1.477)), (y - 0.0035, y + 0.0035), (z0, z1))
    for i, (z, y0, y1) in enumerate(((-0.862, 1.822, 1.945), (0.488, 1.822, 1.945), (-0.592, 1.822, 2.352), (-0.482, 1.822, 2.352), (-0.040, 1.822, 2.140))):
        S.box(T, 'side_post_bar_%s%d' % (side, i), sorted((s * 1.442, s * 1.479)), (y0, y1), (z - 0.003, z + 0.003))
    bar(T, 'side_rail_%s' % side, (s * 1.461, 1.838, 0.160), (s * 1.461, 2.352, -0.405), 0.037, 0.024, up=(0, 0, 1))
    for i, (z, ya, yb) in enumerate(((-0.480, 2.225, 2.000), (-0.040, 2.090, 1.850))):   # крестовые распорки экрана
        bar(T, 'side_strut_%s%d_a' % (side, i), (s * (side_x(ya) - 0.008), ya, z), (s * 1.455, ya, z), 0.014, 0.030)
        bar(T, 'side_strut_%s%d_b' % (side, i), (s * (side_x(yb) - 0.008), yb, z), (s * 1.455, ya - 0.015, z), 0.014, 0.030, up=(0, 0, 1))
        bar(T, 'side_strut_%s%d_c' % (side, i), (s * (side_x(yb) - 0.008), yb, z), (s * 1.455, yb, z), 0.014, 0.030)

# ---------- выгрузка ----------
if globals().get('DETAILS'):                              # этап 3 (details.py): заменить заготовки и добавить детали
    globals()['DETAILS'](globals())
S.finalize()
S.export_obj(out_obj)
st = S.stats()
st['pivots'] = PIVOTS
json.dump(st, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('тел', st['parts'], 'треугольников', st['triangles'])
print('по костям', st['bones'])
print('незамкнутые', st['open'])
