# Этап 3: детали башни LAV-AD поверх крупных форм этапа 2. Координаты замеров (X влево, Y вверх, Z вперёд).
# Размеры и места сняты с образца (мелкие куски turret_0 / weapon_*), геометрия своя. Вне круга погона всё выше 2,16.
# build(T) вызывается из turret.py после крупных форм; T — модуль turret.
import math
import bpy
from mathutils import Vector
import shapes as S
import hw

T = None                                     # модуль turret, ставится в build()
SMOKE, PERISCOPES = [], []
TUBE_SEG = 20                                # граней у гнёзд труб Stinger и их окантовок
AERIALS = {}                                 # кость -> (низ, верх) штыря
FLAG = (-0.146, 3.300, -1.930)               # прокси флага (этап 6), у правой внутренней кормовой антенны


def part(name):
    return next(o for _, n, o in S.PARTS if n == name)


def V3(*a):
    return Vector(a)


# ---------- поверхности половин ----------
def front_surface():
    """передний скат половин: a = x, b = y."""
    n = V3(0, T.ROOF - 2.165, 0.550)
    n = V3(0, 0.550, T.ROOF - 2.165).normalized()
    return hw.Surface(lambda x, y: (V3(x, y, T.front_slope_z(y)), n))


def side_surface(tag):
    """наружный борт половины: a = z, b = y; ищется лучом по готовому телу."""
    s = 1 if tag == 'left' else -1
    return hw.ray_surface(part('half_' + tag), lambda z, y: (s * 2.0, y, z), (-s, 0, 0))


def rear_surface(tag):
    """кормовая стенка половины: a = x, b = y."""
    y0, z0, y1, z1 = (2.200, -1.500, T.ROOF, -1.430) if tag == 'left' else (2.280, -1.700, T.ROOF, -1.450)
    n = V3(0, z1 - z0, -(y1 - y0)).normalized()
    return hw.Surface(lambda x, y: (V3(x, y, z0 + (z1 - z0) * (y - y0) / (y1 - y0)), n))


# ---------- передние крышки: рамки, ручки, подкосы ----------
def front_lids():
    f = front_surface()
    n = f.project(0, 2.3)[1]
    loops = {'left': [(0.425, 2.632), (0.862, 2.632), (0.897, 2.362), (0.864, 2.309), (0.438, 2.309), (0.404, 2.356)],
             'right': [(-0.560, 2.632), (-0.122, 2.632), (-0.100, 2.356), (-0.132, 2.309), (-0.563, 2.309), (-0.595, 2.362)]}
    for tag, loop in loops.items():
        f.plate('otocvez', 'slope_lid_' + tag, hw.shrink_loop(loop, 0.030), -0.004, 0.007)
        f.frame('otocvez', 'slope_frame_' + tag, loop, 0.038, -0.004, 0.020, step=1.0)
        xs = [p[0] for p in loop]
        x0, x1 = min(xs), max(xs)
        f.bolts('otocvez', 'lid_front_' + tag, [(x, 2.328) for x in (x0 + 0.040, x1 - 0.040)] + [((x0 + x1) / 2, 2.612)]
                + [(x0 + 0.028, 2.47), (x1 - 0.028, 2.47)], h=0.019, r=0.0080)
        # петли по нижней кромке
        for k, x in enumerate((x0 + 0.105, x1 - 0.105)):
            S.cyl('otocvez', 'tube_slope_hinge_%s_%d' % (tag, k), f.point(x - 0.035, 2.300, 0.016), f.point(x + 0.035, 2.300, 0.016), 0.0095)
            f.plate('otocvez', 'slope_hinge_leaf_%s_%d' % (tag, k), [(x - 0.028, 2.268), (x + 0.028, 2.268), (x + 0.028, 2.298), (x - 0.028, 2.298)],
                    -0.003, 0.011)
    # гнутые ручки у верхних углов крышек
    for k, (xa, xb) in enumerate(((0.925, 0.800), (0.376, 0.505), (-0.622, -0.497), (-0.072, -0.200))):
        s = 1 if xb > xa else -1
        pts = [f.point(xa, 2.585, -0.003), f.point(xa + s * 0.008, 2.612, 0.034), f.point(xa + s * 0.040, 2.634, 0.043),
               f.point(xb - s * 0.014, 2.640, 0.043), f.point(xb, 2.634, -0.003)]
        hw.sweep('otocvez', 'handle_slope_%d' % k, pts, 0.0085)
    # подкосы: направляющая на крышке, опора на нижнем скате, газовый упор и тяга
    for k, (rail_x, foot_x, base) in enumerate(((0.815, 0.615, (0.545, 0.690)), (-0.512, -0.318, (-0.385, -0.240)))):
        for j, y in enumerate((2.378, 2.578)):
            f.plate('otocvez', 'rail_foot_%d_%d' % (k, j), [(rail_x - 0.008, y - 0.010), (rail_x + 0.008, y - 0.010), (rail_x + 0.008, y + 0.010),
                                                            (rail_x - 0.008, y + 0.010)], -0.002, 0.030)
        S.cyl('otocvez', 'rail_slope_%d' % k, f.point(rail_x, 2.366, 0.031), f.point(rail_x, 2.590, 0.031), 0.0055)
        f.plate('otocvez', 'strut_plate_%d' % k, [(base[0], 2.214), (base[1], 2.214), (base[1] - 0.006, 2.268), (base[0] + 0.006, 2.268)], -0.003, 0.012)
        f.bolts('otocvez', 'strut_plate_%d' % k, [(base[0] + 0.020, 2.228), (base[1] - 0.020, 2.228), (base[0] + 0.026, 2.255),
                                                  (base[1] - 0.026, 2.255)], h=0.011, r=0.0065)
        low, high = Vector(f.point(foot_x, 2.250, 0.040)), Vector(f.point(rail_x, 2.505, 0.045))
        d = high - low
        S.cyl('otocvez', 'strut_gas_%d' % k, tuple(low), tuple(low + d * 0.60), 0.0115)
        S.cyl('otocvez', 'strut_gas_rod_%d' % k, tuple(low + d * 0.57), tuple(high), 0.0062)
        S.cyl('otocvez', 'strut_gas_collar_%d' % k, tuple(low + d * 0.55), tuple(low + d * 0.61), 0.0138, seg=12)
        side = d.cross(n).normalized() * (0.026 if k == 0 else -0.026)
        S.cyl('otocvez', 'strut_flat_%d' % k, tuple(low + side), tuple(high + side), 0.0058, seg=6, exact=True)
        for j, (p, y, x) in enumerate(((low, 2.250, foot_x), (high, 2.505, rail_x))):
            S.cyl('otocvez', 'strut_pin_%d_%d' % (k, j), tuple(p - n * 0.020), tuple(p + n * 0.016), 0.0105, seg=10)
            S.cyl('otocvez', 'strut_clevis_%d_%d' % (k, j), tuple(p - side * 0.2), tuple(p + side * 1.25), 0.0078, seg=8, exact=True)
            f.plate('otocvez', 'strut_clevis_foot_%d_%d' % (k, j), [(x - 0.016, y - 0.016), (x + 0.016, y - 0.016), (x + 0.016, y + 0.016),
                                                                    (x - 0.016, y + 0.016)], -0.002, 0.026 if j == 0 else 0.028)


def hatch_posts():
    """стойки перед люками: тонкая мачта с гнутым верхом между двумя щёками на переднем скате."""
    f = front_surface()
    n = f.project(0, 2.3)[1]
    for k, x in enumerate((0.9775, -0.6735)):
        for j, dx in enumerate((-0.0165, 0.0075)):
            f.plate('otocvez', 'post_cheek_%d_%d' % (k, j), [(x + dx, 2.526), (x + dx + 0.009, 2.526), (x + dx + 0.009, 2.652), (x + dx, 2.652)],
                    -0.004, 0.032)
        for j, y in enumerate((2.552, 2.628)):
            p = Vector(f.point(x, y, 0.018))
            S.cyl('otocvez', 'post_pin_%d_%d' % (k, j), tuple(p - V3(0.022, 0, 0)), tuple(p + V3(0.022, 0, 0)), 0.0078, seg=8, exact=True)
        S.side('otocvez', 'post_%d' % k, [(-0.396, 2.604), (-0.370, 2.606), (-0.336, 3.140), (-0.296, 3.206), (-0.302, 3.227), (-0.340, 3.214),
                                          (-0.362, 3.150)], x - 0.0072, x + 0.0072)


# ---------- боковые панели половин и дымовые мортирки ----------
def side_panels():
    loop = [(-0.125, 2.322), (-0.880, 2.322), (-0.762, 2.634), (-0.458, 2.634)]
    for tag in ('left', 'right'):
        f = side_surface(tag)
        f.plate('otocvez', 'side_sheet_' + tag, hw.shrink_loop(loop, 0.034), -0.004, 0.0035)
        f.frame('otocvez', 'side_frame_' + tag, loop, 0.037, -0.004, 0.012, step=0.16)
        mid = hw.shrink_loop(loop, 0.019)
        spots = []
        for i in range(4):
            a, b = Vector(mid[i]), Vector(mid[(i + 1) % 4])
            count = max(1, int((b - a).length / 0.30) + 1)
            spots += [tuple(a.lerp(b, k / count)) for k in range(count)]
        f.bolts('otocvez', 'side_panel_' + tag, spots, h=0.011, r=0.0075)


