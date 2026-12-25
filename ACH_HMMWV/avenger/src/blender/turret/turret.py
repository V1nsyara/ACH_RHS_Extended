# Avenger: своя башня — крупные формы и оси (этап 2); детали этапа 3 — details.py, салон наводчика (этап 5) — interior.py.
# blender -b --factory-startup -P turret.py -- <папка models/turret>
# Пишет turret.obj (объект = «кость|имя») и axes.json (оси, пределы, точки пуска, прицел, прокси наводчика).
# Координаты замеров: X влево, Y вверх от земли, Z вперёд, метры. Размеры и оси сняты с донора
# (Arma 2 M998A2_Avenger, сдвинут на RHS), геометрия вся своя: сетки донора и образца сюда не загружаются.
import json, math, os, sys
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..', 'ACH_Stryker', 'src', 'blender', 'turret'))
import shapes as S
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..', 'ACH_LAV', 'lav_ad', 'src', 'blender', 'turret'))
import details as D
import interior as I

# ---------- оси и пределы ----------
AZ = -1.532                                 # ось башни (x = 0)
EL = (2.277, -1.924)                        # ось возвышения (y, z), вдоль X
ELEV = (-10.0, 70.0)                        # как у донора
MG = (-0.930, 2.166)                        # ось ствола M3P (x, y)
MUZZLE_Z = -0.634
FLIR = (0.737, 2.004)                       # объектив тепловизора = камера наводчика
LRF = (0.975, 2.095)                        # дальномер
SIGHT_Z = -1.457
# камера прицела (y, z) — не в объективе, а впереди носа кабины и выше: из объектива правую треть кадра закрывала левая
# стенка своей кабины, а ниже 2,40 при −10° кадр упирается в крышу и заднюю стенку кабины машины
CAM = (2.400, -0.400)
GUNNER = (0.0, 2.472, -1.600)               # прокси наводчика под позу RHS_Stryker_M1126_Gunner_in: подошвы на полу
POD_X, POD_Y, POD_Z = (0.630, 1.140), (2.300, 2.770), (-2.370, -0.640)
TUBE_DX, TUBE_DY, TUBE_R = 0.100, 0.125, 0.068
TUBE_FRONT, TUBE_REAR = 0.200, 0.120        # глубина гнёзд: крышки и ракеты — этап 3

T = 0.022                                   # толщина стенок кабины
WALL = 0.570                                # наружная полуширина кабины
FLOOR = (1.312, 1.342)
# нос кабины в плане: (x, z), правая половина зеркальна
NOSE_R = [(0.000, -0.300), (0.090, -0.302), (0.170, -0.310), (0.250, -0.324), (0.320, -0.340), (0.390, -0.359),
          (0.450, -0.381), (0.500, -0.403), (0.540, -0.426), (0.570, -0.450)]
NOSE = [(-x, z) for x, z in reversed(NOSE_R[1:])] + NOSE_R
# верх боковой стенки (z, y): от носа по скосу остекления до крыши
TOP = [(-0.452, 2.040), (-0.575, 2.190), (-1.460, 2.705), (-1.560, 2.728), (-1.700, 2.737)]
GLASS_X = 0.512


def boolean(o, tool):
    mod = o.modifiers.new('bool', 'BOOLEAN')
    mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', tool
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.remove(mod)
    o.data = me


def carve(o, maker):
    """вычесть из тела o временное тело, построенное maker()."""
    tool = maker()
    boolean(o, tool)
    S.PARTS.pop()
    bpy.data.objects.remove(tool)


def normals(path):
    """нормали узлов пути [(z, y)] наружу-вверх, с учётом излома (усом)."""
    seg = []
    for (z0, y0), (z1, y1) in zip(path, path[1:]):
        d = Vector((z1 - z0, y1 - y0)).normalized()
        n = Vector((d.y, -d.x))
        seg.append(-n if n.y < 0 or (abs(n.y) < 1e-6 and n.x < 0) else n)
    out = []
    for i in range(len(path)):
        a, b = seg[max(i - 1, 0)], seg[min(i, len(seg) - 1)]
        m = (a + b).normalized()
        out.append(m / max(m.dot(a), 0.5))
    return out


