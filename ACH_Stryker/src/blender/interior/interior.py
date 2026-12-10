# Этап 5: свой салон — корзина башни (вращается с ней), посты наводчика и командира, боеукладка в корме.
# Кресло, монитор, рукоятки и экран BFT — из RHS (tools/interior_cut.js), здесь только их крепления.
# blender -b --factory-startup -P interior.py -- <выход: interior.obj, interior.blend, interior.json>
#
# Система замеров: X влево, Y вверх от земли, Z вперёд. Объект «<кость>|<класс>_<имя>»:
# кость otocvez — вращается с башней, korba — неподвижно в корпусе.
# Классы: p краска салона, k резина и мягкая обивка, m тёмный металл, o ящики приборов, b латунь,
# g корпуса снарядов, t сердечники, r красное, w плафон, y маркировочный поясок; glass — стёкла (материал ach_st_glass).
import json, math, os, sys
import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'turret'))
import shapes as S

out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
S.reset()

T = 'otocvez'
H = 'korba'
AX = (-0.005, -0.866)               # ось погона (x, z)
CUP = (-0.70, -0.86)                # ось люка командира
FLOOR = 0.744                       # низ пола корзины: в колодце под полом RHS (tools/interior_cut.js)
HULL_FLOOR = 0.815                  # пол RHS
CEIL = (1.850, 1.872)               # потолок корзины: под ним головы экипажа
GUNNER_C = (0.60, -1.06)
GUNNER_LID = S.fillet([(0.40, -0.925), (0.465, -0.850), (0.715, -0.850), (0.795, -0.945), (0.795, -1.175), (0.725, -1.268), (0.480, -1.268), (0.40, -1.180)])   # как в turret.py
CMDR_N = 32
CMDR_HOLE, GUNNER_HOLE = 0.238, 0.855


def circle(r, y, n=72, c=AX):
    return [(c[0] + math.sin(2 * math.pi * (i + 0.5) / n) * r, y, c[1] + math.cos(2 * math.pi * (i + 0.5) / n) * r) for i in range(n)]


def cmdr_outline(r):
    return [(CUP[0] + math.sin(2 * math.pi * (i + 0.5) / CMDR_N) * r, CUP[1] + math.cos(2 * math.pi * (i + 0.5) / CMDR_N) * r) for i in range(CMDR_N)]


def gunner_outline(k):
    return [(GUNNER_C[0] + (x - GUNNER_C[0]) * k, GUNNER_C[1] + (z - GUNNER_C[1]) * k) for x, z in GUNNER_LID]


def band(bone, name, outline, profile):
    """окантовка по контуру: outline(a) -> [(x, z)], profile [(a, y)] — сечение по кругу."""
    S.torus(bone, name, [[(x, y, z) for x, z in outline(a)] for a, y in profile])


def radial(r, deg):
    """точка (x, z) на расстоянии r от оси; угол от носа, + влево."""
    a = math.radians(deg)
    return (AX[0] + math.sin(a) * r, AX[1] + math.cos(a) * r)


