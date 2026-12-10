# Этап 7: картинки интерфейса - превью редактора на три окраски и белый силуэт сбоку (picture). По образцу M1128.
# blender -b --factory-startup -P ui_render.py -- <tmp>/ui <выход>
# <tmp>/ui: res1.obj и res1.camo.json от src/tools/ui_export.js (res 1, створки раскрыты). Это рендер Blender, а не игра.
import json, math, os, sys
import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
B = lambda p: Vector((p[0], -p[2], p[1]))

v, vt, groups, mtl = [], [], {}, ''
for line in open(os.path.join(src, 'res1.obj'), encoding='utf-8'):
    k = line[:2]
    if k == 'v ':
        v.append([float(x) for x in line.split()[1:4]])
    elif k == 'vt':
        vt.append([float(x) for x in line.split()[1:3]])
    elif line.startswith('usemtl '):
        mtl = line[7:].strip()
    elif k == 'f ':
        groups.setdefault(mtl, []).append([[int(i) - 1 if i else -1 for i in s.split('/')] for s in line.split()[1:]])
CAMO = json.load(open(os.path.join(src, 'res1.camo.json'), encoding='utf-8'))
FLAT = {'wd': (0.05, 0.06, 0.035, 1), 'd': (0.25, 0.19, 0.12, 1), 'od': (0.09, 0.08, 0.05, 1)}


def setup(camo, flat=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for mtl, faces in groups.items():
        info = CAMO[camo].get(mtl, {'png': None, 'tex': ''})
        t, image = info['tex'], info['png']
        clip = t.endswith('_ca.paa')
        m = bpy.data.materials.new(mtl or 'none')
        m.use_nodes = True
        nt = m.node_tree
        outn = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Roughness'].default_value = 0.65
        b.inputs['Specular IOR Level'].default_value = 0.3
        if t.startswith('#'):
            b.inputs['Base Color'].default_value = (0.012, 0.022, 0.03, 1)
            b.inputs['Roughness'].default_value = 0.1
        elif image:
            n = nt.nodes.new('ShaderNodeTexImage')
            n.image = bpy.data.images.load(image, check_existing=True)
            nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
            if clip:
                nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
        elif clip:
            b.inputs['Alpha'].default_value = 0.0
        else:
            b.inputs['Base Color'].default_value = FLAT[camo]
        if flat:                                                  # силуэт: всё непрозрачное - белое свечение
            e = nt.nodes.new('ShaderNodeEmission')
            e.inputs['Color'].default_value = (1, 1, 1, 1)
            nt.links.new(e.outputs['Emission'], outn.inputs['Surface'])
        faces = [f for f in faces if len({c[0] for c in f}) == len(f)]
        used = sorted({c[0] for f in faces for c in f})
        remap = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(mtl)
        me.from_pydata([B(v[i]) for i in used], [], [[remap[c[0]] for c in f] for f in faces])
        loops = [c for f in faces for c in f]
        if len(loops) == len(me.loops):
            uv = me.uv_layers.new(name='UVMap')
            uv.data.foreach_set('uv', [x for c in loops for x in vt[c[1]]])
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(40))
        me.materials.append(m)
        scene.collection.objects.link(bpy.data.objects.new(mtl, me))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == 'OPTIX'
        scene.cycles.device = 'GPU'
    except Exception:
        pass
    scene.cycles.transparent_max_bounces = 32
    scene.view_settings.view_transform = 'Standard'
    return scene, cam


def look(cam, pos, target):
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()


# ---------- превью редактора: 3/4 сзади слева сверху - виден миномёт в раскрытом отсеке; небо и земля ----------
for camo in ('wd', 'd', 'od'):
    scene, cam = setup(camo)
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.42, 0.55, 0.75, 1)
    bg.inputs['Strength'].default_value = 0.9
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle = 3.6, math.radians(2)
    sun.rotation_euler = (math.radians(44), 0, math.radians(128))
    scene.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.01))
    ground = bpy.data.materials.new('ground')
    ground.use_nodes = True
    gb = next(n for n in ground.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    gb.inputs['Base Color'].default_value = {'wd': (0.09, 0.09, 0.05, 1), 'd': (0.30, 0.23, 0.13, 1), 'od': (0.16, 0.13, 0.08, 1)}[camo]
    gb.inputs['Roughness'].default_value = 0.95
    bpy.context.object.data.materials.append(ground)
    look(cam, (8.2, 5.9, -9.6), (0.0, 1.55, -0.35))
    cam.data.lens = 56
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 910, 512
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(out, 'preview_%s.png' % camo)
    bpy.ops.render.render(write_still=True)

# ---------- picture: белый силуэт слева, нос влево, прозрачный фон ----------
scene, cam = setup('wd', flat=True)
lo = [min(p[k] for p in v) for k in range(3)]
hi = [max(p[k] for p in v) for k in range(3)]
mid = [(lo[k] + hi[k]) / 2 for k in range(3)]
width = max(hi[2] - lo[2], (hi[1] - lo[1]) * 2) * 1.04
look(cam, (20.0, mid[1], mid[2]), (0.0, mid[1], mid[2]))
cam.data.type = 'ORTHO'
cam.data.ortho_scale = width
scene.render.film_transparent = True
scene.cycles.samples = 32
scene.render.resolution_x, scene.render.resolution_y = 1024, 512
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.filepath = os.path.join(out, 'picture.png')
bpy.ops.render.render(write_still=True)
print('ui готово')
