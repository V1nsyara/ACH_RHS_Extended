# Этап 0: замеры RHS M1097A2, башни Avenger из Arma 2 и образца Broken Arrow в одной системе координат.
# blender -b --factory-startup -P stage0_measure.py -- <папка obj доноров> <папка ba/obj> <башня LAV-AD turret.obj> <выход>
# Система: X влево, Y вверх от земли, Z вперёд (метры) — MLOD RHS с развёрнутым Z.
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

obj_dir, ba_dir, lav_ad, out = sys.argv[sys.argv.index('--') + 1:][:4]
os.makedirs(os.path.join(out, 'ortho'), exist_ok=True)


def load(path):
    v, faces, name, mtl = [], [], '', ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif line.startswith('f '):
            faces.append((name, mtl, [int(c.split('/')[0]) - 1 for c in line.split()[1:]]))
    return np.array(v), faces


part = lambda f: f[0].split('|')
r3 = lambda a: [round(float(x), 3) for x in a]


def bounds(v, faces):
    p = v[sorted({i for f in faces for i in f[2]})]
    return [r3(p.min(0)), r3(p.max(0))]


rv, rf = load(os.path.join(obj_dir, 'rhs_res1.obj'))
av, af = load(os.path.join(obj_dir, 'a2_res1.obj'))
gv, gf = load(os.path.join(obj_dir, 'a2_gunner.obj'))
rj = json.load(open(os.path.join(obj_dir, 'rhs_res1.json'), encoding='utf-8'))
aj = json.load(open(os.path.join(obj_dir, 'a2_res1.json'), encoding='utf-8'))
BA = {}
for k in ('hull_avenger', 'turret_avenger'):
    v, f = load(os.path.join(ba_dir, k + '.obj'))
    f = [x for x in f if part(x)[1] == '01' and part(x)[-1] != 'off' and not part(x)[2].startswith(('lod_1', 'lod_2'))]
    BA[k] = [v, f, json.load(open(os.path.join(ba_dir, k + '.json'), encoding='utf-8'))['nodes']]
node = lambda k, tail: np.array(next(n for n in BA[k][2] if n['path'].endswith(tail))['pos'])

R = {}
# ---------- совмещение по осям колёс (середина базы, среднее по высоте) ----------
rw = np.array([np.mean(rj['memory'][n], 0) for n in ('axis_wheel_1_1', 'axis_wheel_3_1')])
aw = np.array([np.mean(aj['memory'][n], 0) for n in ('wheel_1_1_axis', 'wheel_1_2_axis')])
bw = np.array([node('hull_avenger', 'L002/LR002'), node('hull_avenger', 'L003/LR002')])
R['wheelbase'] = {n: round(float(w[0, 2] - w[1, 2]), 3) for n, w in (('rhs', rw), ('a2', aw), ('ba', bw))}
R['track_half'] = {'rhs': round(float(abs(rw[:, 0]).mean()), 3), 'a2': round(float(abs(aw[:, 0]).mean()), 3),
                   'ba': round(float(abs(bw[:, 0]).mean()), 3)}
SA = np.array([0, *(rw[:, 1:].mean(0) - aw[:, 1:].mean(0))])
SB = np.array([0, *(rw[:, 1:].mean(0) - bw[:, 1:].mean(0))])
# у Avenger важна посадка на кузов: дополнительно сдвиг по задней оси
SA_rear = np.array([0, SA[1], rw[1, 2] - aw[1, 2]])
R['shift_a2'], R['shift_a2_rear'], R['shift_ba'] = r3(SA), r3(SA_rear), r3(SB)
av = av + SA
gv = gv + SA
for k in BA:
    BA[k][0] = BA[k][0] + SB
mem = lambda n: np.mean(aj['memory'][n], 0) + SA
AX = mem('osaveze')
EL = mem('osahlavne')
R['axes'] = {'a2_turret': r3(AX), 'a2_elevation': r3(EL), 'a2_mg': r3(mem('machinegun')), 'a2_gunnerview': r3(mem('gunnerview')),
             'a2_gunner_proxy': r3(np.array(next(p for p in aj['proxies'] if 'gunner' in p['name'])['pts'][0]) + SA),
             'ba_turret': r3(node('turret_avenger', 'body/turret_0') + SB),
             'ba_elevation': r3(node('turret_avenger', 'turret_0/weapon_0_1') + SB),
             'rhs_rear_axle_z': round(float(rw[1, 2]), 3)}

