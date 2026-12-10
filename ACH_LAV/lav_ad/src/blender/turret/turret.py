# LAV-AD: своя башня — крупные формы и кинематика этапа 2, детали этапа 3 (details.py).
# blender -b --factory-startup -P turret.py -- <папка models/turret>
# Пишет turret.obj (объект = «кость|имя») и axes.json (точки осей, пределы, прокси экипажа).
# Координаты замеров: X влево, Y вверх от земли, Z вперёд, метры. Размеры сняты с образца (TURRET.md);
# геометрия вся своя, сетки образца сюда не загружаются.
import json, math, os, sys
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', '..', 'ACH_Stryker', 'src', 'blender', 'turret'))
import shapes as S
sys.path.insert(0, HERE)
import details as D
# граней у круглого: как в shapes.ROUND (Stryker), но на ступень меньше для мелкого — укладываемся в бюджет ~40 тыс.;
# гладкое затенение сохраняется (угол между гранями не больше 22,5° при пороге острых рёбер 40°)
S.ROUND = ((0.012, 10), (0.030, 12), (0.050, 16), (0.080, 24), (0.130, 32), (0.300, 44), (0.500, 52))

# ---------- оси и пределы ----------
AXIS = (0.126, -0.758)                      # ось башни (x, z), как у LAV-25
EL = (0.173, 2.473, -1.024)                 # ось возвышения орудия и пусковых
LINK = (0.173, 2.405, -0.460)               # ось передней рамки: тот же угол, что у орудия
ROD = (0.173, 2.570, -0.650)                # палец тяг на люльке: тяги не поворачиваются, а переносятся
BORE = (0.1715, 2.512)                      # ось блока стволов (x, y)
ELEV = (-8.0, 65.0)
FWD = 0.14                                  # пусковые вперёд относительно образца (решение 2026-12-05: -8…+65)
HATCH_G = ((0.428, 2.688, -0.50), (0.428, 2.688, -0.88))     # наводчик: петля по внутреннему краю
HATCH_C = ((-0.13, 2.688, -0.915), (-0.78, 2.688, -0.915))   # командир: петля сзади
OPEN_G, OPEN_C = 90.0, 108.0
PROXY = {'gunner': (0.625, 2.485, -0.690), 'commander': (-0.430, 2.485, -0.690)}       # сидя
PROXY_OUT = {'gunner': (0.775, 2.665, -0.690), 'commander': (-0.430, 2.565, -0.690)}    # из люка (этап 5: +0,18 и +0,08)
# камера командира на мачте: две невидимые кости (этап 5), имена как у LAV-25
CMDR_YAW = ((-0.600, 3.850, -1.664), (-0.600, 3.950, -1.664))
CMDR_PITCH = ((-0.700, 3.930, -1.664), (-0.500, 3.930, -1.664))
SIGHT = {'gunnerview': (1.030, 2.885, -0.280), 'commanderview': (-0.600, 3.930, -1.664)}
DECK_HOLE = 0.890                           # радиус выреза в палубе корпуса (под погоном)
FLOOR = 0.922                               # низ настила корзин: ниже 0,92 внутренние борта корпуса уже
RING_R = (0.890, 0.945)
ROOF = 2.655
T = 0.025                                   # толщина стенок половин
TUBE_FRONT, TUBE_REAR = 0.160, 0.100        # глубина гнёзд труб Stinger: пустая труба после пуска
TUBE_ROCKET = 0.172                         # глубина гнезда НАР


def boolean(o, tool, op='DIFFERENCE'):
    mod = o.modifiers.new('bool', 'BOOLEAN')
    mod.operation, mod.solver, mod.object = op, 'EXACT', tool
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.remove(mod)
    o.data = me


def carve(o, maker):
    """вычесть из тела o временное тело, построенное maker()."""
    tool = maker()
    boolean(o, tool)
    S.PARTS.pop()
    bpy.data.objects.remove(tool)