def smoke():
    """на каждом борту блок из четырёх труб: две колонки веером вперёд-в стороны, два ряда."""
    SMOKE.clear()
    for tag, s in (('left', 1), ('right', -1)):
        f = side_surface(tag)
        plate = [(-0.375, 2.180), (-0.640, 2.180), (-0.640, 2.352), (-0.375, 2.352)]
        f.frame('otocvez', 'smoke_frame_%s' % tag, plate, 0.030, -0.006, 0.022, step=0.3)
        f.plate('otocvez', 'smoke_plate_%s' % tag, hw.shrink_loop(plate, 0.022), -0.006, 0.014)
        f.bolts('otocvez', 'smoke_plate_%s' % tag, [(z, y) for z in (-0.390, -0.625) for y in (2.195, 2.337)], h=0.021, r=0.008)
        for col, (z, yaw) in enumerate(((-0.447, 34.0), (-0.566, 66.0))):
            ya, pi = math.radians(s * yaw), math.radians(24.0)
            t = V3(math.sin(ya) * math.cos(pi), math.sin(pi), math.cos(ya) * math.cos(pi))
            right = V3(math.cos(ya), 0, -math.sin(ya))
            wall = Vector(f.point(z, 2.262, 0.0))
            out = f.project(z, 2.262)[1]
            centre = wall + out * 0.056
            S.cyl('otocvez', 'smoke_arm_%s_%d' % (tag, col), tuple(wall - out * 0.004), tuple(centre + out * 0.002), 0.021, seg=10, exact=True)
            for row, y in enumerate((-0.037, 0.039)):
                up = t.cross(right).normalized()
                up = up if up.y > 0 else -up
                a = centre + up * y
                e = a + t * 0.178
                n = '%s_%d%d' % (tag, col, row)
                S.tube('otocvez', 'smoke_tube_' + n, tuple(a), tuple(e), 0.0355, 0.0300, 0.135)
                S.cyl('otocvez', 'smoke_tube_base_' + n, tuple(a - t * 0.014), tuple(a + t * 0.012), 0.0385, seg=14, exact=True)
                S.cyl('otocvez', 'smoke_wire_%s_plug' % n, tuple(a - t * 0.030), tuple(a - t * 0.012), 0.011, seg=6, exact=True)
                SMOKE.append({'pos': [round(v, 4) for v in e], 'dir': [round(v, 4) for v in t]})
            S.cyl('otocvez', 'smoke_tube_yoke_%s_%d' % (tag, col), tuple(centre - V3(0, 0.060, 0) + t * 0.004),
                  tuple(centre + V3(0, 0.060, 0) + t * 0.004), 0.012, seg=8)


# ---------- корма половин, антенны, мачта ----------
def rear_left():
    f = rear_surface('left')
    loop = [(0.800, 2.236), (1.168, 2.236), (1.192, 2.262), (1.166, 2.588), (1.144, 2.612), (0.800, 2.612), (0.776, 2.588), (0.776, 2.262)]
    f.plate('otocvez', 'rear_door_left', loop, -0.004, 0.012)
    f.bolts('otocvez', 'rear_door_left', [(0.815, 2.265), (0.985, 2.258), (1.150, 2.265), (0.815, 2.355), (1.158, 2.355), (0.815, 2.585),
                                          (0.985, 2.592), (1.135, 2.585)], h=0.011, r=0.0085)
    for k, y in enumerate((2.300, 2.545)):
        S.cyl('otocvez', 'tube_rear_hinge_%d' % k, f.point(0.768, y - 0.032, 0.013), f.point(0.768, y + 0.032, 0.013), 0.0105)
        f.plate('otocvez', 'rear_hinge_leaf_%d' % k, [(0.768, y - 0.024), (0.806, y - 0.024), (0.806, y + 0.024), (0.768, y + 0.024)], 0.008, 0.019)
    hw.handle('otocvez', 'rear_door', f.point(1.115, 2.285, 0.012), f.point(1.115, 2.370, 0.012), 0.032, r=0.0065,
              up=tuple(f.project(1.1, 2.33)[1]))
    # козырёк над клином
    S.side('otocvez', 'rear_wedge_lip', [(-1.452, 2.588), (-1.545, 2.524), (-1.553, 2.534), (-1.462, 2.600)], 0.800, 1.176)
    for k, x in enumerate((0.806, 1.170)):
        S.cyl('otocvez', 'rear_wedge_pin_%d' % k, (x - 0.010, 2.494, -1.505), (x + 0.010, 2.494, -1.505), 0.010, seg=8)


def rear_right():
    f = rear_surface('right')
    loop = [(-0.752, 2.300), (-0.130, 2.300), (-0.108, 2.322), (-0.115, 2.580), (-0.140, 2.608), (-0.750, 2.608), (-0.778, 2.580), (-0.778, 2.322)]
    f.plate('otocvez', 'mast_back', loop, -0.004, 0.011)
    f.bolts('otocvez', 'mast_back', [(x, y) for x in (-0.757, -0.130) for y in (2.330, 2.425, 2.574)], h=0.010, r=0.0085)
    # козырёк-полка под мачтой и две щеки
    zf = lambda y: f.project(0, y)[0].z
    S.side('otocvez', 'mast_foot', [(zf(2.512) + 0.012, 2.512), (-1.728, 2.512), (-1.734, 2.520), (-1.728, 2.546), (zf(2.546) + 0.012, 2.546)],
           -0.745, -0.131)
    for tag, x in (('r', -0.743), ('ri', -0.716), ('li', -0.165), ('l', -0.141)):
        S.side('otocvez', 'mast_cheek_' + tag, [(zf(2.312) + 0.006, 2.312), (zf(2.515) + 0.006, 2.515), (-1.728, 2.515), (-1.728, 2.490)], x, x + 0.008)
    hw.bolts('otocvez', 'mast_shelf', [(x, 2.546, z) for x in (-0.710, -0.480, -0.175) for z in (-1.700, -1.575)], (0, 1, 0), r=0.009)
    hw.sweep('otocvez', 'rail_mast_lip', [(-0.743, 2.505, -1.727), (-0.133, 2.505, -1.727)], 0.0075)


def whip(bone, base, direction, top_y, thick=0.22):
    """штырь антенны: пружинное основание и прут; кость aerial_*."""
    d = Vector(direction).normalized()
    a = Vector(base)
    length = (top_y - a.y) / d.y
    S.stack(bone, bone + '_spring', tuple(a - d * 0.004), tuple(d), [(0, 0.0125), (0.012, 0.0155), (0.055, 0.0105), (0.075, 0.0080)], seg=10)
    S.cyl(bone, bone + '_wire_low', tuple(a + d * 0.070), tuple(a + d * thick), 0.0068, seg=8, exact=True)
    S.cyl(bone, bone + '_wire', tuple(a + d * (thick - 0.006)), tuple(a + d * length), 0.0042, 0.0030, seg=6, exact=True)
    S.cyl(bone, bone + '_wire_tip', tuple(a + d * (length - 0.004)), tuple(a + d * (length + 0.016)), 0.0075, seg=8, exact=True)
    AERIALS[bone] = (tuple(a), tuple(a + d * length))


def antennas():
    AERIALS.clear()
    # две кормовые на полке под мачтой
    for bone, x in (('aerial_1', -0.146), ('aerial_2', -0.708)):
        a, d = V3(x, 2.258, -1.796), V3(0, 1, -0.18).normalized()
        S.stack('otocvez', 'antenna_flange_' + bone, tuple(a), tuple(d), [(0, 0.052), (0.016, 0.052), (0.020, 0.046)], seg=16, exact=True)
        S.stack('otocvez', 'antenna_body_' + bone, tuple(a + d * 0.018), tuple(d), [(0, 0.032), (0.062, 0.032), (0.068, 0.024)], seg=14, exact=True)
        S.cyl('otocvez', 'antenna_nut_' + bone, tuple(a + d * 0.078), tuple(a + d * 0.128), 0.0235, seg=8, exact=True)
        S.stack('otocvez', 'antenna_base_' + bone, tuple(a + d * 0.124), tuple(d), [(0, 0.020), (0.030, 0.019), (0.078, 0.0135)], seg=12)
        hw.bolt_ring('otocvez', 'antenna_' + bone, tuple(a + d * 0.016), tuple(d), 0.041, 4, r=0.0060, h=0.0045)
        whip(bone, tuple(a + d * 0.200), tuple(d), 3.690)
    # левая на борту: диск, кронштейн, стакан согласующего устройства
    f = side_surface('left')
    c = Vector(f.point(-1.085, 2.463, 0.0))
    n = f.project(-1.085, 2.463)[1]
    S.cyl('otocvez', 'antenna_disc', tuple(c - n * 0.006), tuple(c + n * 0.022), 0.103)
    hw.bolt_ring('otocvez', 'antenna_disc', tuple(c + n * 0.022), tuple(n), 0.082, 6, start=20, r=0.0080)
    for k, y in enumerate((2.330, 2.462)):
        hw.ring('otocvez', 'antenna_can_band_%d' % k, (1.335, y, -1.090), (0, 1, 0), 0.0665, 0.058, 0.022, seg=16)
    hw.bolt_ring('otocvez', 'antenna_can_top', (1.335, 2.470, -1.090), (0, 1, 0), 0.051, 4, r=0.0065, h=0.0045)
    S.cyl('otocvez', 'antenna_can_nut', (1.335, 2.528, -1.090), (1.335, 2.560, -1.090), 0.034, seg=8, exact=True)
    S.cyl('otocvez', 'antenna_can_plug', (1.335, 2.360, -1.150), (1.335, 2.360, -1.185), 0.016, seg=12)
    hw.sweep('otocvez', 'wire_antenna_3', [(1.335, 2.360, -1.182), (1.320, 2.340, -1.230), (1.262, 2.335, -1.245), (1.225, 2.350, -1.230)], 0.007)
    d = V3(0, 1, 0.128).normalized()
    whip('aerial_3', (1.335, 2.694, -1.090), tuple(d), 3.955, thick=0.20)


