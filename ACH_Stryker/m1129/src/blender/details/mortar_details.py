# Этап 3: детали своих узлов миномёта — крепёж, прицел, приводы наведения и штурвалы, изнанка створок.
# Вызывается из mortar.py (m — сам модуль mortar: размеры и построители в осях ствола).
# Всё в координатах замеров до сдвига узла (DZ): mortar.build() сдвигает узел после сборки; створки не сдвигаются.
import math
from mathutils import Vector

import hw
S = hw.S

# ширины фасок там, где shapes.finalize их не ставит
CHAMFERS = [(r'cheek_[lr]|st_cheek_[lr]', 0.006), (r'panel_[lr]', 0.0045),
            (r'rib_(long|cross\d)_[lr]|lip_[lr]|hinge_leaf\d_[lr]', 0.003),
            (r'under_(rib\d|rim_[a-z]+|plate[a-z_]*)_[lr]', 0.0025)]


# походная копия видна только изнутри под закрытыми створками: крепёж и мелочь на ней не нужны (2026-12-04)
STOWED_SKIP = (r'^bolt_|^st_(sight_(button|vial|knob_\w+_cap|lamp|wire|clamp|plug)|glass_(vial|lamp)|wheel_\w+_(knob|nut)'
               r'|gear_(lock|shaft)|deck_tread|axle_nut|trun_pin|breech_pin|collar_groove|band_screw|recoil_nut|buffer_(hub|plug)'
               r'|strut_(lock|eye_pin)|stepbox_handle|canister_handle)')


def _d(m, el):
    return m.axes(el)


def _on(m, el, u, s, t):
    return m.A(el, u, s, t)


# ---------- неподвижное основание ----------
def base(m):
    b = 'mortar_base'
    ax, az = m.AXIS
    m.vstack(b, 'pedestal_flange', ax, az, [(m.FLOOR - 0.003, 0.583), (m.FLOOR + 0.017, 0.580)], seg=32)
    hw.bolt_ring(b, 'flange', (ax, m.FLOOR + 0.017, az), (0, 1, 0), 0.561, 20, start=9, r=0.011)
    y = (m.DISC_Y[0] - 0.032 + m.DISC_Y[0] - 0.006) / 2
    for k in range(28):
        a = 2 * math.pi * (k + 0.5) / 28
        n = Vector((math.cos(a), 0, math.sin(a)))
        hw.bolt(b, 'race_%02d' % k, tuple(Vector((ax, y, az)) + n * 0.609), n, r=0.0075)


# ---------- поворотный круг, щёки, ступень, приводы ----------
def _covered(p):
    """точка настила круга занята стоящими на нём узлами."""
    x, z = p.x, p.z
    if (0.090 < x < 0.168 or -0.224 < x < -0.145) and -2.43 < z < -1.25:
        return True                                              # щёки
    if 0.19 < x < 0.655 and -2.43 < z < -1.47:
        return True                                              # ступень
    if 0.03 < x < 0.22 and -2.48 < z < -2.28:
        return True
    if math.hypot(x + 0.348, z + 2.21) < 0.125:
        return True                                              # бак
    return False


