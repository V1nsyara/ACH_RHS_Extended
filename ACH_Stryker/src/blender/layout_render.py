# Рендеры компоновки MGS: корпус BA, подогнанный салон RHS и манекены экипажа.
# blender -b --factory-startup -P layout_render.py -- <src/source> <models/m1128/layout> <png текстур RHS> <выход>
import json, math, os, sys
import bpy, bmesh
from mathutils import Vector

src, lay, rhstex, out = sys.argv[sys.argv.index('--') + 1:][:4]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def mat(name, image=None, color=(0.5, 0.5, 0.5, 1), rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Base Color'].default_value = color
    if image and os.path.isfile(image):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(image, check_existing=True)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m


tx = lambda f: os.path.join(src, 'textures', f)
ba_mats = {'US_STRYKER_MGS': mat('hull', tx('US_STRYKER_MGS_2_BaseMap.png')),
           'Armor': mat('armor', tx('US_STRYKER_2_Armor_BaseMap.png')),
           'M2_upd': mat('m2', tx('Browning_M2_BaseMap.png')),
           'M240L': mat('m240', tx('m240l mmg_M240L_BaseMap.png')),
           'Glass': mat('glass', color=(0.03, 0.08, 0.08, 1), rough=0.1)}
ba = []
for o in load(os.path.join(src, 'obj', 'hull.obj')) + load(os.path.join(src, 'obj', 'turret_m2.obj')):
    _, lod, mesh = (o.name.split('|') + ['', ''])[:3]
    if lod != '01' or mesh.startswith('Armor'):
        bpy.data.objects.remove(o)
        continue
    for s in o.material_slots:
        n = s.material.name
        key = 'Glass' if 'Glass' in n else 'Armor' if 'Armor' in n else 'US_STRYKER_MGS' if 'STRYKER' in n else n.split('.')[0]
        s.material = ba_mats[key]
    ba.append(o)

paths = json.load(open(os.path.join(lay, 'interior.textures.json'), encoding='utf-8'))
interior = load(os.path.join(lay, 'interior.obj'))
made = {}
for o in interior:
    for s in o.material_slots:
        n = s.material.name.split('.')[0]
        if n not in made:
            p = os.path.join(rhstex, n + '.png')
            made[n] = mat('int_' + n, p, (0.12, 0.14, 0.13, 1))
        s.material = made[n]

COLORS = {'driver': (0.9, 0.35, 0.03, 1), 'commander': (0.05, 0.35, 0.9, 1), 'gunner': (0.1, 0.65, 0.15, 1)}
men = {}
for state in ('in', 'out'):
    men[state] = load(os.path.join(lay, 'men_%s.obj' % state))
    for o in men[state]:
        o.data.materials.clear()
        o.data.materials.append(mat(o.name, color=COLORS[o.name.split('.')[0]], rough=0.6))
        for p in o.data.polygons:
            p.material_index = 0
            p.use_smooth = True


def cut(objs, keep):
    """Копии объектов без граней, центр которых не проходит keep(x влево, y вверх, z вперёд)."""
    made_ = []
    for o in objs:
        me = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        dead = [f for f in bm.faces if not keep(*(lambda c: (c.x, c.z, -c.y))(o.matrix_world @ f.calc_center_median()))]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        bm.to_mesh(me)
        bm.free()
        n = bpy.data.objects.new(o.name + '_cut', me)
        n.matrix_world = o.matrix_world.copy()
        scene.collection.objects.link(n)
        made_.append(n)
    return made_


world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.62, 0.66, 0.72, 1)
bg.inputs['Strength'].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 2.5
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 40
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'
everything = ba + interior + men['in'] + men['out']


def shot(name, parts, pos, target, size, ortho=None, lens=65, sunrot=(45, 0, 35)):
    for o in everything:
        o.hide_render = o not in parts
    sun.rotation_euler = tuple(math.radians(a) for a in sunrot)
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


def section(name, ba_keep, int_keep, pos, target, size, ortho, **kw):
    parts = cut(ba, ba_keep) + cut(interior, int_keep)
    everything.extend(parts)
    shot(name, parts + men['in'], pos, target, size, ortho=ortho, **kw)
    for p in parts:
        everything.remove(p)
        bpy.data.objects.remove(p)


# разрез по левому борту: водитель и наводчик
section('cut_left', lambda x, y, z: x < 0.45, lambda x, y, z: x < 0.60,
        (20, 0, 1.6), (0, 0, 1.6), (1600, 720), 7.6, sunrot=(55, 0, 80))
# разрез по правому борту: командир
section('cut_right', lambda x, y, z: x > -0.45, lambda x, y, z: x > -0.60,
        (-20, 0, 1.6), (0, 0, 1.6), (1600, 720), 7.6, sunrot=(55, 0, -80))
# вид сверху без крыши и башни
section('cut_top', lambda x, y, z: y < 1.70, lambda x, y, z: y < 1.84,
        (0, 0.001, 20), (0, 0, 0), (700, 1500), 7.6, sunrot=(15, 0, 25))
# экипаж в люках
shot('out_front', ba + men['out'], (8.5, -9.5, 5.2), (0, 0, 1.8), (1280, 820))
shot('out_rear', ba + men['out'], (-7.5, 9.0, 5.4), (0, 0, 1.8), (1280, 820), sunrot=(45, 0, 215))
shot('out_side', ba + men['out'], (20, 0, 2.0), (0, 0, 2.0), (1600, 760), ortho=9.6, sunrot=(55, 0, 70))
shot('out_right', ba + men['out'], (-8.5, -9.0, 5.4), (0, 0, 1.8), (1280, 820), sunrot=(45, 0, -35))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'layout.blend'))
