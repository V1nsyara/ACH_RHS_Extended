# Этап 3: рендеры своей башни с деталями (рядом с образцом), корпус до и после, движение, пуски, экипаж.
# blender -b --factory-startup -P stage3_render.py -- <turret.obj> <папка s1 (корпус этапа 1)> <папка s3 (корпус этапа 3)> <crew.obj> <папка ba> <выход> [наборы]
# Наборы: close ortho hull whole motion fire crew (по умолчанию все). Листы собирает ../tools/stage3_sheets.py.
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import rig, turret as T
import ref_ba as ref
import stage3_views as V
from scene import Scene

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, s1, s3, crew_obj, ba, out = args[:6]
todo = args[6:] or ['close', 'ortho', 'hull', 'whole', 'motion', 'fire', 'crew']

HULLCOL, OURS, REF = (0.40, 0.43, 0.41), (0.62, 0.64, 0.62), (0.62, 0.64, 0.62)
GLASS, MAN, MAN2 = (0.16, 0.23, 0.28), (0.85, 0.55, 0.20), (0.25, 0.55, 0.80)
CX, CZ = V.CX, V.CZ


def read_normals(path):
    """{объект: (вершины, грани, нормали по углам)} — чтобы фаски затенялись как в модели."""
    v, vn, objs, name = [], [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('vn '):
            vn.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            objs.setdefault(name, []).append([tuple(int(x) - 1 for x in (c.split('/')[0], c.split('/')[-1])) for c in line.split()[1:]])
    v, vn = np.array(v), np.array(vn)
    result = {}
    for n, faces in objs.items():
        used = sorted({i for f in faces for i, _ in f})
        m = {i: k for k, i in enumerate(used)}
        result[n] = (v[used], [[m[i] for i, _ in f] for f in faces], [vn[j] for f in faces for _, j in f])
    return result


P = read_normals(turret_obj)
CREW = rig.read_obj(crew_obj)
HULL3, HULL1 = rig.read_obj(os.path.join(s3, 'res1.obj')), rig.read_obj(os.path.join(s1, 'res1.obj'))
sc = Scene(out)


def hull(h=HULL3, skip=()):
    for n, (v, f) in h.items():
        g = n.split('|')[1]
        if g.startswith('zasleh') or g in skip:
            continue
        sc.mesh('h_' + g, v, f, HULLCOL)


def ours(variant='stinger', el=0, az=0, lids=0, color=None, skip=(), hidden=()):
    for name, (v, f, normals) in P.items():
        bone, part = name.split('|')
        if not rig.in_variant(name, variant) or bone in hidden or (skip and part.startswith(skip)):
            continue

        def place(p):
            q = rig.pose_bone(p, bone, el, T.OPEN_G * lids, T.OPEN_C * lids)
            return rig.traverse(q, az) if az else q
        q = place(v)
        corner = [i for face in f for i in face]
        base = v[corner]
        turned = place(base + np.array(normals)) - place(base)
        c = (color or {}).get(bone, OURS)
        if 'glass' in part:
            c = GLASS
        o = sc.mesh(name, q, f, c, smooth=False)
        me = o.data
        me.shade_smooth()
        me.normals_split_custom_set([(float(n[0]), float(-n[2]), float(n[1])) for n in turned])


def sample(variant='stinger', shift=True):
    v, objs = ref.load(ba, 'turret_' + variant)
    for (m, b), f in objs.items():
        if m.startswith('lod'):
            continue
        launcher = b in ('Stinger', 'M261') or m == '8Stinger'
        sc.mesh('ref_%s_%s' % (m, b), v + np.array((0.0, 0.0, T.FWD if (launcher and shift) else 0.0)), f, REF)


def crew(pose, az=0):
    for role, c in (('gunner', MAN), ('commander', MAN2)):
        v, f = CREW[pose + '|' + role]
        sc.mesh(pose + role, rig.traverse(v, az) if az else v, f, c)


def around(dx, dy, dz, y=2.55):
    return (CX + dx, y + dy, CZ + dz), (CX, y, CZ)


def shot(name, offset, size=(1200, 900), lens=65, y=2.55):
    pos, target = around(*offset, y=y)
    sc.shot(name, pos, target, size, lens=lens)


if 'close' in todo:
    sc.clear()
    ours('stinger')
    V.render(sc, 'our', ortho=False)
    sc.clear()
    ours('hydra')
    V.render(sc, 'ourhy', ortho=False)
    sc.clear()
    sample('stinger')
    V.render(sc, 'ref', ortho=False)
    sc.clear()
    sample('hydra')
    V.render(sc, 'refhy', ortho=False)

if 'ortho' in todo:
    for variant, tag in (('stinger', 'our'), ('hydra', 'ourhy')):
        sc.clear()
        ours(variant)
        V.render(sc, tag, close=False)

if 'hull' in todo:
    # корпус до (этап 1) и после (этап 3), без башни: вырез сверху и левый борт
    for tag, h in (('before', HULL1), ('after', HULL3)):
        sc.clear()
        hull(h)
        sc.scene.display.shading.show_backface_culling = True             # как в игре
        sc.shot('hull_%s_top' % tag, (CX, 30, CZ), (CX, 0, CZ), (900, 900), ortho=2.6)
        sc.shot('hull_%s_q' % tag, (CX + 2.0, 4.2, CZ + 2.0), (CX, 1.55, CZ - 0.05), (1100, 850), lens=55)
        sc.shot('hull_%s_left' % tag, (CX + 3.1, 2.75, CZ + 1.15), (0.95, 1.93, CZ), (1100, 850), lens=75)
        # изнутри, как в игре: задние грани отсекаются, розовое — дыра
        sh, s = sc.scene.display.shading, sc.scene
        sh.show_backface_culling, s.render.film_transparent = True, False
        sh.show_object_outline = False
        w = bpy.data.worlds.new('w')
        w.color = (1.0, 0.0, 0.6)
        s.world = w
        sc.clear()
        inner = rig.read_obj(os.path.join(s1 if tag == 'before' else s3, 'vg.obj'))
        hull(inner)
        for k, (eye, look) in enumerate(((((0.64, 1.88, -0.70)), (0.1, -0.35, 1)), ((-0.42, 1.88, -0.80), (0.15, -0.35, -1)),
                                         ((0.64, 1.88, -0.75), (-1, -0.45, 0.1)), ((-0.42, 1.88, -0.75), (1, -0.45, -0.1)))):
            sc.shot('inner_%s_%d' % (tag, k), eye, tuple(a + b for a, b in zip(eye, look)), (800, 640), lens=14)
        sc.clear()
        sh.show_backface_culling, s.render.film_transparent = False, True
        sh.show_object_outline = True

if 'whole' in todo:
    for variant, name, pos, target in (('stinger', 'whole_qf', (8.5, 7.0, 10.5), (0, 1.9, -0.1)),
                                       ('stinger', 'whole_qr', (-7.5, 7.0, -10.5), (0, 1.9, -0.3)),
                                       ('hydra', 'whole_hy', (9.5, 6.5, -6.0), (0, 1.9, -0.4)),
                                       ('hydra', 'whole_hf', (-9.0, 5.0, 8.0), (0, 1.9, -0.1))):
        sc.clear()
        hull()
        ours(variant)
        sc.shot(name, pos, target, (1500, 1000), lens=60)
    for variant, tag in (('stinger', 'on'), ('hydra', 'onhy')):
        sc.clear()
        hull()
        ours(variant)
        shot(tag + '_qf', (4.6, 2.9, 5.6), lens=70, y=2.50)
        shot(tag + '_qfr', (-5.0, 2.4, 5.2), lens=70, y=2.50)
        shot(tag + '_qr', (-4.4, 3.2, -5.6), lens=70, y=2.50)
        shot(tag + '_qrl', (5.2, 2.6, -5.0), lens=70, y=2.50)

if 'motion' in todo:
    S = 300
    for variant, el in (('stinger', -8), ('stinger', 0), ('stinger', 35), ('stinger', 65), ('hydra', 65)):
        sc.clear()
        hull()
        ours(variant, el=el)
        sc.shot('el_%s_%d' % (variant, el + 8), (25, 2.8, CZ - 0.1), (0, 2.8, CZ - 0.1), (round(4.2 * S), round(2.9 * S)), ortho=4.2)
    for az in (261, 300, 345):
        sc.clear()
        hull()
        ours('stinger', el=65, az=az)
        sc.shot('tight_%d' % az, (-3.9, 6.2, -5.4), (0.0, 2.2, -1.6), (1200, 900), lens=65)
    sc.clear()
    hull()
    ours('stinger', el=65, az=40)
    shot('el65_q', (4.6, 2.9, 5.6), lens=65, y=2.65)
    sc.clear()
    hull()
    ours('hydra', el=-8, az=330)
    shot('el_8_q', (4.6, 2.9, 5.6), lens=65, y=2.45)
    sc.clear()
    hull()
    ours('stinger', az=180)
    sc.shot('left_collar', (CX - 3.0, 2.9, CZ + 1.0), (-0.6, 2.0, CZ), (1200, 900), lens=70)
    sc.clear()
    hull()
    ours('stinger', az=0)
    sc.shot('left_collar_0', (CX + 3.0, 2.8, CZ + 1.2), (0.95, 2.05, CZ), (1200, 900), lens=75)

if 'fire' in todo:
    fired = ('ad_stg1', 'ad_stg2', 'ad_stg5', 'ad_stg7')
    spent = tuple('ad_rkt%d' % i for i in (8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 2, 3))
    for variant, tag, hide in (('stinger', 'fire_full', ()), ('stinger', 'fire_some', fired), ('hydra', 'rkt_full', ()),
                               ('hydra', 'rkt_some', fired + spent)):
        sc.clear()
        ours(variant, hidden=hide)
        sc.shot(tag + '_f', (CX - 0.55, 3.35, 2.3), (CX - 0.4, 2.95, 0.1), (1100, 760), lens=62)
        sc.shot(tag + '_r', (CX - 1.1, 3.5, CZ - 3.3), (CX - 0.4, 2.95, CZ - 0.7), (1100, 760), lens=62)
    COL = {'otocvez': (0.55, 0.57, 0.55), 'otochlaven': (0.85, 0.62, 0.10), 'ad_barrels': (0.75, 0.20, 0.12),
           'ad_link': (0.20, 0.60, 0.25), 'ad_rod': (0.10, 0.80, 0.80), 'hatch_gunner': (0.20, 0.40, 0.85),
           'hatch_commander': (0.55, 0.25, 0.75), 'aerial_1': (0.95, 0.95, 0.95), 'aerial_2': (0.95, 0.95, 0.95), 'aerial_3': (0.95, 0.95, 0.95)}
    palette = [(0.90, 0.30, 0.45), (0.30, 0.85, 0.55), (0.35, 0.55, 0.95), (0.95, 0.85, 0.25)]
    for i in range(1, 9):
        COL['ad_stg%d' % i] = palette[i % 4]
    for i in range(1, 20):
        COL['ad_rkt%d' % i] = palette[i % 4]
    sc.clear()
    ours('stinger', color=COL)
    shot('bones_qf', (4.6, 2.9, 5.6), lens=70, y=2.50)
    sc.clear()
    ours('hydra', el=40, lids=1, color=COL)
    shot('bones_el', (5.4, 2.6, 4.2), lens=65, y=2.60)

if 'crew' in todo:
    for pose in ('idle', 'aim'):
        sc.clear()
        hull()
        ours('stinger', lids=1)
        crew(pose)
        shot('crew_%s_qf' % pose, (3.4, 2.4, 4.4), lens=65, y=2.75)
        shot('crew_%s_qr' % pose, (-3.2, 2.8, -4.4), lens=65, y=2.75)
        sc.shot('crew_%s_top' % pose, (CX, 30, CZ), (CX, 0, CZ), (900, 800), ortho=3.0)
        sc.shot('crew_%s_front' % pose, (CX, 2.85, 25), (CX, 2.85, 0), (1080, 720), ortho=3.4)
    S = 300
    for role, x in (('gunner', 0.64), ('commander', -0.43)):
        for pose, lids in (('in', 0), ('idle', 1)):
            sc.clear()
            hull()
            ours('stinger', lids=lids)
            crew(pose)
            cx = x if pose == 'in' else T.PROXY_OUT[role][0]
            sc.shot('cut_%s_%s' % (role, pose), (cx + 20, 2.15, CZ), (0, 2.15, CZ), (round(3.0 * S), round(2.9 * S)), ortho=3.0, clip=(20.0, 60))
    for pose, lids in (('in', 0), ('idle', 1)):
        sc.clear()
        hull()
        ours('stinger', lids=lids)
        crew(pose)
        z = -0.80
        sc.shot('cut_front_%s' % pose, (CX, 2.15, z + 20), (CX, 2.15, 0), (round(3.4 * S), round(2.9 * S)), ortho=3.4, clip=(20.0, 20.45))
    hide = ('half_', 'slope_', 'side_sheet', 'side_frame', 'coaming', 'lid_', 'optic', 'glass_optic', 'glass_frame', 'mast', 'antenna', 'rear_',
            'pivot_hinge', 'pivot_knuckle', 'bolt_', 'smoke', 'peri', 'glass_peri', 'handle_lid', 'handle_slope', 'handle_rear', 'handle_roof',
            'handle_gunner', 'strut_gas', 'strut_flat', 'strut_plate', 'strut_pin', 'strut_clevis', 'post', 'eye', 'roof', 'strip_', 'rail_',
            'wire_antenna', 'wire_mast', 'wire_optic', 'tube_', 'box_front', 'front_box', 'drum', 'hatch_stop')
    sc.clear()
    ours('stinger', skip=hide)
    crew('in')
    sc.shot('salon_q', (CX + 2.9, 3.95, CZ - 3.6), (CX, 1.75, CZ), (1200, 900), lens=60)
    sc.shot('salon_qf', (CX - 2.6, 4.1, CZ + 3.6), (CX, 1.70, CZ), (1200, 900), lens=60)
    sc.clear()
    ours('stinger', skip=hide)
    sc.shot('salon_bare', (CX + 2.9, 3.95, CZ - 3.6), (CX, 1.60, CZ), (1200, 900), lens=60)
    sc.shot('salon_bare_f', (CX - 2.4, 3.5, CZ + 3.2), (CX, 1.55, CZ), (1200, 900), lens=60)
    # глазами сидящих, как в игре: корпус (View Gunner) и башня, задние грани отсекаются, розовое — дыра
    sh, s = sc.scene.display.shading, sc.scene
    sh.show_backface_culling, s.render.film_transparent, sh.show_object_outline = True, False, False
    w = bpy.data.worlds.new('w')
    w.color = (1.0, 0.0, 0.6)
    s.world = w
    sc.clear()
    hull(rig.read_obj(os.path.join(s3, 'vg.obj')))
    ours('stinger')
    for who, eye in (('g', (0.64, 1.88, -0.70)), ('c', (-0.42, 1.88, -0.70))):
        for k, look in (('fwd', (0, -0.35, 1)), ('left', (1, -0.4, 0)), ('right', (-1, -0.4, 0)), ('back', (0, -0.35, -1))):
            sc.shot('eye_%s_%s' % (who, k), eye, tuple(a + b for a, b in zip(eye, look)), (800, 640), lens=15)
print('renders done')