def turntable(m, b, pre):
    N = lambda s: pre + s
    y0, y1 = m.DISC_Y
    ax, az = m.AXIS
    L = m.LIFT
    TR = m.TR
    hw.bolt_ring(b, N('disc'), (ax, y1, az), (0, 1, 0), 0.640, 34, start=3, r=0.010, skip=_covered)
    hw.bolt_ring(b, N('disc_inner'), (ax, y1, az), (0, 1, 0), 0.405, 14, start=12, r=0.008, skip=_covered)
    hw.bolt_ring(b, N('hub'), (ax, y1 + 0.012, az), (0, 1, 0), 0.088, 6, start=30, r=0.010)
    # щёки: крепёж у основания и крышки цапф
    for side, x, nx in (('l', 0.150, 1), ('r', -0.205, -1)):
        for k, (z, y) in enumerate(((-1.40, 0.032), (-1.52, 0.032), (-1.66, 0.032), (-2.08, 0.032), (-2.22, 0.032),
                                    (-2.32, 0.032), (-1.50, 0.115), (-2.20, 0.100), (-1.88, 0.032))):
            hw.bolt(b, N('cheek_%s%d' % (side, k)), (x, y1 + y, z), (nx, 0, 0), r=0.010)
        # усиливающее ребро по нижней кромке щеки
        S.box(b, N('cheek_foot_' + side), tuple(sorted((x - nx * 0.004, x + nx * 0.010))), (y1 - 0.003, y1 + 0.016), (-2.35, -1.36))
    for side, x, nx in (('l', 0.168, 1), ('r', -0.222, -1)):
        hw.bolt_ring(b, N('trun_' + side), (x, TR.y, TR.z), (nx, 0, 0), 0.049, 6, start=15, r=0.0085, h=0.005)
    S.cyl(b, N('trun_nut_l'), (0.167, TR.y, TR.z), (0.184, TR.y, TR.z), 0.022, seg=6, exact=True)
    S.cyl(b, N('trun_pin_l'), (0.182, TR.y, TR.z), (0.192, TR.y, TR.z), 0.009, seg=8)
    for k, x in enumerate((-0.130, 0.078)):
        hw.bolt(b, N('tie_front%d' % k), (x, y1 + 0.075, -1.455), (0, 1, 0), r=0.012)
        hw.bolt(b, N('tie_front_b%d' % k), (x, y1 + 0.075, -1.525), (0, 1, 0), r=0.012)
        hw.bolt(b, N('tie_rear%d' % k), (x, y1 + 0.035, -2.34), (0, 1, 0), r=0.010)
    # гайки нижней оси опоры
    for k, (x0, x1) in enumerate(((-0.202, -0.183), (0.123, 0.142))):
        S.cyl(b, N('axle_nut%d' % k), (x0, m.STRUT_LOW.y, m.STRUT_LOW.z), (x1, m.STRUT_LOW.y, m.STRUT_LOW.z), 0.020, seg=6, exact=True)
    # ---- приводы наведения ----
    # редуктор горизонтального наведения: крышка, бобышка вала, стопор
    S.box(b, N('gear_cover'), (-0.325, -0.313), (1.571 + L, 1.634 + L), (-1.589, -1.521))
    for k, (dy, dz) in enumerate(((1.578, -1.581), (1.578, -1.529), (1.627, -1.581), (1.627, -1.529))):
        hw.bolt(b, N('gear_cover%d' % k), (-0.325, dy + L, dz), (-1, 0, 0), r=0.0065, h=0.004)
    S.cyl(b, N('gear_boss'), (-0.323, 1.6025 + L, -1.555), (-0.337, 1.6025 + L, -1.555), 0.017, seg=14)
    S.cyl(b, N('gear_neck'), (-0.283, 1.643 + L, -1.58), (-0.283, 1.657 + L, -1.58), 0.025, seg=14)
    S.cyl(b, N('gear_bearing'), (-0.272, 1.605 + L, -1.598), (-0.272, 1.605 + L, -1.622), 0.024, seg=14)
    S.cyl(b, N('gear_shaft_front'), (-0.272, 1.605 + L, -1.620), (-0.230, 1.600 + L, -1.690), 0.008, seg=8)
    S.bar(b, N('gear_lock_bar'), [(-0.296, 1.564 + L, -1.578), (-0.318, 1.528 + L, -1.590)], 0.0055)     # вниз: спереди бедро наводчика
    hw.ball(b, N('gear_lock_ball'), (-0.321, 1.523 + L, -1.592), 0.010)
    for k, y in enumerate((1.335, 1.415, 1.50)):
        hw.bolt(b, N('gear_arm%d' % k), (-0.228, y + L, -1.5825), (-1, 0, 0), r=0.010)
    S.box(b, N('gear_arm_rib'), (-0.236, -0.226), (1.33 + L, 1.55 + L), (-1.632, -1.616))
    # штурвал горизонтального наведения: гайка и ручка
    S.cyl(b, N('wheel_top_nut'), (-0.283, 1.692 + L, -1.58), (-0.283, 1.705 + L, -1.58), 0.011, seg=6, exact=True)
    hw.knob(b, N('wheel_top_knob'), (-0.2325, 1.682 + L, -1.598), (0, 1, 0), 0.044, 0.0095)
    # вертикальный штурвал: втулка вала, гайка и ручка
    S.cyl(b, N('wheel_side_boss'), (-0.200, 1.515 + L, -1.925), (-0.232, 1.515 + L, -1.925), 0.027, seg=14)
    S.cyl(b, N('wheel_side_nut'), (-0.267, 1.515 + L, -1.925), (-0.280, 1.515 + L, -1.925), 0.011, seg=6, exact=True)
    hw.knob(b, N('wheel_side_knob'), (-0.257, 1.474 + L, -1.968), (-1, 0, 0), 0.042, 0.0095)
    # ---- ступень заряжающего ----
    T = m.STEP_TOP
    for k, (x, z) in enumerate(((0.235, -1.525), (0.475, -1.525), (0.607, -1.675), (0.607, -2.205), (0.475, -2.375), (0.235, -2.375))):
        hw.bolt(b, N('deck%d' % k), (x, T, z), (0, 1, 0), r=0.010, h=0.005)
    for k in range(7):                                           # насечка настила
        z = -1.655 - k * 0.095
        S.box(b, N('deck_tread_bar%d' % k), (0.255, 0.585), (T - 0.002, T + 0.0045), (z - 0.009, z + 0.009))
    for k, z in enumerate((-1.74, -1.96)):
        for j, y in enumerate((y1 + 0.035, T - 0.075)):
            hw.bolt(b, N('stepbox_%d%d' % (k, j)), (0.615, y, z), (1, 0, 0), r=0.009)
    S.box(b, N('stepbox_lid'), (0.255, 0.455), (y1 + 0.022, T - 0.060), (-1.533, -1.520))
    for k, (x, y) in enumerate(((0.268, y1 + 0.035), (0.442, y1 + 0.035), (0.268, T - 0.073), (0.442, T - 0.073))):
        hw.bolt(b, N('stepbox_lid%d' % k), (x, y, -1.520), (0, 0, 1), r=0.007, h=0.004)
    S.bar(b, N('stepbox_handle'), [(0.325, y1 + 0.085, -1.522), (0.332, y1 + 0.085, -1.498), (0.378, y1 + 0.085, -1.498), (0.385, y1 + 0.085, -1.522)], 0.0055)
    # ---- бак ----
    m.vstack(b, N('canister_strap'), -0.348, -2.21, [(y1 + 0.040, 0.1095), (y1 + 0.062, 0.1095)], seg=24)
    S.box(b, N('canister_latch'), (-0.373, -0.323), (y1 + 0.036, y1 + 0.066), (-2.106, -2.092))
    S.bar(b, N('canister_handle'), [(-0.385, y1 + 0.113, -2.21), (-0.375, y1 + 0.140, -2.21), (-0.321, y1 + 0.140, -2.21), (-0.311, y1 + 0.113, -2.21)], 0.006)