def mast():
    x, z = -0.600, -1.664
    hw.bolt_ring('otocvez', 'mast_collar', (x, 3.382, z), (0, 1, 0), 0.055, 6, r=0.0065, h=0.005)
    S.stack('otocvez', 'mast_cap', (x, 3.862, z), (0, 1, 0), [(0, 0.039), (0.010, 0.046), (0.030, 0.046), (0.042, 0.030)], seg=28)
    for k, y in enumerate((2.700, 2.990)):
        S.box('otocvez', 'mast_clamp_%d' % k, (-0.660, -0.540), (y, y + 0.030), (-1.724, -1.604))
        hw.bolts('otocvez', 'mast_clamp_%d' % k, [(x - 0.030, y + 0.015, -1.604), (x + 0.030, y + 0.015, -1.604)], (0, 0, 1), r=0.007)
    S.box('otocvez', 'mast_post_cap', (-0.662, -0.538), (3.122, 3.142), (-1.726, -1.602))
    hw.sweep('otocvez', 'wire_mast', [(x + 0.058, 3.352, z), (x + 0.066, 3.100, z), (x + 0.060, 2.730, z - 0.020), (x + 0.060, 2.560, z - 0.030),
                                   (x + 0.085, 2.548, z + 0.040)], 0.0072)


# ---------- нос башни: упор стволов, рым, передний ящик, крепёж погона ----------
def gun_rest():
    S.box('otocvez', 'lock_base', (0.058, 0.288), (2.166, 2.186), (0.150, 0.212))
    for k, x in enumerate((0.058, 0.288)):
        S.cyl('otocvez', 'lock_lug_%d' % k, (x - 0.014, 2.186, 0.181), (x + 0.014, 2.186, 0.181), 0.019)
        hw.bolt('otocvez', 'lock_lug_%d' % k, (x + (0.014 if k else -0.014), 2.186, 0.181), ((1 if k else -1), 0, 0), r=0.008)
    S.box('otocvez', 'lock_beam', (0.150, 0.194), (2.167, 2.203), (0.196, 0.300))
    S.box('otocvez', 'lock_post', (0.148, 0.196), (2.186, 2.224), (0.248, 0.292))
    S.cyl('otocvez', 'lock_pin', (0.172, 2.202, 0.286), (0.172, 2.191, 0.345), 0.019)
    S.cyl('otocvez', 'lock_pin_head', (0.172, 2.192, 0.338), (0.172, 2.188, 0.357), 0.024, seg=8, exact=True)
    # ложемент под блоком стволов: при -8° блок стволов проходит в 1,8 см над дном
    cx, cy = T.BORE[0], 2.322
    arc = lambda r, a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    angles = [200 + 140 * i / 14 for i in range(15)]
    S.section('otocvez', 'lock_cradle', [arc(0.106, a) for a in angles] + [arc(0.0905, a) for a in reversed(angles)], 0.252, 0.288)


def front_fittings():
    f = front_surface()
    n = f.project(0, 2.3)[1]
    p = Vector(f.point(0.655, 2.196, -0.002))
    hw.lug('otocvez', 'eye_front', tuple(p), tuple(n), (1, 0, 0), r=0.034, th=0.014)
    f.plate('otocvez', 'eye_plate', [(0.615, 2.180), (0.695, 2.180), (0.695, 2.214), (0.615, 2.214)], -0.003, 0.007)
    # передний ящик правой половины: крышка с окантовкой, замки
    S.torus('otocvez', 'box_frame_front', [[(x, y, 0.264) for x, y in loop] if i in (0, 3) else [(x, y, 0.278) for x, y in loop]
                                           for i, loop in enumerate((
                                               [(-0.470, 2.169), (0.004, 2.169), (0.004, 2.296), (-0.470, 2.296)],
                                               [(-0.470, 2.169), (0.004, 2.169), (0.004, 2.296), (-0.470, 2.296)],
                                               [(-0.450, 2.184), (-0.016, 2.184), (-0.016, 2.281), (-0.450, 2.281)],
                                               [(-0.450, 2.184), (-0.016, 2.184), (-0.016, 2.281), (-0.450, 2.281)]))])
    S.box('otocvez', 'box_front_lid', (-0.446, -0.020), (2.188, 2.277), (0.262, 0.272))
    for k, x in enumerate((-0.380, -0.088)):
        S.box('otocvez', 'box_latch_%d' % k, (x - 0.018, x + 0.018), (2.264, 2.304), (0.270, 0.285))
        S.cyl('otocvez', 'box_latch_pin_%d' % k, (x - 0.024, 2.302, 0.262), (x + 0.024, 2.302, 0.262), 0.0065, seg=8)
    hw.bolts('otocvez', 'box_front', [(x, y, 0.278) for x in (-0.460, -0.006) for y in (2.176, 2.289)], (0, 0, 1), r=0.0065, h=0.0045)
    for k, x in enumerate((-0.395, -0.075)):
        hw.bolts('otocvez', 'box_arm_%d' % k, [(x, 2.220, z) for z in (0.150, 0.178)], (0, 1, 0), r=0.007)


def inside_poly(poly, x, z):
    hit = False
    for i, (ax, az) in enumerate(poly):
        bx, bz = poly[i - 1]
        if (az > z) != (bz > z) and x < ax + (z - az) / (bz - az) * (bx - ax):
            hit = not hit
    return hit


def ring_bolts():
    """крепёж по верху погона там, где его не закрывают половины и поддон."""
    left, right = T.level(T.LEFT, 2.170), T.level(T.RIGHT, 2.170)
    grow = lambda p: hw.shrink_loop(p, -0.016)
    k = 0
    for i in range(36):
        a = math.radians(10 * i + 5)
        x, z = T.AXIS[0] + 0.9175 * math.cos(a), T.AXIS[1] + 0.9175 * math.sin(a)
        if inside_poly(grow(left), x, z) or inside_poly(grow(right), x, z) or (-0.10 < x < 0.52 and -1.90 < z < -1.28):
            continue
        if -0.47 < x < 0.31 and z > 0.0:
            continue
        hw.bolt('otocvez', 'ring_%02d' % k, (x, 2.170, z), (0, 1, 0), r=0.0095, h=0.006)
        k += 1


