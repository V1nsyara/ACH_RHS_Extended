# Рендер OBJ с текстурами (система OBJ: X влево, Y вверх, Z вперёд).
# blender -b --factory-startup -P render.py -- <spec.json>
# spec: {"out":папка,"tex":папка png,"objs":[{"file":obj,"group":"имя"}],
#        "shots":[{"name","pos","target","ortho"|"lens","size","groups"}],"cavity":bool,"light":"STUDIO"|"FLAT"}
import json, os, sys
import bpy
from mathutils import Vector, Matrix

S = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
mats, groups = {}, {}


def material(name):
    if name not in mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.diffuse_color = (0.45, 0.47, 0.5, 1)
        p = os.path.join(S.get('tex', ''), name + '.png')
        if os.path.isfile(p):
            n = m.node_tree.nodes.new('ShaderNodeTexImage')
            n.image = bpy.data.images.load(p)
            m.node_tree.links.new(n.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
            m.node_tree.nodes.active = n
        mats[name] = m
    return mats[name]


for e in S['objs']:
    v, vt, faces, uvs, fm, cur = [], [], [], [], [], 'none'
    vn, fn = [], []
    for line in open(e['file'], encoding='utf-8'):
        a = line.split()
        if not a:
            continue
        if a[0] == 'v':
            x, y, z = map(float, a[1:4])
            v.append((x, -z, y))
        elif a[0] == 'vt':
            vt.append((float(a[1]), float(a[2])))
        elif a[0] == 'vn':
            x, y, z = map(float, a[1:4])
            vn.append((x, -z, y))
        elif a[0] == 'usemtl':
            cur = a[1] if len(a) > 1 else 'none'
        elif a[0] == 'f':
            c = [t.split('/') for t in a[1:]]
            faces.append([int(t[0]) - 1 for t in c])
            uvs.append([vt[int(t[1]) - 1] for t in c])
            fm.append(cur)
            fn.append([vn[int(t[2]) - 1] if vn and len(t) > 2 and t[2] else None for t in c])
    me = bpy.data.meshes.new('m')
    me.from_pydata(v, [], faces)
    names = sorted(set(fm))
    for n in names:
        me.materials.append(material(n))
    layer = me.uv_layers.new()
    for poly, uv, n in zip(me.polygons, uvs, fm):
        poly.material_index = names.index(n)
        for li, t in zip(poly.loop_indices, uv):
            layer.data[li].uv = t
    if vn and all(n is not None for poly in fn for n in poly):   # свои нормали: как затенит игра
        for poly in me.polygons:
            poly.use_smooth = True
        me.normals_split_custom_set([n for poly in fn for n in poly])
    o = bpy.data.objects.new('o', me)
    scene.collection.objects.link(o)
    groups.setdefault(e.get('group', 'all'), []).append(o)

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = S.get('light', 'STUDIO'), 'TEXTURE', S.get('cavity', True), 'BOTH'
sh.show_backface_culling = True
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
b = lambda p: Vector((p[0], -p[2], p[1]))
for s in S['shots']:
    for g, objs in groups.items():
        for o in objs:
            o.hide_render = g not in s.get('groups', list(groups))
    pos, target = b(s['pos']), b(s['target'])
    cam.data.type = 'ORTHO' if 'ortho' in s else 'PERSP'
    if 'ortho' in s:
        cam.data.ortho_scale = s['ortho']
    else:
        cam.data.lens = s.get('lens', 55)
    cam.data.clip_start = s.get('clip', 0.02)      # разрез: всё ближе этой глубины не рисуется
    fwd = (target - pos).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = pos
    cam.matrix_world = m
    scene.render.resolution_x, scene.render.resolution_y = s.get('size', [1400, 800])
    scene.render.filepath = os.path.join(S['out'], s['name'] + '.png')
    bpy.ops.render.render(write_still=True)
