# Рендеры ходовой и корпуса «было / стало» с цветовыми текстурами (Workbench).
# blender -b --factory-startup -P gear_render.py -- <задание.json>
# задание: { "png": папка PNG, "out": папка, "models": {тег: obj}, "shots": [{name, w, h, ortho|lens,
#            pos, target (координаты OBJ: X влево, Y вверх, Z вперёд), only: regex имён объектов, hide: regex, flat}] }
import json, os, re, sys
import bpy
from mathutils import Vector

job = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8'))
os.makedirs(job['out'], exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def to_bl(v):                      # OBJ (Y вверх, Z вперёд) -> Blender после импорта
    return Vector((v[0], -v[2], v[1]))


def textured(mat_name, tex):
    mat = bpy.data.materials.new(mat_name)
    base = os.path.splitext(tex.replace('\\', '/').split('/')[-1])[0] if tex else ''
    png = os.path.join(job['png'], base + '.png')
    if base and os.path.exists(png):
        mat.use_nodes = True
        node = mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = bpy.data.images.load(png, check_existing=True)
        mat.node_tree.nodes.active = node
        mat.node_tree.links.new(node.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    else:
        mat.diffuse_color = (0.35, 0.36, 0.34, 1)
    return mat


models = {}
for tag, path in job['models'].items():
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before]
    made = {}
    for o in objs:
        o.color = (0.62, 0.64, 0.66, 1)
        for slot in o.material_slots:
            name = re.sub(r'\.\d+$', '', slot.material.name)
            if name not in made:
                made[name] = textured(tag + '_' + name, tex.get(name, ''))
            slot.material = made[name]
    models[tag] = objs

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.show_backface_culling = True
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = job.get('exposure', 1.1)       # краска RHS тёмная: без этого детали не читаются
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_start = 0.01

for shot in job['shots']:
    sh.color_type = 'OBJECT' if shot.get('flat') else 'TEXTURE'
    pos, target = to_bl(shot['pos']), to_bl(shot['target'])
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    if 'ortho' in shot:
        cam.data.type, cam.data.ortho_scale = 'ORTHO', shot['ortho']
    else:
        cam.data.type, cam.data.lens = 'PERSP', shot['lens']
    cam.data.clip_start = shot.get('clip', 0.01)
    scene.render.resolution_x, scene.render.resolution_y = shot['w'], shot['h']
    for tag, objs in models.items():
        for other in models.values():
            for o in other:
                o.hide_render = True
        for o in objs:
            name = o.name.split('|')[-1].split('.')[0]
            o.hide_render = bool(('only' in shot and not re.fullmatch(shot['only'], name)) or ('hide' in shot and re.fullmatch(shot['hide'], name)))
        scene.render.filepath = os.path.join(job['out'], '%s_%s.png' % (shot['name'], tag))
        bpy.ops.render.render(write_still=True)
print('готово')
