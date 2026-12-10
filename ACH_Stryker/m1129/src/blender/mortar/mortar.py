# Этап 2: форма новых узлов M1129 крупными объёмами — поворотный круг, 120-мм миномёт, откатники,
# опора ствола, прицел, две створки крыши, походная копия под закрытыми створками, точки осей.
# blender -b --factory-startup -P mortar.py -- <выход mortar.obj> <выход pivots.json>
# Этап 3: крепёж, фаски, прицел, приводы и изнанка створок — в ../details/mortar_details.py.
# Система замеров: X влево, Y вверх от земли, Z вперёд (метры). Своя геометрия; образец только замерялся.
# Поза по умолчанию, как у образца: ствол назад, возвышение 64°, створки закрыты (раскрытие — поворотом).
import json, math, os, sys
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'src', 'blender', 'turret'))
import shapes as S
sys.path.insert(0, os.path.join(HERE, '..', 'details'))
import hw
import mortar_details as D

ME = sys.modules[__name__]

# ---------- основные размеры (MEASURE.md и ref_mortar.py) ----------
LIFT = float(os.environ.get('M1129_LIFT', '0.0'))     # подъём узла над образцом
DZ = float(os.environ.get('M1129_DZ', '-0.07'))       # узел сдвинут назад: впереди до кромки проёма было 0,62 м, сзади 1,22
AXIS = (0.0, -1.83)               # ось поворотного круга (x, z)
DISC_R = 0.68
DISC_Y = (0.975 + LIFT, 1.043 + LIFT)
FLOOR = 0.815                     # пол отсека RHS
TR = Vector((-0.030, 1.579 + LIFT, -1.865))        # ось цапф
EL_REST = 64.0
EL_RANGE = (47.0, 85.0)
EL_STOW = 15.0                    # походное положение под закрытыми створками
MUZZLE_S = 1.230                  # от цапф до дульного среза вдоль ствола
RECOIL = 0.12                     # ход отката
STRUT_LOW = Vector((-0.028, 1.110 + LIFT, -2.247))  # нижняя ось опоры, на круге
STRUT_UP_UST = (0.002, 0.370, -0.120)              # верхняя ось опоры в осях ствола (u, s, t)
STRUT_CYL, STRUT_ROD = 0.42, 0.50
STEP_TOP = 1.250 + LIFT           # ступень заряжающего: +21 см над кругом (решение пользователя)
HINGE_X, HINGE_Y = 0.930, 2.166   # петли створок
HATCH_Y = (2.131, 2.161)          # закрытая створка: на рамке проёма (верх рамки 2,128)
HATCH_Z = (-3.110, -1.120)
HATCH_OPEN = 135.0                # от закрытой до раскрытой на 45° выше горизонта, как в образце


def axes(el):
    a = math.radians(el)
    return Vector((0, math.sin(a), -math.cos(a))), Vector((0, math.cos(a), math.sin(a)))


def A(el, u, s, t):
    """точка в осях ствола: u влево от оси ствола, s вдоль ствола от цапф, t поперёк вверх-вперёд."""
    d, n = axes(el)
    return tuple(TR + Vector((u, 0, 0)) + d * s + n * t)


def abox(bone, name, el, u, s, t):
    pts = [A(el, a, b, c) for a in u for b in s for c in t]
    faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    return S.solid(bone, name, pts, faces)


def acyl(bone, name, el, a, b, r0, r1=None, seg=16):
    return S.cyl(bone, name, A(el, *a), A(el, *b), r0, r1, seg=seg)


def vstack(bone, name, x, z, steps, seg=24):
    """тело вращения вокруг вертикали: steps = [(высота, радиус)]."""
    return S.stack(bone, name, (x, 0.0, z), (0, 1, 0), steps, seg=seg)


