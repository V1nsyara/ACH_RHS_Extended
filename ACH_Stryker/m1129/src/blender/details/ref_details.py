# Этап 3: крупные виды образца по узлам деталей (отсек, изнанка створок, приводы и прицел, M240B, крыша) —
# только чтобы смотреть и мерить. Ничего из образца в мод не копируется.
# blender -b --factory-startup -P ref_details.py -- <образец hull.obj> <выход> [теги...]
# Система замеров: X влево, Y вверх, Z вперёд (образец сдвинут на (0, -0.05, -0.10)).
import os, sys
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'mortar'))
import motion as K

args = sys.argv[sys.argv.index('--') + 1:]
src, out, only = args[0], args[1], args[2:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
BA = K.read(src, lambda n: n.split('|')[1] == '01' and n.split('|')[-1] != 'off', K.BA_SHIFT)


def part(n):
    p = n.split('|')
    return p[3] if p[2] == 'Chassis' else p[2]


def take(*names):
    return {n: v for n, v in BA.items() if part(n) in names}


def clip(meshes, lo=(-99, -99, -99), hi=(99, 99, 99)):
    res = {}
    for name, (v, t) in meshes.items():
        pts, tris = [], []
        for tri in t:
            poly = [v[i] for i in tri]
            for axis in range(3):
                for sign, lim in ((1, lo[axis]), (-1, -hi[axis])):
                    if not poly:
                        break
                    new = []
                    for i, a in enumerate(poly):
                        b = poly[(i + 1) % len(poly)]
                        da, db = sign * a[axis] - lim, sign * b[axis] - lim
                        if da >= 0:
                            new.append(a)
                        if (da < 0) != (db < 0) and da != db:
                            new.append(a + (b - a) * (da / (da - db)))
                    poly = new
            if len(poly) >= 3:
                b0 = len(pts)
                pts.extend(poly)
                tris.append(tuple(range(b0, len(pts))))
        if tris:
            res[name] = (pts, tris)
    return res


scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.8, 1.6
sh.show_shadows, sh.shadow_intensity = True, 0.25
scene.display.light_direction = (0.35, -0.45, 0.82)
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_start, cam.data.clip_end = 0.02, 100
B = lambda p: Vector((p[0], -p[2], p[1]))


def render(tag, layers, size):
    objs = []
    for meshes, color in layers:
        for name, (v, t) in meshes.items():
            me = bpy.data.meshes.new('m')
            me.from_pydata([B(p) for p in v], [], [list(x) for x in t])
            me.shade_smooth()
            me.set_sharp_from_angle(angle=0.7)
            o = bpy.data.objects.new('o', me)
            o.color = (*color, 1)
            scene.collection.objects.link(o)
            objs.append(o)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)


def persp(tag, layers, pos, target, lens=50, size=(1200, 900)):
    if only and not any(tag.startswith(t) for t in only):
        return
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    render(tag, layers, size)


def ortho(tag, layers, view, centre, size, S=450):
    if only and not any(tag.startswith(t) for t in only):
        return
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'right': ((1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
               'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1))}[view]
    f, u = Vector(fwd), Vector(up)
    m = Matrix((f.cross(u), u, -f)).transposed().to_4x4()
    m.translation = B(centre) - f * 25
    cam.matrix_world = m
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(size)
    render(tag, layers, (round(size[0] * S), round(size[1] * S)))


BODY, MORT, GUN, HATCH, MG, SHELL = (0.45, 0.47, 0.44), (0.55, 0.62, 0.75), (0.75, 0.62, 0.38), (0.80, 0.70, 0.35), (0.38, 0.55, 0.80), (0.85, 0.45, 0.30)
body = take('body')
mortar = take('aniim_turret_0')
weapon = take('anim_weapon_0', 'anim_recoil_0', 'special', 'special_01')
bay = clip(body, lo=(-1.45, 0.6, -3.55), hi=(1.45, 2.14, -0.85))
full = [(mortar, MORT), (weapon, GUN)]

# отсек: сверху, на левый и правый борт, назад и вперёд
ortho('bay_top', [(bay, BODY)], 'top', (0, 1.5, -2.1), (3.0, 2.7))
ortho('bay_top_m', [(bay, BODY)] + full, 'top', (0, 1.5, -2.1), (3.0, 2.7))
ortho('bay_wall_l', [(clip(bay, lo=(0.35, -9, -9)), BODY)], 'left', (0, 1.45, -2.15), (2.5, 1.6))
ortho('bay_wall_r', [(clip(bay, hi=(-0.35, 9, 9)), BODY)], 'right', (0, 1.45, -2.15), (2.5, 1.6))
ortho('bay_aft', [(clip(bay, hi=(9, 9, -2.3)), BODY)], 'front', (0, 1.45, -3.0), (2.8, 1.6))
ortho('bay_fwd', [(clip(bay, lo=(-9, -9, -1.5)), BODY)], 'rear', (0, 1.45, -1.2), (2.8, 1.6))
persp('bay_p_rl', [(clip(body, lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.05, -0.8)), BODY)], (-0.9, 3.4, -3.9), (0.5, 1.2, -1.9), 28)
persp('bay_p_rr', [(clip(body, lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.05, -0.8)), BODY)], (0.9, 3.4, -3.9), (-0.5, 1.2, -1.9), 28)
persp('bay_p_fl', [(clip(body, lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.05, -0.8)), BODY)], (-0.9, 3.4, -0.2), (0.5, 1.2, -2.4), 28)
persp('bay_p_fr', [(clip(body, lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.05, -0.8)), BODY)], (0.9, 3.4, -0.2), (-0.5, 1.2, -2.4), 28)