def ribbon(bone, name, path, x0, x1, t, sink=0.0):
    """полоса толщиной t под путём [(z, y)] (путь — наружная поверхность), утопленная на sink."""
    rings = []
    for (z, y), n in zip(path, normals(path)):
        o = (z - n.x * sink, y - n.y * sink)
        i = (o[0] - n.x * t, o[1] - n.y * t)
        rings.append([(x0, o[1], o[0]), (x1, o[1], o[0]), (x1, i[1], i[0]), (x0, i[1], i[0])])
    return S.loft(bone, name, rings)


def ycyl(bone, name, x, z, steps, seg=24, y=0.0):
    return S.stack(bone, name, (x, y, z), (0, 1, 0), steps, seg=seg)


def zcyl(bone, name, x, y, z0, z1, r, seg=24):
    return S.cyl(bone, name, (x, y, z0), (x, y, z1), r, seg=seg)


def xcyl(bone, name, x0, x1, y, z, r, seg=24):
    return S.cyl(bone, name, (x0, y, z), (x1, y, z), r, seg=seg)


# ---------- погон ----------
def ring():
    ycyl('otocvez', 'ring_drum', 0.0, AZ, [(1.172, 0.522), (1.184, 0.530), (1.272, 0.530)], seg=56)
    ycyl('otocvez', 'ring_collar', 0.0, AZ, [(1.270, 0.560), (1.314, 0.560)], seg=56)


# ---------- кабина наводчика ----------
def cab():
    B = 'otocvez'
    S.plan(B, 'floor', NOSE + [(WALL, -2.150), (-WALL, -2.150)], *FLOOR)
    for s, tag in ((1, 'l'), (-1, 'r')):
        S.box(B, 'skirt_' + tag, sorted((s * 0.566, s * 0.600)), FLOOR, (-2.150, -0.452))
    # боковые стенки: низ — пол, верх — по скосу остекления
    prof = [(-2.090, 1.340), (-0.452, 1.340)] + TOP + [(-2.090, 2.737)]
    for s, tag in ((1, 'l'), (-1, 'r')):
        S.side(B, 'wall_' + tag, prof, *sorted((s * (WALL - T), s * WALL)))
    # гнутый лоб и скошенный капот носа
    S.plan(B, 'nose_wall', NOSE + [(x * 0.962, z - T) for x, z in reversed(NOSE)], 1.340, 2.040)
    S.loft(B, 'nose_cap', [[(x, 2.040, z), (x, 2.190, -0.575), (x, 2.166, -0.575), (x, 2.016, z - 0.006)] for x, z in NOSE])
    ribbon(B, 'nose_hatch', [(-0.352, 2.081), (-0.535, 2.181)], -0.240, 0.240, 0.016)
    S.box(B, 'rear_wall', (-WALL + 0.004, WALL - 0.004), (1.340, 2.710), (-2.090, -2.066))
    S.box(B, 'roof', (-WALL + 0.004, WALL - 0.004), (2.703, 2.735), (-2.088, -1.690))
    # рама остекления и само стекло
    for s, tag in ((1, 'l'), (-1, 'r')):
        ribbon(B, 'frame_side_' + tag, TOP[1:], *sorted((s * 0.508, s * (WALL - T + 0.004))), 0.034, 0.002)
    ribbon(B, 'frame_bottom', [(-0.575, 2.190), (-0.640, 2.228)], -0.515, 0.515, 0.034, 0.002)
    ribbon(B, 'frame_top', [(-1.655, 2.735), (-1.715, 2.737)], -0.515, 0.515, 0.034, 0.002)
    ribbon(B, 'glass_canopy', [(-0.620, 2.216), (-1.460, 2.705), (-1.560, 2.728), (-1.680, 2.735)], -GLASS_X, GLASS_X, 0.008, 0.010)
    # опоры оси возвышения
    for s, tag in ((1, 'l'), (-1, 'r')):
        xcyl(B, 'hub_' + tag, s * (WALL - 0.008), s * 0.598, EL[0], EL[1], 0.115, seg=32)


