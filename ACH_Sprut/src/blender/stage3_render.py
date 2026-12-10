# Этап 3: серые рендеры «образец / этап 2 / этап 3» одной камерой.
# blender -b --factory-startup -P stage3_render.py -- <donor.obj> <new этапа 2.obj> <new этапа 3.obj> <tubes.obj> <gun.obj> <src/source> <выход>
# Пишет <вид>_<набор>.png; наборы: old, old_arm, ours, ours_arm, ref, ref_arm. Образец только читается.
import os, sys
import bpy
from mathutils import Vector

donor_obj, old_obj, new_obj, tubes_obj, gun_obj, src, out = sys.argv[sys.argv.index('--') + 1:][:7]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SHIFT = (0.0, -0.04, 0.32)
GREY, NEW, ARM, GUN = (0.62, 0.64, 0.66, 1), (0.42, 0.62, 0.82, 1), (0.86, 0.50, 0.18, 1), (0.16, 0.17, 0.19, 1)
GLASS, BRASS = (0.08, 0.20, 0.28, 1), (0.72, 0.58, 0.24, 1)


def B(p):
    return Vector((p[0], -p[2], p[1]))


def load(path, keep, shift=(0, 0, 0)):
    """OBJ -> {объект: (вершины, грани)}."""
    verts, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        t = line.split()
        if not t:
            continue
        if t[0] == 'v':
            verts.append(tuple(float(x) + s for x, s in zip(t[1:4], shift)))
        elif t[0] == 'o':
            name = t[1]
        elif t[0] == 'f' and keep(name):
            objs.setdefault(name, []).append([int(c.split('/')[0]) - 1 for c in t[1:]])
    res = {}
    for n, faces in objs.items():
        ids = sorted({i for f in faces for i in f})
        back = {i: k for k, i in enumerate(ids)}
        res[n] = ([verts[i] for i in ids], [[back[i] for i in f] for f in faces])
    return res


def make(name, data, colour):
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(v) for v in data[0]], [], data[1])
    me.set_sharp_from_angle(angle=0.70)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    o.color = colour
    scene.collection.objects.link(o)
    return o


SETS = {k: [] for k in ('old', 'old_arm', 'ours', 'ours_arm', 'ref', 'ref_arm')}


def put(o, tags, armour=False):
    for t in tags:
        SETS[t + '_arm'].append(o)
        if not armour:
            SETS[t].append(o)


for n, d in load(donor_obj, lambda n: n != 'dn|antena2').items():      # правый штырь донора заменён толстой антенной
    put(make(n, d, GREY), ('old', 'ours'))
for path, tags in ((old_obj, ('old',)), (new_obj, ('ours',)), (tubes_obj, ('old', 'ours')), (gun_obj, ('ours',))):
    for n, d in load(path, lambda n: True).items():
        armour = n.startswith('ach_armor')
        name = n.split('|')[-1]
        colour = GLASS if name.startswith('glass_') else GUN if name == 'rhs_pkt' else BRASS if name.startswith('rhs_belt') else ARM if armour else NEW
        put(make('%s_%s' % (n, tags[0]), d, colour), tags, armour)


def mesh(n):
    p = n.split('|')
    return (p[1], p[2]) if len(p) > 2 else ('', '')


for name, meshes in (('hull', ('Chassis', 'SprutSDM', 'ArmoredHull', 'RU_TanktrakLSDM', 'RU_TanktrakRSDM')),
                     ('turret_sdm', ('Turret_SDM', 'BaseArmor', 'ArmoredSDM'))):
    path = os.path.join(src, 'obj', name + '.obj')
    for n, d in load(path, lambda n: mesh(n)[0] == '01' and mesh(n)[1] in meshes, SHIFT).items():
        armour = mesh(n)[1].startswith('Armored')
        put(make('ref|' + n, d, ARM if armour else GREY), ('ref',), armour)

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_start = 0.02
everything = [o for v in SETS.values() for o in v]

