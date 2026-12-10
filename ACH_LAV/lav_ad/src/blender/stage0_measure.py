# Этап 0: замеры нашего LAV-25 и образца LAV-AD (Broken Arrow) в одной системе координат.
# blender -b --factory-startup -P stage0_measure.py -- <lav res1.obj (lav_obj.js)> <папка ba obj> <выход>
# Система: X влево, Y вверх от земли, Z вперёд (метры) — MLOD донора с развёрнутым Z.
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

lav_obj, ba_dir, out = sys.argv[sys.argv.index('--') + 1:][:3]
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
lv, lf = load(lav_obj)
lf = [f for f in lf if not part(f)[1].startswith('zasleh')]
BA = {}
for k in ('hull_ad', 'hull_25', 'turret_stinger', 'turret_hydra'):
    v, f = load(os.path.join(ba_dir, k + '.obj'))
    # только включённые меши ближнего LOD'а
    f = [x for x in f if part(x)[1] == '01' and part(x)[-1] != 'off' and part(x)[2] not in ('lod_1', 'lod_2', 'blast7')]
    nodes = json.load(open(os.path.join(ba_dir, k + '.json'), encoding='utf-8'))['nodes']
    BA[k] = (v, f, nodes)


def bounds(v, faces):
    p = v[sorted({i for f in faces for i in f[2]})]
    return [[round(float(a), 3) for a in p.min(0)], [round(float(a), 3) for a in p.max(0)]]


def centre(v, faces):
    b = np.array(bounds(v, faces))
    return (b[0] + b[1]) / 2


def node(k, tail):
    n = next(n for n in BA[k][2] if n['path'].rsplit('/', 1)[-1] == tail and 'DELETE' not in n['path'])
    return np.array(n['pos'])


R = {}
# ---------- сдвиг образца по осям колёс (ступицы) ----------
ours = np.array([[1.128, 0.521, z] for z in (1.684, 0.518, -0.817, -1.911)])     # точки Memory wheel_1_N_axis
R['shift'] = {}
for k in ('hull_ad', 'hull_25'):
    ba = np.array([node(k, 'LR%03d' % i) for i in range(1, 5)])
    s = np.array([0.0, float(np.mean(ours[:, 1] - ba[:, 1])), float(np.mean(ours[:, 2] - ba[:, 2]))])
    R['shift'][k] = [round(float(a), 3) for a in s]
    R['wheel_z_' + k] = [round(float(a), 3) for a in ba[:, 2] + s[2]]
    R['wheel_residual_z_' + k] = [round(float(a), 3) for a in ba[:, 2] + s[2] - ours[:, 2]]
R['wheel_z_lav'] = ours[:, 2].tolist()
SHIFT = np.array(R['shift']['hull_ad'])
for k in BA:
    v, f, nodes = BA[k]
    s = np.array(R['shift']['hull_25']) if k == 'hull_25' else SHIFT
    BA[k] = (v + s, f, nodes)

# ---------- оси ----------
R['axes'] = {
    'lav_turret_axis': [0.126, None, -0.758],
    'ba25_turret_0': [round(float(a), 3) for a in node('hull_25', 'turret_0') + R['shift']['hull_25']],
    'ba25_weapon_0_1': [round(float(a), 3) for a in node('hull_25', 'weapon_0_1') + R['shift']['hull_25']],
    'lav_gun_axis': [0.127, 2.386, -0.220],
}
for k in ('turret_stinger', 'turret_hydra'):
    for n in BA[k][2]:
        tail = n['path'].rsplit('/', 1)[-1]
        if '/root/' in n['path'] and (tail.startswith(('turret_0', 'weapon', 'Stinger', 'antenna'))):
            R['axes'][k + ':' + tail] = [round(float(a), 3) for a in np.array(n['pos']) + SHIFT]


def tris_of(faces):
    return [(f[2][0], f[2][i], f[2][i + 1]) for f in faces for i in range(1, len(f[2]) - 1)]


def bvh(v, faces):
    return BVHTree.FromPolygons([Vector(p) for p in v], tris_of(faces))


TURRET_LAV = ('recoilhlaven', 'otochlaven', 'otochlavenvelitele', 'otocvelitele', 'hatch_commander', 'hatch_gunner',
              'aerial_1', 'aerial_2', 'basket', 'damagevez', 'otocvez')
KIT_LAV = ('sparewheel_1', 'sparewheel_2', 'sparewheel_3', 'cied', 'cied_pole', 'backpacks_front_left',
           'backpacks_front_right', 'backpacks_rear_left', 'backpacks_rear_right', 'shovels', 'tow_rope', 'tools',
           'jerrycan_left', 'jerrycan_right', 'camonet_roll')
lav_hull = [f for f in lf if part(f)[1] not in TURRET_LAV]
lav_skin = [f for f in lf if part(f)[1] == 'hull']
lav_turret = [f for f in lf if part(f)[1] in TURRET_LAV]
R['bounds'] = {'lav_hull_skin': bounds(lv, lav_skin), 'lav_turret': bounds(lv, lav_turret)}
for k in BA:
    v, f, _ = BA[k]
    groups = {}
    for x in f:
        groups.setdefault(part(x)[2], []).append(x)
    R['bounds'][k] = {m: bounds(v, fs) for m, fs in groups.items() if not m.startswith('lod_')}