# ---------- правый борт: короб патронов и рукав ----------
def ammo():
    B = 'otocvez'
    S.box(B, 'ammo_box', (-0.765, -0.578), (1.415, 1.735), (-1.340, -0.585))
    S.box(B, 'ammo_lid', (-0.760, -0.578), (1.733, 1.752), (-1.335, -0.590))
    for z in (-1.055, -0.840):
        S.box(B, 'ammo_shelf_%d' % round(-z * 100), (-0.720, -0.566), (1.385, 1.418), (z - 0.014, z + 0.014))
        S.box(B, 'ammo_strap_%d' % round(-z * 100), (-0.772, -0.566), (1.750, 1.765), (z - 0.018, z + 0.018))
    # гофрированный рукав подачи: из торца короба вниз и вверх к переходнику (неподвижный, как у донора)
    path = [(-1.335, 1.545), (-1.520, 1.465), (-1.680, 1.445), (-1.800, 1.495), (-1.865, 1.610), (-1.885, 1.850), (-1.905, 2.035)]
    fine = [path[0]]
    for (za, ya), (zb, yb) in zip(path, path[1:]):
        n = max(1, int(round(math.dist((za, ya), (zb, yb)) / 0.022)))
        fine += [(za + (zb - za) * k / n, ya + (yb - ya) * k / n) for k in range(1, n + 1)]
    rings = []
    for i, ((z, y), n) in enumerate(zip(fine, normals(fine))):
        h, dx = (0.048, 0.0) if i % 2 else (0.056, 0.006)
        a, b = (z - n.x * h, y - n.y * h), (z + n.x * h, y + n.y * h)
        rings.append([(x, c[1], c[0]) for x, c in ((-0.710 - dx, a), (-0.658 + dx, a), (-0.652 + dx, ((a[0] * 3 + b[0]) / 4, (a[1] * 3 + b[1]) / 4)),
                                                   (-0.652 + dx, ((a[0] + b[0] * 3) / 4, (a[1] + b[1] * 3) / 4)), (-0.658 + dx, b), (-0.710 - dx, b),
                                                   (-0.716 - dx, ((a[0] + b[0] * 3) / 4, (a[1] + b[1] * 3) / 4)),
                                                   (-0.716 - dx, ((a[0] * 3 + b[0]) / 4, (a[1] * 3 + b[1]) / 4)))])
    S.loft(B, 'chute', rings)
    S.box(B, 'chute_clip', (-0.662, -0.566), (1.440, 1.480), (-1.720, -1.660))


