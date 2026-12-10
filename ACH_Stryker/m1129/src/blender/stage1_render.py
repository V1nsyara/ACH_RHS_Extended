# Рендеры этапа 1: одни и те же ракурсы «до» (RHS) и «после» (корпус M1129).
# blender -b --factory-startup -P stage1_render.py -- <папка obj: res1.obj, vc.obj> <PNG RHS> <выход> <префикс>
# Задние стороны граней прозрачны, как в Arma, поэтому дыры видны. Основа — ACH_Stryker/src/blender/stage1_render.py.
import json, math, os, sys
import bpy
from mathutils import Vector

objdir, tex_dir, out, prefix = sys.argv[sys.argv.index('--') + 1:][:4]
only = sys.argv[sys.argv.index('--') + 5:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
MATS = {}


def material(t):
    if t in MATS:
        return MATS[t]
    m = bpy.data.materials.new(t[-40:] or 'none')
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out_node = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value = 0.8
    if t.startswith('#') and 'color(' in t:
        v = t[t.index('color(') + 6:].split(',')
        b.inputs['Base Color'].default_value = (float(v[0]), float(v[1]), float(v[2]), 1)
        b.inputs['Alpha'].default_value = float(v[3])
    elif t.startswith('#') or not t:
        b.inputs['Base Color'].default_value = (0.03, 0.04, 0.035, 1)
    else:
        base = os.path.basename(t.replace('\\', '/'))[:-4]
        png = os.path.join(tex_dir, base + '.png')
        if os.path.isfile(png):
            n = nt.nodes.new('ShaderNodeTexImage')
            n.image = bpy.data.images.load(png, check_existing=True)
            nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
            if base.endswith('_ca'):
                nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
        else:                                       # наклейки, канистры и прочее без PNG
            b.inputs['Base Color'].default_value = (0.1, 0.11, 0.08, 1)
            if base.endswith('_ca'):
                b.inputs['Alpha'].default_value = 0.0
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    nt.links.new(b.outputs['BSDF'], mix.inputs[1])
    nt.links.new(clear.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out_node.inputs['Surface'])
    MATS[t] = m
    return m


def load(name):
    before = set(bpy.data.objects)
    path = os.path.join(objdir, name + '.obj')
    bpy.ops.wm.obj_import(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before]
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))
    for o in objs:
        for s in o.material_slots:
            s.material = material(tex.get(s.material.name.split('.')[0], ''))
    return [o for o in objs if 'muzzleflash' not in o.name]


res, vc = load('res1'), load('vc')
for o in bpy.data.objects:
    if 'muzzleflash' in o.name:
        o.hide_render = True

world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.2
scene.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.01))
floor = bpy.context.object
fm = bpy.data.materials.new('floor')
fm.use_nodes = True
next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.22, 0.2, 0.17, 1)
floor.data.materials.append(fm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 32
scene.view_settings.view_transform = 'Standard'


def B(x, y, zf):
    """точка замеров (x влево, y вверх, zf вперёд) -> Blender."""
    return (x, -zf, y)


def shot(name, parts, pos, target, size=(1200, 760), ortho=None, lens=60, sunrot=(45, 0, 35),
         sky=(0.62, 0.66, 0.72), ground=True, lamp=None, up=None, clip=None):
    if only and name not in only:
        return
    for o in res + vc:
        o.hide_render = o not in parts
    floor.hide_render = not ground
    bg.inputs['Color'].default_value = (*sky, 1)
    bg.inputs['Strength'].default_value = 0.9
    sun.rotation_euler = tuple(math.radians(a) for a in sunrot)
    lamps = []
    for p in lamp or []:
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT'))
        l.data.energy, l.data.shadow_soft_size = 60, 0.3
        l.location = p
        scene.collection.objects.link(l)
        lamps.append(l)
    cam.location = pos
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', up or 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens
    cam.data.clip_start = clip or 0.02
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, '%s_%s.png' % (prefix, name))
    bpy.ops.render.render(write_still=True)
    for l in lamps:
        bpy.data.objects.remove(l)


shot('front', res, B(8.6, 5.6, 8.6), B(0, 1.45, -0.4), lens=65)
shot('rear', res, B(-7.2, 6.4, -9.0), B(0, 1.45, -0.7), lens=65, sunrot=(45, 0, 215))
shot('top', res, B(0, 20, -0.1), B(0, 0, -0.1001), (760, 1600), ortho=7.8, sunrot=(25, 0, 40))
shot('pit', res, B(-1.7, 4.7, -4.3), B(0.05, 1.45, -1.9), lens=40, sunrot=(30, 0, 160))
shot('pit_left', res, B(2.6, 4.4, -1.0), B(-0.2, 1.3, -2.2), lens=45, sunrot=(30, 0, 300))
shot('rim', res, B(-2.0, 3.2, -0.2), B(-0.6, 2.05, -1.35), lens=60, sunrot=(40, 0, 220))
shot('ringfront', res, B(-1.5, 3.4, 1.2), B(-0.45, 2.1, -0.2), lens=60, sunrot=(40, 0, 330), sky=(1.0, 0.0, 0.85))
# салон: пурпурное небо — любая щель наружу сразу видна (кроме самого проёма)
HOLE = (1.0, 0.0, 0.85)
lamps = [B(0.0, 1.55, -0.6), B(0.0, 1.75, -2.2)]
shot('inside_rear', vc, B(0.25, 1.55, -0.45), B(-0.1, 1.3, -3.3), (1100, 700), lens=14, sky=HOLE, ground=False, lamp=lamps)
shot('inside_front', vc, B(-0.15, 1.6, -2.95), B(0.1, 1.4, 0.3), (1100, 700), lens=14, sky=HOLE, ground=False, lamp=lamps)
shot('inside_side', vc, B(0.7, 1.65, -2.9), B(-1.0, 1.15, -1.5), (1100, 700), lens=13, sky=HOLE, ground=False, lamp=lamps)
# передние скамьи крупно: правая и левая, из кормы вперёд
shot('bench_l', vc, B(-0.45, 1.85, -2.45), B(0.62, 1.05, -0.95), (1100, 760), lens=24, sky=HOLE, ground=False, lamp=lamps + [B(0.0, 1.8, -1.4)])
shot('bench_r', vc, B(0.45, 1.85, -2.45), B(-0.62, 1.05, -1.0), (1100, 760), lens=24, sky=HOLE, ground=False, lamp=lamps + [B(0.0, 1.8, -1.4)])
