# Разрез LOD'а модели RHS с текстурами: что в нём салон, а что наружная обшивка.
# blender -b --factory-startup -P rhs_view.py -- <lod.obj> <папка png текстур> <выход>
import json, math, os, sys
import bpy, bmesh
from mathutils import Vector

obj, tex, out = sys.argv[sys.argv.index('--') + 1:][:3]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.wm.obj_import(filepath=obj)
objs = list(scene.collection.all_objects)
names = json.load(open(obj[:-4] + '.textures.json', encoding='utf-8'))
for m in bpy.data.materials:
    path = names.get(m.name.split('.')[0], '')
    png = os.path.join(tex, os.path.basename(path.replace('\\', '/'))[:-4] + '.png')
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if os.path.isfile(png):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(png, check_existing=True)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    elif path.startswith('#'):
        for f in m.node_tree.nodes:
            pass
        b.inputs['Alpha'].default_value = 0.1
    else:
        b.inputs['Base Color'].default_value = (0.5, 0.1, 0.5, 1)


def cut(keep):
    """Оставляет грани, центр которых проходит keep(x, y_вверх, z_вперёд); возвращает копии."""
    made = []
    for o in objs:
        me = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        dead = []
        for f in bm.faces:
            c = o.matrix_world @ f.calc_center_median()
            if not keep(c.x, c.z, -c.y):
                dead.append(f)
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
bg.inputs['Color'].default_value = (0.8, 0.8, 0.82, 1)
bg.inputs['Strength'].default_value = 1.0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'
for o in objs:
    o.hide_render = True


def shot(name, parts, pos, target, ortho, size):
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = ortho
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)
    for p in parts:
        bpy.data.objects.remove(p)


p = cut(lambda x, y, z: x < 0.2)                       # вид слева на правую половину
shot('cut_side', p, (20, 0, 1.6), (0, 0, 1.6), 7.6, (1500, 640))
p = cut(lambda x, y, z: y < 1.85)                      # вид сверху без крыши
shot('cut_top', p, (0, 0.001, 20), (0, 0, 0), 7.6, (700, 1500))