# ================= потолок, погон, окантовки проёмов =================
def ceiling():
    S.cyl(T, 'p_ceiling', (AX[0], CEIL[0], AX[1]), (AX[0], CEIL[1], AX[1]), 0.955, seg=48)
    S.cut(('p_ceiling',), cmdr_outline(CMDR_HOLE))
    S.cut(('p_ceiling',), gunner_outline(GUNNER_HOLE))
    # щель под лоток орудия
    S.cut(('p_ceiling',), [(-0.232, -1.165), (0.232, -1.165), (0.232, -1.835), (-0.232, -1.835)])
    for k, x in enumerate((-0.247, 0.247)):
        S.box(T, 'm_slot_edge_%d' % k, (x - 0.015, x + 0.015), (1.834, 1.852), (-1.80, -1.15))
    S.box(T, 'm_slot_edge_f', (-0.262, 0.262), (1.834, 1.852), (-1.165, -1.135))
    # зубчатый венец погона
    S.torus(T, 'm_race', [circle(0.992, 1.818), circle(0.992, 1.852), circle(0.948, 1.852), circle(0.948, 1.818)])
    for i in range(24):
        x, z = radial(0.957, i * 15 + 7)
        S.bolt(T, 'race_%d' % i, (x, 1.818, z), (0, -1, 0), r=0.008)
    for i, o in enumerate(S.PARTS):
        if o[1].startswith('bolt_race'):
            S.PARTS[i] = (o[0], 'm_' + o[1], o[2])
            o[2].name = '%s|m_%s' % (o[0], o[1])
    # обечайки проёмов от потолка до крышки и мягкая окантовка снизу
    band(T, 'p_coaming_cmdr', cmdr_outline, [(0.2375, 1.852), (0.2375, 2.074), (0.2340, 2.074), (0.2340, 1.852)])
    band(T, 'k_pad_cmdr', cmdr_outline, [(0.2470, 1.842), (0.2490, 1.830), (0.2700, 1.828), (0.2800, 1.840), (0.2780, 1.852), (0.2480, 1.852)])
    band(T, 'p_coaming_gunner', gunner_outline, [(0.853, 1.852), (0.853, 2.088), (0.838, 2.088), (0.838, 1.852)])
    band(T, 'k_pad_gunner', gunner_outline, [(0.862, 1.842), (0.872, 1.830), (0.945, 1.828), (0.975, 1.840), (0.968, 1.852), (0.866, 1.852)])


def eyepiece(name, x, z, toward, y=1.808):
    """окуляр смотрового прибора под потолком, стеклом к точке toward (x, z)."""
    yaw = math.degrees(math.atan2(toward[0] - x, toward[1] - z))
    a = math.radians(yaw)
    f = (math.sin(a), math.cos(a))
    S.rbox(T, 'p_eye_' + name, (x, y + 0.022, z), (0.125, 0.046, 0.052), yaw=yaw)
    S.rbox(T, 'glass_eye_' + name, (x + f[0] * 0.027, y + 0.018, z + f[1] * 0.027), (0.100, 0.024, 0.004), yaw=yaw)
    S.rbox(T, 'k_brow_' + name, (x + f[0] * 0.030, y + 0.037, z + f[1] * 0.030), (0.120, 0.012, 0.014), yaw=yaw)


# ================= пол корзины и стойки =================
def basket():
    S.cyl(T, 'm_floor', (AX[0], FLOOR, AX[1]), (AX[0], FLOOR + 0.014, AX[1]), 0.772, seg=48)
    for i in range(-6, 7):
        z = AX[1] + i * 0.105
        half = math.sqrt(max(0.0, 0.74 ** 2 - (i * 0.105) ** 2))
        if half > 0.1:
            S.box(T, 'm_tread_bar_%d' % (i + 6), (AX[0] - half, AX[0] + half), (FLOOR + 0.012, FLOOR + 0.017), (z - 0.011, z + 0.011))
    S.torus(T, 'p_floor_rim', [circle(0.776, FLOOR + 0.002), circle(0.776, FLOOR + 0.017), circle(0.758, FLOOR + 0.017), circle(0.758, FLOOR + 0.002)])
    # стенка колодца неподвижна
    S.torus(H, 'p_well', [circle(0.852, FLOOR - 0.008), circle(0.852, HULL_FLOOR), circle(0.836, HULL_FLOOR), circle(0.836, FLOOR - 0.008)])
    S.torus(H, 'p_well_floor', [circle(0.840, FLOOR - 0.008), circle(0.840, FLOOR - 0.003), circle(0.750, FLOOR - 0.003), circle(0.750, FLOOR - 0.008)])
    # стойки: до бортов RHS (|x| 0,78 ниже y 1,26) основание должно быть ближе 0,76 к оси
    posts = {'gunner_front': (0.748, -0.610), 'gunner_rear': (0.545, -1.340), 'cmdr_front': (-0.640, -0.525),
             'cmdr_rear': (-0.560, -1.310)}
    for name, (x, z) in posts.items():
        hanging = name == 'gunner_front'                   # у ног наводчика основания нет: стойка висит на потолке
        y0 = 1.200 if hanging else FLOOR + 0.01
        S.cyl(T, 'p_post_tube_' + name, (x, y0, z), (x, CEIL[0] + 0.005, z), 0.021, seg=10)
        if not hanging:
            S.cyl(T, 'm_post_tube_foot_' + name, (x, FLOOR + 0.012, z), (x, FLOOR + 0.038, z), 0.036, seg=10)
        S.cyl(T, 'm_post_tube_top_' + name, (x, CEIL[0] - 0.030, z), (x, CEIL[0] + 0.002, z), 0.036, seg=10)
    return posts


