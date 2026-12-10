# Этап 6: рендеры положений из декомпилированного ODOL (OBJ пишет src/tools/stage6_check.js).
# blender -b --factory-startup -P render.py -- <tmp>/s6/poses <выход>
# Цвета условные (по виду материала), без текстур игры; колёса — прокси и в OBJ не входят.
import math, os, sys
import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
COLOR = {'rhs': (0.16, 0.19, 0.12), 'own': (0.27, 0.31, 0.18), 'rounds': (0.30, 0.27, 0.05), 'gun': (0.035, 0.035, 0.04),
         'glass': (0.10, 0.20, 0.30), 'wheel': (0.03, 0.03, 0.03), 'plain': (0.30, 0.30, 0.30), 'armour': (0.32, 0.34, 0.36),
         'new': (0.75, 0.09, 0.04)}


def load(name):
    v, groups, g = [], {}, 'plain'
    for line in open(os.path.join(src, name + '.obj'), encoding='utf-8'):
        if line.startswith('v '):
            x, y, z = (float(a) for a in line.split()[1:4])
            v.append((x, -z, y))
        elif line.startswith('o '):
            g = line[2:].strip()
        elif line.startswith('f '):
            groups.setdefault(g, []).append([int(a) - 1 for a in line.split()[1:]])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for g, faces in groups.items():
        used = sorted({i for f in faces for i in f})
        at = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(g)
        me.from_pydata([v[i] for i in used], [], [[at[i] for i in f] for f in faces])
        mat = bpy.data.materials.new(g)
        mat.diffuse_color = (*COLOR.get(g, COLOR['plain']), 1.0)
        me.materials.append(mat)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(g, me))


def render(name, shot, target, azim, elev, dist, lens=55, size=(900, 640)):
    """azim — откуда смотрим, от носа, влево положительный; цель в замерах (X влево, Y вверх, Z вперёд)."""
    sc = bpy.context.scene
    cam = bpy.data.cameras.new('c')
    cam.lens = lens
    ob = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(ob)
    t = Vector((target[0], -target[2], target[1]))
    a, e = math.radians(azim), math.radians(elev)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    ob.location = t + d * dist
    ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = ob
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = 'STUDIO', 'MATERIAL', True, True
    sh.cavity_type = 'BOTH'
    sh.show_object_outline = False
    sc.display.light_direction = (0.35, 0.4, 0.85)
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w')
    sc.world.color = (0.55, 0.6, 0.66)
    sh.background_type, sh.background_color = 'VIEWPORT', (0.55, 0.6, 0.66)
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = os.path.join(out, shot + '.png')
    bpy.ops.render.render(write_still=True)


BAY = (0.0, 1.9, -1.4)
CAR = (0.0, 1.5, -0.2)
for name in ('open64', 'closed', 'half'):
    load(name)
    render(name, name + '_rear', BAY, 148, 36, 7.2)
    render(name, name + '_top', (0.0, 2.0, -1.5), 90, 76, 6.6)
for name in ('open85', 'open47'):
    load(name)
    render(name, name + '_rear', BAY, 148, 36, 7.2)
    render(name, name + '_side', (0.0, 2.3, -1.2), 90, 6, 9.0)
for name in ('open64', 'res2', 'res3', 'pilot', 'shadow', 'fire'):
    load(name)
    render(name, 'lod_' + name, CAR, 140, 30, 13.5)