def ring(bone, name, centre, axis, r, tube, seg=36):
    """штурвал: обод (тор) со спицами и ступицей."""
    c, n = Vector(centre), Vector(axis).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    rings = []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        rad = u * math.cos(t) + v * math.sin(t)
        rings.append([tuple(c + rad * (r + math.cos(a) * tube * 1.15) + n * (math.sin(a) * tube * 1.15)) for a in (2 * math.pi * (k + 0.5) / 10 for k in range(10))])
    S.torus(bone, name, rings)
    for k, w in enumerate((u, v)):
        S.cyl(bone, '%s_spoke_bar%d' % (name, k), tuple(c - w * r), tuple(c + w * r), tube * 0.8, seg=6)
    S.cyl(bone, name + '_hub', tuple(c - n * 0.016), tuple(c + n * 0.016), 0.018, seg=10)


# ---------- поворотный круг и всё, что только вращается ----------
def turntable(b, pre=''):
    N = lambda s: pre + s
    y0, y1 = DISC_Y
    ax, az = AXIS
    vstack(b, N('disc'), ax, az, [(y0, DISC_R - 0.012), (y0 + 0.012, DISC_R), (y1 - 0.012, DISC_R), (y1, DISC_R - 0.012)], seg=32)
    vstack(b, N('disc_hub'), ax, az, [(y1 - 0.004, 0.13), (y1 + 0.012, 0.12)], seg=20)
    # щёки лафета с цапфами
    L = LIFT
    cheek = [(-1.28, y1 - 0.004), (-1.34, y1 + 0.06), (-1.62, 1.47 + L), (-1.80, 1.655 + L), (-1.905, 1.660 + L), (-1.945, 1.60 + L),
             (-1.955, 1.45 + L), (-2.02, 1.32 + L), (-2.18, 1.205 + L), (-2.31, 1.165 + L), (-2.38, y1 + 0.045), (-2.40, y1 - 0.004)]
    S.side(b, N('cheek_l'), cheek, 0.108, 0.150)
    S.side(b, N('cheek_r'), cheek, -0.205, -0.163)
    for side, x0, x1 in (('l', 0.100, 0.168), ('r', -0.222, -0.155)):
        S.cyl(b, N('trunnion_' + side), (x0, TR.y, TR.z), (x1, TR.y, TR.z), 0.070, seg=16)
    S.box(b, N('cheek_tie_front'), (-0.165, 0.110), (y1 - 0.004, y1 + 0.075), (-1.56, -1.40))
    S.box(b, N('cheek_tie_rear'), (-0.165, 0.110), (y1 - 0.004, y1 + 0.035), (-2.37, -2.31))
    # нижняя ось опоры
    S.cyl(b, N('strut_axle'), (-0.185, STRUT_LOW.y, STRUT_LOW.z), (0.125, STRUT_LOW.y, STRUT_LOW.z), 0.027, seg=10)
    for x in (-0.085, 0.030):
        S.box(b, N('strut_ear%+d' % round(x * 100)), (x - 0.014, x + 0.014), (y1 - 0.004, STRUT_LOW.y + 0.045), (STRUT_LOW.z - 0.05, STRUT_LOW.z + 0.05))
    # приводы наведения справа
    S.box(b, N('gear_arm'), (-0.228, -0.198), (1.30 + L, 1.60 + L), (-1.635, -1.53))      # низ заходит на щёку
    S.box(b, N('gear_box'), (-0.315, -0.224), (1.560 + L, 1.645 + L), (-1.600, -1.510))
    S.cyl(b, N('wheel_top_shaft'), (-0.283, 1.64 + L, -1.58), (-0.283, 1.678 + L, -1.58), 0.014, seg=8)
    ring(b, N('wheel_top'), (-0.283, 1.680 + L, -1.58), (0, 1, 0), 0.055, 0.006)
    S.cyl(b, N('wheel_side_shaft'), (-0.20, 1.515 + L, -1.925), (-0.255, 1.515 + L, -1.925), 0.016, seg=8)
    ring(b, N('wheel_side'), (-0.255, 1.515 + L, -1.925), (-1, 0, 0), 0.060, 0.006)
    # ступень заряжающего слева: ящик спереди, площадка на стойках сзади
    deck = [(0.205, -1.50), (0.50, -1.50), (0.635, -1.66), (0.635, -2.22), (0.50, -2.40), (0.205, -2.40)]
    S.plan(b, N('step_deck'), deck, STEP_TOP - 0.045, STEP_TOP)
    S.plan(b, N('step_box'), [(0.215, -1.53), (0.49, -1.53), (0.615, -1.69), (0.615, -2.0), (0.215, -2.0)], y1 - 0.004, STEP_TOP - 0.040)
    for z in (-2.05, -2.29):
        S.box(b, N('step_post%d' % round(-z * 100)), (0.37, 0.41), (y1 - 0.004, STEP_TOP - 0.04), (z - 0.012, z + 0.012))
    S.box(b, N('step_post_in'), (0.215, 0.245), (y1 - 0.004, STEP_TOP - 0.04), (-2.385, -2.355))
    S.plan(b, N('step_tail'), [(0.045, -2.30), (0.207, -2.30), (0.207, -2.46), (0.045, -2.46)], STEP_TOP - 0.045, STEP_TOP - 0.001)
    S.box(b, N('step_tail_arm'), (0.150, 0.215), (STEP_TOP - 0.075, STEP_TOP - 0.040), (-2.385, -2.33))
    # круглый бак справа сзади
    vstack(b, N('canister'), -0.348, -2.21, [(y1 - 0.004, 0.100), (y1 + 0.095, 0.105), (y1 + 0.115, 0.085)], seg=16)
    S.cyl(b, N('canister_cap'), (-0.40, y1 + 0.055, -2.30), (-0.43, y1 + 0.055, -2.325), 0.030, seg=10)
    D.turntable(ME, b, pre)