# ================= ограждение орудия =================
def guard():
    for side, x in (('l', 0.236), ('r', -0.256)):
        S.bar(T, 'p_guard_rail_' + side, [(x, 1.840, -1.100), (x, 1.660, -1.100), (x, 1.660, -1.680), (x, 1.840, -1.750)], 0.012)
        S.bar(T, 'p_guard_rail_mid_' + side, [(x, 1.840, -1.400), (x, 1.660, -1.400)], 0.010)
        for k, y in enumerate((1.715, 1.772)):
            S.box(T, 'm_guard_slat_%s_%d' % (side, k), (x - 0.003, x + 0.003), (y - 0.017, y + 0.017), (-1.68, -1.11))
    S.bar(T, 'm_guard_rail_rear', [(0.236, 1.660, -1.680), (-0.256, 1.660, -1.680)], 0.012)


# ================= пост наводчика =================
def gunner(posts):
    # внутренняя часть дневного прицела (под наружным корпусом) и окуляр к голове
    S.box(T, 'p_sight_body', (0.330, 0.590), (1.742, CEIL[0] + 0.004), (-0.600, -0.420))
    S.box(T, 'm_sight_plate', (0.315, 0.605), (1.822, CEIL[0] + 0.002), (-0.615, -0.405))
    for k, (x, y) in enumerate(((0.350, 1.815), (0.570, 1.815), (0.350, 1.760), (0.570, 1.760))):
        S.bolt(T, 'sight_%d' % k, (x, y, -0.600), (0, 0, -1), r=0.011)
    S.cyl(T, 'm_eyepiece_tube', (0.496, 1.798, -0.598), (0.498, 1.795, -0.632), 0.026, seg=14)
    S.stack(T, 'k_eyecup', (0.498, 1.795, -0.628), (0.0, -0.10, -0.99), [(0, 0.028), (0.016, 0.036), (0.034, 0.038), (0.034, 0.024), (0.018, 0.019)], seg=14)
    S.cyl(T, 'm_sight_knob_tube', (0.590, 1.760, -0.510), (0.620, 1.760, -0.510), 0.024, seg=10)
    # крепление монитора RHS (монитор: x 0.33..0.75, y 1.37..1.67, z около -0.44) к передней стойке
    x, z = posts['gunner_front']
    for k, y in enumerate((1.440, 1.590)):
        S.bar(T, 'm_monitor_arm_bar_%d' % k, [(x, y, z), (0.760, y, -0.450), (0.715, y, -0.405)], 0.014)
    S.box(T, 'm_monitor_back', (0.360, 0.720), (1.405, 1.630), (-0.402, -0.370))
    # пульт под рукоятками: балка от передней стойки, блоки под каждой рукояткой
    S.bar(T, 'm_yoke_bar', [(x, 1.215, z), (0.700, 1.215, -0.600), (0.305, 1.215, -0.600)], 0.016)
    for k, hx in enumerate((0.620, 0.340)):
        S.box(T, 'o_yoke_box_%d' % k, (hx - 0.048, hx + 0.048), (1.188, 1.250), (-0.635, -0.560))
        S.bar(T, 'm_yoke_stem_bar_%d' % k, [(hx, 1.228, -0.615), (hx, 1.252, -0.690)], 0.009)
    S.box(T, 'o_yoke_mid', (0.425, 0.535), (1.180, 1.258), (-0.605, -0.555))
    for k, bx in enumerate((0.448, 0.480, 0.512)):
        S.cyl(T, 'k_knob_tube_%d' % k, (bx, 1.222, -0.604), (bx, 1.222, -0.620), 0.010, seg=8)
    # щиток переключателей у левого борта
    S.box(T, 'o_panel', (0.782, 0.862), (1.430, 1.660), (-0.800, -0.560))
    S.bar(T, 'm_panel_arm_bar', [(x, 1.500, z), (0.820, 1.500, -0.640)], 0.012)
    for i in range(3):
        for j in range(4):
            c = (0.782, 1.610 - i * 0.058, -0.600 - j * 0.052)
            S.cyl(T, 'm_switch_tube_%d_%d' % (i, j), c, (c[0] - 0.014, c[1] + 0.004, c[2]), 0.008, seg=8)
        S.box(T, 'k_panel_label_%d' % i, (0.778, 0.783), (1.575 - i * 0.058, 1.587 - i * 0.058), (-0.785, -0.575))
    # кресло RHS: сиденье y 0.99, спинка за z -1.18; тумба и кронштейн спинки
    S.cyl(T, 'm_seat_tube', (0.565, FLOOR + 0.01, -1.050), (0.565, 0.925, -1.050), 0.034, seg=12)
    S.cyl(T, 'm_seat_tube_base', (0.565, FLOOR + 0.012, -1.050), (0.565, FLOOR + 0.035, -1.050), 0.110, seg=16)
    S.box(T, 'm_seat_plate', (0.430, 0.700), (0.900, 0.928), (-1.160, -0.930))
    px, pz = posts['gunner_rear']
    S.bar(T, 'm_seat_back_bar', [(px, 1.350, pz), (0.565, 1.350, -1.268)], 0.016)
    S.box(T, 'm_seat_back_plate', (0.485, 0.645), (1.280, 1.420), (-1.278, -1.250))
    # огнетушитель на задней стойке
    S.stack(T, 'r_extinguisher', (px + 0.060, 1.330, pz - 0.020), (0, 1, 0), [(0, 0.030), (0.012, 0.048), (0.270, 0.048), (0.298, 0.030), (0.318, 0.016)], seg=14)
    S.box(T, 'm_ext_valve', (px + 0.040, px + 0.085), (1.645, 1.670), (pz - 0.040, pz))
    for k, y in enumerate((1.390, 1.550)):
        S.box(T, 'm_ext_clamp_%d' % k, (px, px + 0.062), (y, y + 0.028), (pz - 0.030, pz - 0.008))
    # переговорное устройство
    S.box(T, 'o_intercom_g', (0.545, 0.650), (1.600, 1.735), (-1.385, -1.330))
    for k, (ix, iy) in enumerate(((0.572, 1.690), (0.620, 1.690), (0.597, 1.635))):
        S.cyl(T, 'k_knob_tube_ig_%d' % k, (ix, iy, -1.332), (ix, iy, -1.312), 0.016, seg=10)
    # окуляры четырёх перископов вокруг люка
    for k, (ex, ez) in enumerate(((0.845, -0.800), (0.880, -1.075), (0.800, -1.300), (0.600, -1.345))):
        eyepiece('g%d' % k, ex, ez, GUNNER_C)


