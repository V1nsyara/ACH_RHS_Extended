# Этап 5: сравнение «пулемёт на месте» и «пулемёт вперёд на 14 см» с манекеном командира (серые рендеры).
# blender -b --factory-startup -P stage5_cmdr_render.py -- <turret.obj> <pivots.json> <M2.obj> <командир.obj> <выход> <сдвиг, м>
import json, math, os, sys
import bpy
from mathutils import Vector

turret_obj, pivots_json, m2_obj, man_obj, out, shift = sys.argv[sys.argv.index('--') + 1:][:6]
shift = float(shift)
os.makedirs(out, exist_ok=True)
P = json.load(open(pivots_json, encoding='utf-8'))
B = lambda p: Vector((p[0], -p[2], p[1]))


def read(path):
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            objs.setdefault(name, []).append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])
    return v, objs


def mat(name, color, rough=0.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    return m


for tag, d in (('now', 0.0), ('forward', shift)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    grey, mount, glass, man, red = (mat('grey', (0.22, 0.23, 0.22)), mat('mount', (0.45, 0.30, 0.06)),
                                    mat('glass', (0.01, 0.03, 0.06), 0.1), mat('man', (0.04, 0.22, 0.75)),
                                    mat('scope', (0.55, 0.04, 0.03)))

    def add(name, v, faces, material, offset=(0, 0, 0)):
        used = sorted({i for f in faces for i in f})
        remap = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(name)
        me.from_pydata([B([v[i][k] + offset[k] for k in range(3)]) for i in used], [], [[remap[i] for i in f] for f in faces if len(set(f)) == len(f)])
        me.materials.append(material)
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        return o

    v, objs = read(turret_obj)
    lid = []
    for n, f in objs.items():
        bone, part = n.split('|')
        if bone == 'hatch_commander':
            continue                                                  # крышка показывается открытой отдельно
        moved = bone in ('cmdr_turret', 'cmdr_gun')
        m = mount if moved else red if part.startswith('cmdr_scope') else glass if part.startswith('glass') else grey
        add(n, v, f, m, (0, 0, d if moved else 0))
    v2, o2 = read(m2_obj)
    off = P['m2_rhs']['offset']
    for n, f in o2.items():
        add(n, v2, f, mount, (off[0], off[1], off[2] + d))
    mv, mo = read(man_obj)
    for n, f in mo.items():
        add(n, mv, f, man, (0, 0, d))

    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.65, 0.70, 0.78, 1)
    bg.inputs['Strength'].default_value = 0.9
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.0
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'

    def shot(name, pos, target, size=(900, 700), ortho=None, lens=70, up_front=False, sunrot=(35, 0, 30)):
        sun.rotation_euler = tuple(math.radians(a) for a in sunrot)
        cam.location = B(pos)
        if up_front:                                                  # вид сверху, нос вверху
            cam.rotation_euler = (0, 0, math.radians(180))
        else:
            cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO' if ortho else 'PERSP'
        if ortho:
            cam.data.ortho_scale = ortho
        cam.data.lens = lens
        scene.render.resolution_x, scene.render.resolution_y = size
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, tag))
        bpy.ops.render.render(write_still=True)

    shot('top', (-0.70, 8, -0.80), None, ortho=1.7, up_front=True)
    shot('side', (-6, 2.45, -0.75), (-0.70, 2.45, -0.75), ortho=2.1)
    shot('quarter', (-2.9, 3.9, -2.6), (-0.70, 2.30, -0.80), lens=70, sunrot=(40, 0, 235))
