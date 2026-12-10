# Этап 3: крыша — поворотный кронштейн M240B у люка командира (по образцу) и свои дымовые блоки веером.
# Координаты замеров (X влево, Y вверх, Z вперёд), без сдвига узла миномёта. Сам пулемёт — из RHS (m240B_vehiclepintle),
# в модель вклеивается на этапе 6; здесь задана только его посадка (details.json: mg.gun_from_rhs).
# Кости: mg_rail — неподвижный рельс на подкове; mg_turret — кронштейн, поворот вокруг оси люка; mg_gun — качание
# на штифте вертлюга; smoke — дымовые блоки (неподвижны).
import math
from mathutils import Vector

import hw
S = hw.S

# ---------- кронштейн ----------
AXIS = (-0.4536, -0.6928)          # ось поворота = центр подковы RHS (подгонка по вершинам её верха)
HORSE_Y = 2.301                    # верх подковы
RAIL_AZ = 116.0                    # дуги подковы кончаются на ±116,6°
REACH = 0.900                      # от оси люка до штифта вертлюга
PIVOT = Vector((AXIS[0], 2.765, AXIS[1] + REACH))
SPINDLE = 0.930                    # ось передней стойки
TRAVERSE = (-105.0, 90.0)          # поворот от носа, влево положительный: по stage3_check, с запасом 3°
# наш LOD: какой LOD пулемёта RHS. «View Gunner» самого RHS не годится: в нём нет крышки приёмника и ленты
GUN_LODS = {'res 1': 'res 0', 'View Gunner': 'res 0', 'res 2': 'res 2', 'res 3': 'res 3'}
ELEVATION = (-15.0, 20.0)          # качание пулемёта: приклад RHS касается крышки поворотной коробки с +23°
# посадка пулемёта RHS: штифтовое отверстие под коробкой в его координатах замеров (ствол вдоль -X)
PIN_IN_RHS = (-0.220, 0.047, 0.0)
RHS_DROP = ('bipod', 'bipodr', 'bipodl', 'bipod_base', 'm240', 'rifle',        # сошки на вертлюге не нужны
            'bullet_001', 'bullet_002', 'bullet_003', 'bullet_004')              # патроны целиком внутри своего короба

# ---------- дымы ----------
SMOKE_AT = {1: (1.075, 2.098, 0.030), -1: (-1.085, 2.099, 0.030)}           # центр блока на крыше (левый, правый)
SMOKE_AZ = (20.0, 38.0, 56.0, 74.0)     # курсы труб от носа наружу
SMOKE_EL = 32.0
TUBE_LEN, TUBE_RO, TUBE_RI = 0.190, 0.040, 0.0335

CHAMFERS = []


def at(az, r, y):
    """точка на круге вокруг оси люка: az от носа, влево положительный."""
    a = math.radians(az)
    return (AXIS[0] + r * math.sin(a), y, AXIS[1] + r * math.cos(a))


def sector(bone, name, a0, a1, r0, r1, y0, y1, step=3.0):
    n = max(2, int(math.ceil((a1 - a0) / step)) + 1)
    rings = []
    for k in range(n):
        a = a0 + (a1 - a0) * k / (n - 1)
        rings.append([at(a, r0, y0), at(a, r1, y0), at(a, r1, y1), at(a, r0, y1)])
    return S.loft(bone, name, rings)


def band(bone, name, base, d, s0, s1, ro, ri, seg=24):
    """кольцо (обечайка) с отверстием вокруг оси d."""
    d = Vector(d).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    B = Vector(base)
    rings = []
    for i in range(seg):
        t = 2 * math.pi * (i + 0.5) / seg
        r = u * math.cos(t) + v * math.sin(t)
        rings.append([tuple(B + d * s0 + r * ri), tuple(B + d * s0 + r * ro), tuple(B + d * s1 + r * ro), tuple(B + d * s1 + r * ri)])
    return S.torus(bone, name, rings)