for b in sorted({part(f)[1] for f in lav_turret}):
    R['bounds']['lav:' + b] = bounds(lv, [f for f in lav_turret if part(f)[1] == b])

# ---------- профиль палубы и ширина ----------
XS = np.arange(-1.7, 1.7 + 1e-9, 0.03)
ZS = np.arange(-3.4, 3.3 + 1e-9, 0.03)


def heights(tree):
    h = np.full((len(ZS), len(XS)), np.nan)
    for i, z in enumerate(ZS):
        for j, x in enumerate(XS):
            hit = tree.ray_cast(Vector((x, 2.62, z)), Vector((0, -1, 0)))     # ниже крыши башни
            if hit[0] is not None:
                h[i, j] = hit[0].y
    return h


bav, baf, _ = BA['hull_ad']
ba_body = [f for f in baf if part(f)[3] == 'body']
t_lav, t_ba = bvh(lv, lav_skin), bvh(bav, ba_body)
maps = {'lav': heights(t_lav), 'ba_ad': heights(t_ba),
        'ba_25': heights(bvh(BA['hull_25'][0], [f for f in BA['hull_25'][1] if part(f)[3] == 'body']))}
np.savez_compressed(os.path.join(out, 'maps.npz'), xs=XS, zs=ZS, **maps)


def strip(h, z, x0, x1):
    i = int(np.argmin(abs(ZS - z)))
    band = h[max(i - 1, 0):i + 2][:, (XS >= x0) & (XS <= x1)]
    band = band[~np.isnan(band)]
    return round(float(np.median(band)), 3) if band.size else None


stations = [2.4, 1.8, 1.2, 0.6, 0.2, -0.2, -0.6, -1.0, -1.4, -1.8, -2.2, -2.6, -3.0]
for title, x0, x1 in (('deck_centre', -0.35, 0.35), ('deck_side', 0.8, 1.0)):
    R[title] = [dict(z=z, **{k: strip(m, z, x0, x1) for k, m in maps.items()}) for z in stations]


def half_width(tree, y, z):
    res = []
    for s in (1, -1):
        hit = tree.ray_cast(Vector((s * 4.0, y, z)), Vector((-s, 0, 0)))
        res.append(abs(hit[0].x) if hit[0] is not None else None)
    return None if None in res else round(res[0] + res[1], 3)


R['width'] = [{'y': y, 'z': z, 'lav': half_width(t_lav, y, z), 'ba_ad': half_width(t_ba, y, z)}
              for y in (1.2, 1.5, 1.8) for z in (1.4, 0.0, -1.0, -2.0, -2.6)]

# радиус, заметаемый вращающейся частью образца, по слоям высоты (от оси башни образца)
R['sweep'] = {}
for k in ('turret_stinger', 'turret_hydra'):
    v, f, _ = BA[k]
    ax = node(k, 'turret_0') + SHIFT
    p = v[sorted({i for x in f if not part(x)[2].startswith('lod_') and part(x)[2] != 'ArmoredTurret' for i in x[2]})]
    r = np.hypot(p[:, 0] - ax[0], p[:, 2] - ax[2])
    rows = []
    for y0 in np.arange(1.3, 3.9, 0.2):
        m = (p[:, 1] >= y0) & (p[:, 1] < y0 + 0.2)
        if m.any():
            rows.append({'y': round(float(y0), 2), 'rmax': round(float(r[m].max()), 3)})
    R['sweep'][k] = rows

# ---------- посадка башни образца на наш корпус ----------
# палуба у погона: наш LAV-25 против LAV-25 образца
LIFT = round(float(np.nanmedian(maps['lav'][(ZS > -1.2) & (ZS < -0.4)][:, abs(XS - 0.126) < 0.5])
                   - np.nanmedian(maps['ba_25'][(ZS > -1.2) & (ZS < -0.4)][:, abs(XS - 0.126) < 0.5])), 3)
ax_ad = node('turret_stinger', 'turret_0') + SHIFT
POS = {'A_ring_lav25': np.array([0.126 - ax_ad[0], LIFT, -0.758 - ax_ad[2]]),     # ось нашей башни LAV-25
       'B_as_sample': np.array([0.126 - ax_ad[0], LIFT, 0.0])}                     # ось по образцу (дальше к корме)
R['lift'] = LIFT
R['turret_offset'] = {k: [round(float(a), 3) for a in v] for k, v in POS.items()}
# пересечения вращающейся башни (без корзины ниже палубы и экипажа) с тем, что стоит на крыше, шаг 5 градусов
tv, tf, _ = BA['turret_stinger']
rot_faces = [x for x in tf if part(x)[2] in ('Turret', '8Stinger') and min(tv[i][1] for i in x[2]) > 1.97]
roof = {}
for f in lf:
    g = part(f)[1]
    if g in TURRET_LAV:
        continue
    if min(lv[i][1] for i in f[2]) > (2.09 if g == 'hull' else 2.02):
        roof.setdefault(g, []).append(f)
