# Этап 2: серые рендеры «наша модель / образец» одной камерой.
# blender -b --factory-startup -P stage2_render.py -- <donor.obj> <new.obj> <tubes.obj> <src/source> <выход>
# Пишет <вид>_<набор>.png; наборы: ours, ours_arm, ref, ref_arm. Образец только читается.
import os, sys
import bpy
from mathutils import Vector

donor_obj, new_obj, tubes_obj, src, out = sys.argv[sys.argv.index('--') + 1:][:5]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SHIFT = (0.0, -0.04, 0.32)
GREY, NEW, ARM = (0.62, 0.64, 0.66, 1), (0.42, 0.62, 0.82, 1), (0.86, 0.50, 0.18, 1)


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


SETS = {'ours': [], 'ours_arm': [], 'ref': [], 'ref_arm': []}
for n, d in load(donor_obj, lambda n: n != 'dn|antena2').items():      # правый штырь донора заменён толстой антенной
    o = make(n, d, GREY)
    SETS['ours'].append(o)
    SETS['ours_arm'].append(o)
for path in (new_obj, tubes_obj):
    for n, d in load(path, lambda n: True).items():
        armour = n.startswith('ach_armor')
        o = make(n, d, ARM if armour else NEW)
        SETS['ours_arm'].append(o)
        if not armour:
            SETS['ours'].append(o)


def mesh(n):
    p = n.split('|')
    return (p[1], p[2]) if len(p) > 2 else ('', '')


for name, meshes in (('hull', ('Chassis', 'SprutSDM', 'ArmoredHull', 'RU_TanktrakLSDM', 'RU_TanktrakRSDM')),
                     ('turret_sdm', ('Turret_SDM', 'BaseArmor', 'ArmoredSDM'))):
    path = os.path.join(src, 'obj', name + '.obj')
    for n, d in load(path, lambda n: mesh(n)[0] == '01' and mesh(n)[1] in meshes, SHIFT).items():
        armour = mesh(n)[1].startswith('Armored')
        o = make('ref|' + n, d, ARM if armour else GREY)
        SETS['ref_arm'].append(o)
        if not armour:
            SETS['ref'].append(o)

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
scene.collection.objects.link(cam)
scene.camera = cam
everything = [o for v in SETS.values() for o in v]

# вид: (положение, цель, объектив или ('ortho', размер), ширина, высота)
VIEWS = {
    'fl': ((9.6, 4.8, 10.4), (0, 1.3, 0.3), 62, 900, 560),
    'rr': ((-8.8, 5.4, -10.2), (0, 1.35, -0.2), 62, 900, 560),
    'side': ((20, 1.9, 1.5), (0, 1.9, 1.5), ('ortho', 10.8), 1200, 480),
    'top': ((0, 20, 0.25), (0, 0, 0.25), ('ortho', 8.6), 560, 900),
    'front': ((0, 1.9, 20), (0, 1.9, 0), ('ortho', 4.8), 760, 560),
    'rear': ((0, 1.9, -20), (0, 1.9, 0), ('ortho', 4.8), 760, 560),
    'tfl': ((4.4, 4.3, 5.0), (0.15, 2.25, 0.1), 62, 900, 620),
    'tfr': ((-4.6, 4.2, 4.6), (-0.15, 2.2, 0.1), 62, 900, 620),
    'trr': ((-3.9, 4.6, -4.8), (-0.2, 2.35, -0.7), 62, 900, 620),
    'trl': ((3.9, 4.6, -4.8), (0.2, 2.35, -0.7), 62, 900, 620),
    'muz': ((1.3, 2.7, 7.5), (0.0, 2.05, 6.0), 90, 600, 420),
    'nose': ((4.2, 2.6, 6.6), (0.9, 1.1, 3.2), 70, 900, 560),
}
for view, (pos, target, lens, w, h) in VIEWS.items():
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
    if isinstance(lens, tuple):
        cam.data.type, cam.data.ortho_scale = 'ORTHO', lens[1]
    else:
        cam.data.type, cam.data.lens = 'PERSP', lens
    scene.render.resolution_x, scene.render.resolution_y = w, h
    for tag, objs in SETS.items():
        keep = set(objs)
        for o in everything:
            o.hide_render = o not in keep
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (view, tag))
        bpy.ops.render.render(write_still=True)
print('готово')