# ---------- кормовой блок ----------
def rear():
    B = 'otocvez'
    for y in (1.600, 1.830):
        S.box(B, 'rear_spacer_%d' % round(y * 100), (-0.360, 0.360), (y, y + 0.050), (-2.160, -2.085))
    S.side(B, 'rear_low', [(-2.150, 1.560), (-2.330, 1.310), (-2.610, 1.310), (-2.610, 1.930), (-2.150, 1.930)], -0.500, 0.500)
    gear = []
    for i in range(32):
        a = 2 * math.pi * (i + 0.5) / 32
        r = 0.150 if (i // 2) % 2 == 0 else 0.124
        gear.append((-2.385 + r * math.cos(a), 1.600 + r * math.sin(a)))
    S.side(B, 'rear_gear', gear, -0.528, -0.496)
    xcyl(B, 'rear_gear_hub', -0.542, -0.520, 1.600, -2.385, 0.062)
    S.box(B, 'rear_shelf', (-0.455, 0.455), (1.926, 1.962), (-2.520, -2.085))
    S.section(B, 'rear_box_r', [(-0.530, 1.958), (-0.310, 1.958), (-0.310, 2.450), (-0.480, 2.450), (-0.530, 2.400)], -2.440, -2.085)
    S.box(B, 'rear_box_mid', (-0.312, 0.080), (1.958, 2.362), (-2.570, -2.085))
    S.box(B, 'sensor_box', (-0.222, 0.192), (2.360, 2.680), (-2.600, -2.085))
    zcyl(B, 'sensor_cover', -0.015, 2.515, -2.640, -2.596, 0.137, seg=40)
    zcyl(B, 'glass_sensor', -0.015, 2.515, -2.647, -2.638, 0.108, seg=40)
    S.box(B, 'rear_box_l', (0.150, 0.490), (1.958, 2.270), (-2.530, -2.085))
    # раскосы по бокам блока
    for s, tag in ((1, 'l'), (-1, 'r')):
        x = sorted((s * 0.553, s * 0.569))
        S.side(B, 'strut_' + tag, [(-2.080, 2.405), (-2.080, 2.325), (-2.495, 1.825), (-2.565, 1.825), (-2.565, 1.890),
                                   (-2.150, 2.405)], *x)
        xcyl(B, 'strut_pin_' + tag, s * 0.494, s * 0.578, 1.862, -2.528, 0.024, seg=16)
    # основания антенн (сами штыри — этап 3)
    S.box(B, 'ant_bracket_r', (-0.550, -0.450), (2.425, 2.452), (-2.535, -2.420))
    ycyl(B, 'ant_base_r', -0.500, -2.500, [(2.450, 0.035), (2.482, 0.035), (2.500, 0.022), (2.610, 0.016)])
    S.box(B, 'ant_post_l', (0.360, 0.440), (2.268, 2.662), (-2.190, -2.108))
    ycyl(B, 'ant_base_l', 0.400, -2.149, [(2.660, 0.035), (2.692, 0.035), (2.710, 0.022), (2.820, 0.016)])


# ---------- качающаяся часть ----------
def pod_ring(inset, mirror):
    """сечение пускового блока (x, y): скошенные углы и рёбра сверху и снизу."""
    x0, x1 = POD_X
    y0, y1 = POD_Y
    pts = [(x0, y0 + 0.060), (x0 + 0.018, y0 + 0.045), (x0 + 0.018, y0 + 0.022), (x0 + 0.034, y0),
           (x1 - 0.034, y0), (x1 - 0.018, y0 + 0.022), (x1 - 0.018, y0 + 0.045), (x1, y0 + 0.060),
           (x1, y1 - 0.060), (x1 - 0.018, y1 - 0.045), (x1 - 0.018, y1 - 0.022), (x1 - 0.034, y1),
           (x0 + 0.034, y1), (x0 + 0.018, y1 - 0.022), (x0 + 0.018, y1 - 0.045), (x0, y1 - 0.060)]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out = [(x - math.copysign(inset, x - cx), y - math.copysign(inset, y - cy)) for x, y in pts]
    return [(mirror * x, y) for x, y in out]


def tube_centres(s):
    cx, cy = sum(POD_X) / 2, sum(POD_Y) / 2
    return [(s * (cx + dx), cy + dy) for dy in (TUBE_DY, -TUBE_DY) for dx in (-TUBE_DX, TUBE_DX)]


def pod(s, tag):
    B = 'otochlaven'
    z0, z1 = POD_Z
    # обечайки по торцам и два пояса — одним телом: (z, заглубление)
    steps = [(z0, 0), (z0 + 0.060, 0), (z0 + 0.060, 1), (-1.810, 1), (-1.810, 0), (-1.770, 0), (-1.770, 1),
             (-1.230, 1), (-1.230, 0), (-1.190, 0), (-1.190, 1), (z1 - 0.050, 1), (z1 - 0.050, 0), (z1, 0)]
    o = S.loft(B, 'pod_' + tag, [[(x, y, z) for x, y in pod_ring(0.008 * k, s)] for z, k in steps])
    for x, y in tube_centres(s):
        carve(o, lambda: zcyl('tool', 'h', x, y, z1 - TUBE_FRONT, z1 + 0.05, TUBE_R, seg=32))
        carve(o, lambda: zcyl('tool', 'h', x, y, z0 - 0.05, z0 + TUBE_REAR, TUBE_R, seg=32))
    # щека крепления блока на оси
    S.side(B, 'mount_' + tag, [(-2.100, 1.880), (-1.520, 1.880), (-1.400, 2.050), (-1.400, 2.335), (-2.100, 2.335)],
           *sorted((s * 0.600, s * 0.634)))
    S.box(B, 'saddle_' + tag, sorted((s * 0.601, s * 0.760)), (2.250, 2.308), (-2.040, -1.450))


def gun():
    B = 'otochlaven'
    x, y = MG
    S.side(B, 'mg_housing', [(-2.440, 1.980), (-1.400, 1.980), (-1.400, 2.245), (-2.400, 2.245), (-2.440, 2.200)], -1.130, -0.730)
    S.section(B, 'mg_low', [(-1.040, 1.790), (-0.800, 1.790), (-0.778, 1.900), (-0.778, 1.985), (-1.120, 1.985), (-1.120, 1.905)],
              -2.240, -1.550)
    S.box(B, 'mg_bridge', (-0.734, -0.620), (2.020, 2.200), (-2.050, -1.600))
    zcyl(B, 'mg_barrel', x, y, -1.405, -0.700, 0.021)
    S.tube(B, 'mg_muzzle', (x, y, -0.712), (x, y, MUZZLE_Z), 0.031, 0.0064, 0.060)


def optics():
    B = 'otochlaven'
    S.box(B, 'optic_tray', (0.620, 1.125), (1.866, 1.892), (-2.070, -1.400))
    S.side(B, 'optic_body', [(-1.970, 1.890), (-1.540, 1.890), (-1.540, 2.245), (-1.930, 2.245), (-1.970, 2.205)], 0.632, 1.120)
    for tag, (x, y), ro, ri, front in (('flir', FLIR, 0.106, 0.090, SIGHT_Z - 0.005), ('lrf', LRF, 0.074, 0.060, -1.410)):
        S.tube(B, 'optic_' + tag, (x, y, -1.545), (x, y, front), ro, ri, front + 1.530)
        zcyl(B, 'glass_' + tag, x, y, -1.532, -1.524, ri + 0.004, seg=32)
    S.bar(B, 'guard_wire', [(1.104, 2.232, -1.545), (1.104, 2.232, -1.412), (0.660, 1.880, -1.412)], 0.008)


def trunnion():
    xcyl('otochlaven', 'axle', -0.632, 0.632, EL[0], EL[1], 0.068)


def build():
    S.reset()
    ring()
    cab()
    ammo()
    rear()
    trunnion()
    pod(1, 'l')
    pod(-1, 'r')
    gun()
    optics()
    D.build(sys.modules[__name__])
    I.build(sys.modules[__name__])
    D.finish()


AXES = {
    'note': 'X влево, Y вверх от земли, Z вперёд; в MLOD z с обратным знаком',
    'turret': {'bone': 'otocvez', 'axis': [[0.0, 1.232, AZ], [0.0, 1.632, AZ]]},
    'gun': {'bone': 'otochlaven', 'axis': [[-0.3, EL[0], EL[1]], [0.3, EL[0], EL[1]]], 'limits_deg': ELEV},
    'mg': {'muzzle': [MG[0], MG[1], MUZZLE_Z], 'breech': [MG[0], MG[1], -1.400]},
    'tubes': [{'front': [x, y, POD_Z[1]], 'rear': [x, y, POD_Z[0]]} for s in (1, -1) for x, y in tube_centres(s)],
    'sights': {'gunnerview': [FLIR[0], CAM[0], CAM[1]], 'gunnerview_dir': [FLIR[0], CAM[0], CAM[1] + 0.5], 'bone': 'otochlaven'},
    'gunner_proxy': list(GUNNER),
}

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]
    os.makedirs(out, exist_ok=True)
    build()
    st = S.stats()
    S.export_obj(os.path.join(out, 'turret.obj'))
    AXES['stats'] = st
    AXES['aerials'] = {k: {'bone': k, 'parent': 'otocvez', 'base': [round(a, 4) for a in v[0]], 'top': [round(a, 4) for a in v[1]]}
                       for k, v in D.AERIALS.items()}
    AXES['hide_on_fire'] = {'bones': ['av_stg%d' % i for i in range(1, 9)], 'parent': 'otochlaven',
                            'note': 'av_stg1..4 — левый блок, 5..8 — правый; порядок выстрелов — этап 7'}
    json.dump(AXES, open(os.path.join(out, 'axes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PARTS', st['parts'], 'TRIS', st['triangles'], st['bones'])
    print('OPEN', st['open'])
