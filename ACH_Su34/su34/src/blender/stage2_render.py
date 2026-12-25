# Этап 2: рендер OBJ в EEVEE — краска, блеск, нормали и цифры с прозрачностью. Приближение, не шейдер Arma.
# blender -b --factory-startup -P stage2_render.py -- <spec.json>
# spec: {"obj":путь, "out":папка, "schemes":{"имя":{"материал":{"co":png,"smdi":png,"nohq":png,"spec":s,"power":p,"alpha":bool}}},
#        "shots":[{"name","pos","target","ortho"|"lens","size","sun":[x,y,z]}]}
# Система OBJ: X влево, Y вверх, Z вперёд.
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector

S = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
b = lambda p: Vector((p[0], -p[2], p[1]))

v, vt, faces, uvs, fm, cur = [], [], [], [], [], 'none'
for line in open(S['obj'], encoding='utf-8'):
    a = line.split()
    if not a:
        continue
    if a[0] == 'v':
        v.append(tuple(b(tuple(map(float, a[1:4])))))
    elif a[0] == 'vt':
        vt.append((float(a[1]), float(a[2])))
    elif a[0] == 'usemtl':
        cur = a[1]
    elif a[0] == 'f':
        c = [t.split('/') for t in a[1:]]
        faces.append([int(t[0]) - 1 for t in c])
        uvs.append([vt[int(t[1]) - 1] for t in c])
        fm.append(cur)
me = bpy.data.meshes.new('m')
me.from_pydata(v, [], faces)
names = sorted(set(fm))
mats = {n: bpy.data.materials.new(n) for n in names}
for n in names:
    me.materials.append(mats[n])
layer = me.uv_layers.new()
for poly, uv, n in zip(me.polygons, uvs, fm):
    poly.material_index = names.index(n)
    poly.use_smooth = True
    for li, t in zip(poly.loop_indices, uv):
        layer.data[li].uv = t
me.set_sharp_from_angle(angle=math.radians(35))
obj = bpy.data.objects.new('o', me)
scene.collection.objects.link(obj)

images = {}


def image(path, color=True):
    key = (path, color)
    if key not in images:
        im = bpy.data.images.load(path, check_existing=False)
        if not color:
            im.colorspace_settings.name = 'Non-Color'
        images[key] = im
    return images[key]


def build(m, d):
    m.use_nodes = True
    m.use_backface_culling = True
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial')
    p = t.nodes.new('ShaderNodeBsdfPrincipled')
    t.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    p.inputs['Base Color'].default_value = (0.09, 0.1, 0.11, 1)
    p.inputs['Roughness'].default_value = math.sqrt(math.sqrt(2 / (d.get('power', 30) + 2)))
    p.inputs['Specular IOR Level'].default_value = 0.2

    def tex(path, color=True):
        node = t.nodes.new('ShaderNodeTexImage')
        node.image = image(path, color)
        return node

    if d.get('co'):
        co = tex(d['co'])
        t.links.new(co.outputs['Color'], p.inputs['Base Color'])
        if d.get('alpha'):
            t.links.new(co.outputs['Alpha'], p.inputs['Alpha'])
    if d.get('smdi'):
        sm = tex(d['smdi'], False)
        sep = t.nodes.new('ShaderNodeSeparateColor')
        mul = t.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = d.get('spec', 1.0) * 5.0
        t.links.new(sm.outputs['Color'], sep.inputs['Color'])
        t.links.new(sep.outputs['Green'], mul.inputs[0])
        t.links.new(mul.outputs[0], p.inputs['Specular IOR Level'])
    if d.get('nohq'):
        nq = tex(d['nohq'], False)
        nm = t.nodes.new('ShaderNodeNormalMap')
        nm.convention = 'DIRECTX'                      # у Arma зелёный канал вниз
        t.links.new(nq.outputs['Color'], nm.inputs['Color'])
        t.links.new(nm.outputs['Normal'], p.inputs['Normal'])


scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 24
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.55, 0.62, 0.72, 1)
bg.inputs['Strength'].default_value = 0.85
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 2.6
sun.data.angle = math.radians(3)
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam


def look(o, pos, target):
    fwd = (target - pos).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = pos
    o.matrix_world = m


for scheme, table in S['schemes'].items():
    images.clear()
    for n, m in mats.items():
        build(m, table.get(n, {}))
    for s in S['shots']:
        pos, target = b(s['pos']), b(s['target'])
        cam.data.type = 'ORTHO' if 'ortho' in s else 'PERSP'
        if 'ortho' in s:
            cam.data.ortho_scale = s['ortho']
        else:
            cam.data.lens = s.get('lens', 55)
        cam.data.clip_start = 0.1
        cam.data.clip_end = 500
        look(cam, pos, target)
        look(sun, b(s['sun']), Vector((0, 0, 0)))
        scene.render.resolution_x, scene.render.resolution_y = s.get('size', [1600, 900])
        scene.render.filepath = os.path.join(S['out'], f"{scheme}_{s['name']}.png")
        bpy.ops.render.render(write_still=True)