# изнанка створок: взгляд из середины отсека на раскрытую створку
for side, name in ((1, 'Lhatch'), (-1, 'Rhatch')):
    h = take(name)
    persp('hatch_%s_in' % name[0], [(h, HATCH)], (-side * 0.55, 3.6, -3.6), (side * 1.22, 2.5, -2.05), 42)
    persp('hatch_%s_in2' % name[0], [(h, HATCH)], (-side * 1.2, 3.9, -2.1), (side * 1.2, 2.5, -2.1), 40)
    persp('hatch_%s_edge' % name[0], [(h, HATCH)], (side * 0.1, 3.0, -0.2), (side * 1.2, 2.45, -1.8), 50)

# приводы наведения, прицел, казённик
for tag, pos, tgt, lens in (('sight', (-0.9, 2.5, -1.2), (-0.12, 1.88, -1.9), 70), ('sight_f', (-0.35, 2.35, -0.85), (-0.08, 1.9, -1.85), 70),
                            ('sight_top', (-0.35, 3.1, -1.75), (-0.08, 1.8, -1.9), 70), ('drive', (-1.3, 1.9, -1.4), (-0.18, 1.58, -1.8), 65),
                            ('drive_r', (-1.15, 2.3, -2.7), (-0.18, 1.6, -1.8), 65), ('strut', (-0.8, 1.9, -3.4), (0.0, 1.4, -2.25), 60),
                            ('breech', (1.0, 2.3, -1.1), (0.0, 1.75, -1.95), 65)):
    persp('d_' + tag, full, pos, tgt, lens)
    persp('d_%s_gun' % tag, [(weapon, GUN)], pos, tgt, lens)

# пулемёт командира и кронштейн
mg = take('turret_1', 'blast7')
roof = clip(body, lo=(-1.45, 2.0, -1.2), hi=(0.2, 2.45, 0.9))
for tag, pos, tgt, lens in (('mg_left', (2.6, 3.1, 0.1), (-0.48, 2.55, 0.1), 60), ('mg_right', (-2.9, 3.1, 0.1), (-0.48, 2.55, 0.1), 60),
                            ('mg_rear', (-1.5, 3.5, -1.9), (-0.48, 2.5, 0.0), 55), ('mg_front', (-1.4, 3.1, 1.9), (-0.48, 2.55, 0.1), 55),
                            ('mg_top', (-0.5, 4.8, -0.5), (-0.5, 2.3, -0.1), 60)):
    persp(tag, [(roof, BODY), (mg, MG)], pos, tgt, lens)
    persp(tag + '_only', [(mg, MG)], pos, tgt, lens)
ortho('mg_o_left', [(take('turret_1'), MG), (take('blast7'), GUN)], 'left', (-0.48, 2.55, 0.15), (1.5, 0.8), 800)
ortho('mg_o_top', [(take('turret_1'), MG), (take('blast7'), GUN)], 'top', (-0.48, 2.55, 0.15), (1.5, 0.6), 800)
ortho('mg_o_front', [(take('turret_1'), MG), (take('blast7'), GUN)], 'front', (-0.48, 2.55, 0.15), (0.6, 0.8), 800)

# снаряд
ortho('mina_left', [(take('Mina'), SHELL)], 'left', (0, 2.74, -2.44), (0.7, 0.7), 800)
persp('mina_p', [(take('Mina'), SHELL)], (1.2, 3.1, -1.6), (-0.03, 2.74, -2.44), 80, (900, 900))

# крыша: дымовые блоки и прочее впереди
top = clip(body, lo=(-1.6, 1.6, -1.3), hi=(1.6, 3.0, 2.6))
ortho('roof_top', [(top, BODY), (mg, MG)], 'top', (0, 2.2, 0.6), (4.2, 3.2), 300)
persp('roof_fr', [(clip(body, lo=(-9, 0.8, -1.5)), BODY), (mg, MG)], (-3.2, 3.9, 3.6), (0, 2.0, 0.3), 55)
persp('roof_fl', [(clip(body, lo=(-9, 0.8, -1.5)), BODY), (mg, MG)], (3.2, 3.9, 3.6), (0, 2.0, 0.3), 55)
persp('roof_side', [(clip(body, lo=(-9, 0.8, -1.5)), BODY), (mg, MG)], (-6.5, 3.2, 0.6), (0, 2.1, 0.4), 60)
print('REF DONE')