def mount():
    ax, az = AXIS
    X = lambda x: ax + x
    Z = lambda r: az + r
    bx = lambda b, n, x, y, r: S.box(b, n, (X(x[0]), X(x[1])), y, (Z(r[0]), Z(r[1])))
    # неподвижный рельс на подкове (перекрывает её передний разрыв), упоры на концах
    sector('mg_rail', 'ring_rail', -RAIL_AZ, RAIL_AZ, 0.425, 0.470, HORSE_Y - 0.002, HORSE_Y + 0.012)
    for k, a in enumerate((-RAIL_AZ, RAIL_AZ)):
        sector('mg_rail', 'ring_stop%d' % k, a - (2.6 if a > 0 else 0.0), a + (2.6 if a < 0 else 0.0), 0.419, 0.477, HORSE_Y - 0.002, HORSE_Y + 0.030)
    for k, a in enumerate((-106, -88, -70, -52, -34, 34, 52, 70, 88, 106)):
        hw.bolt('mg_rail', 'rail%d' % k, at(a, 0.4475, HORSE_Y + 0.012), (0, 1, 0), r=0.0085, h=0.0045)
    b = 'mg_turret'
    # башмак на рельсе с захватом снаружи и стопором
    sector(b, 'shoe', -10.5, 10.5, 0.400, 0.494, HORSE_Y + 0.012, HORSE_Y + 0.044)
    sector(b, 'shoe_lip', -8.0, 8.0, 0.4915, 0.505, HORSE_Y - 0.004, HORSE_Y + 0.030)
    for k, a in enumerate((-7.0, 7.0)):
        for j, r in enumerate((0.4115, 0.482)):
            hw.bolt(b, 'shoe%d%d' % (k, j), at(a, r, HORSE_Y + 0.044), (0, 1, 0), r=0.0085, h=0.0045)
    S.bar(b, 'shoe_lock_bar', [at(8.5, 0.470, 2.334), at(19.0, 0.510, 2.350)], 0.0065)
    hw.ball(b, 'shoe_lock_ball', at(20.0, 0.514, 2.352), 0.011)
    # стойка и поворотная коробка
    # коробка и рука ниже образца (на 6 и 4 см): иначе приклад и рукоятка RHS упираются в них уже выше +17°
    bx(b, 'mount_post', (-0.034, 0.034), (2.343, 2.383), (0.408, 0.470))
    bx(b, 'swing_base', (-0.046, 0.046), (2.368, 2.385), (0.385, 0.495))
    bx(b, 'swing_box', (-0.050, 0.050), (2.381, 2.513), (0.365, 0.522))
    bx(b, 'swing_cap', (-0.044, 0.044), (2.510, 2.526), (0.380, 0.508))
    for k, (x, r) in enumerate(((-0.031, 0.392), (0.031, 0.392), (-0.031, 0.496), (0.031, 0.496))):
        hw.bolt(b, 'swing_cap%d' % k, (X(x), 2.526, Z(r)), (0, 1, 0), r=0.0075, h=0.0045)
    S.cyl(b, 'swing_pivot', (X(0), 2.524, Z(0.444)), (X(0), 2.536, Z(0.444)), 0.019, seg=6, exact=True)
    bx(b, 'swing_side_plate', (-0.058, -0.047), (2.404, 2.488), (0.392, 0.495))
    for k, (y, r) in enumerate(((2.416, 0.405), (2.476, 0.405), (2.416, 0.482), (2.476, 0.482))):
        hw.bolt(b, 'swing_side%d' % k, (X(-0.058), y, Z(r)), (-1, 0, 0), r=0.0065, h=0.004)
    S.cyl(b, 'clamp_rod', (X(-0.055), 2.446, Z(0.452)), (X(-0.122), 2.446, Z(0.452)), 0.0115, seg=10)
    hw.knurl(b, 'clamp_knob', (X(-0.112), 2.446, Z(0.452)), (X(-0.142), 2.446, Z(0.452)), 0.020, seg=14)
    S.bar(b, 'swing_lever_bar', [(X(0.048), 2.413, Z(0.480)), (X(0.092), 2.403, Z(0.500)), (X(0.100), 2.403, Z(0.545))], 0.0065)
    hw.ball(b, 'swing_lever_ball', (X(0.1005), 2.403, Z(0.553)), 0.0105)
    # рука вперёд с косынкой
    bx(b, 'mount_arm', (-0.022, 0.022), (2.447, 2.488), (0.515, 0.905))
    S.side(b, 'arm_gusset', [(Z(0.512), 2.396), (Z(0.534), 2.396), (Z(0.668), 2.449), (Z(0.512), 2.449)], X(-0.009), X(0.009))
    for k, r in enumerate((0.56, 0.86)):
        for j, x in enumerate((-0.022, 0.022)):
            hw.bolt(b, 'arm%d%d' % (k, j), (X(x), 2.4675, Z(r)), (1 if x > 0 else -1, 0, 0), r=0.008, h=0.0045)
    # передняя стойка, шпиндель вертлюга
    S.stack(b, 'front_sleeve', (X(0), 0.0, Z(SPINDLE)), (0, 1, 0), [(2.385, 0.029), (2.396, 0.036), (2.508, 0.036), (2.520, 0.029)], seg=24)
    S.cyl(b, 'front_cap', (X(0), 2.375, Z(SPINDLE)), (X(0), 2.387, Z(SPINDLE)), 0.019, seg=6, exact=True)
    S.cyl(b, 'spindle', (X(0), 2.516, Z(SPINDLE)), (X(0), 2.630, Z(SPINDLE)), 0.022, seg=16)
    S.cyl(b, 'spindle_collar', (X(0), 2.600, Z(SPINDLE)), (X(0), 2.627, Z(SPINDLE)), 0.031, seg=18, exact=True)
    S.bar(b, 'sleeve_lock_bar', [(X(-0.030), 2.488, Z(SPINDLE)), (X(-0.080), 2.488, Z(SPINDLE - 0.012))], 0.0065)
    hw.ball(b, 'sleeve_lock_ball', (X(-0.086), 2.488, Z(SPINDLE - 0.0135)), 0.0105)
    # вилка вертлюга
    bx(b, 'yoke_base', (-0.056, 0.056), (2.624, 2.649), (0.862, 0.964))
    prof = [(Z(0.866), 2.646), (Z(0.962), 2.646), (Z(0.946), 2.700), (Z(0.924), 2.784), (Z(0.912), 2.795), (Z(0.888), 2.795), (Z(0.876), 2.784), (Z(0.882), 2.716), (Z(0.866), 2.676)]
    for k, (x0, x1) in enumerate(((-0.055, -0.039), (0.039, 0.055))):    # на левом боку пулемёта у штифта шпенёк до 38 мм
        S.side(b, 'yoke_cheek%d' % k, prof, X(x0), X(x1))
    for j, r in enumerate((0.882, 0.944)):                                # слева головки не ставятся: там полка короба
        hw.bolt(b, 'yoke%d' % j, (X(-0.055), 2.663, Z(r)), (-1, 0, 0), r=0.0065, h=0.004)
    py, pz = PIVOT.y, PIVOT.z
    S.cyl(b, 'yoke_pin', (X(-0.060), py, pz), (X(0.0565), py, pz), 0.0085, seg=10)
    S.cyl(b, 'yoke_pin_head', (X(-0.069), py, pz), (X(-0.054), py, pz), 0.0145, seg=6, exact=True)
    S.cyl(b, 'yoke_pin_lock', (X(0.054), py, pz), (X(0.0572), py, pz), 0.012, seg=10)
    # ---------- качающееся: короб с лентой слева и его полка ----------
    g = 'mg_gun'
    P = lambda x, y, z: (PIVOT.x + x, PIVOT.y + y, PIVOT.z + z)
    gb = lambda n, x, y, z: S.box(g, n, (PIVOT.x + x[0], PIVOT.x + x[1]), (PIVOT.y + y[0], PIVOT.y + y[1]), (PIVOT.z + z[0], PIVOT.z + z[1]))
    gb('ammo_box', (0.061, 0.195), (-0.165, -0.014), (-0.206, -0.014))
    gb('ammo_box_rim', (0.058, 0.198), (-0.024, -0.012), (-0.209, -0.011))
    gb('ammo_box_lid', (0.123, 0.199), (-0.013, -0.004), (-0.208, -0.012))
    for k, z in enumerate((-0.168, -0.110, -0.052)):
        gb('ammo_box_press%d' % k, (0.193, 0.1995), (-0.150, -0.038), (z - 0.008, z + 0.008))
    gb('ammo_box_latch', (0.1955, 0.206), (-0.044, -0.012), (-0.128, -0.092))
    S.bar(g, 'ammo_box_handle', [P(0.125, -0.004, -0.170), P(0.137, 0.016, -0.150), P(0.137, 0.016, -0.080), P(0.125, -0.004, -0.060)], 0.0048)
    gb('ammo_tray', (0.016, 0.064), (-0.021, -0.009), (-0.162, -0.044))
    gb('ammo_tray_side', (0.0578, 0.0625), (-0.085, -0.014), (-0.162, -0.044))      # короткая: при +25° не доходит до вилки
    for k, z in enumerate((-0.150, -0.056)):
        hw.bolt(g, 'tray%d' % k, P(0.035, -0.009, z), (0, 1, 0), r=0.0065, h=0.004)


