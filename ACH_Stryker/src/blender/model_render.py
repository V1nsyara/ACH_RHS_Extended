# Рендер собранной модели (LOD'ы MLOD, переведённые tools/mlod_obj.js) — проверка до Binarize.
# blender -b --factory-startup -P model_render.py -- <папка obj: res1.obj, vc.obj> <PNG мода> <PNG RHS> <выход>
import json, math, os, sys
import bpy, bmesh
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
objdir, ours, rhs, out = args[:4]
scheme = args[4] if len(args) > 4 else None      # только превью для редактора в этой схеме
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load(name):
    before = set(bpy.data.objects)
    path = os.path.join(objdir, name + '.obj')
    bpy.ops.wm.obj_import(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before]
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))
    for o in objs:
        for s in o.material_slots:
            t = tex.get(s.material.name.split('.')[0], '')
            s.material = material(t)
    return objs


MATS = {}


def material(t):
    if t in MATS:
        return MATS[t]
    m = bpy.data.materials.new(t[-40:] or 'none')
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.75
    if t.startswith('#') and 'color(' not in t:          # r2t и прочее: экраны
        b.inputs['Base Color'].default_value = (0.02, 0.05, 0.04, 1)
    elif t.startswith('#'):
        v = t[t.index('color(') + 6:].split(',')
        b.inputs['Base Color'].default_value = (float(v[0]), float(v[1]), float(v[2]), 1)
        b.inputs['Alpha'].default_value = float(v[3])
    else:
        base = os.path.basename(t.replace('\\', '/'))[:-4]
        if scheme:
            base = base.replace('_green_co', '_%s_co' % scheme)
        png = next((p for p in (os.path.join(ours, base + '.png'), os.path.join(rhs, base + '.png')) if os.path.isfile(p)), None)
        if png:
            n = nt.nodes.new('ShaderNodeTexImage')
            n.image = bpy.data.images.load(png, check_existing=True)
            nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
            if base.endswith('_ca'):
                nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
        else:
            b.inputs['Base Color'].default_value = (0.6, 0.1, 0.6, 1)
    MATS[t] = m
    return m


res = load('res1')
vc = load('vc')
hidden = lambda o: o.name.split('|')[1].startswith(('armor_slat', 'armor_trophy')) if '|' in o.name else False


def cut(objs, keep):
    made = []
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
        made.append(n)
    return made


world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.62, 0.66, 0.72, 1)
bg.inputs['Strength'].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3
scene.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.05))
floor = bpy.context.object
floor.data.materials.append(material('#(argb,8,8,3)color(0.22,0.2,0.17,1,CO)'))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 40
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'
extra = []


def shot(name, parts, pos, target, size, ortho=None, lens=65, sunrot=(45, 0, 35)):
    for o in res + vc + extra:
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


base = [o for o in res if not hidden(o)]
if scheme:                                          # картинка для редактора Eden
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 90
    shot('preview', base, (9.5, -10.5, 4.6), (0, 0, 1.45), (455, 256), lens=70)
    sys.exit(0)
shot('front', base, (8.5, -9.5, 4.8), (0, 0, 1.5), (1280, 820))
shot('rear', base, (-8.0, 9.0, 5.2), (0, 0, 1.5), (1280, 820), sunrot=(45, 0, 215))
shot('side', base, (20, 0, 1.8), (0, 0, 1.8), (1600, 760), ortho=9.6, sunrot=(55, 0, 70))
shot('driver_hatch', base, (2.6, -4.2, 3.9), (0.45, -1.7, 1.9), (900, 700), lens=85)
# салон изнутри, как видит наводчик (голова ~ (0,57; 1,76; 0,67) в координатах модели) — проверка «сквозного» корпуса
floor.hide_render = True
lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT'))
lamp.data.energy = 120
lamp.data.shadow_soft_size = 0.3
lamp.location = (0.3, 0.2, 1.75)
scene.collection.objects.link(lamp)
shot('inside_gunner_front', vc, (0.57, 0.67, 1.76), (0.45, -3.0, 1.35), (1100, 700), lens=16, sunrot=(50, 0, 30))
shot('inside_gunner_rear', vc, (0.57, 0.67, 1.76), (0.0, 3.5, 1.2), (1100, 700), lens=16, sunrot=(50, 0, 30))
shot('inside_gunner_up', vc, (0.57, 0.67, 1.76), (0.2, -0.6, 3.0), (1100, 700), lens=16, sunrot=(50, 0, 30))
bpy.data.objects.remove(lamp)
floor.hide_render = False
# салон: разрез сверху и со стороны левого борта
p = cut(vc, lambda x, y, z: y < 1.80)
extra.extend(p)
floor.hide_render = True
shot('vc_top', p, (0, 0.001, 20), (0, 0, 0), (700, 1500), ortho=7.6, sunrot=(15, 0, 25))
p2 = cut(vc, lambda x, y, z: x < 0.45)
extra.extend(p2)
shot('vc_left', p2, (20, 0, 1.6), (0, 0, 1.6), (1600, 720), ortho=7.6, sunrot=(55, 0, 80))
shot('gunner_seat', vc, (0.67, -0.15, 1.75), (0.55, -3.0, 1.35), (1100, 800), lens=18, sunrot=(5, 0, 0))