def inset(poly, t):
    """многоугольник [(x, z)], сдвинутый внутрь на t."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        a, b = Vector(poly[i]), Vector(poly[(i + 1) % n])
        d = (b - a).normalized()
        nrm = Vector((-d.y, d.x)) * sgn
        lines.append((a + nrm * t, d))
    out = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        den = d.x * e.y - d.y * e.x
        if abs(den) < 1e-6:
            out.append((q.x, q.y))
            continue
        s = ((q - p).x * e.y - (q - p).y * e.x) / den
        r = p + d * s
        out.append((r.x, r.y))
    return out


def level(levels, y):
    """многоугольник на высоте y по таблице [(y, [(x, z)])]."""
    if y <= levels[0][0]:
        i = 0
    else:
        i = max(k for k in range(len(levels) - 1) if levels[k][0] <= y)
    (y0, a), (y1, b) = levels[i], levels[i + 1]
    t = (y - y0) / (y1 - y0)
    return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b)]


def ring3(poly, y):
    return [(x, y, z) for x, z in poly]


# ---------- половины башни ----------
def left_poly(zf, xfo, xmax, zm, zr):
    return [(0.385, zf), (xfo, zf), (xmax, zm), (xmax - 0.004, zr), (0.530, zr), (0.530, -1.300), (0.385, -0.860)]


LEFT = [(2.165, left_poly(0.120, 0.923, 1.250, -0.905, -1.495)),
        (2.200, left_poly(0.081, 0.930, 1.280, -0.920, -1.500)),
        (ROOF, left_poly(-0.430, 1.020, 1.200, -0.960, -1.430))]


def right_poly(zf, xfo, xmax, xr, zr):
    return [(-0.070, zf), (xfo, zf), (xmax, -0.960), (xr, zr), (-0.070, zr)]


RIGHT = [(2.165, right_poly(0.120, -0.607, -0.975, -0.805, -1.700)),
         (2.280, right_poly(-0.009, -0.630, -0.953, -0.800, -1.700)),
         (ROOF, right_poly(-0.430, -0.720, -0.870, -0.785, -1.450))]


def rrect(cx, cz, w, l, r):
    return S.fillet([(cx - w / 2, cz - l / 2), (cx + w / 2, cz - l / 2), (cx + w / 2, cz + l / 2), (cx - w / 2, cz + l / 2)],
                    size=r, steps=6)


OPEN_L = rrect(0.740, -0.690, 0.550, 0.380, 0.12)     # проёмы люков
OPEN_R = rrect(-0.430, -0.690, 0.560, 0.380, 0.12)


def half(name, levels, hatch):
    o = S.loft('otocvez', name, [ring3(p, y) for y, p in levels])
    inner = [ring3(inset(level(levels, 2.165), T), 2.10)]                   # полость открыта вниз
    inner += [ring3(inset(level(levels, y), T), y) for y in [l[0] for l in levels[:-1]] + [ROOF - T]]
    carve(o, lambda: S.loft('tool', 'cavity', inner))
    carve(o, lambda: S.plan('tool', 'hole', hatch, 2.55, 2.80))
    return o


def front_slope_z(y):
    return 0.120 + (y - 2.165) * (-0.430 - 0.120) / (ROOF - 2.165)


def halves():
    half('half_left', LEFT, OPEN_L)
    half('half_right', RIGHT, OPEN_R)
    # комингсы проёмов: низкие рамки на крыше
    for tag, poly in (('left', OPEN_L), ('right', OPEN_R)):
        outer = inset(poly, -0.022)
        S.torus('otocvez', 'coaming_' + tag, [ring3(outer, ROOF - 0.004), ring3(outer, ROOF + 0.006),
                                              ring3(poly, ROOF + 0.006), ring3(poly, ROOF - 0.004)])
    # крышки люков (закрыты)
    S.plan('hatch_gunner', 'lid_gunner', rrect(0.760, -0.688, 0.648, 0.418, 0.12), ROOF + 0.006, ROOF + 0.032)
    S.plan('hatch_commander', 'lid_commander', rrect(-0.455, -0.688, 0.650, 0.418, 0.12), ROOF + 0.006, ROOF + 0.032)
    for z in (-0.58, -0.80):
        S.cyl('otocvez', 'pivot_hinge_g_%d' % round(-z * 100), (0.405, 2.688, z - 0.03), (0.405, 2.688, z + 0.03), 0.014)
        S.box('otocvez', 'pivot_hinge_g_base_%d' % round(-z * 100), (0.386, 0.418), (ROOF - 0.004, 2.680), (z - 0.03, z + 0.03))
    for x in (-0.28, -0.63):
        S.cyl('otocvez', 'pivot_hinge_c_%d' % round(-x * 100), (x - 0.03, 2.682, -0.940), (x + 0.03, 2.682, -0.940), 0.014)
        S.box('otocvez', 'pivot_hinge_c_base_%d' % round(-x * 100), (x - 0.03, x + 0.03), (ROOF - 0.004, 2.676), (-0.958, -0.926))


# ---------- погон, середина, корма ----------
def circle(r, seg=72, cx=AXIS[0], cz=AXIS[1]):
    return [(cx + r * math.cos(2 * math.pi * i / seg), cz + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def ring_and_middle():
    out, inn = circle(RING_R[1]), circle(RING_R[0])
    o = S.torus('otocvez', 'ring', [ring3(out, 2.052), ring3(out, 2.170), ring3(inn, 2.170), ring3(inn, 2.052)])
    # за пушкой погон низкий: туда опускаются задние торцы верхнего блока
    carve(o, lambda: S.box('tool', 'ring_notch', (-0.075, 0.390), (2.115, 2.300), (-1.900, -1.300)))
    # наклонный щиток под пушкой и стенка за ним
    S.side('otocvez', 'cover_front', [(0.165, 2.150), (0.030, 2.222), (-0.795, 2.324), (-0.800, 2.050), (-0.778, 2.050),
                                      (-0.776, 2.300), (0.022, 2.200), (0.140, 2.134), (0.165, 2.134)], -0.072, 0.387)
    # поддон под казёнником и подающим лотком
    pan = [(-0.082, -0.778), (0.402, -0.778), (0.402, -0.870), (0.495, -1.220), (0.495, -1.330), (0.370, -1.515), (-0.082, -1.530)]
    o = S.plan('otocvez', 'pan', pan, 1.825, 2.074)
    carve(o, lambda: S.plan('tool', 'pan_in', inset(pan, 0.014), 1.842, 2.30))
    # пол внутри погона: закрывает вырез палубы везде, где над ним нет половин и поддона
    o = S.plan('otocvez', 'turret_floor', circle(RING_R[0] + 0.004), 2.056, 2.070)
    for y, levels in ((2.165, LEFT), (2.165, RIGHT)):
        carve(o, lambda: S.plan('tool', 'under', inset(level(levels, y), T), 2.00, 2.20))
    carve(o, lambda: S.plan('tool', 'under_pan', inset(pan, 0.010), 2.00, 2.20))
    # передний ящик правой половины и опора стволов под пушкой
    S.box('otocvez', 'front_box', (-0.460, -0.005), (2.170, 2.296), (0.192, 0.266))
    for x in (-0.40, -0.09):
        S.box('otocvez', 'front_box_arm_%d' % round(-x * 100), (x, x + 0.03), (2.190, 2.220), (0.040, 0.196))
    # кормовая полка правой половины (стойки антенн — details.antennas)
    S.side('otocvez', 'rear_shelf', [(-1.690, 2.168), (-1.835, 2.168), (-1.848, 2.255), (-1.690, 2.285)], -0.800, -0.072)
    S.box('otocvez', 'antenna_arm_3', (1.190, 1.300), (2.340, 2.400), (-1.130, -1.050))
    S.stack('otocvez', 'antenna_base_3', (1.335, 2.300, -1.090), (0, 1, 0), [(0, 0.062), (0.17, 0.062), (0.19, 0.040), (0.23, 0.030), (0.24, 0.012), (0.40, 0.010)])
    # мачта
    S.box('otocvez', 'mast_post', (-0.652, -0.548), (2.540, 3.130), (-1.716, -1.612))
    c = (-0.600, 3.128, -1.664)
    S.stack('otocvez', 'mast_tube', c, (0, 1, 0), [(0, 0.041), (0.735, 0.041), (0.74, 0.034)])
    S.stack('otocvez', 'mast_collar', (c[0], 3.352, c[2]), (0, 1, 0), [(0, 0.070), (0.030, 0.070)])
    # клин на корме левой половины
    S.side('otocvez', 'rear_wedge_left', [(-1.440, 2.590), (-1.470, 2.390), (-1.532, 2.520), (-1.495, 2.592)], 0.810, 1.166)
    # приводной барабан правой пусковой на борту правой половины
    S.cyl('otocvez', 'pivot_drum', (-0.855, EL[1], EL[2]), (-0.994, EL[1], EL[2]), 0.112)


# ---------- блок оптики ----------
def optics():
    ring = lambda x, top: [(x, 2.650, -1.000), (x, min(2.900, top - 0.02), -1.000), (x, top, -1.065), (x, top, -1.440), (x, 2.650, -1.440)]
    o = S.loft('otocvez', 'optic_body', [ring(0.650, 2.920), ring(0.750, 3.020), ring(1.205, 3.020)])
    carve(o, lambda: S.box('tool', 'window', (0.700, 1.165), (2.700, 2.890), (-1.045, -0.960)))
    S.box('otocvez', 'glass_optic_tv', (0.720, 0.880), (2.720, 2.870), (-1.049, -1.037))
    S.cyl('otocvez', 'glass_optic_ti', (1.030, 2.795, -1.049), (1.030, 2.795, -1.032), 0.086)
    S.box('otocvez', 'optic_mullion', (0.900, 0.925), (2.696, 2.894), (-1.050, -1.004))
    S.side('otocvez', 'optic_hood', [(-0.992, 3.004), (-1.170, 3.142), (-1.352, 3.078), (-1.350, 3.058), (-1.172, 3.120), (-1.006, 2.990)],
           0.642, 1.214)
    for x in (0.640, 1.196):
        S.side('otocvez', 'optic_hood_arm_%d' % round(x * 100), [(-1.300, 2.940), (-1.350, 2.950), (-1.345, 3.075), (-1.305, 3.085)], x, x + 0.022)


# ---------- орудие и люлька ----------
def zcyl(bone, name, x, y, z0, z1, r, **k):
    return S.cyl(bone, name, (x, y, z0), (x, y, z1), r, **k)


def gun():
    bx, by = BORE
    for i in range(5):
        a = math.radians(-90 + 72 * i)
        x, y = bx + 0.0545 * math.cos(a), by + 0.0545 * math.sin(a)
        S.tube('ad_barrels', 'barrel_%d' % i, (x, y, -0.545), (x, y, 0.576), 0.0262, 0.0130, 0.12)
        S.tube('ad_barrels', 'muzzle_%d' % i, (x, y, 0.500), (x, y, 0.578), 0.0284, 0.0130, 0.075)
    for name, z in (('clamp_front', 0.536), ('clamp_mid', 0.412)):
        o = zcyl('ad_barrels', name, bx, by, z, z + 0.012, 0.0855)
        carve(o, lambda: S.cyl('tool', 'h', (bx, by, z - 0.05), (bx, by, z + 0.05), 0.0285))
    zcyl('ad_barrels', 'rotor_front', bx, by, -0.568, -0.526, 0.097)
    zcyl('otochlaven', 'breech_plate', bx, by, -1.560, -1.543, 0.118)
    zcyl('otochlaven', 'receiver_rear', bx, by, -1.545, -1.178, 0.104)
    zcyl('otochlaven', 'receiver_band', bx, by, -1.182, -1.150, 0.121)
    zcyl('otochlaven', 'receiver', bx, by, -1.152, -0.580, 0.114)
    zcyl('otochlaven', 'receiver_nose', bx, by, -0.584, -0.566, 0.134)
    # гидромотор слева-сзади и коробка справа-сверху
    zcyl('otochlaven', 'motor', 0.372, 2.545, -1.490, -1.362, 0.062)
    S.box('otochlaven', 'motor_mount', (0.255, 0.350), (2.470, 2.570), (-1.470, -1.375))
    S.box('otochlaven', 'drive_box', (0.030, 0.135), (2.560, 2.668), (-1.350, -1.190))
    # подающий лоток: J-образный, уходит вниз за ось возвышения
    S.side('otochlaven', 'feed_chute', [(-1.370, 2.440), (-1.470, 2.440), (-1.528, 2.350), (-1.545, 2.250), (-1.520, 2.178),
                                        (-1.450, 2.143), (-1.310, 2.140), (-1.140, 2.196), (-1.152, 2.232), (-1.310, 2.188),
                                        (-1.420, 2.190), (-1.468, 2.232), (-1.466, 2.322), (-1.425, 2.380), (-1.370, 2.390)],
           0.062, 0.335)
    # ось цапф и щёки люльки
    S.cyl('otochlaven', 'pivot_trunnion', (-0.071, EL[1], EL[2]), (0.386, EL[1], EL[2]), 0.044)
    for tag, x in (('r', 0.040), ('l', 0.285)):
        S.side('otochlaven', 'cradle_cheek_' + tag, [(-1.100, 2.430), (-0.950, 2.430), (-0.940, 2.545), (-1.100, 2.560)], x, x + 0.018)
    # опора верхнего блока: стойки и плита
    for z in (-0.920, -0.640):
        for x in (0.056, 0.246):
            S.box('otochlaven', 'cradle_post_%d_%d' % (round(-z * 100), round(x * 100)), (x, x + 0.042), (2.560, 2.712), (z, z + 0.036))
    S.box('otochlaven', 'cradle_plate', (0.052, 0.293), (2.702, 2.754), (-0.962, -0.272))
    # пальцы тяг на люльке
    S.cyl('otochlaven', 'pivot_rod_pin', (0.000, ROD[1], ROD[2]), (0.364, ROD[1], ROD[2]), 0.012)


def front_frame():
    """передняя рамка с прицельными трубками (параллелограмм с люлькой) и две тяги."""
    for tag, x0, x1 in (('r', -0.071, 0.060), ('l', 0.302, 0.386)):           # два пальца: между ними идут стволы
        S.cyl('ad_link', 'pivot_link_%s' % tag, (x0, LINK[1], LINK[2]), (x1, LINK[1], LINK[2]), 0.027)
    for tag, x in (('r', 0.012), ('l', 0.304)):
        S.box('ad_link', 'link_rail_' + tag, (x, x + 0.046), (2.381, 2.429), (-0.488, 0.130))
        S.box('ad_link', 'link_lug_' + tag, (x - 0.010, x + 0.056), (2.381, 2.515), (-0.106, -0.068))
        S.box('ad_link', 'link_drop_' + tag, (x, x + 0.046), (2.306, 2.385), (0.112, 0.134))
        S.cyl('ad_link', 'pivot_rod_end_' + tag, (x - 0.014, 2.502, -0.100), (x + 0.060, 2.502, -0.100), 0.011)
    bar = [(-0.262, 2.426), (-0.236, 2.402), (-0.080, 2.318), (0.016, 2.305), (0.328, 2.305), (0.430, 2.318), (0.536, 2.398), (0.560, 2.426)]
    up = [(x, y + 0.030) for x, y in reversed(bar)]
    S.section('ad_link', 'link_bar', bar + up, 0.134, 0.182)
    for tag, x in (('r', -0.286), ('l', 0.577)):
        S.stack('ad_link', 'sight_' + tag, (x, 2.428, 0.076), (0, 0, 1), [(0, 0.017), (0.025, 0.026), (0.17, 0.026), (0.195, 0.021)])
    # тяги: от пальца на люльке до пальца на рамке
    for tag, x in (('r', 0.0045), ('l', 0.3595)):
        S.cyl('ad_rod', 'rod_' + tag, (x, ROD[1], ROD[2]), (x, 2.502, -0.100), 0.0065)


# ---------- пусковые ----------
def pod_profile(x0, x1, y0, y1, c=0.045):
    return [(x0 + c, y0), (x1 - c, y0), (x1 - c, y0 + 0.016), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1 - 0.016), (x1 - c, y1),
            (x0 + c, y1), (x0 + c, y1 - 0.016), (x0, y1 - c), (x0, y0 + c), (x0 + c, y0 + 0.016)]


def stinger_pod(prefix, first, x0, x1, y0, y1, z0, z1):
    o = S.section('otochlaven', prefix + 'pod', pod_profile(x0, x1, y0, y1), z0, z1)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    holes = [(cx + sx * 0.115, cy + sy * 0.088) for sx in (-1, 1) for sy in (1, -1)]
    for hx, hy in holes:
        carve(o, lambda: S.cyl('tool', 'h', (hx, hy, z1 - TUBE_FRONT), (hx, hy, z1 + 0.05), 0.053, seg=D.TUBE_SEG, exact=True))
        carve(o, lambda: S.cyl('tool', 'h', (hx, hy, z0 - 0.05), (hx, hy, z0 + TUBE_REAR), 0.053, seg=D.TUBE_SEG, exact=True))
    for z in (z0 + 0.02, (z0 + z1) / 2 - 0.02, z1 - 0.07):
        S.box('otochlaven', '%sband_%d' % (prefix, round(-z * 100)), (x0 + 0.040, x1 - 0.040), (y1 - 0.004, y1 + 0.006), (z, z + 0.035))
    D.stinger(prefix, first, x0, x1, y0, y1, z0, z1, holes)


def hydra_pod():
    cx, cy, r, z0, z1 = 0.178, 3.049, 0.2015, -1.712 + FWD, -0.032 + FWD
    o = S.stack('otochlaven', 'hy_pod', (cx, cy, z0), (0, 0, 1),
                [(0, r - 0.030), (0.045, r), (z1 - z0 - 0.020, r), (z1 - z0, r - 0.012)])
    spots = [(0.0, 0.0)]
    spots += [(0.0755 * math.cos(math.radians(60 * i)), 0.0755 * math.sin(math.radians(60 * i))) for i in range(6)]
    for i in range(12):
        rr = 0.149 if i % 2 == 0 else 0.131
        spots.append((rr * math.cos(math.radians(30 * i)), rr * math.sin(math.radians(30 * i))))
    for dx, dy in spots:
        carve(o, lambda: S.cyl('tool', 'h', (cx + dx, cy + dy, z1 - TUBE_ROCKET), (cx + dx, cy + dy, z1 + 0.05), 0.0335, exact=True, seg=14))
    for dx, dy in spots[:7] + spots[7::2]:                      # кормовые торцы труб: мелкие, только те, что внутри скоса
        carve(o, lambda: S.cyl('tool', 'h', (cx + dx, cy + dy, z0 - 0.05), (cx + dx, cy + dy, z0 + 0.018), 0.030, exact=True, seg=16))
    S.section('otochlaven', 'hy_saddle', [(0.070, 2.750), (0.286, 2.750), (0.300, 2.868), (0.250, 2.884), (0.106, 2.884), (0.056, 2.868)],
              -0.962, -0.272)
    for z in (-0.86, -0.51):
        S.stack('otochlaven', 'hy_strap_%d' % round(-z * 100), (cx, cy, z - 0.022), (0, 0, 1), [(0, r + 0.007), (0.044, r + 0.007)])
    for x in (0.060, 0.250):                                    # задние стойки опоры блока НАР (в наборе со Stinger их нет)
        S.box('otochlaven', 'hy_rear_post_%d' % round(x * 100), (x, x + 0.036), (2.545, 2.868), (-1.056, -1.022))
    S.box('otochlaven', 'hy_rear_tie', (0.056, 0.290), (2.836, 2.866), (-1.056, -0.962))
    D.hydra(cx, cy, r, z0, z1, spots)


def side_launcher():
    stinger_pod('side_', 1, -1.310, -0.901, 2.726, 3.175, -1.560 + FWD, 0.033 + FWD)
    S.section('otochlaven', 'side_arm', [(-1.000, 2.362), (-1.000, 2.602), (-1.000, 2.702), (-1.222, 2.702), (-1.222, 2.664),
                                         (-1.075, 2.362)], -1.190, -0.800)
    S.section('otochlaven', 'side_arm_front', [(-1.020, 2.600), (-1.020, 2.702), (-1.200, 2.702), (-1.200, 2.668), (-1.120, 2.600)],
              -0.802, -0.560)
    S.box('otochlaven', 'side_saddle', (-1.236, -0.972), (2.700, 2.730), (-1.200, -0.548))
    S.cyl('otochlaven', 'pivot_disc', (-0.992, EL[1], EL[2]), (-1.030, EL[1], EL[2]), 0.098)


# ---------- простой салон ----------
def arc_floor(x_in, side, r, z_back, z_front, seg=20):
    """контур пола корзины: внутренняя стенка x_in, снаружи дуга радиуса r от оси башни."""
    a0 = math.asin(max(-1, min(1, (z_back - AXIS[1]) / r)))
    a1 = math.asin(max(-1, min(1, (z_front - AXIS[1]) / r)))
    arc = [(AXIS[0] + side * r * math.cos(a0 + (a1 - a0) * i / seg), AXIS[1] + r * math.sin(a0 + (a1 - a0) * i / seg))
           for i in range(seg + 1)]
    return [(x_in, z_back)] + arc + [(x_in, z_front)]


def salon():
    for tag, side, x_in, r, role, sw in (('g', 1, 0.355, 0.775, 'gunner', 0.340), ('c', -1, -0.068, 0.775, 'commander', 0.300)):
        px, py, pz = PROXY[role]
        outline = arc_floor(x_in, side, r, -1.175, -0.275)
        S.plan('otocvez', 'floor_' + tag, outline, FLOOR, FLOOR + 0.025)
        outer = outline[1:-1]
        shrink = lambda p, k: ((p[0] - AXIS[0]) * k + AXIS[0], (p[1] - AXIS[1]) * k + AXIS[1])
        lip = outer + [shrink(p, 0.972) for p in reversed(outer)]
        S.plan('otocvez', 'lip_' + tag, lip, FLOOR + 0.022, FLOOR + 0.130)
        # стенка канала пушки
        wx = (x_in - 0.014, x_in + 0.001) if side > 0 else (x_in - 0.001, x_in + 0.014)
        S.box('otocvez', 'wall_' + tag, wx, (FLOOR + 0.010, 1.815), (-1.175, -0.275))
        # подвесы к полу погона: по два на корзину
        for i, k in enumerate((2, len(outer) - 3)):
            sx, sz = shrink(outer[k], 0.965)
            S.cyl('otocvez', 'strut_%s_%d' % (tag, i), (sx, FLOOR + 0.020, sz), (sx, 2.040, sz), 0.017)
            hx, hz = shrink((sx, sz), 1.19)
            S.cyl('otocvez', 'strut_arm_%s_%d' % (tag, i), (sx, 2.036, sz), (hx, 2.076, hz), 0.015)
        # сиденье
        S.cyl('otocvez', 'seat_post_' + tag, (px, FLOOR + 0.020, pz - 0.28), (px, 1.140, pz - 0.28), 0.034)
        S.plan('otocvez', 'seat_' + tag, rrect(px, pz - 0.270, sw, 0.270, 0.07), 1.122, 1.170)
        S.box('otocvez', 'seat_bar_' + tag, (px - 0.025, px + 0.025), (1.140, 1.360), (pz - 0.455, pz - 0.425))
        bw = sw / 2 - 0.015
        S.section('otocvez', 'seat_back_' + tag, [(px - bw, 1.330), (px + bw, 1.330), (px + bw - 0.015, 1.660), (px - bw + 0.015, 1.660)],
                  pz - 0.465, pz - 0.420)
        # пульт перед сиденьем: корпус, экран, две рукоятки под кистями позы
        S.side('otocvez', 'panel_' + tag, [(pz + 0.335, 1.560), (pz + 0.410, 1.560), (pz + 0.410, 1.880), (pz + 0.375, 1.880)],
               px - 0.150, px + 0.150)
        S.side('otocvez', 'glass_screen_' + tag, [(pz + 0.344, 1.680), (pz + 0.356, 1.680), (pz + 0.376, 1.838), (pz + 0.364, 1.838)],
               px - 0.095, px + 0.095)
        S.box('otocvez', 'panel_post_' + tag, (px - 0.025, px + 0.025), (1.860, 2.100), (pz + 0.385, pz + 0.420))
        S.box('otocvez', 'panel_arm_' + tag, (px - 0.025, px + 0.025), (2.080, 2.110), (pz + 0.405, pz + 0.560))
        for k, hx in enumerate((px - 0.070, px + 0.130)):
            S.cyl('otocvez', 'handle_%s_%d' % (tag, k), (hx, 1.585, pz + 0.262), (hx, 1.680, pz + 0.250), 0.018)
            S.box('otocvez', 'handle_arm_%s_%d' % (tag, k), (hx - 0.012, hx + 0.012), (1.568, 1.594), (pz + 0.252, pz + 0.345))
    # приборные блоки на стенках канала
    S.box('otocvez', 'box_wall_g', (0.355, 0.378), (1.020, 1.220), (-0.560, -0.320))
    S.box('otocvez', 'box_wall_c', (-0.068, -0.030), (1.220, 1.520), (-1.140, -0.930))


def build():
    S.reset()
    halves()
    ring_and_middle()
    optics()
    gun()
    front_frame()
    side_launcher()
    stinger_pod('st_', 5, -0.031, 0.377, 2.753, 3.202, -1.560 + FWD, 0.032 + FWD)
    hydra_pod()
    salon()
    D.build(sys.modules[__name__])
    D.finish()


AXES = {
    'note': 'X влево, Y вверх от земли, Z вперёд; в MLOD z с обратным знаком',
    'turret': {'bone': 'otocvez', 'axis': [[AXIS[0], 2.052, AXIS[1]], [AXIS[0], 2.45, AXIS[1]]], 'limits_deg': 'круговая'},
    'gun': {'bone': 'otochlaven', 'parent': 'otocvez', 'axis': [[-0.071, EL[1], EL[2]], [0.386, EL[1], EL[2]]],
            'limits_deg': list(ELEV), 'positive': 'стволы вверх'},
    'link': {'bone': 'ad_link', 'parent': 'otocvez', 'axis': [[-0.071, LINK[1], LINK[2]], [0.386, LINK[1], LINK[2]]],
             'angle': 'равен углу орудия'},
    'rod': {'bone': 'ad_rod', 'parent': 'otochlaven', 'axis': [[0.0, ROD[1], ROD[2]], [0.364, ROD[1], ROD[2]]],
            'angle': 'минус угол орудия (тяги переносятся без поворота)'},
    'barrels': {'bone': 'ad_barrels', 'parent': 'otochlaven', 'axis': [[BORE[0], BORE[1], -1.56], [BORE[0], BORE[1], 0.578]],
                'angle': 'вращение при стрельбе, шаг 72 градуса'},
    'muzzle': {'beg': [BORE[0], BORE[1] + 0.0545, 0.578], 'end': [BORE[0], BORE[1] + 0.0545, -0.545]},
    'hatch_gunner': {'bone': 'hatch_gunner', 'parent': 'otocvez', 'axis': [list(p) for p in HATCH_G], 'open_deg': OPEN_G,
                     'direction': 'наружный край вверх'},
    'hatch_commander': {'bone': 'hatch_commander', 'parent': 'otocvez', 'axis': [list(p) for p in HATCH_C], 'open_deg': OPEN_C,
                        'direction': 'передний край вверх и назад'},
    'proxy': {k: list(v) for k, v in PROXY.items()},
    'proxy_out': {k: list(v) for k, v in PROXY_OUT.items()},
    'seat_gunner': {'bone': 'ad_seat_g', 'parent': 'otocvez', 'what': 'прокси наводчика переезжает под люк',
                    'translate': [round(PROXY_OUT['gunner'][i] - PROXY['gunner'][i], 3) for i in range(3)], 'source': 'hatchGunner'},
    'seat_commander': {'bone': 'ad_seat_c', 'parent': 'otocvez', 'what': 'прокси командира поднимается в люке',
                       'translate': [round(PROXY_OUT['commander'][i] - PROXY['commander'][i], 3) for i in range(3)], 'source': 'hatchCommander'},
    'commander_turret': {'bone': 'otocvelitele', 'parent': 'otocvez', 'axis': [list(p) for p in CMDR_YAW], 'what': 'без видимой геометрии'},
    'commander_gun': {'bone': 'otochlavenvelitele', 'parent': 'otocvelitele', 'axis': [list(p) for p in CMDR_PITCH], 'what': 'без видимой геометрии'},
    'sights': {k: list(v) for k, v in SIGHT.items()},
    'deck_hole': {'centre': [AXIS[0], AXIS[1]], 'radius': DECK_HOLE},
    'pose_in': 'ACH_LAV_lav25_commanderin (обоим)',
    'pose_out': 'A3 cargoposes_F_heli Vehicle_TurnOut_2idle / 2aim (vehicle_turnout_2)',
    'launcher_shift_forward': FWD,
    'variants': {'stinger': 'имена st_*', 'hydra': 'имена hy_*'},
}

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]
    os.makedirs(out, exist_ok=True)
    build()
    st = S.stats()
    S.export_obj(os.path.join(out, 'turret.obj'))
    AXES.update(D.pivots())
    AXES['stats'] = st
    json.dump(AXES, open(os.path.join(out, 'axes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PARTS', st['parts'], 'TRIS', st['triangles'], st['bones'])
    print('OPEN', st['open'])