# вид: (положение, цель, объектив или ('ortho', размер), ширина, высота, наборы)
PAIR, PLAIN, ALL3 = ('ref_arm', 'ours_arm'), ('ref', 'ours'), ('ref_arm', 'old_arm', 'ours_arm')
VIEWS = {
    'fl': ((9.6, 4.8, 10.4), (0, 1.3, 0.3), 62, 900, 560, PAIR),
    'rr': ((-8.8, 5.4, -10.2), (0, 1.35, -0.2), 62, 900, 560, PAIR),
    'tfl': ((4.4, 4.3, 5.0), (0.15, 2.25, 0.1), 62, 900, 620, PAIR),
    'tfr': ((-4.6, 4.2, 4.6), (-0.15, 2.2, 0.1), 62, 900, 620, PAIR),
    'trr': ((-3.9, 4.6, -4.8), (-0.2, 2.35, -0.7), 62, 900, 620, PLAIN),
    'trl': ((3.9, 4.6, -4.8), (0.2, 2.35, -0.7), 62, 900, 620, PLAIN),
    'mod_l': ((2.6, 3.45, -0.35), (0.50, 2.74, -1.05), 85, 620, 520, ('ref', 'old', 'ours')),
    'mod_r': ((-1.45, 3.62, 0.35), (0.38, 2.80, -1.05), 85, 620, 520, ('ref', 'old', 'ours')),
    'mod_back': ((1.35, 3.45, -3.2), (0.45, 2.74, -1.15), 85, 620, 520, ('ref', 'old', 'ours')),
    'pano': ((-2.6, 3.55, 1.1), (-0.97, 2.56, -1.0), 85, 620, 640, ('ref', 'old', 'ours')),
    'pano_back': ((-2.7, 3.4, -3.0), (-0.98, 2.50, -1.05), 85, 620, 640, ('ref', 'old', 'ours')),
    'mask': ((-1.3, 3.05, 3.3), (0.0, 2.17, 1.68), 85, 620, 460, ('ref', 'old', 'ours')),
    'muz': ((1.25, 2.55, 5.35), (0.0, 2.05, 6.22), 90, 620, 460, ('ref', 'old', 'ours')),
    'mortar': ((2.9, 3.0, 2.5), (0.98, 2.0, 1.02), 85, 620, 520, ('ref', 'old', 'ours')),
    'side_arm': ((4.6, 3.0, 1.7), (1.80, 1.35, 0.35), 85, 620, 520, ALL3),
    'side_top': ((3.5, 4.4, -3.4), (1.72, 1.40, -1.75), 75, 620, 520, ALL3),
    'rear_side': ((4.2, 2.2, -4.8), (1.7, 1.1, -2.6), 75, 620, 520, ALL3),
    'front_side': ((3.6, 2.4, 6.3), (1.6, 1.15, 3.35), 75, 620, 520, ALL3),
    'nose': ((1.9, 1.35, 6.6), (0.65, 1.05, 3.75), 75, 620, 520, ALL3),
    'glacis': ((0.8, 5.0, 6.0), (0.5, 1.5, 3.0), 62, 620, 520, ALL3),
    'cheek': ((3.9, 3.3, 2.3), (1.1, 2.08, 0.45), 85, 620, 520, ALL3),
    'cheek_r': ((-3.2, 3.2, 3.5), (-0.85, 2.08, 0.80), 85, 620, 520, ALL3),
    'turret_side': ((4.6, 2.9, -1.6), (1.25, 2.08, 0.1), 85, 620, 520, ALL3),
    'under_slats': ((3.4, 2.25, -0.2), (1.80, 1.35, -0.55), 60, 620, 520, ALL3),
}
only = os.environ.get('VIEWS')
for view, (pos, target, lens, w, h, tags) in VIEWS.items():
    if only and view not in only.split(','):
        continue
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
    if isinstance(lens, tuple):
        cam.data.type, cam.data.ortho_scale = 'ORTHO', lens[1]
    else:
        cam.data.type, cam.data.lens = 'PERSP', lens
    scene.render.resolution_x, scene.render.resolution_y = w, h
    for tag in tags:
        keep = set(SETS[tag])
        for o in everything:
            o.hide_render = o not in keep
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (view, tag))
        bpy.ops.render.render(write_still=True)
print('готово')