# ---------- качающаяся часть: казённик, люлька-откатник, прицел ----------
def cradle(b, el, pre=''):
    N = lambda s: pre + s
    abox(b, N('breech'), el, (-0.128, 0.128), (-0.155, 0.115), (-0.098, 0.150))
    abox(b, N('breech_plate'), el, (-0.132, 0.132), (-0.185, -0.150), (-0.092, 0.145))
    abox(b, N('breech_top'), el, (-0.118, 0.118), (-0.15, 0.17), (0.146, 0.172))
    # ящик на казённике между двумя щеками (по образцу)
    abox(b, N('breech_cheek_rear'), el, (-0.128, 0.128), (-0.162, -0.138), (0.150, 0.312))
    abox(b, N('breech_cheek_front'), el, (-0.128, 0.128), (0.152, 0.178), (0.150, 0.305))
    abox(b, N('breech_box'), el, (-0.082, 0.122), (-0.140, 0.154), (0.170, 0.308))
    abox(b, N('cradle_block'), el, (-0.130, 0.130), (0.095, 0.215), (-0.105, 0.150))
    acyl(b, N('cradle_sleeve'), el, (0, 0.20, 0.012), (0, 0.480, 0.012), 0.128, seg=14)
    # поперечный цилиндр откатника с крышками и проушинами
    acyl(b, N('buffer_cross'), el, (-0.198, 0.527, 0.158), (0.198, 0.527, 0.158), 0.047, seg=14)
    for k, u in enumerate((-0.156, 0.156)):
        acyl(b, N('buffer_cap%d' % k), el, (u - 0.011, 0.527, 0.158), (u + 0.011, 0.527, 0.158), 0.056, seg=14)
        abox(b, N('buffer_ear%d' % k), el, (u * 0.60 - 0.013, u * 0.60 + 0.013), (0.440, 0.545), (0.098, 0.130))
    # два цилиндра отката вдоль люльки
    for k, u in enumerate((-0.072, 0.072)):
        acyl(b, N('recoil_cyl%d' % k), el, (u, 0.155, 0.140), (u, 0.468, 0.140), 0.030, seg=10)
        acyl(b, N('recoil_rod_tube%d' % k), el, (u, 0.46, 0.140), (u, 0.520, 0.140), 0.017, seg=8)
    # прицел: стойка, головка, окуляр вправо (к наводчику), визирная труба
    abox(b, N('sight_post'), el, (-0.072, -0.030), (0.185, 0.225), (0.16, 0.285))
    abox(b, N('sight_head'), el, (-0.102, 0.028), (0.165, 0.290), (0.280, 0.352))
    acyl(b, N('sight_eye_tube'), el, (-0.095, 0.205, 0.318), (-0.160, 0.205, 0.318), 0.022, seg=10)
    acyl(b, N('sight_lens_tube'), el, (-0.040, 0.280, 0.320), (-0.040, 0.335, 0.320), 0.026, seg=10)
    abox(b, N('sight_cable'), el, (0.020, 0.050), (0.175, 0.245), (0.172, 0.300))
    # кронштейн верхней оси опоры
    u, s, t = STRUT_UP_UST
    abox(b, N('strut_lug'), el, (-0.135, u - 0.020), (s - 0.045, s - 0.002), (t + 0.000, t + 0.108))
    acyl(b, N('strut_pin'), el, (u - 0.036, s, t), (u + 0.030, s, t), 0.012, seg=8)
    abox(b, N('strut_lug_arm'), el, (-0.060, u - 0.020), (s - 0.030, s + 0.016), (t - 0.016, t + 0.030))
    D.cradle(ME, b, el, pre)