# ---------- казённик, люлька, прицел ----------
def cradle(m, b, el, pre):
    N = lambda s: pre + s
    d, n = m.axes(el)
    A = lambda u, s, t: m.A(el, u, s, t)
    box = lambda name, u, s, t: m.abox(b, N(name), el, u, s, t)
    cyl = lambda name, p, q, r0, r1=None, seg=14: m.acyl(b, N(name), el, p, q, r0, r1, seg=seg)
    # задняя стенка казённика: крышка с пробкой ударника и болты
    for k, (u, t) in enumerate(((-0.108, -0.068), (0.108, -0.068), (-0.108, 0.120), (0.108, 0.120))):
        hw.bolt(b, N('breech_plate%d' % k), A(u, -0.185, t), -d, r=0.012)
    m.S.cyl(b, N('breech_cap'), A(0, -0.183, 0.0), A(0, -0.206, 0.0), 0.046, seg=8, exact=True)
    cyl('breech_cap_ring', (0, -0.185, 0.0), (0, -0.192, 0.0), 0.060, seg=20)
    cyl('breech_pin', (0, -0.204, 0.0), (0, -0.222, 0.0), 0.017, seg=10)
    box('breech_selector', (-0.092, -0.066), (-0.200, -0.183), (-0.062, -0.012))
    # щёки ящика и крышка ящика на казённике
    for k, (u, t) in enumerate(((-0.102, 0.186), (0.102, 0.186), (-0.102, 0.284), (0.102, 0.284))):
        hw.bolt(b, N('box_rear%d' % k), A(u, -0.162, t), -d, r=0.009)
    box('box_lid', (-0.062, 0.102), (-0.112, 0.122), (0.305, 0.316))
    for k, (u, s) in enumerate(((-0.048, -0.098), (0.088, -0.098), (-0.048, 0.108), (0.088, 0.108))):
        hw.bolt(b, N('box_lid%d' % k), A(u, s, 0.316), n, r=0.0075, h=0.004)
    cyl('box_hinge', (0.106, -0.095, 0.309), (0.106, 0.105, 0.309), 0.0075, seg=8)
    # бока казённика (под щёками лафета зазор несколько миллиметров — головки низкие)
    for side, u in ((-1, -0.128), (1, 0.128)):
        for k, (s, t) in enumerate(((-0.115, 0.112), (0.078, 0.112), (-0.115, -0.066))):
            hw.bolt(b, N('breech_side%d_%d' % (side + 1, k)), A(u, s, t), (side, 0, 0), r=0.008, h=0.0035)
    # передняя стенка блока люльки и втулка
    for k, (u, t) in enumerate(((-0.111, -0.086), (0.111, -0.086), (-0.113, 0.128), (0.113, 0.128))):
        hw.bolt(b, N('block%d' % k), A(u, 0.215, t), d, r=0.011)
    cyl('sleeve_band', (0, 0.385, 0.012), (0, 0.412, 0.012), 0.1335, seg=24)
    cyl('sleeve_flange', (0, 0.213, 0.012), (0, 0.234, 0.012), 0.1345, seg=24)
    for k in range(10):
        a = math.radians(18 + 36 * k)
        u, t = 0.118 * math.cos(a), 0.012 + 0.118 * math.sin(a)
        if not (t > 0.085 and abs(u) > 0.04):
            hw.bolt(b, N('sleeve_end%d' % k), A(u, 0.480, t), d, r=0.0065, h=0.004)
    box('sleeve_clamp', (-0.016, 0.016), (0.383, 0.414), (-0.138, -0.113))
    hw.bolt(b, N('sleeve_clamp'), A(0, 0.3985, -0.138), -n, r=0.010)
    # поперечный цилиндр откатника: болты крышек, пробка; сальники цилиндров отката
    for side in (-1, 1):
        for k in range(5):
            a = math.radians(72 * k + 20)
            hw.bolt(b, N('buffer%d_%d' % (side + 1, k)), A(side * 0.167, 0.527 + 0.036 * math.cos(a), 0.158 + 0.036 * math.sin(a)), (side, 0, 0), r=0.0065, h=0.004)
        cyl('buffer_hub%d' % (side + 1), (side * 0.164, 0.527, 0.158), (side * 0.180, 0.527, 0.158), 0.015, seg=8)
    cyl('buffer_plug', (0.062, 0.527, 0.200), (0.062, 0.527, 0.214), 0.012, seg=8)
    for k, u in enumerate((-0.072, 0.072)):
        cyl('recoil_gland%d' % k, (u, 0.432, 0.140), (u, 0.456, 0.140), 0.036, seg=14)
        S.cyl(b, N('recoil_nut%d' % k), A(u, 0.516, 0.140), A(u, 0.530, 0.140), 0.022, seg=6, exact=True)
    # ---- прицел ----
    box('sight_dovetail', (-0.096, -0.006), (0.176, 0.236), (0.147, 0.168))
    box('sight_dovetail_top', (-0.082, -0.020), (0.180, 0.231), (0.166, 0.180))
    for k, (u, s) in enumerate(((-0.089, 0.185), (-0.089, 0.227), (-0.013, 0.185), (-0.013, 0.227))):
        hw.bolt(b, N('dovetail%d' % k), A(u, s, 0.168), n, r=0.006, h=0.004)
    m.S.bar(b, N('sight_clamp_bar'), [A(-0.072, 0.205, 0.214), A(-0.112, 0.205, 0.236)], 0.0055)
    hw.ball(b, N('sight_clamp_ball'), A(-0.116, 0.205, 0.239), 0.0095)
    cyl('sight_post_collar', (-0.051, 0.205, 0.262), (-0.051, 0.205, 0.283), 0.027, seg=14)
    # лицевая панель: рамка, экран, кнопки, уровень
    box('sight_frame_a', (-0.093, 0.019), (0.178, 0.192), (0.3505, 0.3605))
    box('sight_frame_b', (-0.093, 0.019), (0.256, 0.273), (0.3505, 0.3605))
    box('sight_frame_c', (-0.093, -0.080), (0.190, 0.258), (0.3505, 0.3595))
    box('sight_frame_d', (0.006, 0.019), (0.190, 0.258), (0.3505, 0.3595))
    box('glass_sight_screen', (-0.0815, 0.0075), (0.1905, 0.2575), (0.3495, 0.3535))
    for k, u in enumerate((-0.062, -0.037, -0.012)):
        cyl('sight_button%d' % k, (u, 0.2645, 0.3595), (u, 0.2645, 0.3665), 0.0055, seg=10)
    for k, (u, s) in enumerate(((-0.086, 0.185), (0.012, 0.185), (-0.086, 0.2645), (0.012, 0.2645))):
        hw.bolt(b, N('sight_face%d' % k), A(u, s, 0.3605), n, r=0.0045, h=0.003)
    cyl('sight_vial', (-0.062, 0.2815, 0.3555), (-0.004, 0.2815, 0.3555), 0.0068, seg=10)
    cyl('glass_vial', (-0.047, 0.2815, 0.3590), (-0.019, 0.2815, 0.3590), 0.0052, seg=8)
    # окуляр с наглазником и диоптрийным кольцом
    hw.knurl(b, N('sight_diopter'), A(-0.122, 0.205, 0.318), A(-0.146, 0.205, 0.318), 0.0275)
    m.S.tube(b, N('sight_eyecup'), A(-0.157, 0.205, 0.318), A(-0.193, 0.205, 0.318), 0.0295, 0.019, 0.029, seg=14)
    cyl('glass_eyepiece', (-0.160, 0.205, 0.318), (-0.167, 0.205, 0.318), 0.0195, seg=12)
    # объектив с блендой
    cyl('sight_lens_ring', (-0.040, 0.289, 0.320), (-0.040, 0.304, 0.320), 0.031, seg=16)
    m.S.tube(b, N('sight_hood_tube'), A(-0.040, 0.322, 0.320), A(-0.040, 0.347, 0.320), 0.0315, 0.0255, 0.018, seg=16)
    cyl('glass_objective', (-0.040, 0.332, 0.320), (-0.040, 0.338, 0.320), 0.026, seg=14)
    # маховички установок: по азимуту сбоку и по углу сзади головки
    hw.knurl(b, N('sight_knob_az'), A(0.026, 0.214, 0.316), A(0.058, 0.214, 0.316), 0.022)
    cyl('sight_knob_az_cap', (0.056, 0.214, 0.316), (0.064, 0.214, 0.316), 0.010, seg=8)
    hw.knurl(b, N('sight_knob_el'), A(-0.066, 0.167, 0.327), A(-0.066, 0.137, 0.327), 0.0185, seg=16)
    cyl('sight_knob_el_cap', (-0.066, 0.139, 0.327), (-0.066, 0.131, 0.327), 0.0085, seg=8)
    hw.knurl(b, N('sight_knob_small'), A(0.027, 0.255, 0.300), A(0.046, 0.255, 0.300), 0.0125, seg=14)
    # подсветка и кабель к люльке
    cyl('sight_lamp', (-0.087, 0.247, 0.150), (-0.087, 0.247, 0.188), 0.0115, seg=10)
    cyl('glass_lamp', (-0.087, 0.247, 0.186), (-0.087, 0.247, 0.194), 0.0085, seg=10)
    m.S.bar(b, N('sight_wire'), [A(0.036, 0.215, 0.296), A(0.076, 0.185, 0.276), A(0.088, 0.135, 0.226), A(0.088, 0.108, 0.164), A(0.070, 0.100, 0.146)], 0.0072)
    cyl('sight_plug', (0.036, 0.215, 0.296), (0.050, 0.205, 0.289), 0.012, seg=8)