grp = lambda faces, *names: [f for f in faces if part(f)[1] in names]
A_base, A_gun = grp(af, 'otocvez'), grp(af, 'otochlaven', 'stinger_01', 'stinger_02')
A_hull = [f for f in af if f not in A_base and f not in A_gun] if len(af) < 100 else \
    [f for f in af if part(f)[1] not in ('otocvez', 'otochlaven', 'stinger_01', 'stinger_02')]
B_h = [f for f in BA['hull_avenger'][1] if not part(f)[2].startswith('lod_')]
B_tb = [f for f in BA['turret_avenger'][1] if part(f)[2] == 'Stinger_8' and part(f)[3] != 'weapon_0_1']
B_tg = [f for f in BA['turret_avenger'][1] if part(f)[2] == 'Stinger_8' and part(f)[3] == 'weapon_0_1']
bhv, btv = BA['hull_avenger'][0], BA['turret_avenger'][0]
R_chassis = [f for f in rf if part(f)[1] != '2drtarp_2']        # тент кузова снимается, тент кабины остаётся
tri = lambda fs: sum(len(f[2]) - 2 for f in fs)
R['tris'] = {'a2_base': tri(A_base), 'a2_gun': tri(A_gun), 'ba_base': tri(B_tb), 'ba_gun': tri(B_tg), 'rhs_all': tri(rf)}
R['bounds'] = {'a2_base': bounds(av, A_base), 'a2_gun': bounds(av, A_gun), 'ba_base': bounds(btv, [f for f in B_tb if 'ntenna' not in part(f)[3]]),
               'ba_gun': bounds(btv, B_tg), 'rhs': bounds(rv, R_chassis), 'ba_hull': bounds(bhv, B_h)}
for n in sorted({part(f)[1] for f in rf}):
    R['bounds']['rhs:' + n] = bounds(rv, grp(rf, n))


def bvh(v, faces):
    return BVHTree.FromPolygons([Vector(p) for p in v], [(f[2][0], f[2][i], f[2][i + 1]) for f in faces for i in range(1, len(f[2]) - 1)])


# ---------- кузов: высота пола и бортов ----------
def height(tree, x, z, top=1.95):
    h = tree.ray_cast(Vector((x, top, z)), Vector((0, -1, 0)))[0]
    return round(h.y, 3) if h else None


t_rhs, t_a2h, t_bah = bvh(rv, R_chassis), bvh(av, A_hull), bvh(bhv, B_h)
R['bed'] = [{'z': z, 'x': x, 'rhs': height(t_rhs, x, z), 'a2': height(t_a2h, x, z), 'ba': height(t_bah, x, z)}
            for z in (-0.5, -0.8, -1.1, -1.5, -1.9, -2.2) for x in (0.0, 0.4, 0.8, 1.0)]
R['cab_top'] = {n: height(t, 0.3, 0.2, 4) for n, t in (('rhs', t_rhs), ('a2', t_a2h), ('ba', t_bah))}


# ---------- вращение башни Arma 2 на кузове RHS ----------
def rot_y(p, c, deg):
    a = math.radians(deg)
    q = p - c
    return np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + c