# ---------- ствол (ходит в откате) ----------
def barrel(b, el, pre=''):
    N = lambda s: pre + s
    d, _ = axes(el)
    base = tuple(TR)
    S.stack(b, N('barrel_collar'), base, d, [(0.445, 0.100), (0.462, 0.107), (0.630, 0.107), (0.652, 0.092)], seg=40)
    S.stack(b, N('barrel_tube'), base, d, [(-0.06, 0.070), (1.085, 0.070)], seg=40)
    S.stack(b, N('barrel_band'), base, d, [(0.86, 0.075), (0.90, 0.075)], seg=40)
    # дульный раструб с открытым каналом
    S.stack(b, N('muzzle_bell'), base, d, [(1.062, 0.074), (1.095, 0.086), (MUZZLE_S, 0.121), (MUZZLE_S, 0.101), (1.12, 0.060)], seg=40)
    D.barrel(ME, b, el, pre)


# ---------- телескопическая опора ствола ----------
def strut_up_point(el):
    return Vector(A(el, *STRUT_UP_UST))


def strut(b_low, b_up, el, pre='', rod=STRUT_ROD, cyl=STRUT_CYL):
    N = lambda s: pre + s
    up = strut_up_point(el)
    d = (up - STRUT_LOW).normalized()
    p = lambda base, k: tuple(base + d * k)
    S.box(b_low, N('strut_foot'), (STRUT_LOW.x - 0.044, STRUT_LOW.x + 0.044),
          (STRUT_LOW.y - 0.040, STRUT_LOW.y + 0.040), (STRUT_LOW.z - 0.040, STRUT_LOW.z + 0.040))
    S.cyl(b_low, N('strut_cylinder'), p(STRUT_LOW, 0.02), p(STRUT_LOW, cyl), 0.037, seg=12)
    S.cyl(b_low, N('strut_gland'), p(STRUT_LOW, cyl - 0.03), p(STRUT_LOW, cyl + 0.012), 0.046, seg=12)
    S.cyl(b_up, N('strut_rod'), p(up, -rod), p(up, -0.02), 0.026, seg=12)
    S.cyl(b_up, N('strut_collar'), p(up, -0.105), p(up, -0.070), 0.036, seg=12)
    for k, x in enumerate((-0.026, 0.026)):
        S.cyl(b_up, N('strut_fork_link%d' % k), tuple(up + Vector((x, 0, 0)) - d * 0.065), tuple(up + Vector((x, 0, 0)) + d * 0.022), 0.015, seg=8)
    S.cyl(b_up, N('strut_fork_base'), p(up, -0.075), p(up, -0.050), 0.040, seg=10)
    D.strut(ME, b_low, b_up, el, pre, rod, cyl)


