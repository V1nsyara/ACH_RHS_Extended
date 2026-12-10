# Этап 2: серые рендеры своей башни рядом с образцом, движение, экипаж, оси.
# blender -b --factory-startup -P stage2_render.py -- <turret.obj> <hull res1.obj> <crew.obj> <папка ba obj> <выход> [наборы]
# Наборы: compare motion crew bones (по умолчанию все). Листы собирает ../tools/stage2_sheets.py.
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import rig, turret as T
import ref_ba as ref

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, hull_obj, crew_obj, ba, out = args[:5]
todo = args[5:] or ['compare', 'motion', 'crew', 'bones']
os.makedirs(out, exist_ok=True)

P = rig.read_obj(turret_obj)
HULL = rig.read_obj(hull_obj)
CREW = rig.read_obj(crew_obj)
HULLCOL, OURS, REF, MAN, MAN2 = (0.40, 0.43, 0.41), (0.62, 0.64, 0.62), (0.62, 0.64, 0.62), (0.85, 0.55, 0.20), (0.25, 0.55, 0.80)
CX, CZ, CY = 0.126, -0.758, 2.55

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.show_object_outline = True
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
LIVE = []


def clear():
    for o in LIVE:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    LIVE.clear()


def mesh(name, v, faces, color, smooth=True):
    used = sorted({i for f in faces for i in f})
    m = {i: k for k, i in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[m[i] for i in f] for f in faces])
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(40))
    o = bpy.data.objects.new(name, me)
    o.color = (*color, 1)
    scene.collection.objects.link(o)
    LIVE.append(o)
    return o


def hull(skip=()):
    for n, (v, f) in HULL.items():
        g = n.split('|')[1]
        if g.startswith('zasleh') or g in skip:
            continue
        mesh('h_' + g, v, f, HULLCOL)


def ours(variant='stinger', el=0, az=0, lids=0, color=None, skip=()):
    Q = rig.posed(P, el=el, az=az, hg=T.OPEN_G * lids, hc=T.OPEN_C * lids, variant=variant)
    for n, (v, f) in Q.items():
        if n.split('|')[1].startswith(skip) if skip else False:
            continue
        bone = n.split('|')[0]
        c = (color or {}).get(bone, OURS)
        if n.split('|')[1].startswith('glass_'):
            c = (0.18, 0.24, 0.28)
        mesh(n, v, f, c)


def sample(variant='stinger'):
    v, objs = ref.load(ba, 'turret_' + variant)
    for (m, b), f in objs.items():
        mesh('ref_%s_%s' % (m, b), v, f, REF)


def crew(pose, color=(MAN, MAN2), az=0):
    for role, c in zip(('gunner', 'commander'), color):
        v, f = CREW[pose + '|' + role]
        mesh(pose + role, rig.traverse(v, az) if az else v, f, c)


def shot(name, pos, target, size, ortho=None, lens=60, clip=None):
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    cam.data.clip_start, cam.data.clip_end = clip or (0.05, 200)
    fwd = (Vector(target) - Vector(pos)).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = Vector(pos)
    cam.matrix_world = m
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


# Blender: X влево, -Y вперёд, Z вверх
C = (CX, -CZ, CY)
S = 300                                            # пикселей на метр на ортовидах


def around(dx, dy, dz):
    return (C[0] + dx, C[1] + dy, C[2] + dz)


def views(tag):
    shot(tag + '_qf', around(4.6, -5.6, 2.9), (CX, -CZ, 2.50), (1200, 900), lens=70)
    shot(tag + '_qr', around(-4.4, 5.6, 3.2), (CX, -CZ, 2.50), (1200, 900), lens=70)
    shot(tag + '_qfr', around(-5.0, -5.2, 2.4), (CX, -CZ, 2.50), (1200, 900), lens=70)
    shot(tag + '_qrl', around(5.2, 5.0, 2.6), (CX, -CZ, 2.50), (1200, 900), lens=70)
    # ортовиды без перспективы: центр кадра z = CZ, y = 2.9 (бок и перед), x = CX
    shot(tag + '_left', (25, -CZ, 2.9), (0, -CZ, 2.9), (round(3.6 * S), round(2.4 * S)), ortho=3.6)
    shot(tag + '_front', (CX, -25, 2.9), (CX, 0, 2.9), (round(3.6 * S), round(2.4 * S)), ortho=3.6)
    shot(tag + '_top', (CX, -CZ, 25), (CX, -CZ, 2.5), (round(3.6 * S), round(3.2 * S)), ortho=3.6)


if 'compare' in todo:
    for variant in ('stinger', 'hydra'):
        for tag, fn in (('ref', sample), ('our', ours)):
            clear()
            hull()
            fn(variant)
            views('%s_%s' % (tag, variant))
    clear()
    ours('stinger')
    views('bare_our')
    clear()
    hull()
    ours('stinger')
    shot('whole_qf', (8.5, -10.5, 7.0), (0, 0.1, 1.9), (1500, 1000))
    shot('whole_qr', (-7.5, 10.5, 7.0), (0, 0.3, 1.9), (1500, 1000))
    clear()
    hull()
    ours('hydra')
    shot('whole_hy', (9.5, 6.0, 6.5), (0, 0.4, 1.9), (1500, 1000))