# ================= пост командира =================
def commander(posts):
    # площадка под ногами: манекен стоит на y 1.10
    deck = [(-0.465, -0.545), (-0.790, -0.545), (-0.920, -0.660), (-0.920, -1.020), (-0.790, -1.135), (-0.465, -1.135)]
    S.plan(T, 'm_cmdr_platform', deck, 1.072, 1.096)
    for k in range(6):
        z = -0.620 - k * 0.088
        S.box(T, 'm_tread_bar_c%d' % k, (-0.885, -0.490), (1.094, 1.101), (z - 0.012, z + 0.012))
    for name, (x, z) in (('f', (-0.560, -0.580)), ('b', (-0.560, -1.100))):
        S.cyl(T, 'p_cmdr_leg_tube_' + name, (x, FLOOR + 0.01, z), (x, 1.075, z), 0.026, seg=10)
        S.bar(T, 'm_cmdr_brace_bar_' + name, [(x, 0.900, z), (-0.760, 1.068, z)], 0.012)
    S.bar(T, 'p_cmdr_edge_rail', [(-0.470, 1.085, -0.545), (-0.470, 1.085, -1.135)], 0.016)
    fx, fz = posts['cmdr_front']
    rx, rz = posts['cmdr_rear']
    # поручень под люком спереди и сзади
    S.bar(T, 'm_cmdr_grab_rail', [(fx, 1.720, fz), (-0.590, 1.720, -0.480), (-0.420, 1.720, -0.540), (-0.420, 1.850, -0.540)], 0.013)
    # пульт связи на задней стойке и коробка у передней
    S.box(T, 'o_intercom_c', (rx - 0.120, rx - 0.010), (1.460, 1.640), (rz - 0.010, rz + 0.055))
    for k, (dx, y) in enumerate(((-0.092, 1.595), (-0.042, 1.595), (-0.067, 1.525))):
        S.cyl(T, 'k_knob_tube_ic_%d' % k, (rx + dx, y, rz + 0.050), (rx + dx, y, rz + 0.072), 0.016, seg=10)
    S.box(T, 'o_box_cf', (fx - 0.050, fx + 0.110), (1.230, 1.390), (fz - 0.030, fz + 0.080))
    S.bar(T, 'k_cable_wire_c', [(fx + 0.05, 1.390, fz + 0.02), (fx + 0.05, 1.500, fz + 0.06), (fx, 1.700, fz + 0.02), (fx - 0.02, 1.846, fz - 0.03)], 0.008)
    # крепление экрана BFT на ограждении орудия
    S.box(T, 'm_bft_back', (-0.276, -0.256), (1.420, 1.620), (-0.890, -0.570))
    for k, z in enumerate((-0.640, -0.820)):
        S.bar(T, 'm_bft_arm_bar_%d' % k, [(-0.264, 1.615, z), (-0.264, 1.668, z), (-0.256, 1.668, -1.100)], 0.011)
    # свёрнутое откидное сиденье на задней стойке
    S.box(T, 'k_cmdr_seat', (-0.560, -0.330), (1.180, 1.470), (-1.440, -1.385))
    S.bar(T, 'm_cmdr_seat_bar', [(rx, 1.200, rz - 0.035), (-0.350, 1.200, rz - 0.035)], 0.013)
    # окуляры перископов башенки (у правого борта места под потолком нет)
    for k, (ex, ez) in enumerate(((-0.585, -0.535), (-0.872, -0.580), (-0.668, -1.195))):
        eyepiece('c%d' % k, ex, ez, CUP, y=1.806)