# ---------- крыша: крепёж, скобы, крышка отсека, перископы ----------
def roof():
    y = T.ROOF
    PERISCOPES.clear()
    for bone_tag, front, yaw, width, depth in (('left_front', (0.650, y, -0.411), 0, 0.150, 0.062),
                                              ('right_front', (-0.345, y, -0.411), 0, 0.150, 0.062),
                                              ('left_side', (1.129, y, -0.810), 90, 0.110, 0.043),
                                              ('right_side', (-0.822, y, -0.810), -90, 0.110, 0.037)):
        hw.periscope('otocvez', 'peri_' + bone_tag, front, yaw, width=width, depth=depth)
        if bone_tag.endswith('front'):
            S.side('otocvez', 'peri_seat_' + bone_tag, [(-0.474, y - 0.010), (-0.405, y - 0.032), (-0.405, y - 0.001), (-0.474, y + 0.002)],
                   front[0] - width / 2 - 0.012, front[0] + width / 2 + 0.012)
        PERISCOPES.append({'name': bone_tag, 'pos': [front[0], y + 0.040, front[2]], 'yaw': yaw})
    spots = [(0.405, -0.452), (0.540, -0.452), (0.985, -0.452), (0.560, -1.120), (0.600, -1.395), (-0.093, -0.452), (-0.460, -0.452),
             (-0.665, -0.452), (-0.100, -0.985), (-0.100, -1.405), (-0.590, -1.418), (-0.750, -1.395), (-0.805, -0.985)]
    hw.bolts('otocvez', 'roof', [(x, y, z) for x, z in spots], (0, 1, 0), r=0.009, h=0.006)
    # крышка отсека на кормовой части правой половины
    plate = S.fillet([(-0.660, -1.340), (-0.200, -1.340), (-0.200, -1.040), (-0.660, -1.040)], size=0.045, steps=3)
    S.plan('otocvez', 'roof_access', plate, y - 0.004, y + 0.008)
    hw.bolts('otocvez', 'roof_access', [(x, y + 0.008, z) for x in (-0.630, -0.430, -0.230) for z in (-1.310, -1.070)], (0, 1, 0), r=0.0085)
    hw.handle('otocvez', 'roof_access', (-0.500, y + 0.008, -1.190), (-0.360, y + 0.008, -1.190), 0.030, r=0.0065)
    for k, (x, z, yaw) in enumerate(((-0.145, -1.130, 0), (-0.145, -1.330, 0), (0.470, -0.945, 90), (-0.730, -1.050, 4))):
        S.strip('otocvez', '%02d' % k, (x, y, z), yaw, length=0.135, height=0.028, width=0.030)
    hw.handle('otocvez', 'gunner_roof', (0.625, y, -0.949), (0.790, y, -0.949), 0.034, r=0.0075)
    # рымы на кормовых углах крыши
    for k, (x, z) in enumerate(((0.690, -0.948), (-0.790, -1.360))):
        pos = (1.000, y - 0.002, -0.950) if k == 0 else (-0.735, y - 0.002, -1.405)
        hw.lug('otocvez', 'eye_roof_%d' % k, pos, (0, 1, 0), (1, 0, 0.4) if k else (1, 0, 0), r=0.026, th=0.012)