# ---------- дымовые блоки ----------
def smoke_dirs():
    """[(основание трубы, направление, сторона, номер)]"""
    res = []
    for side, (cx, cy, cz) in SMOKE_AT.items():
        perp = Vector((side * 0.7071, 0, -0.7071))                # ряд труб по диагонали угла: спереди изнутри — назад наружу
        for k, a in enumerate(SMOKE_AZ):
            base = Vector((cx, cy + 0.067, cz)) + perp * ((k - 1.5) * 0.082)
            az, el = math.radians(side * a), math.radians(SMOKE_EL)
            d = Vector((math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)))
            res.append((base, d, side, k))
    return res


def smoke():
    b = 'smoke'
    for side, (cx, cy, cz) in SMOKE_AT.items():
        t = 'l' if side > 0 else 'r'
        X = lambda x: cx + side * x                               # x наружу от центра блока
        outline = [(X(-0.108), cz - 0.082), (X(-0.070), cz - 0.118), (X(0.108), cz - 0.118), (X(0.108), cz + 0.086), (X(0.070), cz + 0.122), (X(-0.108), cz + 0.122)]
        S.plan(b, 'launcher_base_' + t, outline, cy - 0.003, cy + 0.012)
        for k, (x, z) in enumerate(((-0.090, 0.100), (-0.090, -0.070), (0.090, -0.098), (0.090, 0.068), (-0.012, -0.102), (0.012, 0.104))):
            hw.bolt(b, 'launcher_%s%d' % (t, k), (X(x), cy + 0.012, cz + z), (0, 1, 0), r=0.0095, h=0.005)
        # распределительная коробка проводки
        S.box(b, 'launcher_junction_' + t, tuple(sorted((X(-0.100), X(-0.048)))), (cy + 0.010, cy + 0.044), (cz - 0.098, cz - 0.052))
        hw.bolt(b, 'junction_%s' % t, (X(-0.074), cy + 0.044, cz - 0.075), (0, 1, 0), r=0.007)
    saddles = {}
    for base, d, side, k in smoke_dirs():
        t = 'l' if side > 0 else 'r'
        n = '%s%d' % (t, k)
        cx, cy, cz = SMOKE_AT[side]
        p = lambda s: tuple(base + d * s)
        S.tube(b, 'mortar_tube_' + n, p(0.0), p(TUBE_LEN), TUBE_RO, TUBE_RI, 0.152, seg=20)
        S.cyl(b, 'launcher_breech_' + n, p(-0.026), p(0.014), 0.0445, seg=20)
        S.cyl(b, 'launcher_contact_' + n, p(-0.040), p(-0.024), 0.019, seg=10)
        band(b, 'launcher_lip_' + n, base, d, TUBE_LEN - 0.014, TUBE_LEN + 0.001, 0.0438, TUBE_RO - 0.001)
        band(b, 'launcher_clamp_' + n, base, d, 0.052, 0.074, 0.0442, TUBE_RO - 0.001)
        S.cyl(b, 'launcher_grenade_' + n, p(0.034), p(0.052), 0.030, 0.022, seg=14)
        mid = base + d * 0.063
        foot = Vector((mid.x - d.x * 0.012, cy + 0.008, mid.z - d.z * 0.012))
        S.cyl(b, 'launcher_saddle_' + n, tuple(foot), tuple(mid - Vector((0, 0.030, 0))), 0.018, 0.015, seg=10)
        S.box(b, 'launcher_shoe_' + n, (foot.x - 0.024, foot.x + 0.024), (cy + 0.009, cy + 0.019), (foot.z - 0.024, foot.z + 0.024))
        saddles.setdefault(side, []).append(mid - Vector((0, 0.044, 0)))
        end = base - d * 0.040
        junction = Vector((cx - side * 0.074, cy + 0.030, cz - 0.075))
        S.bar(b, 'wire_%s' % n, [tuple(end + d * 0.006), (end.x - side * 0.006, cy + 0.016, end.z - 0.012), tuple(junction)], 0.0042)
    for side, pts in saddles.items():
        S.bar(b, 'launcher_brace_%s_bar' % ('l' if side > 0 else 'r'), [tuple(p) for p in pts], 0.0095)