# ================= проводка и свет под потолком =================
def wiring():
    y = 1.836
    for name, r, a0, a1 in (('a', 0.860, 140, 215), ('b', 0.895, 150, 205), ('c', 0.865, -25, 25)):
        pts = [(radial(r, a)[0], y, radial(r, a)[1]) for a in range(a0, a1 + 1, 13)]
        S.bar(T, 'k_cable_wire_%s' % name, pts, 0.010)
    for k, a in enumerate((140, 215, -25, 25)):
        x, z = radial(0.862, a)
        S.rbox(T, 'o_junction_%d' % k, (x, 1.826, z), (0.100, 0.048, 0.070), yaw=a)
    for k, (x, z) in enumerate(((-0.450, -1.520), (0.050, -0.300))):
        S.cyl(T, 'm_lamp_tube_%d' % k, (x, 1.822, z), (x, 1.852, z), 0.070, seg=20)
        S.stack(T, 'w_lens_%d' % k, (x, 1.822, z), (0, -1, 0), [(0, 0.052), (0.012, 0.044), (0.018, 0.020)], seg=20)
    # болты по потолку
    for i in range(16):
        x, z = radial(0.885, i * 22.5 + 11)
        if math.hypot(x - CUP[0], z - CUP[1]) > 0.31 and math.hypot(x - GUNNER_C[0], z - GUNNER_C[1]) > 0.29:
            S.bolt(T, 'ceil_%d' % i, (x, CEIL[0], z), (0, -1, 0), r=0.018)


# ================= боеукладка 105 мм: неподвижная, по 9 выстрелов с борта =================
COLS, ROWS = (0.430, 0.575, 0.720), (0.930, 1.095, 1.260)
Z0 = -3.000                                      # донья гильз, к аппарели