# ---------- ствол ----------
def barrel(m, b, el, pre):
    N = lambda s: pre + s
    d, n = m.axes(el)
    side = Vector((1, 0, 0))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        r = side * math.cos(a) + n * math.sin(a)
        hw.bolt(b, N('collar%d' % k), tuple(Vector(m.A(el, 0, 0.545, 0)) + r * 0.1065), r, r=0.0085, h=0.0045)
    for k, s in enumerate((0.475, 0.612)):
        S.stack(b, N('collar_groove%d' % k), tuple(m.TR), d, [(s, 0.1085), (s + 0.012, 0.1085)], seg=40)
    # разрезной хомут кольца ствола
    m.abox(b, N('band_ear_a'), el, (0.005, 0.017), (0.862, 0.898), (0.070, 0.098))
    m.abox(b, N('band_ear_b'), el, (-0.017, -0.005), (0.862, 0.898), (0.070, 0.098))
    S.cyl(b, N('band_screw'), m.A(el, -0.025, 0.880, 0.086), m.A(el, 0.025, 0.880, 0.086), 0.0065, seg=6, exact=True)


# ---------- телескопическая опора ----------
def strut(m, b_low, b_up, el, pre, rod, cyl):
    N = lambda s: pre + s
    up = m.strut_up_point(el)
    d = (up - m.STRUT_LOW).normalized()
    p = lambda base, k: tuple(base + d * k)
    if rod >= m.STRUT_ROD - 1e-6:                                 # в походной копии шток почти весь в цилиндре
        for k in range(7):
            s = -0.128 - k * 0.012
            S.cyl(b_up, N('strut_thread%d' % k), p(up, s - 0.0055), p(up, s), 0.0292, seg=12)
    S.cyl(b_low, N('strut_band'), p(m.STRUT_LOW, 0.075), p(m.STRUT_LOW, 0.105), 0.0425, seg=14)
    g = m.STRUT_LOW + d * (cyl - 0.009)
    S.bar(b_low, N('strut_lock_bar'), [tuple(g + Vector((-0.040, 0, 0))), tuple(g + Vector((-0.086, 0, -0.006)))], 0.0055)
    hw.ball(b_low, N('strut_lock_ball'), tuple(g + Vector((-0.092, 0, -0.007))), 0.0095)
    S.cyl(b_up, N('strut_eye_pin'), tuple(up + Vector((-0.047, 0, 0))), tuple(up + Vector((0.047, 0, 0))), 0.0085, seg=8)


