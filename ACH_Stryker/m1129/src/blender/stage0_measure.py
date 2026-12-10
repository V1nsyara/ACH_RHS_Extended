# Этап 0: замеры RHS M1126 и образца M1129 (Broken Arrow) в одной системе координат.
# blender -b --factory-startup -P stage0_measure.py -- <образец hull.obj> <rhs res1.obj> <выход>
# Система: X влево, Y вверх от земли, Z вперёд (метры) — MLOD RHS с развёрнутым Z.
# Сдвиг образца подбирается сам (по осям колёс и профилю передней палубы).
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ba_obj, rhs_obj, out = sys.argv[sys.argv.index('--') + 1:][:3]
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


rv, rf = load(rhs_obj)
rf = [f for f in rf if f[0] != 'rhs|muzzleflash']
bv, bf = load(ba_obj)
bf = [f for f in bf if f[0].split('|')[1] == '01']
part = lambda f: f[0].split('|')


def verts_of(v, faces):
    return v[sorted({i for f in faces for i in f[2]})]


def bounds(v, faces):
    p = verts_of(v, faces)
    return [[round(float(a), 3) for a in p.min(0)], [round(float(a), 3) for a in p.max(0)]]


def centre(v, faces):
    b = np.array(bounds(v, faces))
    return (b[0] + b[1]) / 2


def tris_of(faces):
    return [(f[2][0], f[2][i], f[2][i + 1]) for f in faces for i in range(1, len(f[2]) - 1)]


def bvh(v, faces):
    return BVHTree.FromPolygons([Vector(p) for p in v], tris_of(faces))


# ---------- сдвиг образца по осям колёс ----------
R = {}
w_ba = [centre(bv, [f for f in bf if part(f)[2] == 'Chassis' and part(f)[3] == 'LR%03d' % i]) for i in range(1, 5)]
w_rhs = [centre(rv, [f for f in rf if f[0] == 'rhs|wheel_1_%d_damage' % i]) for i in range(1, 5)]
mid = [centre(bv, [f for f in bf if part(f)[3] == s]) for s in ('LR002', 'RR002')]
SHIFT = np.array([-(mid[0][0] + mid[1][0]) / 2,
                  float(np.mean([r[1] - b[1] for r, b in zip(w_rhs, w_ba)])),
                  float(np.mean([r[2] - b[2] for r, b in zip(w_rhs, w_ba)]))])
R['wheels_rhs'] = [[round(float(a), 3) for a in c] for c in w_rhs]
R['wheels_ba_raw'] = [[round(float(a), 3) for a in c] for c in w_ba]
R['shift_wheels'] = [round(float(a), 3) for a in SHIFT]

# по осям колёс сдвиг тот же, что у MGS (0; -0,05; -0,10): префабы BA стоят в одном начале координат.
# Подгонка по наклонной передней палубе не годится: в ней сдвиг по z и по y не разделяются.
body_ba = [f for f in bf if part(f)[2] == 'Chassis' and part(f)[3] == 'body']
skin_rhs = [f for f in rf if any(k in f[1] for k in ('hull_co', 'slat_co')) and f[0] in ('rhs|camo_1', 'rhs|camo_3', 'rhs|rest')]
t_rhs = bvh(rv, skin_rhs)


def heights(tree, xs, zs):
    h = np.full((len(zs), len(xs)), np.nan)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            hit = tree.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
            if hit[0] is not None:
                h[i, j] = hit[0].y
    return h


SHIFT = np.array([0.0, -0.05, -0.10])
R['shift'] = [round(float(a), 3) for a in SHIFT]
bv = bv + SHIFT
R['wheels_ba'] = [[round(float(a), 3) for a in (c + SHIFT)] for c in w_ba]
t_ba = bvh(bv, body_ba)

# ---------- узлы образца ----------
R['ba_parts'] = {}
groups = {}
for f in bf:
    p = part(f)
    groups.setdefault(p[2] + '/' + p[3] + ('|off' if p[-1] == 'off' else ''), []).append(f)