# ---------- неподвижное основание на полу ----------
def base():
    y0 = DISC_Y[0]
    vstack('mortar_base', 'pedestal', AXIS[0], AXIS[1], [(FLOOR - 0.004, 0.545), (FLOOR + 0.025, 0.540), (y0 - 0.030, 0.500), (y0 - 0.004, 0.500)], seg=32)
    vstack('mortar_base', 'race_ring', AXIS[0], AXIS[1], [(y0 - 0.032, 0.610), (y0 - 0.006, 0.610)], seg=32)
    D.base(ME)


# ---------- створки ----------
def hatch(side):
    """side = +1 левая, -1 правая. Строится закрытой."""
    b = 'hatch_l' if side > 0 else 'hatch_r'
    t = 'l' if side > 0 else 'r'
    X = lambda x: side * x
    z0, z1 = HATCH_Z
    y0, y1 = HATCH_Y
    outline = S.fillet([(X(0.002), z0), (X(0.906), z0), (X(0.906), z1), (X(0.002), z1)], size=0.12, steps=8, only=(1, 2))   # скруглённые углы
    S.plan(b, 'panel_' + t, outline, y0, y1)
    # рёбра жёсткости и накладки сверху
    S.box(b, 'rib_long_' + t, tuple(sorted((X(0.30), X(0.345)))), (y1 - 0.003, y1 + 0.016), (z0 + 0.12, z1 - 0.12))
    for k, z in enumerate((z0 + 0.42, z1 - 0.42)):
        S.box(b, 'rib_cross%d_%s' % (k, t), tuple(sorted((X(0.345), X(0.80)))), (y1 - 0.003, y1 + 0.012), (z - 0.022, z + 0.022))
    S.box(b, 'lip_' + t, tuple(sorted((X(0.030), X(0.070)))), (y1 - 0.003, y1 + 0.010), (z0 + 0.05, z1 - 0.05))
    # ручки снаружи у свободной кромки (изнанка створок — этап 3)
    for k, z in enumerate((-1.62, -2.62)):
        S.bar(b, 'handle%d_%s' % (k, t), [(X(0.13), y1 - 0.004, z - 0.09), (X(0.13), y1 + 0.040, z - 0.075), (X(0.13), y1 + 0.040, z + 0.075), (X(0.13), y1 - 0.004, z + 0.09)], 0.009)
    # петли: подвижные втулки и накладки на створке, неподвижные кронштейны на крыше
    zs = (z0 + 0.17, -2.115, z1 - 0.17)
    for k, z in enumerate(zs):
        S.cyl(b, 'hinge_tube%d_%s' % (k, t), (X(HINGE_X), HINGE_Y, z - 0.065), (X(HINGE_X), HINGE_Y, z + 0.065), 0.019, seg=10)
        S.box(b, 'hinge_leaf%d_%s' % (k, t), tuple(sorted((X(0.845), X(HINGE_X)))), (y1 - 0.003, y1 + 0.012), (z - 0.052, z + 0.052))
        for j, dz in enumerate((-0.092, 0.092)):
            S.box('hinge_base', 'bracket%d%d_%s' % (k, j, t), tuple(sorted((X(HINGE_X - 0.020), X(HINGE_X + 0.042)))), (2.085, HINGE_Y + 0.016), (z + dz - 0.024, z + dz + 0.024))
    S.cyl('hinge_base', 'hinge_rod_' + t, (X(HINGE_X), HINGE_Y, z0 + 0.06), (X(HINGE_X), HINGE_Y, z1 - 0.06), 0.009, seg=8)
    D.hatch(ME, side)