# ---------- створки: изнанка (по раскладке образца) и крепёж снаружи ----------
def hatch(m, side):
    """side = +1 левая, -1 правая. Строится закрытой; изнанка — вниз от y0. Всё в пределах проёма (|x| <= 0,80)."""
    b = 'hatch_l' if side > 0 else 'hatch_r'
    t = 'l' if side > 0 else 'r'
    X = lambda x: side * x
    y0, y1 = m.HATCH_Y
    z0, z1 = m.HATCH_Z
    U = y0 + 0.003                                                # заглубление в плиту
    bx = lambda name, x, y, z: S.box(b, name + '_' + t, tuple(sorted((X(x[0]), X(x[1])))), y, z)
    down = (0, -1, 0)
    # окантовка изнанки
    bx('under_rim_free', (0.028, 0.056), (y0 - 0.012, U), (-2.985, -1.285))
    bx('under_rim_hinge', (0.772, 0.800), (y0 - 0.012, U), (-2.985, -1.285))
    bx('under_rim_front', (0.040, 0.790), (y0 - 0.0114, U), (-1.313, -1.285))
    bx('under_rim_rear', (0.040, 0.790), (y0 - 0.0114, U), (-2.985, -2.957))
    k = 0
    for z in (-1.340, -1.680, -1.990, -2.300, -2.620, -2.930):
        for x in (0.042, 0.786):
            hw.bolt(b, 'under_rim%d_%s' % (k, t), (X(x), y0 - 0.012, z), down, r=0.0085, h=0.0045)
            k += 1
    for j, (x, z) in enumerate(((0.22, -1.299), (0.44, -1.299), (0.64, -1.299), (0.22, -2.971), (0.44, -2.971), (0.64, -2.971))):
        hw.bolt(b, 'under_rim_end%d_%s' % (j, t), (X(x), y0 - 0.0114, z), down, r=0.0085, h=0.0045)
    # рёбра жёсткости от петель к свободной кромке
    for j, (z, xa) in enumerate(((-1.54, 0.050), (-2.10, 0.385), (-2.70, 0.050))):
        S.section(b, 'under_rib%d_%s' % (j, t), [(X(xa), U), (X(xa + 0.030), y0 - 0.017), (X(0.752), y0 - 0.017), (X(0.790), U)], z - 0.012, z + 0.012)
    # запорная тяга на среднем ребре с поворотной шайбой у свободной кромки
    S.cyl(b, 'under_lock_rod_' + t, (X(0.085), y0 - 0.019, -2.10), (X(0.405), y0 - 0.019, -2.10), 0.0095, seg=10)
    for j, x in enumerate((0.155, 0.335)):
        bx('under_lock_guide%d' % j, (x - 0.013, x + 0.013), (y0 - 0.031, U), (-2.124, -2.076))
        for i, dz in enumerate((-0.016, 0.016)):
            hw.bolt(b, 'under_guide%d%d_%s' % (j, i, t), (X(x), y0 - 0.031, -2.10 + dz), down, r=0.0055, h=0.0035)
    S.cyl(b, 'under_lock_disc_' + t, (X(0.088), U, -2.10), (X(0.088), y0 - 0.026, -2.10), 0.028, seg=18, exact=True)
    S.cyl(b, 'under_lock_hub_' + t, (X(0.088), y0 - 0.024, -2.10), (X(0.088), y0 - 0.036, -2.10), 0.012, seg=6, exact=True)
    # ручки у свободной кромки: за них створку тянут изнутри
    for j, z in enumerate((-1.425, -2.835)):
        S.bar(b, 'under_handle%d_%s' % (j, t), [(X(0.108), U, z - 0.082), (X(0.108), y0 - 0.040, z - 0.064), (X(0.108), y0 - 0.040, z + 0.064), (X(0.108), U, z + 0.082)], 0.0092)
        for i, dz in enumerate((-0.082, 0.082)):
            S.cyl(b, 'under_boss%d%d_%s' % (j, i, t), (X(0.108), U, z + dz), (X(0.108), y0 - 0.007, z + dz), 0.018, seg=12)
    # защёлки по свободной кромке
    for j, z in enumerate((-1.80, -2.42)):
        bx('under_latch%d' % j, (0.052, 0.098), (y0 - 0.020, U), (z - 0.028, z + 0.028))
        S.cyl(b, 'under_latch_pin%d_%s' % (j, t), (X(0.036), y0 - 0.013, z), (X(0.066), y0 - 0.013, z), 0.0075, seg=8)
        hw.bolt(b, 'under_latch%d_%s' % (j, t), (X(0.080), y0 - 0.020, z), down, r=0.009, h=0.005)
    if side > 0:
        # левая створка: угловой кронштейн с поручнем и вилкой
        bx('under_plate_long', (0.135, 0.500), (y0 - 0.008, U), (-2.575, -2.515))
        bx('under_plate_leg', (0.440, 0.500), (y0 - 0.0075, U), (-2.545, -2.235))
        S.bar(b, 'under_grab_bar_' + t, [(X(0.170), U, -2.545), (X(0.190), y0 - 0.037, -2.545), (X(0.385), y0 - 0.037, -2.545), (X(0.405), U, -2.545)], 0.009)
        for j, dz in enumerate((-0.058, 0.058)):
            S.bar(b, 'under_fork%d_bar_%s' % (j, t), [(X(0.145), y0 - 0.011, -2.545), (X(0.078), y0 - 0.011, -2.545 + dz)], 0.0085)
        for j, (x, z) in enumerate(((0.155, -2.530), (0.155, -2.560), (0.470, -2.560), (0.470, -2.530), (0.470, -2.420), (0.470, -2.265))):
            hw.bolt(b, 'under_bracket%d_%s' % (j, t), (X(x), y0 - 0.008, z), down, r=0.008, h=0.0045)
    else:
        # правая створка: накладка с двумя скобами и круглая крышка
        bx('under_plate', (0.165, 0.735), (y0 - 0.0065, U), (-2.555, -2.265))
        for j, x in enumerate((0.235, 0.665)):
            S.bar(b, 'under_grab%d_bar_%s' % (j, t), [(X(x), U, -2.525), (X(x), y0 - 0.035, -2.510), (X(x), y0 - 0.035, -2.310), (X(x), U, -2.295)], 0.0085)
        j = 0
        for x in (0.183, 0.45, 0.717):
            for z in (-2.538, -2.282):
                hw.bolt(b, 'under_plate%d_%s' % (j, t), (X(x), y0 - 0.0065, z), down, r=0.008, h=0.0045)
                j += 1
        S.stack(b, 'under_cover_' + t, (X(0.665), U, -1.43), (0, -1, 0), [(0.0, 0.088), (0.017, 0.088), (0.025, 0.074)], seg=36)
        hw.bolt_ring(b, 'under_cover_' + t, (X(0.665), y0 - 0.022, -1.43), down, 0.054, 6, start=0, r=0.0075, h=0.004)
    # шпилька на заднем торце створки (передняя, как в образце, цепляет крышу RHS на 6–9° раскрытия — не ставится)
    ym = (y0 + y1) / 2
    S.cyl(b, 'end_pin_' + t, (X(0.520), ym, z0 + 0.004), (X(0.520), ym, z0 - 0.030), 0.0085, seg=8)
    S.cyl(b, 'end_pin_cap_' + t, (X(0.520), ym, z0 - 0.026), (X(0.520), ym, z0 - 0.036), 0.012, seg=10)
    # крепёж снаружи: накладки петель, неподвижные кронштейны, кромки плиты
    up = (0, 1, 0)
    for j, z in enumerate((z0 + 0.17, -2.115, z1 - 0.17)):
        for i, dz in enumerate((-0.030, 0.030)):
            hw.bolt(b, 'leaf%d%d_%s' % (j, i, t), (X(0.868), y1 + 0.012, z + dz), up, r=0.011)
        for i, dz in enumerate((-0.092, 0.092)):
            hw.bolt('hinge_base', 'bracket%d%d_%s' % (j, i, t), (X(m.HINGE_X + 0.028), m.HINGE_Y + 0.016, z + dz), up, r=0.010)
    k = 0
    for z in (z0 + 0.09, z0 + 0.42, -2.115, z1 - 0.42, z1 - 0.09):
        for x in (0.095, 0.775):
            hw.bolt(b, 'top%d_%s' % (k, t), (X(x), y1, z), up, r=0.010, h=0.005)
            k += 1
