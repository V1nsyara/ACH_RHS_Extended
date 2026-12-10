# Общая сцена серых рендеров этапа 6 (копия ACH_LAV/lav_ad/src/blender/scene.py): меш по вершинам в координатах замеров, камера, снимок.
# Координаты замеров: X влево, Y вверх, Z вперёд. Blender: (x, -z, y).
import math, os
import bpy
from mathutils import Vector, Matrix


class Scene:
    def __init__(self, out, cavity=True, outline=True):
        self.out = out
        os.makedirs(out, exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.scene = bpy.context.scene
        s.render.engine = 'BLENDER_WORKBENCH'
        sh = s.display.shading
        sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', cavity, 'BOTH'
        sh.show_object_outline = outline
        s.display.render_aa = '16'
        s.view_settings.view_transform = 'Standard'
        s.render.film_transparent = True
        self.cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
        s.collection.objects.link(self.cam)
        s.camera = self.cam
        self.live = []

    def clear(self):
        for o in self.live:
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        self.live.clear()

    def mesh(self, name, v, faces, color, smooth=True):
        used = sorted({i for f in faces for i in f})
        m = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(name)
        me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[m[i] for i in f] for f in faces])
        if smooth:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(40))
        o = bpy.data.objects.new(name, me)
        o.color = (*color, 1)
        self.scene.collection.objects.link(o)
        self.live.append(o)
        return o

    def shot(self, name, pos, target, size, ortho=None, lens=60, clip=None):
        """pos и target — в координатах ЗАМЕРОВ."""
        B = lambda p: Vector((p[0], -p[2], p[1]))
        c = self.cam
        c.data.type = 'ORTHO' if ortho else 'PERSP'
        if ortho:
            c.data.ortho_scale = ortho
        else:
            c.data.lens = lens
        c.data.clip_start, c.data.clip_end = clip or (0.05, 200)
        fwd = (B(target) - B(pos)).normalized()
        upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
        rgt = fwd.cross(upv).normalized()
        upv = rgt.cross(fwd)
        m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
        m.translation = B(pos)
        c.matrix_world = m
        r = self.scene.render
        r.resolution_x, r.resolution_y = size
        r.filepath = os.path.join(self.out, name + '.png')
        bpy.ops.render.render(write_still=True)