# ---------- сборка ----------
def build():
    S.reset()
    base()
    turntable('otocvez')
    cradle('otochlaven', EL_REST)
    barrel('recoil', EL_REST)
    strut('strut_low', 'strut_up', EL_REST)
    for side in (1, -1):
        hatch(side)
    # походная копия: тот же миномёт, круг стволом назад, ствол опущен; неподвижна, показывается под закрытыми створками
    turntable('stowed', 'st_')
    cradle('stowed', EL_STOW, 'st_')
    barrel('stowed', EL_STOW, 'st_')
    length = (strut_up_point(EL_STOW) - STRUT_LOW).length
    strut('stowed', 'stowed', EL_STOW, 'st_', rod=length - 0.06, cyl=min(STRUT_CYL, length - 0.12))
    hw.drop('stowed', D.STOWED_SKIP)
    for bone, _, o in S.PARTS:                       # сдвиг всего узла миномёта; створки и петли — по проёму
        if not bone.startswith('hinge') and not bone.startswith('hatch'):
            o.data.transform(Matrix.Translation((0, -DZ, 0)))
    hw.chamfer(D.CHAMFERS)
    S.finalize()


def pivots():
    v = lambda p: [round(float(a), 4) for a in p]
    m = lambda p: v(Vector(p) + Vector((0, 0, DZ)))       # точки узла миномёта
    d, _ = axes(EL_REST)
    P = {
        'coords': 'X влево, Y вверх от земли, Z вперёд, метры; MLOD = (x, y, -z)',
        'shift': [0.0, LIFT, DZ],
        'rest': {'azimuth': 'ствол назад', 'elevation': EL_REST, 'hatches': 'закрыты'},
        'elevation_range': list(EL_RANGE), 'elevation_stowed': EL_STOW, 'recoil_travel': RECOIL,
        'turret_axis': {'a': m((AXIS[0], DISC_Y[0], AXIS[1])), 'b': m((AXIS[0], DISC_Y[0] + 0.7, AXIS[1]))},
        'trunnion_axis': {'a': m(TR + Vector((0.20, 0, 0))), 'b': m(TR - Vector((0.20, 0, 0)))},
        'trunnion': m(TR),
        'recoil_axis': {'a': m(A(EL_REST, 0, 0.45, 0)), 'b': m(A(EL_REST, 0, 0.90, 0))},
        'gun_beg': m(A(EL_REST, 0, MUZZLE_S, 0)), 'gun_end': m(A(EL_REST, 0, 0.0, 0)),
        'sight_eye': m(A(EL_REST, -0.17, 0.205, 0.318)),
        'strut_low_axis': {'a': m(STRUT_LOW + Vector((0.14, 0, 0))), 'b': m(STRUT_LOW - Vector((0.14, 0, 0)))},
        'strut_up_axis': {'a': m(strut_up_point(EL_REST) + Vector((0.07, 0, 0))), 'b': m(strut_up_point(EL_REST) - Vector((0.07, 0, 0)))},
        'hatch_l_axis': {'a': v((HINGE_X, HINGE_Y, HATCH_Z[1] - 0.06)), 'b': v((HINGE_X, HINGE_Y, HATCH_Z[0] + 0.06))},
        'hatch_r_axis': {'a': v((-HINGE_X, HINGE_Y, HATCH_Z[1] - 0.06)), 'b': v((-HINGE_X, HINGE_Y, HATCH_Z[0] + 0.06))},
        'hatch_open_deg': HATCH_OPEN,
        'step_top': round(STEP_TOP, 4), 'disc_top': round(DISC_Y[1], 4),
    }
    # опора: угол от вертикали (+ — верх назад) и длина по всему диапазону — для анимаций model.cfg
    rows = []
    for el in (EL_STOW, EL_RANGE[0], 55, 64, 75, EL_RANGE[1]):
        q = strut_up_point(el) - STRUT_LOW
        rows.append({'el': el, 'angle': round(math.degrees(math.atan2(-q.z, q.y)), 2), 'length': round(q.length, 4)})
    P['strut'] = rows
    return P


if __name__ == '__main__':
    out_obj, out_json = sys.argv[sys.argv.index('--') + 1:][:2]
    build()
    os.makedirs(os.path.dirname(os.path.abspath(out_obj)), exist_ok=True)
    S.export_obj(out_obj)
    P = pivots()
    P['stats'] = S.stats()
    json.dump(P, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('stats', json.dumps(P['stats'], ensure_ascii=False))
    print('strut', P['strut'])
