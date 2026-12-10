# Этап 6: рендеры LOD'ов из декомпиляции ODOL (то, что попадёт в игру).
# blender -b --factory-startup -P stage6_render.py -- <папка OBJ> <PNG RHS> <PNG башни> <PNG салона> <выход>
# В папке OBJ: res1, res2, res3, vgunner, shadow, geometry, fire, geophys (.obj и .textures.json от tools/mlod_obj.js).
import json, math, ntpath, os, sys
import bpy
from mathutils import Vector

src, rhs, turret_png, interior_png, out = sys.argv[sys.argv.index('--') + 1:][:5]
os.makedirs(out, exist_ok=True)
B = lambda p: Vector((p[0], -p[2], p[1]))


def read(path):
    v, vt, groups, mtl = [], [], {}, ''
    for line in open(path, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(x) for x in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(x) for x in line.split()[1:3]])
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif k == 'f ':
            groups.setdefault(mtl, []).append([[int(i) - 1 if i else -1 for i in s.split('/')] for s in line.split()[1:]])
    return v, vt, groups


def scene_for(name, flat=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    path = os.path.join(src, name + '.obj')
    v, vt, groups = read(path)
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))
    cache = {}

    def material(key):
        if key in cache:
            return cache[key]
        t = tex.get(key, '').lower()
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        outn = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        b.inputs['Roughness'].default_value = 0.65
        b.inputs['Specular IOR Level'].default_value = 0.3
        color, image, clip = (0.14, 0.15, 0.13), None, False
        if flat:
            color = flat
        elif 'r2t(' in t:
            color = (0.02, 0.10, 0.07)
        elif t.startswith('#'):
            color, b.inputs['Roughness'].default_value = (0.012, 0.022, 0.03), 0.1
        elif t:
            base = ntpath.splitext(ntpath.basename(t))[0]
            for folder in (turret_png, interior_png, rhs):
                found = [f for f in os.listdir(folder) if f.lower() == base + '.png']
                if found:
                    image, clip = os.path.join(folder, found[0]), base.endswith('_ca')
                    break
            if not image and base.endswith('_ca'):
                b.inputs['Alpha'].default_value = 0.0
        b.inputs['Base Color'].default_value = (*color, 1)
        if image:
            n = nt.nodes.new('ShaderNodeTexImage')
            n.image = bpy.data.images.load(image, check_existing=True)
            nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
            if clip:
                nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
        geo = nt.nodes.new('ShaderNodeNewGeometry')            # задние грани прозрачны для камеры, как в игре
        lp = nt.nodes.new('ShaderNodeLightPath')
        mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        nt.links.new(geo.outputs['Backfacing'], mul.inputs[0])
        nt.links.new(lp.outputs['Is Camera Ray'], mul.inputs[1])
        clear = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(mul.outputs[0], mix.inputs['Fac'])
        nt.links.new(b.outputs['BSDF'], mix.inputs[1])
        nt.links.new(clear.outputs['BSDF'], mix.inputs[2])
        nt.links.new(mix.outputs['Shader'], outn.inputs['Surface'])
        cache[key] = m
        return m

    for mtl, faces in groups.items():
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
        me.materials.append(material(mtl))
        o = bpy.data.objects.new(mtl, me)
        scene.collection.objects.link(o)
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.62, 0.67, 0.75, 1)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.angle = math.radians(3)
    scene.collection.objects.link(sun)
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
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 48
    scene.view_settings.view_transform = 'Standard'

    def shot(tag, pos, target, lens, size=(960, 640), sunrot=(48, 0, 38), sky=0.85, energy=3.2, lamps=()):
        for o in [o for o in scene.collection.objects if o.type == 'LIGHT' and o != sun]:
            bpy.data.objects.remove(o)
        for p, w in lamps:
            l = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT'))
            l.data.energy, l.data.shadow_soft_size, l.location = w, 0.08, B(p)
            scene.collection.objects.link(l)
        bg.inputs['Strength'].default_value = sky
        sun.data.energy = energy
        sun.rotation_euler = tuple(math.radians(a) for a in sunrot)
        cam.location = B(pos)
        cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.03
        scene.render.resolution_x, scene.render.resolution_y = size
        scene.render.filepath = os.path.join(out, tag + '.png')
        bpy.ops.render.render(write_still=True)
    return shot


# координаты декомпиляции совпадают с замерами (смещение autocenter у Dep3d нулевое)
FRONT, REAR = ((8.4, 5.2, 9.2), (0, 1.55, -0.1), 60), ((-8.0, 5.6, -9.4), (0, 1.55, -0.5), 60)
ONLY = sys.argv[sys.argv.index('--') + 6:]
if ONLY:                                                  # сравнение: указанные OBJ сверху сзади, дыры пурпуром
    for name in ONLY[0].split(','):
        shot = scene_for(name)
        shot(name + '_top', (-3.6, 8.2, -5.8), (0.1, 1.7, -1.2), 55, sunrot=(30, 0, 218))
    sys.exit(0)
for lod in ('res1', 'res2', 'res3'):
    shot = scene_for(lod)
    shot(lod + '_front', *FRONT)
    shot(lod + '_rear', *REAR, sunrot=(48, 0, 218))
shot = scene_for('vgunner')
LAMPS = (((-0.45, 1.76, -1.52), 9), ((0.05, 1.76, -0.30), 7), ((0.55, 1.74, -1.45), 5), ((0.0, 1.55, -2.45), 5), ((0.42, 1.55, 1.45), 5))
shot('vgunner_in', (0.50, 1.745, -0.90), (0.52, 1.42, -0.35), 16, sky=0.35, energy=2.0, lamps=LAMPS)
shot('vgunner_rear', (0.0, 1.62, -3.02), (0.0, 1.32, -1.0), 18, sky=0.35, energy=2.0, lamps=LAMPS)
shot('vgunner_cmdr', (-0.70, 2.95, -1.55), (-0.72, 2.35, -0.2), 28)
for lod, color in (('shadow', (0.35, 0.35, 0.40)), ('geometry', (0.10, 0.35, 0.14)), ('fire', (0.45, 0.16, 0.08)), ('geophys', (0.10, 0.18, 0.45))):
    shot = scene_for(lod, flat=color)
    shot(lod, *FRONT)
