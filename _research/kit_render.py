# Рендер комплектаций: по машине и варианту. blender -b --factory-startup -P kit_render.py -- <папка экспорта> <выход>
import json, math, os, re, sys
import bpy
from mathutils import Vector

root, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
# вариант: (подпись, какие выключенные меши включить, какие включённые убрать)
V = {
    't72b3': [('stock', None, None), ('K5_B3', r'^K5_B3(\.001)?$', None), ('K5_B3M', r'^K5_B3M(\.001)?$', None),
              ('K5_B3M+SA', r'^K5_B3M\+SA(\.001)?$', None), ('Kaz', r'^Kaz(\.001)?$', r'^Kaz')],
    't80bvm': [('stock BV', None, None), ('BVM2017', r'^BVM2017(body|turret)$', r'^BV(body|turret)$'),
               ('BVM2018', r'^BVM2018(body|turret)$', r'^BV(body|turret)$'), ('BVM2018+SA', r'^BVM2018(body|turret)\+SA$', r'^BV(body|turret)$')],
    't90m': [('stock', None, None), ('Armored', r'^Armored(12\.7)?$', r'^BaseArmor'), ('Arena', r'^(Armored|Arena12\.7Armored)$', r'^BaseArmor')],
    'm1a2c': [('stock', None, None), ('TUSK1', r'^TUSK1$', r'^BaseArmor'), ('TUSK2', r'^TUSK2$', r'^BaseArmor'),
              ('TUSK2+Trophy', r'^TUSK2Trophy$', r'^BaseArmor')],
    'm2a3': [('stock', None, None), ('BUSK1', r'^(BUSK1Armored)$', r'^BaseArmor'), ('BUSK3', r'^(BUSK3|BUSK3ArmoredTurret)$', r'^BaseArmor')],
    'btr82a': [('stock', None, None), ('Armored', r'^Armored', r'^BaseArmor')],
    'bmp3': [('stock', None, None), ('Armored', r'^Armored', r'^BaseArmor')],
    't62m': [('T-62M', None, None), ('T-62MV', r'^Armor_T62MV(_turret)?$', r'^Armor_T62M(_turret)?$'),
             ('T-62M 2020', r'^Armor_T62M_2020(_turret)?$', r'^Armor_T62M(_turret)?$')],
}
for name, variants in V.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    src = os.path.join(root, name)
    mats = json.load(open(os.path.join(src, 'materials.json'), encoding='utf-8'))
    objs = []
    for f in sorted(os.listdir(os.path.join(src, 'obj'))):
        if f.endswith('.obj'):
            before = set(bpy.data.objects)
            bpy.ops.wm.obj_import(filepath=os.path.join(src, 'obj', f))
            objs += [o for o in bpy.data.objects if o not in before]
    made = {}
    for o in objs:
        for s in o.material_slots:
            n = s.material.name.split('.0')[0]
            if n not in made:
                info = next((v for k, v in mats.items() if k.replace(' ', '_') == n), {'textures': {}})
                tx = info['textures']
                f = tx.get('_BaseMap') or tx.get('_BaseColorMap') or tx.get('_MainTex') or next((v for k, v in tx.items() if k.startswith('Layer_')), None)
                m = bpy.data.materials.new('m_' + n)
                m.use_nodes = True
                nt = m.node_tree
                b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
                b.inputs['Roughness'].default_value = 0.75
                b.inputs['Base Color'].default_value = (0.1, 0.12, 0.09, 1)
                if f:
                    t = nt.nodes.new('ShaderNodeTexImage')
                    t.image = bpy.data.images.load(os.path.join(src, 'textures', f), check_existing=True)
                    mix = nt.nodes.new('ShaderNodeGamma')          # исходные текстуры игры тёмные
                    mix.inputs['Gamma'].default_value = 0.75
                    nt.links.new(t.outputs['Color'], mix.inputs['Color'])
                    nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
                made[n] = m
            s.material = made[n]
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.65, 0.7, 0.76, 1)
    bg.inputs['Strength'].default_value = 1.0
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN'))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(45), 0, math.radians(35))
    scene.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=80)
    floor = bpy.context.object
    fm = bpy.data.materials.new('f')
    fm.use_nodes = True
    next(x for x in fm.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.27, 0.25, 0.2, 1)
    floor.data.materials.append(fm)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = 640, 420

    def info(o):
        p = o.name.split('.0')[0] if re.search(r'\.\d{3}$', o.name) and '|off.' in o.name else o.name
        parts = p.split('|')
        return parts[1], parts[2], len(parts) > 4 and parts[4].startswith('off')

    for label, show, hide in variants:
        shown = []
        for o in objs:
            lod, mesh, off = info(o)
            vis = lod == '01' and 'POLY_REDUCED' not in mesh
            if vis and off:
                vis = bool(show and re.search(show, mesh))
            elif vis and hide and re.search(hide, mesh):
                vis = False
            o.hide_render = not vis
            if vis:
                shown.append(o)
        if label == variants[0][0]:
            pts = [o.matrix_world @ Vector(c) for o in shown for c in o.bound_box]
            lo = Vector([min(p[i] for p in pts) for i in range(3)])
            hi = Vector([max(p[i] for p in pts) for i in range(3)])
            centre = (lo + hi) / 2
            size = max(hi.x - lo.x, hi.y - lo.y)
        cam.location = centre + Vector((0.78, -0.86, 0.46)) * size * 1.25
        cam.rotation_euler = (centre - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = 62
        scene.render.filepath = os.path.join(out, '%s__%d.png' % (name, variants.index((label, show, hide))))
        bpy.ops.render.render(write_still=True)
        print('SHOT', name, label, len(shown), sorted({info(o)[1] for o in shown if info(o)[2]}))
    json.dump([v[0] for v in variants], open(os.path.join(out, name + '.json'), 'w'))