def build():
    mount()
    smoke()


def pivots():
    v = lambda p: [round(float(a), 4) for a in p]
    ax, az = AXIS
    gun = lambda p: Vector((PIVOT.x + (p[2] - PIN_IN_RHS[2]), PIVOT.y + (p[1] - PIN_IN_RHS[1]), PIVOT.z - (p[0] - PIN_IN_RHS[0])))
    return {
        'mg': {
            'turret_axis': {'a': v((ax, 2.30, az)), 'b': v((ax, 2.90, az))},
            'gun_axis': {'a': v((PIVOT.x + 0.15, PIVOT.y, PIVOT.z)), 'b': v((PIVOT.x - 0.15, PIVOT.y, PIVOT.z))},
            'pivot': v(PIVOT), 'rail_az': RAIL_AZ,
            'traverse': list(TRAVERSE), 'elevation': list(ELEVATION),
            'gun_lods': GUN_LODS,
            'gun_from_rhs': {'model': r'rhsusf\addons\rhsusf_weapons2\M240\m240B_vehiclepintle.p3d', 'pin': list(PIN_IN_RHS),
                             'rule': 'x = pivot.x + p.z; y = pivot.y + (p.y - pin.y); z = pivot.z - (p.x - pin.x); p - точка модели RHS в замерах',
                             'drop': list(RHS_DROP)},
            'gun_beg': v(gun((-0.805, 0.100, 0.0))), 'gun_end': v(gun((-0.400, 0.100, 0.0))),
            # глаз на линии «апертура целика — вершина мушки» (мушка RHS на y 0,1537); выше неё мушку закрывает целик
            'sight_eye': v(gun((0.300, 0.1537, 0.0))),
        },
        'smoke': [{'side': 'l' if side > 0 else 'r', 'n': k, 'muzzle': v(base + d * TUBE_LEN), 'dir': v(d)} for base, d, side, k in smoke_dirs()],
    }