def shell(name, x, y, heat):
    seg = 20
    P = lambda steps: [(d, r) for d, r in steps]
    at = (x, y, Z0)
    S.stack(H, 'b_case_' + name, at, (0, 0, 1), P([(0, 0.0705), (0.012, 0.0705), (0.012, 0.0640), (0.030, 0.0675), (0.430, 0.0600), (0.480, 0.0535), (0.505, 0.0535)]), seg=seg, exact=True)
    S.cyl(H, 'm_primer_%s' % name, (x, y, Z0 - 0.004), (x, y, Z0 + 0.002), 0.022, seg=10)
    if heat:
        S.stack(H, 'g_heat_' + name, at, (0, 0, 1), P([(0.500, 0.0520), (0.700, 0.0520), (0.780, 0.0330), (0.815, 0.0190)]), seg=seg, exact=True)
        S.stack(H, 'm_probe_' + name, at, (0, 0, 1), P([(0.810, 0.0150), (0.920, 0.0150), (0.925, 0.0210), (0.955, 0.0120)]), seg=10)
        S.stack(H, 'y_band_' + name, at, (0, 0, 1), P([(0.560, 0.0532), (0.585, 0.0532)]), seg=seg, exact=True)
    else:
        S.stack(H, 't_sabot_' + name, at, (0, 0, 1), P([(0.500, 0.0520), (0.600, 0.0520), (0.650, 0.0390), (0.690, 0.0220)]), seg=seg, exact=True)
        S.stack(H, 'm_rod_' + name, at, (0, 0, 1), P([(0.685, 0.0150), (0.900, 0.0150), (0.965, 0.0030)]), seg=10)


def racks():
    for side, s in (('l', 1), ('r', -1)):
        for i, cx in enumerate(COLS):
            for j, cy in enumerate(ROWS):
                shell('%s%d%d' % (side, i, j), s * cx, cy, j == 2)          # верхний ряд — 6 кумулятивных
        xr = sorted((s * 0.352, s * 0.797))
        S.box(H, 'p_rack_base_%s' % side, xr, (FLOOR - 0.01, 0.850), (-2.970, -2.150))
        for k, z in enumerate((-2.880, -2.330)):
            for h, y in enumerate((1.012, 1.177, 1.343)):
                S.box(H, 'p_rack_shelf_%s%d%d' % (side, k, h), xr, (y - 0.0085, y + 0.0075), (z - 0.020, z + 0.020))
            for v, x in enumerate((0.352, 0.797)):
                a, b = sorted((s * (x - 0.009), s * (x + 0.009)))
                S.box(H, 'p_rack_upright_%s%d%d' % (side, k, v), (a, b), (0.850, 1.360), (z - 0.024, z + 0.024))
            # гнёзда: упоры между выстрелами
            for h, y in enumerate((0.862, 1.027, 1.192)):
                for v, x in enumerate((0.5025, 0.6475)):
                    S.box(H, 'm_rack_stop_%s%d%d%d' % (side, k, h, v), sorted((s * (x - 0.008), s * (x + 0.008))), (y - 0.014, y + 0.020), (z - 0.016, z + 0.016))
        S.bar(H, 'm_rack_rail_%s' % side, [(s * 0.360, 1.352, -2.880), (s * 0.360, 1.352, -2.330)], 0.012)
    # торец обрезанного центрального короба пола
    S.box(H, 'p_tunnel_cap', (-0.155, 0.155), (HULL_FLOOR - 0.004, 0.902), (-1.690, -1.645))


ceiling()
P = basket()
guard()
gunner(P)
commander(P)
wiring()
racks()
# болты из общего построителя получают класс «тёмный металл»
for i, (bone, name, o) in enumerate(S.PARTS):
    if name.startswith('bolt_'):
        S.PARTS[i] = (bone, 'm_' + name, o)
        o.name = '%s|m_%s' % (bone, name)
S.finalize()
S.export_obj(os.path.join(out, 'interior.obj'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'interior.blend'))
print('interior', json.dumps(S.stats(), ensure_ascii=False))
