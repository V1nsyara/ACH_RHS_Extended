# Превью экспорта из Broken Arrow: сборка корпус + башня, комплектации и камуфляжи.
# blender -b --factory-startup -P preview.py -- <src/source> <src/renders/папка>
import math, os, sys
import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load(name):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=os.path.join(src, 'obj', name + '.obj'))
    return [o for o in bpy.data.objects if o not in before]


objs = load('hull') + load('turret_m2')


def part(o):                       # "<префаб>|<лод>|<меш>|<кость>"
    return (o.name.split('|') + ['', '', ''])[:4]


def image(file):
    return bpy.data.images.load(os.path.join(src, 'textures', file), check_existing=True)


mats = {}
relief = True                      # карты нормалей и масок (False — только цвет, для сравнения)


def material(kind, camo):
    key = (kind, camo, relief)
    if key in mats:
        return mats[key]
    m = bpy.data.materials.new('%s_%s_%d' % key)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.7
    file = {'hull': 'US_STRYKER_MGS_%s_BaseMap.png' % camo,
            'armor': 'US_STRYKER_%s_Armor_BaseMap.png' % camo,
            'M2_upd': 'Browning_M2_BaseMap.png',
            'M240L': 'm240l mmg_M240L_BaseMap.png',
            'glass': None}[kind]
    maps = {'hull': ('US_STRYKER_MGS_Normal.png', 'US_STRYKER_MGS_Mask.png'),
            'armor': ('US_STRYKER_Armor_M_Normal.png', 'US_STRYKER_Armor_M_MaskMap.png'),
            'M2_upd': ('Browning_M2_Normal.png', 'Browning_M2_MaskMap.png'),
            'M240L': ('m240l mmg_M240L_Normal.png', 'm240l mmg_M240L_MaskMap.png')}.get(kind)
    if file:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = image(file)
        color = t.outputs['Color']
        if relief and maps:
            # нормали: зелёный вверх, как ждёт Blender; маска: G = затенение, A = гладкость
            nm = nt.nodes.new('ShaderNodeTexImage')
            nm.image = image(maps[0])
            nm.image.colorspace_settings.name = 'Non-Color'
            bump = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(nm.outputs['Color'], bump.inputs['Color'])
            nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
            mk = nt.nodes.new('ShaderNodeTexImage')
            mk.image = image(maps[1])
            mk.image.colorspace_settings.name = 'Non-Color'
            mk.image.alpha_mode = 'CHANNEL_PACKED'
            sep = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(mk.outputs['Color'], sep.inputs['Color'])
            mix = nt.nodes.new('ShaderNodeMixRGB')
            mix.blend_type = 'MULTIPLY'
            mix.inputs['Fac'].default_value = 1
            nt.links.new(color, mix.inputs['Color1'])
            nt.links.new(sep.outputs['Green'], mix.inputs['Color2'])
            color = mix.outputs['Color']
            inv = nt.nodes.new('ShaderNodeMath')
            inv.operation = 'SUBTRACT'
            inv.inputs[0].default_value = 1
            nt.links.new(mk.outputs['Alpha'], inv.inputs[1])
            nt.links.new(inv.outputs[0], b.inputs['Roughness'])
        nt.links.new(color, b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (0.03, 0.08, 0.08, 1)
        b.inputs['Roughness'].default_value = 0.1
    mats[key] = m
    return m


def paint(camo):
    for o in objs:
        for s in o.material_slots:
            n = s.material.get('src') or s.material.name
            if 'Glass' in n:
                m = material('glass', '')
            elif 'Armor' in n:
                m = material('armor', camo)
            elif 'STRYKER' in n:
                m = material('hull', camo)
            else:
                m = material(n.split('.')[0], '')
            m['src'] = n
            s.material = m


def show(armor):
    for o in objs:
        _, lod, mesh, _ = part(o)
        vis = lod == '01' and (not mesh.startswith('Armor') or mesh == armor)
        o.hide_render = not vis


world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.55, 0.6, 0.66, 1)
bg.inputs['Strength'].default_value = 0.8
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(45), 0, math.radians(35))
scene.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=60)
floor = bpy.context.object
fm = bpy.data.materials.new('floor')
fm.use_nodes = True
next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.25, 0.25, 0.23, 1)
floor.data.materials.append(fm)

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'


def shot(name, pos, target=(0, 0, 1.5), lens=60, size=(1280, 800), ortho=None):
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


# нос машины смотрит в -Y
show('BaseArmor')
for relief, tag in ((False, 'off'), (True, 'on')):     # сравнение крупным планом
    paint('2')
    shot('relief_' + tag, (6.2, -6.4, 3.9), (0.2, -0.9, 1.9), lens=75, size=(960, 760))
paint('1')
shot('front_left', (9.5, -11, 5), (0, 0, 1.4))
shot('rear_right', (-9.5, 11, 5), (0, 0, 1.4))
shot('side', (20, 0, 1.7), (0, 0, 1.7), ortho=9.5, size=(1280, 560))
shot('top', (0, 0.001, 20), (0, 0, 0), ortho=9.5, size=(900, 1100))
for armor, tag in (('', 'a_none'), ('BaseArmor', 'b_base'), ('Armor', 'c_armor'), ('Armor_Trophy', 'd_trophy')):
    show(armor)
    shot('kit_' + tag, (10.5, -9, 4.5), (0, 0, 1.4), size=(800, 520))
show('BaseArmor')
for camo in ('1', '2', '3', '4.1', '4.6', '7', '8'):
    paint(camo)
    shot('camo_' + camo.replace('.', '_'), (10.5, -9, 4.5), (0, 0, 1.4), size=(800, 520))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'preview.blend'))
