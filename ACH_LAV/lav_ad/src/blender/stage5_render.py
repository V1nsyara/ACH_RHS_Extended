# Этап 5: рендеры экипажа (серые, Workbench): сидящие, высунувшиеся, ход, камеры прицелов.
# blender -b --factory-startup -P stage5_render.py -- <turret.obj> <папка s3> <crew5.obj> <crew5.json> <выход> [наборы]
# Наборы: seated out raise death sights (по умолчанию все). Глазами сидящих с текстурами — stage5_eyes.py.
import json, math, os, sys
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, turret as T
from scene import Scene
from stage5_lib import PROXY, PROXY_OUT, PROXY_OUT_STAGE2, load_crew, stand

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, s3, crew_obj, crew_json, out = args[:5]
todo = args[5:] or ['seated', 'out', 'raise', 'death', 'sights']

HULLCOL, OURS, GLASS = (0.40, 0.43, 0.41), (0.62, 0.64, 0.62), (0.16, 0.23, 0.28)
MAN = {'gunner': (0.85, 0.55, 0.20), 'commander': (0.25, 0.55, 0.80)}
PALE = {'gunner': (0.95, 0.80, 0.55), 'commander': (0.62, 0.80, 0.93)}
RIFLE, DEAD = (0.08, 0.08, 0.08), (0.75, 0.15, 0.12)
CX, CZ = T.AXIS
CREWCFG = json.load(open(os.path.join(HERE, '..', '..', 'models', 'crew.json'), encoding='utf-8'))
P = rig.read_obj(turret_obj)
MANQ, J = load_crew(crew_obj, crew_json)
HULL = rig.read_obj(os.path.join(s3, 'res1.obj'))
sc = Scene(out)

# детали, за которыми не видно салона (как в этапе 3)
HIDE = ('half_', 'slope_', 'side_sheet', 'side_frame', 'coaming', 'lid_', 'optic', 'glass_optic', 'glass_frame', 'mast', 'antenna', 'rear_',
        'pivot_hinge', 'pivot_knuckle', 'bolt_', 'smoke', 'peri', 'glass_peri', 'handle_lid', 'handle_slope', 'handle_rear', 'handle_roof',
        'handle_gunner', 'strut_gas', 'strut_flat', 'strut_plate', 'strut_pin', 'strut_clevis', 'post', 'eye', 'roof', 'strip_', 'rail_',
        'wire_antenna', 'wire_mast', 'wire_optic', 'tube_', 'box_front', 'front_box', 'drum', 'hatch_stop')


def hull():
    for n, (v, f) in HULL.items():
        g = n.split('|')[1]
        if not g.startswith('zasleh'):
            sc.mesh('h_' + g, v, f, HULLCOL)


def ours(variant='stinger', el=0, lids=0, skip=(), only_static=False):
    for name, (v, f) in rig.posed(P, el=el, hg=T.OPEN_G * lids, hc=T.OPEN_C * lids, variant=variant).items():
        bone, part = name.split('|')
        if (skip and part.startswith(skip)) or (only_static and bone != 'otocvez'):
            continue
        sc.mesh(name, v, f, GLASS if 'glass' in part else OURS)


def man(pose, role, turn=0.0, aim=0.0, dy=None, color=None, rifle=True):
    """dy задан — прокси в люке этапа 2, поднятый на dy (листы сравнения); иначе принятый из turret.py."""
    if pose in ('in', 'in1', 'kia'):
        proxy = PROXY[role]
    else:
        proxy = PROXY_OUT[role] if dy is None else PROXY_OUT_STAGE2[role] + np.array((0.0, dy, 0.0))
    for kind, (v, f) in stand(MANQ, J, pose, proxy, turn, aim).items():
        if kind == 'rifle' and not rifle:
            continue
        sc.mesh('%s_%s_%s_%d' % (pose, role, kind, turn), v, f, RIFLE if kind == 'rifle' else (color or MAN[role]))


def top(name, size=(1000, 1000), scale=3.4, y=25):
    sc.shot(name, (CX, y, CZ), (CX, 0, CZ), size, ortho=scale)


S = 330
if 'seated' in todo:
    # разрезы по местам и спереди
    for role in ('gunner', 'commander'):
        x = PROXY[role][0]
        sc.clear()
        hull()
        ours(lids=0)
        man('in', role)
        sc.shot('in_cut_%s' % role, (x + 20, 1.95, CZ), (0, 1.95, CZ), (round(2.6 * S), round(2.6 * S)), ortho=2.6, clip=(20.0, 60))
    sc.clear()
    hull()
    ours(lids=0)
    man('in', 'gunner')
    man('in', 'commander')
    sc.shot('in_cut_front', (CX, 1.95, -0.78 + 20), (CX, 1.95, 0), (round(3.0 * S), round(2.6 * S)), ortho=3.0, clip=(20.0, 20.4))
    sc.clear()
    ours(skip=HIDE, only_static=True)
    man('in', 'gunner')
    man('in', 'commander')
    top('in_top', scale=2.3)
    sc.shot('in_q', (CX + 2.6, 4.0, CZ - 3.2), (CX, 1.65, CZ), (1100, 950), lens=62)
    sc.shot('in_qf', (CX - 2.5, 4.1, CZ + 3.2), (CX, 1.65, CZ), (1100, 950), lens=62)