for k, fs in sorted(groups.items()):
    if not k.startswith('lod_'):
        R['ba_parts'][k] = {'faces': len(fs), 'bounds': bounds(bv, fs)}
nodes = json.load(open(ba_obj.replace('.obj', '.json'), encoding='utf-8'))['nodes']
R['ba_nodes'] = {}
for n in nodes:
    name = n['path']
    tail = name.split('/')[-1]
    if tail in ('turret_0', 'weapon_0', 'shell_spawn_0', 'recoil_0', 'turret_1', 'Lhatch', 'Rhatch', 'Lantenna',
                'Rantenna', 'M240C_box') and '/aniim' not in name and '/anim' not in name:
        R['ba_nodes'][name.replace('US_stryker_mc/root/body/', '')] = [round(float(a), 3) for a in np.array(n['pos']) + SHIFT]

# ---------- профиль крыши и ширина ----------
XS = np.arange(-1.8, 1.8 + 1e-9, 0.03)
ZS = np.arange(-4.0, 3.9 + 1e-9, 0.03)
noant = lambda fs: [f for f in fs if 'antenna' not in f[0].lower() and 'duke' not in f[0].lower()]
rhs_nocrows = noant([f for f in rf if f[0] != 'rhs|camo_4' and not f[0].startswith('rhs|vis_optic_crows')])
ba_static = noant([f for f in bf if part(f)[2] in ('Chassis', 'BaseArmor') and part(f)[3] == 'body'])
maps = {'rhs_skin': heights(t_rhs, XS, ZS), 'rhs_all': heights(bvh(rv, rhs_nocrows), XS, ZS),
        'ba_body': heights(t_ba, XS, ZS), 'ba_static': heights(bvh(bv, ba_static), XS, ZS)}
np.savez_compressed(os.path.join(out, 'maps.npz'), xs=XS, zs=ZS, **maps)


def strip(h, z, x0, x1):
    i = int(np.argmin(abs(ZS - z)))
    band = h[max(i - 1, 0):i + 2][:, (XS >= x0) & (XS <= x1)]
    band = band[~np.isnan(band)]
    return round(float(np.median(band)), 3) if band.size else None


stations = [2.6, 2.0, 1.4, 0.8, 0.4, 0.0, -0.4, -0.8, -1.2, -1.6, -2.0, -2.4, -2.8, -3.2]
R['roof_centre'] = [{'z': z, 'rhs': strip(maps['rhs_skin'], z, -0.4, 0.4), 'ba': strip(maps['ba_body'], z, -0.4, 0.4)} for z in stations]
R['roof_side'] = [{'z': z, 'rhs': strip(maps['rhs_skin'], z, 0.95, 1.2), 'ba': strip(maps['ba_body'], z, 0.95, 1.2)} for z in stations]


def half_width(tree, y, z):
    res = []
    for s in (1, -1):
        hit = tree.ray_cast(Vector((s * 4.0, y, z)), Vector((-s, 0, 0)))
        res.append(abs(hit[0].x) if hit[0] is not None else None)
    return None if None in res else round(res[0] + res[1], 3)


R['width'] = [{'y': y, 'z': z, 'rhs': half_width(t_rhs, y, z), 'ba': half_width(t_ba, y, z)}
              for y in (1.2, 1.5, 1.75, 2.0) for z in (1.4, 0.0, -1.3, -2.3, -3.0)]

# ---------- миномёт ----------
nd = {k.split('/')[-1] + ('' if k.count('/') < 2 or 'turret_1' not in k else '@cmd'): np.array(v) for k, v in R['ba_nodes'].items()}
TT = np.array(R['ba_nodes']['turret_0'])
TR = np.array(R['ba_nodes']['turret_0/weapon_0'])
MZ = np.array(R['ba_nodes']['turret_0/weapon_0/shell_spawn_0'])
d = MZ - TR
R['mortar'] = {'turntable_axis': TT.tolist(), 'trunnion': TR.tolist(), 'muzzle': MZ.tolist(),
               'muzzle_from_trunnion_m': round(float(np.linalg.norm(d)), 3),
               'elevation_deg': round(math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))), 1),
               'points': 'назад' if d[2] < 0 else 'вперёд'}