def rot_x(p, c, deg):                      # положительный угол поднимает нос
    a = math.radians(deg)
    q = p - c
    return np.stack([q[:, 0], q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), -q[:, 1] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + c


names = sorted({part(f)[1] for f in R_chassis})
trees = {n: bvh(rv, grp(R_chassis, n)) for n in names}
R['fit'] = {}
for lift in (0.0, 0.05, 0.1, 0.15):
    off = np.array([0, lift, 0])
    res = {'base': {}, 'gun0': {}, 'min_elev': {}}
    for deg in range(0, 360, 10):
        tb = bvh(rot_y(av + off, AX, deg), A_base)
        tg = bvh(rot_y(av + off, AX, deg), A_gun)
        for n, t in trees.items():
            if tb.overlap(t):
                res['base'].setdefault(n, []).append(deg)
            if tg.overlap(t):
                res['gun0'].setdefault(n, []).append(deg)
    if lift == 0.0:
        for deg in range(0, 360, 15):
            for e in range(-10, 11, 2):
                p = rot_y(rot_x(av, EL, e), AX, deg)
                if not any(bvh(p, A_gun).overlap(t) for t in trees.values()):
                    res['min_elev'][deg] = e
                    break
            else:
                res['min_elev'][deg] = None
    R['fit'][str(lift)] = res
p = av[sorted({i for f in A_base + A_gun for i in f[2]})]
rr = np.hypot(p[:, 0] - AX[0], p[:, 2] - AX[2])
R['sweep_radius'] = [{'y': round(float(y), 2), 'r': round(float(rr[(p[:, 1] >= y) & (p[:, 1] < y + .2)].max()), 3)}
                     for y in np.arange(0.8, 3.4, 0.2) if ((p[:, 1] >= y) & (p[:, 1] < y + .2)).any()]
json.dump(R, open(os.path.join(out, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False))

# ---------- рендеры ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mesh_obj(name, v, faces, color):
    me = bpy.data.meshes.new(name)
    used = sorted({i for f in faces for i in f[2]})
    remap = {i: k for k, i in enumerate(used)}
    me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[remap[i] for i in f[2]] for f in faces])
    o = bpy.data.objects.new(name, me)
    o.color = (*color, 1)
    scene.collection.objects.link(o)
    return o


GREY, RED, BLUE, SAND, GREEN = (.52, .55, .52), (.8, .28, .2), (.12, .4, .82), (.62, .52, .35), (.3, .5, .3)
rhs_o = [mesh_obj('rhs', rv, [f for f in R_chassis if part(f)[1] != '2drtarp_1'], GREY),
         mesh_obj('rhs_cabtop', rv, grp(rf, '2drtarp_1'), SAND)]
a2_h = [mesh_obj('a2_hull', av, A_hull, GREEN)]
a2_t = [mesh_obj('a2_base', av, A_base, RED), mesh_obj('a2_gun', av, A_gun, BLUE)]
ba_h = [mesh_obj('ba_hull', bhv, B_h, GREY)]
ba_t = [mesh_obj('ba_base', btv, B_tb, RED), mesh_obj('ba_gun', btv, B_tg, BLUE)]
lv, lf = load(lav_ad)
lav_t = [mesh_obj('lav_ad', lv, lf, SAND)]
every = rhs_o + a2_h + a2_t + ba_h + ba_t + lav_t
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam


def shot(name, objs, pos, target, size, ortho=None, lens=60):
    for o in every:
        o.hide_render = o not in objs
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    fwd = (Vector(target) - Vector(pos)).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = Vector(pos)
    cam.matrix_world = m
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, 'ortho', name + '.png')
    bpy.ops.render.render(write_still=True)


for tag, objs in {'ba': ba_h + ba_t, 'a2': a2_h + a2_t, 'fit': rhs_o + a2_t, 'rhs': rhs_o}.items():
    shot(tag + '_side', objs, (25, 0, 1.6), (0, 0, 1.6), (1200, 760), ortho=6.0)
    shot(tag + '_top', objs, (0, 0, 25), (0, 0, 1.6), (1200, 640), ortho=6.0)
    shot(tag + '_q_front', objs, (6.5, -8, 5), (0, 0.3, 1.3), (1200, 850))
    shot(tag + '_q_rear', objs, (-6, 8.5, 5), (0, 0.6, 1.4), (1200, 850))
c = lambda a, y: (float(a[0]), float(-a[2]), y)
for tag, objs, t in (('t_a2', a2_t, c(AX, 2.15)), ('t_ba', ba_t, c(np.array(R['axes']['ba_turret']), 2.15))):
    shot(tag + '_front', objs, (t[0] + 2.8, t[1] - 4.2, 3.4), t, (1000, 850), lens=62)
    shot(tag + '_rear', objs, (t[0] - 2.8, t[1] + 4.2, 3.4), t, (1000, 850), lens=62)
b = np.array(bounds(lv, lf)).mean(0)
t = (float(b[0]), float(-b[2]), float(b[1]))
shot('t_lav_front', lav_t, (t[0] + 3.3, t[1] - 5, t[2] + 1.4), t, (1000, 850), lens=62)
shot('t_lav_rear', lav_t, (t[0] - 3.3, t[1] + 5, t[2] + 1.4), t, (1000, 850), lens=62)
print('renders done')