# предлагаемые пределы поворота тела (влево +)
LIM = {'gunner': (-12, 110), 'commander': (-16, 32)}
if 'out' in todo:
    for role in ('gunner', 'commander'):
        for turn in (LIM[role][0], 0, LIM[role][1]):
            sc.clear()
            hull()
            ours(lids=1)
            man('aim', role, turn=turn)
            top('out_top_%s_%d' % (role, turn + 180))
    sc.clear()
    hull()
    ours(lids=1)
    man('aim', 'gunner')
    man('aim', 'commander')
    sc.shot('out_aim_qf', (CX + 3.3, 4.9, CZ + 3.9), (CX, 2.75, CZ), (1200, 900), lens=65)
    sc.shot('out_aim_qr', (CX - 3.1, 5.2, CZ - 3.9), (CX, 2.75, CZ), (1200, 900), lens=65)
    sc.clear()
    hull()
    ours(lids=1)
    man('idle', 'gunner')
    man('idle', 'commander')
    sc.shot('out_idle_qf', (CX + 3.3, 4.9, CZ + 3.9), (CX, 2.75, CZ), (1200, 900), lens=65)
    sc.shot('out_idle_qr', (CX - 3.1, 5.2, CZ - 3.9), (CX, 2.75, CZ), (1200, 900), lens=65)
    # за пределом: поворот, который дал бы конфиг LAV-25 (-100…100)
    for role, turn in (('gunner', -70), ('commander', 80)):
        sc.clear()
        hull()
        ours(lids=1)
        man('aim', role, turn=turn)
        sc.shot('out_over_%s' % role, (CX + (1.2 if role == 'gunner' else -1.2), 6.2, CZ + 2.6), (CX, 2.8, CZ), (1100, 900), lens=60)

if 'raise' in todo:
    # винтовка в покое у командира: проходит ли сквозь край крыши (пусковые скрыты, чтобы было видно)
    for tag, dy in (('now', 0.0), ('up', 0.08)):
        sc.clear()
        hull()
        ours(lids=1, skip=('st_', 'side_', 'bolt_st_', 'bolt_side_'))
        man('idle', 'commander', dy=dy)
        sc.shot('raise_rifle_%s' % tag, (0.75, 3.55, 0.55), (-0.45, 2.70, -0.55), (900, 700), lens=65)
    # нога наводчика под нависающей половиной по левому борту: башня 0, тело повёрнуто на 48°
    for tag, dy in (('now', 0.0), ('up8', 0.08), ('up18', 0.18)):
        sc.clear()
        hull()
        ours(lids=1)
        man('idle', 'gunner', turn=48, dy=dy, rifle=False)
        sc.shot('raise_leg_%s' % tag, (3.2, 2.25, 0.25), (0.98, 2.00, -0.62), (900, 700), lens=105)
        sc.clear()
        hull()
        ours(lids=1)
        man('idle', 'gunner', turn=48, dy=dy)
        sc.shot('raise_body_%s' % tag, (3.5, 4.3, 3.2), (0.65, 2.75, -0.70), (900, 700), lens=75)

if 'death' in todo:
    sc.clear()
    hull()
    ours(lids=0)
    man('kia', 'gunner', color=DEAD)
    man('kia', 'commander', color=DEAD)
    sc.shot('kia_qf', (CX + 3.3, 4.4, CZ + 3.9), (CX, 2.55, CZ), (1200, 900), lens=65)
    sc.shot('kia_side', (20, 2.45, CZ), (0, 2.45, CZ), (round(3.0 * S), round(2.4 * S)), ortho=3.0)
    sc.clear()
    hull()
    ours(lids=0)
    man('in1', 'gunner', color=DEAD)
    man('in1', 'commander', color=DEAD)
    sc.shot('in1_qf', (CX + 3.3, 4.4, CZ + 3.9), (CX, 2.55, CZ), (1200, 900), lens=65)


def sight(name, eye, az, el, tan_v, gun_el, variant='stinger', size=(960, 540)):
    """вид из точки камеры: поле по вертикали ±atan(tan_v) — так заданы fov прицелов."""
    sc.clear()
    hull()
    ours(variant, el=gun_el)
    sc.mesh('ground', np.array([(-60, 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)], float), [[0, 3, 2, 1]], (0.30, 0.26, 0.20))
    for k, dist in enumerate((8, 16)):                                      # столбы вдали, чтобы читалась сторона
        for a in range(0, 360, 30):
            x, z = eye[0] + dist * math.sin(math.radians(a)), eye[2] + dist * math.cos(math.radians(a))
            box = np.array([(x + dx, y, z + dz) for y in (0, 1.8 + k) for dx, dz in ((-0.1, -0.1), (0.1, -0.1), (0.1, 0.1), (-0.1, 0.1))], float)
            sc.mesh('p%d_%d' % (k, a), box, [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], (0.45, 0.35, 0.25))
    a, e = math.radians(az), math.radians(el)
    d = (math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    sc.shot(name, eye, tuple(p + q for p, q in zip(eye, d)), size, lens=18.0 / (tan_v * size[0] / size[1]), clip=(0.03, 300))


if 'sights' in todo:
    sc.scene.display.shading.show_backface_culling = True
    glass = CREWCFG['cameras']['gunner_at_glass']
    ahead = CREWCFG['cameras']['gunner']
    for tag, eye in (('glass', glass), ('ahead', ahead)):
        for el in (-8, 5):
            sight('sight_g_%s_wide_%d' % (tag, el + 8), eye, 0, el, 0.25, el)
        sight('sight_g_%s_low' % tag, eye, 0, 0, 0.2, 0)
    cmd = CREWCFG['cameras']['commander']
    for k, az in enumerate((0, 90, 180, 270)):
        sight('sight_c_%d' % k, cmd, az, -8, 0.234, 0)
    sight('sight_c_up', cmd, 32, 0, 0.234, 65)
    sight('sight_c_down', cmd, 320, -10, 0.234, 65)
print('renders done')