# ---------- люки ----------
def hatches():
    y0, y1 = T.ROOF + 0.006, T.ROOF + 0.032
    # наводчик: петля по внутреннему краю, крышка уходит наружным краем вверх
    for z in (-0.58, -0.80):
        for s in (-1, 1):
            S.cyl('hatch_gunner', 'pivot_knuckle_g_%d_%d' % (round(-z * 100), (s + 1) // 2), (0.428, 2.688, z + s * 0.031),
                  (0.428, 2.688, z + s * 0.052), 0.0145)
            S.box('hatch_gunner', 'lid_leaf_g_%d_%d' % (round(-z * 100), (s + 1) // 2), (0.430, 0.505), (y1 - 0.004, y1 + 0.007),
                  (z + s * 0.041 - 0.010, z + s * 0.041 + 0.010))
        hw.bolts('hatch_gunner', 'leaf_g_%d' % round(-z * 100), [(0.488, y1 + 0.007, z - 0.041), (0.488, y1 + 0.007, z + 0.041)], (0, 1, 0), r=0.0065)
    rib = S.fillet([(0.540, -0.842), (1.020, -0.842), (1.020, -0.534), (0.540, -0.534)], size=0.075, steps=4)
    S.torus('hatch_gunner', 'lid_rib_g', [T.ring3(rib, y1 - 0.003), T.ring3(rib, y1 + 0.007), T.ring3(hw.shrink_loop(rib, 0.024), y1 + 0.007),
                                          T.ring3(hw.shrink_loop(rib, 0.024), y1 - 0.003)])
    # низкая: открытая крышка стоит вплотную к верхнему блоку, высокая ручка задевала бы его на +16…22°
    hw.handle('hatch_gunner', 'lid_g', (0.945, y1, -0.765), (0.945, y1, -0.610), 0.018, r=0.0065)
    hw.bolts('hatch_gunner', 'lid_g', [(x, y1, z) for x, z in ((0.510, -0.508), (1.030, -0.545), (1.030, -0.832), (0.760, -0.870),
                                                              (0.760, -0.505))], (0, 1, 0), r=0.0090)
    S.cyl('hatch_gunner', 'lid_knob_g', (0.700, y1 - 0.002, -0.690), (0.700, y1 + 0.016, -0.690), 0.022, seg=8, exact=True)
    # изнанка: подушка, замок и ручка у дальнего края
    pad = S.fillet([(0.560, -0.815), (0.870, -0.815), (0.870, -0.560), (0.560, -0.560)], size=0.07, steps=4)
    S.plan('hatch_gunner', 'lid_pad_g', pad, y0 - 0.011, y0 + 0.002)
    hw.handle('hatch_gunner', 'lid_g_in', (0.950, y0, -0.755), (0.950, y0, -0.625), 0.024, r=0.0065, up=(0, -1, 0))
    S.box('hatch_gunner', 'lid_latch_g', (0.975, 1.000), (y0 - 0.018, y0 + 0.002), (-0.716, -0.664))
    # командир: петля сзади, крышка уходит передним краем вверх и назад
    for x in (-0.28, -0.63):
        for s in (-1, 1):
            S.cyl('hatch_commander', 'pivot_knuckle_c_%d_%d' % (round(-x * 100), (s + 1) // 2), (x + s * 0.031, 2.688, -0.915),
                  (x + s * 0.052, 2.688, -0.915), 0.0145)
            S.box('hatch_commander', 'lid_leaf_c_%d_%d' % (round(-x * 100), (s + 1) // 2), (x + s * 0.041 - 0.010, x + s * 0.041 + 0.010),
                  (y1 - 0.004, y1 + 0.007), (-0.917, -0.835))
        hw.bolts('hatch_commander', 'leaf_c_%d' % round(-x * 100), [(x - 0.041, y1 + 0.007, -0.852), (x + 0.041, y1 + 0.007, -0.852)],
                 (0, 1, 0), r=0.0065)
    rib = S.fillet([(-0.712, -0.808), (-0.198, -0.808), (-0.198, -0.532), (-0.712, -0.532)], size=0.075, steps=4)
    S.torus('hatch_commander', 'lid_rib_c', [T.ring3(rib, y1 - 0.003), T.ring3(rib, y1 + 0.007), T.ring3(hw.shrink_loop(rib, 0.024), y1 + 0.007),
                                             T.ring3(hw.shrink_loop(rib, 0.024), y1 - 0.003)])
    hw.handle('hatch_commander', 'lid_c', (-0.540, y1, -0.505), (-0.370, y1, -0.505), 0.036)
    hw.bolts('hatch_commander', 'lid_c', [(x, y1, z) for x, z in ((-0.740, -0.550), (-0.740, -0.830), (-0.170, -0.550), (-0.170, -0.830))],
             (0, 1, 0), r=0.0090)
    S.cyl('hatch_commander', 'lid_knob_c', (-0.455, y1 - 0.002, -0.670), (-0.455, y1 + 0.016, -0.670), 0.022, seg=8, exact=True)
    pad = S.fillet([(-0.610, -0.805), (-0.250, -0.805), (-0.250, -0.580), (-0.610, -0.580)], size=0.07, steps=4)
    S.plan('hatch_commander', 'lid_pad_c', pad, y0 - 0.011, y0 + 0.002)
    hw.handle('hatch_commander', 'lid_c_in', (-0.500, y0, -0.540), (-0.360, y0, -0.540), 0.024, r=0.0065, up=(0, -1, 0))
    S.box('hatch_commander', 'lid_latch_c', (-0.456, -0.404), (y0 - 0.018, y0 + 0.002), (-0.532, -0.508))
    # защёлки открытого положения на крыше
    S.box('otocvez', 'hatch_stop_c', (-0.480, -0.430), (T.ROOF - 0.004, T.ROOF + 0.022), (-1.040, -1.005))


# ---------- блок оптики ----------
def optics():
    b = 'otocvez'
    for k, (x, y) in enumerate((((0.688, 0.710), (2.690, 2.900)), ((1.157, 1.178), (2.690, 2.900)))):
        S.box(b, 'optic_jamb_%d' % k, x, y, (-1.004, -0.986))
    S.box(b, 'optic_sill', (0.700, 1.168), (2.682, 2.704), (-1.004, -0.986))
    S.box(b, 'optic_lintel', (0.700, 1.168), (2.884, 2.906), (-1.004, -0.990))
    S.torus(b, 'glass_frame_tv', [[(x, y, z) for x, y in loop] for loop, z in (
        ([(0.712, 2.712), (0.888, 2.712), (0.888, 2.878), (0.712, 2.878)], -1.048), ([(0.712, 2.712), (0.888, 2.712), (0.888, 2.878), (0.712, 2.878)], -1.030),
        ([(0.726, 2.726), (0.874, 2.726), (0.874, 2.864), (0.726, 2.864)], -1.030), ([(0.726, 2.726), (0.874, 2.726), (0.874, 2.864), (0.726, 2.864)], -1.048))])
    hw.ring(b, 'optic_lens_ring', (1.030, 2.795, -1.040), (0, 0, 1), 0.0930, 0.0815, 0.016)
    hw.bolt_ring(b, 'optic_lens', (1.030, 2.795, -1.024), (0, 0, 1), 0.0875, 6, start=30, r=0.0050, h=0.0035)
    S.box(b, 'optic_lip', (0.652, 1.205), (2.652, 2.686), (-1.001, -0.982))
    hw.bolts(b, 'optic_lip', [(x, 2.669, -0.982) for x in (0.675, 0.810, 0.915, 1.050, 1.185)], (0, 0, 1), r=0.0075)
    # боковые щёки козырька и пальцы стоек
    for k, x in enumerate((0.634, 1.214)):
        S.side(b, 'optic_cheek_%d' % k, [(-1.012, 2.856), (-1.170, 2.900), (-1.170, 3.010), (-1.064, 3.036), (-1.012, 2.990)], x, x + 0.010)
        out = x + 0.010 if k else x
        hw.bolts(b, 'optic_cheek_%d' % k, [(out, y, z) for y, z in ((2.880, -1.040), (2.985, -1.050), (2.920, -1.145))], (1 if k else -1, 0, 0), r=0.0075)
    for k, x in enumerate((0.629, 1.229)):
        S.cyl(b, 'optic_hood_pin_%d' % k, (x - 0.012, 2.945, -1.326), (x + 0.012, 2.945, -1.326), 0.0085, seg=8)
    # крышки обслуживания: наружный борт и корма
    S.side(b, 'optic_hatch_side', [(-1.060, 2.700), (-1.385, 2.700), (-1.385, 2.935), (-1.100, 2.935), (-1.060, 2.890)], 1.200, 1.215)
    hw.bolts(b, 'optic_side', [(1.215, y, z) for y, z in ((2.718, -1.080), (2.718, -1.365), (2.915, -1.365), (2.915, -1.120), (2.815, -1.365))],
             (1, 0, 0), r=0.0085)
    S.box(b, 'optic_hatch_rear', (0.760, 1.130), (2.705, 2.945), (-1.452, -1.436))
    hw.bolts(b, 'optic_rear', [(x, y, -1.452) for x in (0.778, 0.945, 1.112) for y in (2.723, 2.927)], (0, 0, -1), r=0.0085)
    S.cyl(b, 'optic_gland', (1.090, 2.765, -1.450), (1.090, 2.765, -1.478), 0.019, seg=12)
    hw.sweep(b, 'wire_optic', [(1.090, 2.765, -1.470), (1.095, 2.720, -1.505), (1.100, 2.655, -1.510), (1.100, 2.600, -1.480)], 0.009)


# ---------- привод правой пусковой на борту ----------
def drums():
    x, y, z = -0.902, T.EL[1], T.EL[2]
    hw.ring('otocvez', 'drum_flange', (x, y, z), (-1, 0, 0), 0.165, 0.108, 0.018, seg=40)
    hw.bolt_ring('otocvez', 'drum', (x - 0.018, y, z), (-1, 0, 0), 0.138, 8, start=22, r=0.0095)
    hw.ring('otocvez', 'drum_seal', (-0.960, y, z), (-1, 0, 0), 0.119, 0.106, 0.016, seg=32)
    hw.bolt_ring('otochlaven', 'pivot_disc', (-1.030, y, z), (-1, 0, 0), 0.068, 6, r=0.0095)
    S.cyl('otochlaven', 'pivot_disc_cap', (-1.026, y, z), (-1.046, y, z), 0.036, seg=8, exact=True)
    # корпус цапфы на внутренней стенке правой половины
    S.cyl('otocvez', 'pivot_housing_r', (-0.072, y, z), (-0.036, y, z), 0.122)
    hw.ring('otocvez', 'pivot_housing_ring', (-0.036, y, z), (1, 0, 0), 0.098, 0.062, 0.020, seg=24)
    hw.bolt_ring('otocvez', 'pivot_housing', (-0.036, y, z), (1, 0, 0), 0.110, 8, start=10, r=0.0075)


# ---------- орудие ----------
def gun():
    bx, by = T.BORE
    z = lambda name, bone, z0, z1, r, **k: S.cyl(bone, name, (bx, by, z0), (bx, by, z1), r, **k)
    for i in range(5):
        a = math.radians(-90 + 72 * i)
        x, y = bx + 0.0545 * math.cos(a), by + 0.0545 * math.sin(a)
        S.stack('ad_barrels', 'barrel_root_%d' % i, (x, y, -0.530), (0, 0, 1), [(0, 0.0315), (0.052, 0.0315), (0.085, 0.0268)], seg=12, exact=True)
    for j, zc in enumerate((0.548, 0.404)):
        a0 = [math.radians(-54 + 72 * i) for i in range(5)]
        if j == 0:
            hw.bolts('ad_barrels', 'clamp_%d' % j, [(bx + 0.070 * math.cos(a), by + 0.070 * math.sin(a), zc) for a in a0], (0, 0, 1), r=0.0062, h=0.0045)
        else:
            hw.bolts('ad_barrels', 'clamp_%d' % j, [(bx + 0.070 * math.cos(a), by + 0.070 * math.sin(a), 0.412) for a in a0], (0, 0, -1), r=0.0062, h=0.0045)
    z('rotor_ring', 'ad_barrels', -0.548, -0.536, 0.104)
    hw.bolt_ring('ad_barrels', 'rotor', (bx, by, -0.526), (0, 0, 1), 0.090, 5, start=18, r=0.0065, h=0.0045)
    z('rotor_hub', 'ad_barrels', -0.530, -0.496, 0.026, seg=12)
    # ствольная коробка: бурты, рёбра, крышки
    for j, zc in enumerate((-0.700, -0.915)):
        hw.ring('otochlaven', 'receiver_rib_%d' % j, (bx, by, zc), (0, 0, 1), 0.122, 0.100, 0.018, seg=28)
    for j, a in enumerate((55, 125, 250, 290)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        S.cyl('otochlaven', 'receiver_stringer_%d' % j, (bx + 0.113 * c, by + 0.113 * s, -1.140), (bx + 0.113 * c, by + 0.113 * s, -0.590), 0.0085, seg=8)
    S.box('otochlaven', 'receiver_hatch', (bx - 0.040, bx + 0.040), (by - 0.128, by - 0.100), (-0.880, -0.735))
    hw.bolts('otochlaven', 'receiver_hatch', [(x, by - 0.128, zz) for x in (bx - 0.027, bx + 0.027) for zz in (-0.866, -0.750)], (0, -1, 0), r=0.0065)
    hw.bolt_ring('otochlaven', 'breech', (bx, by, -1.560), (0, 0, -1), 0.098, 8, start=9, r=0.0090)
    S.stack('otochlaven', 'breech_boss', (bx, by, -1.558), (0, 0, -1), [(0, 0.052), (0.010, 0.052), (0.016, 0.040)], seg=20)
    hw.bolt_ring('otochlaven', 'receiver_nose', (bx, by, -0.566), (0, 0, 1), 0.120, 6, start=30, r=0.0080)
    # гидромотор, коробка привода, шланги
    S.cyl('otochlaven', 'motor_cap', (0.372, 2.545, -1.512), (0.372, 2.545, -1.488), 0.050, seg=20)
    hw.bolt_ring('otochlaven', 'motor_cap', (0.372, 2.545, -1.512), (0, 0, -1), 0.036, 6, r=0.0065)
    hw.ring('otochlaven', 'motor_band', (0.372, 2.545, -1.446), (0, 0, 1), 0.067, 0.056, 0.016)
    S.cyl('otochlaven', 'motor_port', (0.372, 2.600, -1.405), (0.372, 2.636, -1.405), 0.017, seg=12)
    hw.sweep('otochlaven', 'wire_hose_motor', [(0.372, 2.628, -1.405), (0.345, 2.662, -1.360), (0.262, 2.660, -1.300), (0.205, 2.628, -1.235),
                                            (0.190, 2.606, -1.180)], 0.011)
    hw.bolts('otochlaven', 'drive_box', [(x, 2.668, zz) for x in (0.047, 0.118) for zz in (-1.335, -1.205)], (0, 1, 0), r=0.0070)
    S.box('otochlaven', 'drive_lid', (0.050, 0.115), (2.666, 2.676), (-1.318, -1.222))
    # рёбра J-образного лотка подачи
    pairs = (((-1.528, 2.350), (-1.466, 2.322)), ((-1.545, 2.250), (-1.468, 2.250)), ((-1.450, 2.143), (-1.420, 2.190)),
             ((-1.310, 2.140), (-1.310, 2.188)))
    for j, (o, i) in enumerate(pairs):
        d = Vector((o[0] - i[0], o[1] - i[1])).normalized()
        w = Vector((-d.y, d.x)) * 0.008
        a, b = Vector(o) + d * 0.0035, Vector(i) - d * 0.0035
        S.side('otochlaven', 'chute_rib_%d' % j, [tuple(a + w), tuple(a - w), tuple(b - w), tuple(b + w)], 0.058, 0.339)
    # гнутый рукав выброса гильз: от коробки вниз и к правой стенке канала
    duct = [(0.100, 2.372, -1.250), (0.096, 2.268, -1.262), (0.074, 2.212, -1.262), (0.040, 2.200, -1.250), (0.004, 2.222, -1.235),
            (-0.022, 2.285, -1.215)]
    hw.sweep('otochlaven', 'eject_duct', duct, 0.034, seg=8)
    for j in (1, 3):
        a, b = Vector(duct[j]), Vector(duct[j + 1])
        c = a.lerp(b, 0.5)
        d = (b - a).normalized()
        S.cyl('otochlaven', 'eject_duct_band_%d' % j, tuple(c - d * 0.009), tuple(c + d * 0.009), 0.0395, seg=10, exact=True)
    # люлька: болты щёк и плиты
    for tag, x, s in (('r', 0.040, -1), ('l', 0.303, 1)):
        hw.bolts('otochlaven', 'cheek_' + tag, [(x, y, zz) for y, zz in ((2.447, -1.075), (2.447, -0.975), (2.535, -1.080), (2.528, -0.968))],
                 (s, 0, 0), r=0.0085)
    hw.bolts('otochlaven', 'cradle_plate', [(x, 2.754, zz) for x in (0.070, 0.275) for zz in (-0.940, -0.790, -0.440, -0.295)], (0, 1, 0), r=0.0085)
    for zz in (-0.902, -0.622):
        S.box('otochlaven', 'cradle_tie_%d' % round(-zz * 100), (0.098, 0.246), (2.668, 2.690), (zz - 0.010, zz + 0.010))


def front_frame():
    """прицельные трубки передней рамки: стёкла, хомуты, регулировочные винты."""
    for tag, x in (('r', -0.286), ('l', 0.577)):
        S.cyl('ad_link', 'glass_sight_' + tag, (x, 2.428, 0.2705), (x, 2.428, 0.2745), 0.0150, seg=16)
        hw.ring('ad_link', 'sight_lip_' + tag, (x, 2.428, 0.262), (0, 0, 1), 0.0245, 0.0150, 0.016, seg=16)
        for j, z in enumerate((0.115, 0.200)):
            hw.ring('ad_link', 'sight_band_%s_%d' % (tag, j), (x, 2.428, z), (0, 0, 1), 0.0305, 0.0235, 0.016, seg=12)
        S.cyl('ad_link', 'sight_knob_%s' % tag, (x, 2.450, 0.158), (x, 2.474, 0.158), 0.011, seg=8, exact=True)
        S.cyl('ad_link', 'sight_wire_%s' % tag, (x, 2.408, 0.130), (x + (0.022 if x < 0 else -0.022), 2.384, 0.160), 0.0055, seg=8)
        inner = -0.262 if x < 0 else 0.556
        S.box('ad_link', 'sight_mount_' + tag, (min(x, inner) - 0.004, max(x, inner) + 0.004), (2.415, 2.442), (0.140, 0.176))
    hw.bolts('ad_link', 'link_bar', [(x, y, 0.182) for x, y in ((-0.180, 2.376), (-0.040, 2.322), (0.340, 2.322), (0.480, 2.380))],
             (0, 0, 1), r=0.0080)
    for tag, x in (('r', 0.035), ('l', 0.327)):
        hw.bolts('ad_link', 'link_rail_' + tag, [(x, 2.429, z) for z in (-0.330, -0.230, 0.040)], (0, 1, 0), r=0.0070)


# ---------- пусковые Stinger ----------
def stinger(prefix, first, x0, x1, y0, y1, z0, z1, holes):
    """обвес контейнера и содержимое труб: в трубе i головка спереди и крышка сзади на своей кости ad_stg<n>."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    b = 'otochlaven'
    # направляющие по четырём кромкам и их захваты
    for j, (x, y, s) in enumerate(((x0 + 0.050, y1, 1), (x1 - 0.062, y1, 1), (x0 + 0.050, y0 - 0.008, -1), (x1 - 0.062, y0 - 0.008, -1))):
        S.box(b, '%srail_%d' % (prefix, j), (x, x + 0.012), (y - 0.001, y + 0.009), (z0 + 0.012, z1 - 0.012))
        for k, z in enumerate((z0 + 0.055, (z0 + z1) / 2 + 0.065, z1 - 0.130)):
            S.box(b, '%sclip_%d_%d' % (prefix, j, k), (x - 0.007, x + 0.019), (y - 0.002, y + 0.0115), (z, z + 0.026))
    # торцы: окантовки труб, угловой крепёж, разъём
    for n, (hx, hy) in enumerate(holes):
        hw.ring(b, '%scollar_front_%d' % (prefix, n), (hx, hy, z1 - 0.002), (0, 0, 1), 0.0635, 0.0525, 0.008, seg=TUBE_SEG)
    for z, s in ((z1, 1), (z0, -1)):
        hw.bolts(b, '%scorner_%d' % (prefix, (s + 1) // 2), [(cx + sx * 0.172, cy + sy * 0.178, z) for sx in (-1, 1) for sy in (-1, 1)],
                 (0, 0, s), r=0.0090)
    S.box(b, prefix + 'plug', (cx - 0.030, cx + 0.030), (cy - 0.019, cy + 0.019), (z0 - 0.022, z0 + 0.003))
    S.cyl(b, prefix + 'plug_nose', (cx, cy, z0 - 0.020), (cx, cy, z0 - 0.040), 0.014, seg=12)
    # лючки обслуживания по бортам
    for x, s in ((x0, -1), (x1, 1)):
        for k, z in enumerate((z0 + 0.300, z1 - 0.470)):
            S.box(b, '%saccess_%d_%d' % (prefix, (s + 1) // 2, k), (x - 0.006, x + 0.006) if s < 0 else (x - 0.006, x + 0.006),
                  (cy - 0.075, cy + 0.075), (z, z + 0.170))
            hw.bolts(b, '%saccess_%d_%d' % (prefix, (s + 1) // 2, k), [(x + s * 0.006, cy + sy * 0.058, z + 0.085 + sy * 0.067) for sy in (-1, 1)],
                     (s, 0, 0), r=0.0085)
    for n, (hx, hy) in enumerate(holes):
        bone = 'ad_stg%d' % (first + n)
        tag = '%s%d' % (prefix, n)
        S.cyl(bone, prefix + 'missile_body_%d' % n, (hx, hy, z1 - 0.118), (hx, hy, z1 - 0.043), 0.0455, 0.0425, seg=16, exact=True)
        S.stack(bone, prefix + 'glass_seeker_%d' % n, (hx, hy, z1 - 0.044), (0, 0, 1),
                [(0, 0.0385), (0.016, 0.0340), (0.028, 0.0215), (0.034, 0.0055)], seg=16, exact=True)
        # крышка заднего торца
        S.cyl(bone, prefix + 'cap_%d' % n, (hx, hy, z0 + 0.003), (hx, hy, z0 + 0.012), 0.0512, seg=TUBE_SEG, exact=True)
        S.stack(bone, prefix + 'cap_boss_%d' % n, (hx, hy, z0 + 0.004), (0, 0, -1), [(0, 0.021), (0.005, 0.021), (0.009, 0.013)], seg=10, exact=True)
        for k, (w, h) in enumerate(((0.092, 0.008), (0.008, 0.092))):
            S.box(bone, prefix + 'cap_web_%d_%d' % (n, k), (hx - w / 2, hx + w / 2), (hy - h / 2, hy + h / 2), (z0 - 0.0005, z0 + 0.005))


def launcher_mounts():
    """крепёж кронштейна правой пусковой и опоры верхнего блока."""
    b = 'otochlaven'
    hw.bolts(b, 'side_saddle', [(x, 2.730, z) for x in (-1.215, -0.992) for z in (-1.175, -0.880, -0.575)], (0, 1, 0), r=0.0090)
    for k, z in enumerate((-1.190, -0.800)):
        s = -1 if k == 0 else 1
        hw.bolts(b, 'side_arm_%d' % k, [(x, y, z) for x, y in ((-1.040, 2.575), (-1.040, 2.660), (-1.170, 2.678), (-1.085, 2.420))], (0, 0, s), r=0.0090)
    S.box(b, 'side_arm_web', (-1.150, -1.060), (2.640, 2.702), (-0.700, -0.668))


# ---------- блок 70-мм НАР ----------
def hydra(cx, cy, r, z0, z1, spots):
    b = 'otochlaven'
    for k, (dx, dy) in enumerate(spots):
        S.stack('ad_rkt%d' % (k + 1), 'hy_rocket_%02d' % (k + 1), (cx + dx, cy + dy, z1 - 0.168), (0, 0, 1),
                [(0.0, 0.0292), (0.108, 0.0302), (0.136, 0.0195), (0.149, 0.0078), (0.162, 0.0038)], seg=12, exact=True)
    hw.ring(b, 'hy_lip_front', (cx, cy, z1 - 0.016), (0, 0, 1), r - 0.002, r - 0.0145, 0.019, seg=48)
    hw.ring(b, 'hy_lip_rear', (cx, cy, z0 + 0.012), (0, 0, -1), r - 0.016, r - 0.032, 0.016, seg=36)
    for z, rr in ((z0 + 0.060, r), (z1 - 0.045, r)):
        hw.ring(b, 'hy_band_%d' % round(-z * 100), (cx, cy, z), (0, 0, 1), rr + 0.005, rr - 0.004, 0.022, seg=40)
    hw.bolt_ring(b, 'hy_front', (cx, cy, z1 + 0.003), (0, 0, 1), r - 0.008, 12, start=15, r=0.0055, h=0.0045)
    hw.bolt_ring(b, 'hy_rear', (cx, cy, z0 - 0.004), (0, 0, -1), r - 0.024, 8, r=0.0060)
    for z in (-0.860, -0.510):
        # хомуты: ушки стяжки снизу по бокам и болты
        for s in (-1, 1):
            a = math.radians(-90 + s * 38)
            p = (cx + (r + 0.006) * math.cos(a), cy + (r + 0.006) * math.sin(a))
            S.box(b, 'hy_ear_%d_%d' % (round(-z * 100), (s + 1) // 2), (p[0] - 0.016, p[0] + 0.016), (p[1] - 0.018, p[1] + 0.014), (z - 0.024, z + 0.024))
            hw.bolt(b, 'hy_ear_%d_%d' % (round(-z * 100), (s + 1) // 2), (p[0] + s * 0.016, p[1] - 0.004, z), (s, 0, 0), r=0.0090)
        S.box(b, 'hy_lug_%d' % round(-z * 100), (cx - 0.016, cx + 0.016), (cy + r - 0.004, cy + r + 0.022), (z - 0.020, z + 0.020))
    S.box(b, 'hy_spine', (cx - 0.011, cx + 0.011), (cy + r - 0.003, cy + r + 0.007), (-0.980, -0.390))
    S.box(b, 'hy_socket', (cx - 0.030, cx + 0.030), (cy + r - 0.006, cy + r + 0.016), (-1.230, -1.140))
    hw.sweep(b, 'wire_hydra', [(cx, cy + r + 0.012, -1.180), (cx + 0.060, cy + r + 0.004, -1.262), (cx + 0.108, cy + r - 0.040, -1.285)], 0.0085)
    hw.bolts(b, 'hy_saddle', [(x, 2.780, z) for x, s in ((0.0605, -1), (0.2955, 1)) for z in (-0.900, -0.615, -0.335)], (1, 0, 0), r=0.0080)


# ---------- салон ----------
def salon():
    b = 'otocvez'
    # стенки канала орудия до самого пола погона: сидя не видно улицу под лобовым щитком
    S.box(b, 'wall_top_g', (0.341, 0.356), (1.808, 2.100), (-0.778, -0.275))
    S.box(b, 'wall_top_c', (-0.069, -0.054), (1.808, 2.100), (-0.778, -0.275))
    # короб боепитания в канале под казёнником и рукав к поддону
    S.box(b, 'ammo_box', (-0.050, 0.337), (1.020, 1.690), (-1.150, -0.830))
    S.box(b, 'ammo_lid', (-0.044, 0.331), (1.686, 1.712), (-1.140, -0.840))
    for k, y in enumerate((1.120, 1.320, 1.520)):
        for z, s in ((-1.150, -1), (-0.830, 1)):
            S.box(b, 'ammo_rib_%d_%d' % (k, (s + 1) // 2), (-0.040, 0.327), (y, y + 0.030), (z - 0.010, z + 0.010))
    hw.bolts(b, 'ammo_lid', [(x, 1.712, z) for x in (-0.025, 0.312) for z in (-1.115, -0.865)], (0, 1, 0), r=0.010)
    hw.handle(b, 'ammo', (0.075, 1.712, -0.990), (0.205, 1.712, -0.990), 0.034)
    S.box(b, 'ammo_duct', (0.075, 0.255), (1.700, 1.832), (-1.120, -0.960))
    for k, y in enumerate((1.735, 1.770, 1.805)):
        S.box(b, 'ammo_duct_rib_%d' % k, (0.067, 0.263), (y, y + 0.014), (-1.128, -0.952))
    for k, (y, z) in enumerate(((1.150, -1.000), (1.580, -1.000))):
        S.box(b, 'ammo_bracket_%d' % k, (-0.056, 0.343), (y, y + 0.034), (z - 0.026, z + 0.026))
    for role, sw in (('gunner', 0.340), ('commander', 0.300)):
        tag = role[0]
        px, py, pz = T.PROXY[role]
        # сиденье: рама под подушкой, тяга регулировки, трубки спинки
        S.box(b, 'seat_rail_%s' % tag, (px - sw / 2 + 0.030, px + sw / 2 - 0.030), (1.096, 1.124), (pz - 0.370, pz - 0.180))
        S.cyl(b, 'seat_collar_%s' % tag, (px, 1.060, pz - 0.28), (px, 1.100, pz - 0.28), 0.046)
        hw.sweep(b, 'handle_seat_%s' % tag, [(px, 1.108, pz - 0.230), (px + 0.100, 1.095, pz - 0.185), (px + 0.100, 1.095, pz - 0.150)], 0.0085)
        for k, dx in enumerate((-sw / 2 + 0.045, sw / 2 - 0.045)):
            hw.sweep(b, 'seat_wire_%s_%d' % (tag, k), [(px + dx * 0.3, 1.300, pz - 0.458), (px + dx, 1.345, pz - 0.470), (px + dx * 0.94, 1.645, pz - 0.470)], 0.0095)
        S.section(b, 'seat_pad_%s' % tag, [(px - sw / 2 + 0.048, 1.365), (px + sw / 2 - 0.048, 1.365), (px + sw / 2 - 0.058, 1.630),
                                           (px - sw / 2 + 0.058, 1.630)], pz - 0.428, pz - 0.413)
        hw.bolts(b, 'seat_%s' % tag, [(px, y, pz - 0.465) for y in (1.385, 1.600)], (0, 0, -1), r=0.0095)
        # пульт: окантовка экрана, кнопки, ручки настройки, козырёк
        face = lambda x, y, h: (x, y - 0.124 * h * -1, pz + 0.335 + (y - 1.560) * 0.125 - 0.992 * h)
        nrm = (0, 0.124, -0.992)
        S.torus(b, 'screen_frame_%s' % tag, [[face(x, y, h) for x, y in loop] for loop, h in (
            ([(px - 0.112, 1.668), (px + 0.112, 1.668), (px + 0.112, 1.852), (px - 0.112, 1.852)], -0.004),
            ([(px - 0.112, 1.668), (px + 0.112, 1.668), (px + 0.112, 1.852), (px - 0.112, 1.852)], 0.011),
            ([(px - 0.095, 1.683), (px + 0.095, 1.683), (px + 0.095, 1.836), (px - 0.095, 1.836)], 0.011),
            ([(px - 0.095, 1.683), (px + 0.095, 1.683), (px + 0.095, 1.836), (px - 0.095, 1.836)], -0.004))])
        for k in range(6):
            x = px - 0.100 + 0.040 * k
            S.cyl(b, 'button_%s_%d' % (tag, k), face(x, 1.636, -0.003), face(x, 1.636, 0.009), 0.0105, seg=8, exact=True)
        for k, x in enumerate((px - 0.130, px + 0.130)):
            for j, y in enumerate((1.700, 1.752, 1.804)):
                S.cyl(b, 'button_side_%s_%d_%d' % (tag, k, j), face(x, y, -0.003), face(x, y, 0.007), 0.0085, seg=8, exact=True)
            S.cyl(b, 'knob_%s_%d' % (tag, k), face(x, 1.592, -0.003), face(x, 1.592, 0.022), 0.0160, seg=12)
        S.side(b, 'panel_hood_%s' % tag, [(pz + 0.320, 1.882), (pz + 0.415, 1.882), (pz + 0.415, 1.902), (pz + 0.322, 1.892)], px - 0.160, px + 0.160)
        for k, hx in enumerate((px - 0.070, px + 0.130)):
            S.cyl(b, 'handle_cap_%s_%d' % (tag, k), (hx, 1.678, pz + 0.2505), (hx, 1.702, pz + 0.2480), 0.021, seg=12)
            S.box(b, 'handle_trigger_%s_%d' % (tag, k), (hx - 0.006, hx + 0.006), (1.620, 1.660), (pz + 0.264, pz + 0.282))
        # подкосы корзины: хомуты
        S.cyl(b, 'seat_foot_%s' % tag, (px, 0.944, pz - 0.28), (px, 0.962, pz - 0.28), 0.058)
    # юбки под внутренними кромками половин: без них изнутри видно небо в щель между полом погона и низом половины
    for tag, path in (('left', [(0.391, 0.060), (0.391, -0.860), (0.536, -1.300), (0.536, -1.486), (0.648, -1.486)]),
                      ('right', [(-0.076, 0.060), (-0.076, -1.640)])):
        for k, ((ax, az), (bx, bz)) in enumerate(zip(path, path[1:])):
            d = Vector((bx - ax, bz - az)).normalized()
            w = Vector((-d.y, d.x)) * 0.006
            S.plan(b, 'wall_skirt_%s_%d' % (tag, k), [(ax + w.x, az + w.y), (bx + w.x, bz + w.y), (bx - w.x, bz - w.y), (ax - w.x, az - w.y)],
                   2.060, 2.172)
    # шов между стенкой канала и поддоном; съёмные крышки на стенках перед сидящими
    S.box(b, 'wall_seam_g', (0.341, 0.356), (1.806, 1.834), (-1.175, -0.776))
    S.box(b, 'wall_seam_c', (-0.069, -0.054), (1.806, 1.834), (-1.175, -0.776))
    for tag, x, s in (('g', 0.356, 1), ('c', -0.069, -1)):
        S.box(b, 'wall_hatch_%s' % tag, (x - 0.001, x + 0.007) if s > 0 else (x - 0.007, x + 0.001), (1.440, 1.690), (-0.760, -0.500))
        hw.bolts(b, 'wall_hatch_%s' % tag, [(x + s * 0.007, y, z) for y in (1.462, 1.668) for z in (-0.736, -0.524)], (s, 0, 0), r=0.0095, h=0.005)
        hw.handle(b, 'wall_hatch_%s' % tag, (x + s * 0.007, 1.565, -0.680), (x + s * 0.007, 1.565, -0.580), 0.016, r=0.0058, up=(s, 0, 0))
    # приборные блоки на стенках канала: лицевые панели, тумблеры
    S.box(b, 'switch_face_g', (0.376, 0.384), (1.040, 1.200), (-0.540, -0.340))
    for k, (y, z) in enumerate([(y, z) for y in (1.080, 1.160) for z in (-0.510, -0.460, -0.410, -0.365)]):
        S.cyl(b, 'switch_wire_g_%d' % k, (0.382, y, z), (0.398, y + 0.008, z), 0.0048, seg=6, exact=True)
    S.box(b, 'radio_face_c', (-0.032, -0.024), (1.240, 1.500), (-1.120, -0.950))
    S.box(b, 'radio_c', (-0.168, -0.062), (1.575, 1.745), (-1.178, -1.108))
    for k, (x, y) in enumerate(((-0.145, 1.610), (-0.100, 1.610), (-0.145, 1.700), (-0.100, 1.700))):
        S.cyl(b, 'knob_radio_%d' % k, (x, y, -1.110), (x, y, -1.090), 0.0145, seg=12)
    S.box(b, 'intercom_g', (0.350, 0.398), (1.620, 1.765), (-1.176, -1.108))
    for k, y in enumerate((1.650, 1.700)):
        S.cyl(b, 'knob_intercom_%d' % k, (0.376, y, -1.110), (0.376, y, -1.092), 0.0120, seg=12)
    hw.sweep(b, 'wire_intercom_g', [(0.368, 1.620, -1.140), (0.362, 1.450, -1.120), (0.362, 1.250, -0.700), (0.366, 1.210, -0.520)], 0.0075)
    hw.sweep(b, 'wire_radio_c', [(-0.075, 1.575, -1.140), (-0.078, 1.540, -1.120), (-0.056, 1.500, -1.060), (-0.050, 1.485, -1.040)], 0.0075)
    hw.sweep(b, 'wire_panel_c', [(-0.076, 1.930, -0.352), (-0.078, 1.760, -0.420), (-0.076, 1.700, -0.900), (-0.050, 1.520, -0.990)], 0.0075)
    # огнетушитель на стенке канала перед командиром
    S.stack(b, 'extinguisher', (-0.114, 0.990, -0.318), (0, 1, 0), [(0, 0.030), (0.016, 0.043), (0.268, 0.043), (0.300, 0.028), (0.312, 0.014),
                                                                   (0.338, 0.014)], seg=20)
    S.box(b, 'extinguisher_grip', (-0.140, -0.100), (1.328, 1.348), (-0.332, -0.304))
    for k, y in enumerate((1.050, 1.210)):
        hw.ring(b, 'extinguisher_band_%d' % k, (-0.114, y, -0.318), (0, 1, 0), 0.0475, 0.0415, 0.022, seg=14)
        S.box(b, 'extinguisher_arm_%d' % k, (-0.080, -0.062), (y, y + 0.022), (-0.332, -0.304))
    # изнутри половин: обивка проёмов, окуляры передних перископов, плафоны, коробки
    for tag, poly in (('left', T.OPEN_L), ('right', T.OPEN_R)):
        out = hw.shrink_loop(poly, -0.015)
        S.torus(b, 'hatch_padding_' + tag, [T.ring3(out, T.ROOF - T.T - 0.016), T.ring3(out, T.ROOF - T.T + 0.004), T.ring3(poly, T.ROOF - T.T + 0.004),
                                            T.ring3(poly, T.ROOF - T.T - 0.016)])
    for tag, x in (('left', 0.650), ('right', -0.345)):
        S.box(b, 'eyepiece_' + tag, (x - 0.078, x + 0.078), (2.572, 2.634), (-0.494, -0.455))
        S.box(b, 'glass_eyepiece_' + tag, (x - 0.060, x + 0.060), (2.584, 2.620), (-0.4975, -0.492))
        S.box(b, 'eyepiece_pad_' + tag, (x - 0.070, x + 0.070), (2.562, 2.576), (-0.504, -0.462))
    for tag, x, z in (('left', 0.545, -1.050), ('right', -0.420, -1.150)):
        S.cyl(b, 'dome_base_' + tag, (x, 2.633, z), (x, 2.606, z), 0.050)
        S.stack(b, 'glass_dome_' + tag, (x, 2.608, z), (0, -1, 0), [(0, 0.037), (0.012, 0.032), (0.020, 0.018)], seg=20)
    S.box(b, 'junction_left', (0.600, 0.800), (2.300, 2.470), (-1.478, -1.420))
    S.box(b, 'junction_right', (-0.640, -0.360), (2.330, 2.500), (-1.620, -1.545))
    for tag, x in (('left', 0.700), ('right', -0.500)):
        z = -1.420 if tag == 'left' else -1.545
        hw.sweep(b, 'wire_junction_' + tag, [(x, 2.465, z - 0.028), (x, 2.560, z + 0.030), (x - 0.050, 2.615, z + 0.160), (x - 0.060, 2.622, -1.000)], 0.0085)


# фаски там, где shapes.finalize их не ставит
CHAMFERS = [(r'half_(left|right)', 0.008), (r'pan', 0.004), (r'optic_body', 0.007),
            (r'hy_saddle', 0.004), (r'side_arm(_front)?', 0.005), (r'lid_(gunner|commander)', 0.006), (r'feed_chute', 0.004),
            (r'rear_shelf', 0.006), (r'rear_door_left', 0.004), (r'mast_back', 0.003), (r'roof_access', 0.003), (r'slope_lid_.*', 0.003)]
# мелочь, которой фаска не нужна: удваивает треугольники и не видна
PLAIN = (r'ring|(st_|side_)pod|cradle_post_.*|ammo_(rib|duct|bracket|lid).*|junction_.*|radio_c|intercom_g|box_wall_.*|panel_(post|arm)_.*|'
         r'handle_arm_.*|wall_.*|seat_(rail|bar)_.*|.*(_ring|_flange|_band|_lip(_.*)?|_seal|_rib(_.*)?|_clip(_.*)?|padding.*|_leaf(_.*)?|_foot(_.*)?|_web(_.*)?|_trigger_.*|'
         r'_jamb_.*|_sill|_lintel|rail_.*|eyepiece.*|switch_face_.*|radio_face_.*|extinguisher.*|_pad_.*|_latch(_.*)?)')


def build(turret):
    global T
    T = turret
    front_lids()
    hatch_posts()
    side_panels()
    smoke()
    rear_left()
    rear_right()
    antennas()
    mast()
    gun_rest()
    front_fittings()
    ring_bolts()
    roof()
    hatches()
    optics()
    drums()
    gun()
    front_frame()
    launcher_mounts()
    salon()


def finish():
    hw.finalize(CHAMFERS, PLAIN)


def pivots():
    return {
        'aerials': {k: {'bone': k, 'parent': 'otocvez', 'base': [round(a, 4) for a in v[0]], 'top': [round(a, 4) for a in v[1]]}
                    for k, v in AERIALS.items()},
        'flag_proxy': {'proxy': r'\a3\data_f\proxies\flags\flag_auto', 'pos': list(FLAG),
                       'note': 'у LAV-25 прокси на (0; 4,04; -1,806) над своими антеннами; здесь ниже, у правой внутренней антенны'},
        'smoke_muzzles': SMOKE,
        'periscopes': PERISCOPES,
        'hide_on_fire': {'stinger': ['ad_stg%d' % i for i in range(1, 9)], 'hydra_stinger': ['ad_stg%d' % i for i in range(1, 5)],
                         'rockets': ['ad_rkt%d' % i for i in range(1, 20)],
                         'note': 'ad_stg1..4 — трубы правого блока, ad_stg5..8 — верхнего; всё дочернее к otochlaven; порядок выстрелов — этап 7'},
    }
