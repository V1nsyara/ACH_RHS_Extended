# Этап 2: серые рендеры своего миномёта и створок M1129 рядом с образцом, разрезы, движения, точки осей.
# blender -b --factory-startup -P stage2_render.py -- <mortar.obj> <pivots.json> <корпус res1.obj> <образец hull.obj> <выход> [теги...]
# Система замеров: X влево, Y вверх, Z вперёд. Образец только рисуется, в мод ничего из него не идёт.
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as K

args = sys.argv[sys.argv.index('--') + 1:]
mortar_obj, pivots_json, hull_obj, ba_obj, out = args[:5]
only = args[5:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

rig = K.Rig(mortar_obj, pivots_json)
P, M = rig.P, rig.M
DZ = P['shift'][2]
OPEN = P['hatch_open_deg']

HULL = K.read(hull_obj, lambda n: 'muzzleflash' not in n)
BA = K.read(ba_obj, lambda n: n.split('|')[1] == '01' and n.split('|')[-1] != 'off', K.BA_SHIFT)
BA_MORTAR = ('aniim_turret_0', 'anim_weapon_0', 'anim_recoil_0', 'special', 'special_01')


def ba_part(n):
    p = n.split('|')
    if p[2] == 'Chassis':
        return p[3]
    return 'crew' if p[2] == 'lod_0' else p[2]


ba = lambda test: {n: v for n, v in BA.items() if test(ba_part(n))}
pick = lambda *b: {n: M[n] for n in rig.bone(*b)}

STEEL, DISC, HATCH = (0.66, 0.68, 0.64), (0.48, 0.50, 0.47), (0.55, 0.57, 0.52)
BODY, MAN, SHELL = (0.17, 0.21, 0.17), (0.34, 0.45, 0.36), (0.80, 0.70, 0.35)


def mortar(el=None, heading=180.0, recoil=0.0):
    """узлы миномёта по цветам: [(детали, цвет)]; поза по умолчанию — как построено."""
    el = rig.rest if el is None else el
    disc = rig.turned(pick('otocvez'), heading)
    gun = rig.turned(rig.elevated(el, recoil), heading)
    return [(pick('mortar_base'), DISC), (disc, DISC), (gun, STEEL)]


def hatches(deg):
    return [(rig.hatches(deg), HATCH), (pick('hinge_base'), DISC)]


def crew(heading=180.0):
    return [(rig.turned(rig.crew(ba_obj), heading), MAN)]


def clip(meshes, axis, lo=-99.0, hi=99.0):
    """обрезать детали слоем lo <= p[axis] <= hi — разрез без обрезки камерой."""
    res = {}
    for name, (v, t) in meshes.items():
        pts, tris = [], []
        for tri in t:
            poly = [v[i] for i in tri]
            for sign, lim in ((1, lo), (-1, -hi)):
                new = []
                for i, a in enumerate(poly):
                    b = poly[(i + 1) % len(poly)]
                    da, db = sign * a[axis] - lim, sign * b[axis] - lim
                    if da >= 0:
                        new.append(a)
                    if (da < 0) != (db < 0) and da != db:
                        new.append(a + (b - a) * (da / (da - db)))
                poly = new
                if len(poly) < 3:
                    break
            if len(poly) >= 3:
                b0 = len(pts)
                pts.extend(poly)
                tris.append(tuple(range(b0, len(pts))))
        if tris:
            res[name] = (pts, tris)
    return res


def cut(layers, axis, lo=-99.0, hi=99.0):
    return [(clip(m, axis, lo, hi), c) for m, c in layers]


scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.5, 1.4
sh.show_shadows, sh.shadow_intensity = True, 0.28
scene.display.light_direction = (0.35, -0.45, 0.82)
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_start, cam.data.clip_end = 0.05, 100
META = {}
B = lambda p: Vector((p[0], -p[2], p[1]))


def render(tag, layers, size):
    objs = []
    for meshes, color in layers:
        pts, faces = [], []
        for v, t in meshes.values():
            b = len(pts)
            pts.extend(B(p) for p in v)
            faces.extend([b + i for i in x] for x in t)
        me = bpy.data.meshes.new('m')
        me.from_pydata(pts, [], faces)
        me.shade_smooth()                                     # как в игре: рёбра острые с 40 градусов (shapes.SHARP)
        me.set_sharp_from_angle(angle=math.radians(40))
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


def persp(tag, layers, pos, target, lens=60, size=(1200, 820)):
    if only and not any(tag.startswith(t) for t in only):
        return
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    render(tag, layers, size)


def ortho(tag, layers, view, centre, size, S=360):
    if only and not any(tag.startswith(t) for t in only):
        return
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
               'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1))}[view]
    f, u = Vector(fwd), Vector(up)
    m = Matrix((f.cross(u), u, -f)).transposed().to_4x4()
    m.translation = B(centre) - f * 25
    cam.matrix_world = m
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(size)
    render(tag, layers, (round(size[0] * S), round(size[1] * S)))
    META[tag] = {'view': view, 'c': list(centre), 'w': size[0], 'h': size[1], 'S': S}


# 1. миномёт и образец одними ракурсами (камера для своего сдвинута вместе с узлом)
ref_m = [(ba(lambda p: p == 'aniim_turret_0'), DISC), (ba(lambda p: p in BA_MORTAR[1:]), STEEL)]
for tag, pos in (('fl', (2.0, 3.0, -0.2)), ('fr', (-2.0, 3.0, -0.2)), ('rl', (2.1, 3.0, -3.7)), ('rr', (-2.1, 3.0, -3.7)),
                 ('left', (3.4, 1.9, -1.85)), ('high', (0.6, 4.4, -3.2))):
    persp('m_%s_ref' % tag, ref_m, pos, (0, 1.89, -1.9), 43, (900, 800))
    persp('m_%s_our' % tag, mortar(), (pos[0], pos[1], pos[2] + DZ), (0, 1.89, -1.9 + DZ), 43, (900, 800))
for view, c, size in (('left', (0, 1.8, -1.9), (2.2, 2.1)), ('rear', (0, 1.8, -1.9), (1.8, 2.1)), ('top', (0, 1.8, -1.9), (2.2, 1.7))):
    ortho('ov_%s_ref' % view, ref_m, view, (c[0], c[1], c[2] - DZ), size, 420)
    ortho('ov_%s_our' % view, mortar(), view, c, size, 420)

# 2. машина с раскрытыми створками и расчётом рядом с образцом
hull = [(HULL, BODY)]
ref_v = [(ba(lambda p: p not in BA_MORTAR + ('Lhatch', 'Rhatch', 'crew', 'Mina')), BODY),
         (ba(lambda p: p == 'aniim_turret_0'), DISC), (ba(lambda p: p in BA_MORTAR[1:]), STEEL),
         (ba(lambda p: p in ('Lhatch', 'Rhatch')), HATCH), (ba(lambda p: p == 'crew'), MAN)]
our_v = hull + mortar() + hatches(OPEN) + crew()
for tag, pos, target, lens in (('rear', (-3.6, 5.4, -7.2), (0, 2.0, -1.9), 55), ('front', (4.6, 5.0, 3.0), (0, 2.0, -1.9), 55),
                               ('side', (9.0, 2.6, -1.4), (0, 1.9, -1.4), 60)):
    persp('v_%s_ref' % tag, ref_v, pos, target, lens)
    persp('v_%s_our' % tag, our_v, pos, target, lens)
ortho('v_top_ref', ref_v, 'top', (0, 2.0, -1.8), (4.6, 3.6), 260)
ortho('v_top_our', our_v, 'top', (0, 2.0, -1.8), (4.6, 3.6), 260)
ortho('v_back_ref', ref_v, 'rear', (0, 2.0, -1.8), (4.4, 3.4), 260)
ortho('v_back_our', our_v, 'rear', (0, 2.0, -1.8), (4.4, 3.4), 260)

# 3. створки закрыты: снаружи и разрезы с походной копией
stow = [(pick('mortar_base'), DISC), (pick('stowed'), STEEL)]
closed = hull + hatches(0) + stow
persp('c_rear', closed, (-3.6, 5.4, -7.2), (0, 1.8, -1.9), 55)
persp('c_front', closed, (4.6, 5.0, 3.0), (0, 1.8, -1.9), 55)
ortho('c_top', closed, 'top', (0, 2.0, -1.8), (4.6, 3.0), 260)
ortho('s_side', cut(hull + hatches(0), 0, hi=-0.0) + stow, 'left', (0, 1.6, -2.0), (3.8, 2.0), 340)
ortho('s_rear', cut(hull + hatches(0), 2, lo=-2.45) + stow, 'rear', (0, 1.6, -2.0), (3.0, 2.0), 340)
persp('s_in', cut(hull + hatches(0), 0, hi=0.55) + stow, (4.6, 2.9, -4.2), (0, 1.5, -2.0), 60)

# 4. возвышение в разрезе и курсы
half = cut(hull + hatches(OPEN), 0, hi=0.72)
for el in (47, 64, 85):
    ortho('e_%d' % el, half + mortar(el), 'left', (0, 1.95, -1.9), (3.4, 2.8), 320)
    ortho('e_crew_%d' % el, half + mortar(el) + crew(), 'left', (0, 2.05, -1.9), (3.4, 3.0), 320)
for h in (0, 90, 180, 270):
    persp('h_%03d' % h, hull + hatches(OPEN) + mortar(47, h), (-3.0, 5.6, -5.4), (0, 1.9, -1.8), 62)
    persp('hc_%03d' % h, hull + hatches(OPEN) + mortar(64, h) + crew(h), (-3.0, 5.6, -5.4), (0, 2.1, -1.8), 58)
    ortho('ht_%03d' % h, hull + hatches(OPEN) + mortar(47, h) + crew(h), 'top', (0, 2.0, -1.9), (3.0, 3.2), 260)

# 5. виды для точек осей (без створок: в позе ствола 64° они пересекали бы его на картинке; петли на месте)
axes_layers = mortar() + [(pick('hinge_base'), DISC)]
ortho('p_left', axes_layers, 'left', (0, 1.8, -2.05), (2.8, 2.2), 420)
ortho('p_rear', axes_layers, 'rear', (0, 1.8, -2.05), (2.4, 2.2), 420)
ortho('p_top', axes_layers, 'top', (0, 1.8, -2.1), (2.8, 2.4), 420)

path = os.path.join(out, 'meta.json')
if os.path.isfile(path):
    META = {**json.load(open(path)), **META}
json.dump(META, open(path, 'w'))
print('RENDERS DONE')
