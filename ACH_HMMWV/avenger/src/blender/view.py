# Рендеры OBJ (система: X влево, Y вверх, Z вперёд). Цвет объекта по подстроке имени из --color.
# blender -b --factory-startup -P view.py -- <выход> <spec.json>
# spec: {"objs":[{"file":..,"color":[r,g,b],"only":"regex","skip":"regex"}], "shots":[{"name","pos","target","ortho"|"lens","size"}]}
import json, math, re, sys
import bpy
from mathutils import Vector, Matrix

out, spec = sys.argv[sys.argv.index('--') + 1:][:2]
S = json.load(open(spec, encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
groups = {}


def load(e):
    v, faces, name = [], [], ''
    for line in open(e['file'], encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            if ('only' in e and not re.search(e['only'], name)) or ('skip' in e and re.search(e['skip'], name)):
                continue
            faces.append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])
    used = sorted({i for f in faces for i in f})
    remap = {i: k for k, i in enumerate(used)}
    off = e.get('offset', [0, 0, 0])
    if 'el' in e:                                   # [y, z, градусы]: подъём вокруг поперечной оси
        cy, cz, a_ = e['el'][0], e['el'][1], math.radians(e['el'][2])
        v = [[p[0], cy + (p[1] - cy) * math.cos(a_) + (p[2] - cz) * math.sin(a_),
              cz + (p[2] - cz) * math.cos(a_) - (p[1] - cy) * math.sin(a_)] for p in v]
    if S.get('flip'):
        faces = [f[::-1] for f in faces]
    me = bpy.data.meshes.new('m')
    me.from_pydata([(v[i][0] + off[0], -(v[i][2] + off[2]), v[i][1] + off[1]) for i in used], [], [[remap[i] for i in f] for f in faces])
    if e.get('smooth'):                             # как в игре: круглое гладко, изломы острые
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(35))
    o = bpy.data.objects.new('o', me)
    o.color = (*e['color'], 1)
    scene.collection.objects.link(o)
    groups.setdefault(e.get('group', 'all'), []).append(o)


for e in S['objs']:
    load(e)
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.show_backface_culling = bool(S.get('cull', False))
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
for s in S['shots']:
    for g, objs in groups.items():
        for o in objs:
            o.hide_render = g not in s.get('groups', list(groups))
    b = lambda p: Vector((p[0], -p[2], p[1]))
    pos, target = b(s['pos']), b(s['target'])
    cam.data.type = 'ORTHO' if 'ortho' in s else 'PERSP'
    if 'ortho' in s:
        cam.data.ortho_scale = s['ortho']
    else:
        cam.data.lens = s.get('lens', 55)
    cam.data.clip_start = 0.02
    fwd = (target - pos).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = pos
    cam.matrix_world = m
    scene.render.resolution_x, scene.render.resolution_y = s.get('size', [1100, 800])
    scene.render.filepath = out + '/' + s['name'] + '.png'
    bpy.ops.render.render(write_still=True)
print('done')
