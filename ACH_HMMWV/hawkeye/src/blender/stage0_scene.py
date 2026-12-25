# Этап 0: общие функции Blender — BVH и рендеры Workbench; геометрия без Blender в stage0_geom.py.
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage0_geom import *


def bvh(v, faces):
    tris = [(f[2][0], f[2][i], f[2][i + 1]) for f in faces for i in range(1, len(f[2]) - 1)]
    return BVHTree.FromPolygons([Vector(p) for p in v], tris)


# ---------- рендеры ----------
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
    scene.display.render_aa = '16'
    scene.view_settings.view_transform = 'Standard'
    scene.render.film_transparent = True
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def mesh_obj(scene, name, v, faces, color):
    me = bpy.data.meshes.new(name)
    ids = sorted({i for f in faces for i in f[2]})
    remap = {i: k for k, i in enumerate(ids)}
    me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in ids], [], [[remap[i] for i in f[2]] for f in faces])
    o = bpy.data.objects.new(name, me)
    o.color = (*color, 1)
    scene.collection.objects.link(o)
    return o


def shot(scene, cam, every, path, objs, pos, target, size, ortho=None, lens=60):
    """pos и target — в системе замеров (X влево, Y вверх, Z вперёд)."""
    for o in every:
        o.hide_render = o not in objs
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    p, t = Vector((pos[0], -pos[2], pos[1])), Vector((target[0], -target[2], target[1]))
    fwd = (t - p).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = p
    cam.matrix_world = m
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# виды: ортопроекции одного масштаба (6,4 м по ширине кадра) и две перспективы
ORTHO = 6.9
ZC = -0.45                                 # середина кадра по длине


def views(scene, cam, every, out, tag, objs):
    j = lambda n: os.path.join(out, tag + '_' + n + '.png')
    shot(scene, cam, every, j('side'), objs, (25, 1.5, ZC), (0, 1.5, ZC), (1600, 900), ortho=ORTHO)      # левый борт, нос слева
    shot(scene, cam, every, j('top'), objs, (0, 25, ZC), (0, 0, ZC), (1600, 900), ortho=ORTHO)           # нос слева
    shot(scene, cam, every, j('rear'), objs, (0, 1.5, -25), (0, 1.5, 0), (1000, 900), ortho=4.4)
    shot(scene, cam, every, j('front'), objs, (0, 1.5, 25), (0, 1.5, 0), (1000, 900), ortho=4.4)
    shot(scene, cam, every, j('q_front'), objs, (6.8, 4.6, 7.2), (0, 1.0, -0.2), (1400, 950), lens=60)
    shot(scene, cam, every, j('q_rear'), objs, (-6.0, 4.8, -8.2), (0, 1.0, -0.6), (1400, 950), lens=60)