if 'motion' in todo:
    for variant, el in (('stinger', -8), ('stinger', 0), ('stinger', 35), ('stinger', 65), ('hydra', 65)):
        clear()
        hull()
        ours(variant, el=el)
        shot('el_%s_%d' % (variant, el + 8), (25, -CZ + 0.1, 2.8), (0, -CZ + 0.1, 2.8), (round(4.2 * S), round(2.8 * S)), ortho=4.2)
    # самые тесные положения: пусковые на +65 над кормовым навесным
    for az in (261, 300, 345):
        clear()
        hull()
        ours('stinger', el=65, az=az)
        shot('tight_%d' % az, (-3.9, 5.4, 6.2), (0.0, 1.6, 2.2), (1200, 900), lens=65)
    clear()
    hull()
    ours('stinger', el=65, az=40)
    shot('el65_q', around(4.6, -5.6, 2.9), (CX, -CZ, 2.65), (1200, 900), lens=65)
    clear()
    hull()
    ours('hydra', el=-8, az=330)
    shot('el_8_q', around(4.6, -5.6, 2.9), (CX, -CZ, 2.45), (1200, 900), lens=65)

if 'crew' in todo:
    for pose in ('idle', 'aim'):
        clear()
        hull()
        ours('stinger', lids=1)
        crew(pose)
        shot('crew_%s_qf' % pose, around(3.4, -4.4, 2.4), (CX, -CZ, 2.75), (1200, 900), lens=65)
        shot('crew_%s_qr' % pose, around(-3.2, 4.4, 2.8), (CX, -CZ, 2.75), (1200, 900), lens=65)
        shot('crew_%s_top' % pose, (CX, -CZ, 25), (CX, -CZ, 2.5), (900, 800), ortho=3.0)
        shot('crew_%s_front' % pose, (CX, -25, 2.85), (CX, 0, 2.85), (1080, 720), ortho=3.4)
    # продольные разрезы по местам: плоскость обрезки через середину сиденья (смотрим слева направо)
    for role, x in (('gunner', 0.64), ('commander', -0.43)):
        for pose, lids in (('in', 0), ('idle', 1)):
            clear()
            hull()
            ours('stinger', lids=lids)
            crew(pose)
            cx = x if pose == 'in' else T.PROXY_OUT[role][0]
            shot('cut_%s_%s' % (role, pose), (cx + 20, -CZ, 2.15), (0, -CZ, 2.15), (round(3.0 * S), round(2.9 * S)), ortho=3.0,
                 clip=(20.0, 60))
    # поперечный разрез через сиденья (вид спереди), корпус в разрезе
    for pose, lids in (('in', 0), ('idle', 1)):
        clear()
        hull()
        ours('stinger', lids=lids)
        crew(pose)
        z = -0.80
        shot('cut_front_%s' % pose, (CX, -z - 20, 2.15), (CX, 0, 2.15), (round(3.4 * S), round(2.9 * S)), ortho=3.4,
             clip=(20.0, 20.45))
    # салон без корпуса и половин: корзины, сиденья, пульты, экипаж
    clear()
    ours('stinger', skip=('half_', 'slope_', 'coaming', 'lid_', 'optic', 'glass_optic', 'mast', 'antenna', 'rear_shelf', 'pivot_hinge'))
    crew('in')
    shot('salon_q', around(2.9, 3.6, 2.2), (CX, -CZ, 1.75), (1200, 900), lens=60)
    shot('salon_qf', around(-2.6, -3.6, 2.4), (CX, -CZ, 1.70), (1200, 900), lens=60)
    shot('salon_top', (CX, -CZ, 25), (CX, -CZ, 2.0), (900, 800), ortho=2.5)

if 'bones' in todo:
    COL = {'otocvez': (0.55, 0.57, 0.55), 'otochlaven': (0.85, 0.62, 0.10), 'ad_barrels': (0.75, 0.20, 0.12),
           'ad_link': (0.20, 0.60, 0.25), 'ad_rod': (0.10, 0.80, 0.80), 'hatch_gunner': (0.20, 0.40, 0.85),
           'hatch_commander': (0.55, 0.25, 0.75)}
    clear()
    ours('stinger', color=COL)
    shot('bones_qf', around(4.6, -5.6, 2.9), (CX, -CZ, 2.50), (1200, 900), lens=70)
    shot('bones_qr', around(-4.4, 5.6, 3.2), (CX, -CZ, 2.50), (1200, 900), lens=70)
    clear()
    ours('hydra', el=40, lids=1, color=COL)
    shot('bones_el', around(5.4, -4.2, 2.6), (CX, -CZ, 2.60), (1200, 900), lens=65)
print('renders done')