json.dump(R, open(os.path.join(out, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('measure.json written, shift', R['shift'], 'wheel fit', R['shift_wheels'])

# ---------- ортогональные и перспективные рендеры ----------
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


GREY = (0.52, 0.55, 0.52)
on = [f for f in bf if part(f)[-1] != 'off']
sel = lambda test: [f for f in on if test(part(f)[2], part(f)[3])]
MORTAR = ('aniim_turret_0', 'anim_weapon_0', 'anim_recoil_0', 'special', 'special_01')
ba_sets = [
    ('hull', sel(lambda m, b: m in ('Chassis', 'BaseArmor') and b not in MORTAR + ('Lhatch', 'Rhatch', 'turret_1')), GREY),
    ('mortar', sel(lambda m, b: (m == 'Chassis' and b in MORTAR) or m == 'Mina'), (0.85, 0.12, 0.05)),
    ('hatch', sel(lambda m, b: b in ('Lhatch', 'Rhatch')), (0.95, 0.65, 0.02)),
    ('cmdr', sel(lambda m, b: b == 'turret_1' or m == 'blast7'), (0.05, 0.35, 0.85)),
    ('crew', [f for f in on if part(f)[2] == 'lod_0'], (0.15, 0.55, 0.2)),
]
ba_objs = [mesh_obj('ba_' + n, bv, fs, c) for n, fs, c in ba_sets if fs]
rhs_obj_ = mesh_obj('rhs', rv, rf, GREY)
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam


def shot(path, objs, pos, target, size, ortho=None, up='Y', lens=60):
    for o in ba_objs + [rhs_obj_]:
        o.hide_render = o not in objs
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    cam.location = pos
    fwd = (Vector(target) - Vector(pos)).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    from mathutils import Matrix
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = Vector(pos)
    cam.matrix_world = m
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


S = 200
for tag, objs in (('ba', ba_objs), ('rhs', [rhs_obj_])):
    p = lambda n: os.path.join(out, 'ortho', '%s_%s.png' % (tag, n))
    shot(p('side'), objs, (25, -0.1, 2.0), (0, -0.1, 2.0), (round(8.4 * S), round(4.4 * S)), ortho=8.4)
    shot(p('top'), objs, (0, -0.1, 25), (0, -0.1, 2.0), (round(8.4 * S), round(4.2 * S)), ortho=8.4)
    shot(p('rear'), objs, (0, 25, 2.0), (0, 0, 2.0), (round(4.4 * S), round(4.4 * S)), ortho=4.4)
    shot(p('front'), objs, (0, -25, 2.0), (0, 0, 2.0), (round(4.4 * S), round(4.4 * S)), ortho=4.4)
    # Blender: X влево, -Y вперёд, Z вверх
    shot(p('q_front'), objs, (8.5, -10.5, 7.0), (0, 0.2, 1.5), (1600, 1000))
    shot(p('q_rear'), objs, (-7.5, 10.5, 7.5), (0, 0.6, 1.5), (1600, 1000))
inner = [o for o in ba_objs]
shot(os.path.join(out, 'ortho', 'ba_mortar_top.png'), inner, (-3.2, 6.0, 8.0), (0, 1.5, 1.8), (1600, 1100), lens=65)
# только миномёт и люди, без корпуса
only = [o for o in ba_objs if o.name != 'ba_hull']
shot(os.path.join(out, 'ortho', 'ba_mortar_side.png'), only, (25, 1.7, 2.0), (0, 1.7, 2.0), (1200, 1000), ortho=4.2)
shot(os.path.join(out, 'ortho', 'ba_mortar_rear.png'), only, (0, 25, 2.0), (0, 0, 2.0), (1200, 1000), ortho=4.2)
print('renders done')