roof_t = {g: bvh(lv, fs) for g, fs in roof.items()}
R['sweep_hits'] = {}
for key, off in POS.items():
    axis = ax_ad + off
    hits = {}
    for deg in range(0, 360, 5):
        a = math.radians(deg)
        p = tv + off - axis
        q = np.stack([p[:, 0] * math.cos(a) + p[:, 2] * math.sin(a), p[:, 1],
                      -p[:, 0] * math.sin(a) + p[:, 2] * math.cos(a)], 1) + axis
        t = bvh(q, rot_faces)
        for g, tree in roof_t.items():
            if t.overlap(tree):
                hits.setdefault(g, []).append(deg)
    R['sweep_hits'][key] = {g: {'angles': len(v), 'from': v[0], 'to': v[-1],
                                'top_y': bounds(lv, roof[g])[1][1]} for g, v in sorted(hits.items())}

json.dump(R, open(os.path.join(out, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('measure.json written, shift', R['shift'], 'lift', LIFT)
print(json.dumps(R['sweep_hits'], ensure_ascii=False))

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


GREY, RED, BLUE, GREEN, YELLOW = (0.52, 0.55, 0.52), (0.85, 0.15, 0.08), (0.08, 0.38, 0.85), (0.15, 0.55, 0.2), (0.9, 0.65, 0.05)


def ba_objs(k, tag):
    v, f, _ = BA[k]
    sets = [
        ('turret', [x for x in f if part(x)[2] == 'Turret' and part(x)[3] != 'weapon_0_1' and not part(x)[3].startswith('weapon')], RED),
        ('weapon', [x for x in f if part(x)[2] == 'Turret' and part(x)[3].startswith('weapon')], YELLOW),
        ('pod', [x for x in f if part(x)[2] in ('8Stinger', 'Main')], BLUE),
        ('crew', [x for x in f if part(x)[2] == 'lod_0'], GREEN),
    ]
    return [mesh_obj(tag + n, v, fs, c) for n, fs, c in sets if fs]


hull_ad = [mesh_obj('ad_hull', bav, baf, GREY)]
tur = {k: ba_objs('turret_' + k, k + '_') for k in ('stinger', 'hydra')}
o_lav = [mesh_obj('lav_hull', lv, lav_hull, GREY), mesh_obj('lav_turret', lv, lav_turret, (0.62, 0.52, 0.35))]
o_skin = mesh_obj('lav_skin', lv, [f for f in lf if part(f)[1] not in TURRET_LAV + KIT_LAV], GREY)
mix = {}
for key, off in POS.items():
    mix[key] = [o_skin]
    for src in tur['stinger']:
        if src.name.endswith('crew'):
            continue
        o = src.copy()
        o.name = key + src.name
        o.location = (off[0], -off[2], off[1])
        scene.collection.objects.link(o)
        mix[key].append(o)
every = hull_ad + tur['stinger'] + tur['hydra'] + o_lav + [o_skin] + [o for m in mix.values() for o in m[1:]]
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


S = 200
sets = {'ad': hull_ad + tur['stinger'], 'lav': o_lav, 'mixA': mix['A_ring_lav25'], 'mixB': mix['B_as_sample']}
for tag, objs in sets.items():
    shot(tag + '_side', objs, (25, 0, 2.0), (0, 0, 2.0), (round(7.6 * S), round(4.8 * S)), ortho=7.6)
    shot(tag + '_top', objs, (0, 0, 25), (0, 0, 2.0), (round(7.6 * S), round(4.0 * S)), ortho=7.6)
    shot(tag + '_rear', objs, (0, 25, 2.2), (0, 0, 2.2), (round(4.0 * S), round(4.8 * S)), ortho=4.8)
    # Blender: X влево, -Y вперёд, Z вверх
    shot(tag + '_q_front', objs, (8.5, -10.5, 7.0), (0, 0.1, 1.8), (1400, 950))
    shot(tag + '_q_rear', objs, (-7.5, 10.5, 7.5), (0, 0.3, 1.8), (1400, 950))
ax = node('turret_stinger', 'turret_0') + SHIFT
c = (0, -ax[2], 2.4)
for k in ('stinger', 'hydra'):
    t = tur[k]
    shot(k + '_front', t, (3.6, c[1] - 5.2, 4.2), c, (1100, 900), lens=65)
    shot(k + '_rear', t, (-3.6, c[1] + 5.2, 4.6), c, (1100, 900), lens=65)
    shot(k + '_left', t, (25, c[1], 2.5), (0, c[1], 2.5), (1100, 900), ortho=3.8)
    shot(k + '_right', t, (-25, c[1], 2.5), (0, c[1], 2.5), (1100, 900), ortho=3.8)
    shot(k + '_front_o', t, (0, -25, 2.5), (0, 0, 2.5), (900, 900), ortho=3.4)
    shot(k + '_top', t, (0, c[1], 25), (0, c[1], 2.5), (1100, 900), ortho=3.8)
print('renders done')
