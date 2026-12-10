# Этап 0: замеры RHS M1126 и образца MGS в одной системе координат + ортогональные рендеры.
# blender -b --factory-startup -P stage0_measure.py -- <src/source> <rhs res1.obj> <выход>
# Система: X влево, Y вверх от земли, Z вперёд (метры). Это MLOD RHS с развёрнутым Z.
# Образец переносится в неё сдвигом (0, -0.05, -0.10).
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

src, rhs_obj, out = sys.argv[sys.argv.index('--') + 1:][:3]
os.makedirs(os.path.join(out, 'ortho'), exist_ok=True)
SHIFT = np.array([0.0, -0.05, -0.10])


def load(path, shift=0.0):
    """OBJ -> вершины и грани [(объект, материал, [индексы])]."""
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
    return np.array(v) + shift, faces


rv, rf = load(rhs_obj)
hv, hf = load(os.path.join(src, 'obj', 'hull.obj'), SHIFT)
tv, tf = load(os.path.join(src, 'obj', 'turret_m2.obj'), SHIFT)
rf = [f for f in rf if f[0] != 'rhs|muzzleflash']


def part(name):
    return name.split('|')


hf = [f for f in hf if part(f[0])[1] == '01' and not part(f[0])[2].startswith('Armor')]
tf = [f for f in tf if part(f[0])[1] == '01']
ba_chassis = [f for f in hf if part(f[0])[2] == 'Chassis']

nodes = {}
for n in json.load(open(os.path.join(src, 'obj', 'turret_m2.json'), encoding='utf-8'))['nodes']:
    nodes[n['path'].split('/')[-1]] = (np.array(n['pos']) + SHIFT).tolist()
RING = np.array(nodes['turret_0'])           # ось погона
TRUN = np.array(nodes['weapon_0_1'])         # ось цапф
R = {'nodes': {k: [round(a, 3) for a in nodes[k]] for k in
               ('turret_0', 'turret_0_0', 'weapon_0', 'weapon_0_1', 'recoil_0_0', 'shell_spawn_0_0',
                'scope_00', 'M240C_coax_clean', 'eject_point')}}


def verts_of(v, faces):
    return v[sorted({i for f in faces for i in f[2]})]


def bounds(v, faces):
    p = verts_of(v, faces)
    return [[round(float(a), 3) for a in p.min(0)], [round(float(a), 3) for a in p.max(0)]]


def tris_of(faces):
    return [(f[2][0], f[2][i], f[2][i + 1]) for f in faces for i in range(1, len(f[2]) - 1)]


def bvh(v, faces):
    return BVHTree.FromPolygons([Vector(p) for p in v], tris_of(faces))


# ---------- карты высот (вид сверху) ----------
STEP = 0.02
XS = np.arange(-1.8, 1.8 + 1e-9, STEP)
ZS = np.arange(-4.0, 4.2 + 1e-9, STEP)


def heightmap(tree):
    h = np.full((len(ZS), len(XS)), np.nan)
    down = Vector((0, -1, 0))
    for i, z in enumerate(ZS):
        for j, x in enumerate(XS):
            hit = tree.ray_cast(Vector((x, 6.0, z)), down)
            if hit[0] is not None:
                h[i, j] = hit[0].y
    return h


SKIN = ('hull_co', 'slat_co')                # текстуры обшивки RHS
rhs_skin = [f for f in rf if any(k in f[1] for k in SKIN) and f[0] in ('rhs|camo_1', 'rhs|camo_3', 'rhs|rest')]
rhs_nocrows = [f for f in rf if f[0] != 'rhs|camo_4']
maps = {
    'rhs_skin': heightmap(bvh(rv, rhs_skin)),
    'rhs_all': heightmap(bvh(rv, rhs_nocrows)),
    'ba': heightmap(bvh(hv, ba_chassis)),
}
np.savez_compressed(os.path.join(out, 'maps.npz'), xs=XS, zs=ZS, **maps)

# ---------- профиль крыши и ширина ----------
stations = [2.6, 2.0, 1.4, 0.8, 0.3, 0.0, -0.4, -0.87, -1.3, -1.8, -2.3, -2.8, -3.1]


def strip(h, z, xlim):
    i = int(np.argmin(abs(ZS - z)))
    band = h[max(i - 2, 0):i + 3][:, abs(XS) <= xlim]
    band = band[~np.isnan(band)]
    return round(float(np.median(band)), 3) if band.size else None


R['roof'] = [{'z': z, 'rhs': strip(maps['rhs_skin'], z, 0.9), 'ba': strip(maps['ba'], z, 0.9)} for z in stations]


def half_width(tree, y, z):
    res = []
    for s in (1, -1):
        hit = tree.ray_cast(Vector((s * 4.0, y, z)), Vector((-s, 0, 0)))
        res.append(abs(hit[0].x) if hit[0] is not None else None)
    return None if None in res else round(res[0] + res[1], 3)


t_rhs, t_ba = bvh(rv, rhs_skin), bvh(hv, ba_chassis)
R['width'] = [{'y': y, 'z': z, 'rhs': half_width(t_rhs, y, z), 'ba': half_width(t_ba, y, z)}
              for y in (1.2, 1.5, 1.75) for z in (1.4, 0.0, -1.3, -2.3)]

wheel_ba = []
for i in range(1, 5):
    fs = [f for f in hf if part(f[0])[3] == 'LR%03d' % i]
    b = bounds(hv, fs)
    wheel_ba.append({'z': round((b[0][2] + b[1][2]) / 2, 3), 'y': round((b[0][1] + b[1][1]) / 2, 3),
                     'd': round(b[1][1] - b[0][1], 3), 'x_in': b[0][0], 'x_out': b[1][0]})
wheel_rhs = []
for i in range(1, 5):
    fs = [f for f in rf if f[0] == 'rhs|wheel_1_%d_damage' % i]
    b = bounds(rv, fs)
    wheel_rhs.append({'z': round((b[0][2] + b[1][2]) / 2, 3), 'y': round((b[0][1] + b[1][1]) / 2, 3),
                      'd': round(b[1][1] - b[0][1], 3), 'x_in': b[0][0], 'x_out': b[1][0]})
R['wheels'] = {'rhs': wheel_rhs, 'ba': wheel_ba}
R['hull_bounds'] = {'rhs_skin': bounds(rv, rhs_skin), 'ba': bounds(hv, [f for f in ba_chassis if part(f[0])[3] == 'body'])}

# точки на поверхности с шагом step
def sample(v, faces, step=0.03):
    pts = []
    for a, b, c in tris_of(faces):
        A, B, C = v[a], v[b], v[c]
        n = max(1, int(max(np.linalg.norm(B - A), np.linalg.norm(C - A), np.linalg.norm(C - B)) / step))
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
        m = i + j <= n
        u, w = i[m] / n, j[m] / n
        pts.append(A + np.outer(u, B - A) + np.outer(w, C - A))
    return np.concatenate(pts)


# ---------- башня ----------
gun_mesh = lambda f: part(f[0])[2] == 'Turret'
groups = {}
for f in tf:
    p = part(f[0])
    groups.setdefault(p[3] if p[2] == 'Turret' else p[2], []).append(f)
R['turret_parts'] = {k: {'faces': len(v), 'bounds': bounds(tv, v)} for k, v in groups.items()}
R['turret_bounds'] = bounds(tv, [f for f in tf if gun_mesh(f)])
base = verts_of(tv, groups['turret_0'])
low = base[base[:, 1] < base[:, 1].min() + 0.06]
ring_r = float(np.hypot(low[:, 0] - RING[0], low[:, 2] - RING[2]).max())
R['ring_radius'] = round(ring_r, 3)
barrel = verts_of(tv, groups['recoil_0_0'])
R['muzzle_z'] = round(float(barrel[:, 2].max()), 3)
prof = []
bp = sample(tv, groups['recoil_0_0'], 0.02)
for z in (0.9, 1.7, 2.4, 3.2):                # диаметр: медиана расстояний от оси в сечении
    p = bp[abs(bp[:, 2] - z) < 0.03]
    prof.append([z, round(float(2 * np.median(np.hypot(p[:, 0], p[:, 1] - TRUN[1]))), 3) if len(p) else None])
R['barrel'] = prof


# ---------- что мешает башне ----------


rot = sample(tv, [f for f in tf if gun_mesh(f)])
rad = np.hypot(rot[:, 0] - RING[0], rot[:, 2] - RING[2])
RSTEP = 0.05
env = np.full(int(rad.max() / RSTEP) + 2, np.inf)
np.minimum.at(env, (rad / RSTEP).astype(int), rot[:, 1])
R['envelope'] = [[round(i * RSTEP, 2), round(float(h), 3)] for i, h in enumerate(env) if np.isfinite(h)]

GX, GZ = np.meshgrid(XS, ZS)
grad = np.hypot(GX - RING[0], GZ - RING[2])
emap = np.where(grad < rad.max(), env[np.minimum((grad / RSTEP).astype(int), len(env) - 1)], np.inf)
np.save(os.path.join(out, 'envmap.npy'), emap)
for k in maps:
    d = maps[k] - emap
    m = np.nan_to_num(d, nan=-1.0) > 0.005
    R.setdefault('intrusion', {})[k] = {'area_m2': round(float(m.sum()) * STEP * STEP, 2),
                                        'max_m': round(float(np.nanmax(np.where(m, d, np.nan))), 3) if m.any() else 0}

# острова RHS (связные куски), пересекающие объём под башней
parent = list(range(len(rv)))


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


# сварка совпадающих точек: острова по геометрии, а не по номерам вершин
key = {}
weld = [key.setdefault(tuple(np.round(p, 4)), i) for i, p in enumerate(rv)]
for _, _, idx in rf:
    for i in idx[1:]:
        parent[find(weld[i])] = find(weld[idx[0]])
islands = {}
for f in rf:
    islands.setdefault(find(weld[f[2][0]]), []).append(f)
found, flag = [], {}
skin_ids = {id(f) for f in rhs_skin}
ZLOW = 0.35                                   # назад от этого z крыша образца ниже крыши RHS


def ba_height(x, z):
    j = np.clip(np.round((x - XS[0]) / STEP).astype(int), 0, len(XS) - 1)
    i = np.clip(np.round((z - ZS[0]) / STEP).astype(int), 0, len(ZS) - 1)
    return maps['ba'][i, j]


def above_new_roof(p):
    h = ba_height(p[:, 0], p[:, 2])
    return (p[:, 2] < ZLOW) & (p[:, 1] > 1.85) & (p[:, 1] > np.nan_to_num(h, nan=9.0) + 0.03)


for k, fs in islands.items():
    p = sample(rv, fs, 0.05)
    r_ = np.hypot(p[:, 0] - RING[0], p[:, 2] - RING[2])
    # CROWS: свои выделения и дымы, плюс мелочь, висящая в его объёме выше крыши
    q = rv[[i for f in fs for i in f[2]]]
    crows = (sum(f[0] == 'rhs|camo_4' or f[0].startswith('rhs|vis_optic_crows') or 'galix' in f[1] for f in fs) > len(fs) / 2
             or (q[:, 1].min() > 2.3 and q[:, 0].min() > -0.95 and q[:, 0].max() < 0.1
                 and q[:, 2].min() > -0.5 and q[:, 2].max() < 1.35))
    duke = any(f[0] == 'rhs|camo_duke' for f in fs)        # антенна на пути ствола
    skin = sum(id(f) in skin_ids for f in fs) > len(fs) / 2
    high = above_new_roof(p)
    if crows:
        kind = 'crows'
        for f in fs:
            flag[id(f)] = kind
    elif duke:
        kind = 'move'
        for f in fs:
            flag[id(f)] = kind
    elif skin:
        c = np.array([rv[f[2]].mean(0) for f in fs])
        m = above_new_roof(c)
        for f, bad in zip(fs, m):
            if bad:
                flag[id(f)] = 'panel'
        if not m.any():
            continue
        kind = 'panel'
    elif high.any():
        kind = 'delete' if (high & (r_ < ring_r)).sum() > high.sum() / 2 else 'move'
        for f in fs:
            flag[id(f)] = kind
    else:
        continue
    found.append({'kind': kind, 'faces': len(fs), 'bounds': bounds(rv, fs),
                  'sel': sorted({f[0].split('|')[1] for f in fs}), 'tex': sorted({f[1] for f in fs})[:4]})
R['islands'] = sorted(found, key=lambda a: -a['faces'])

# ---------- склонение и возвышение орудия ----------
elev_faces = groups['weapon_0_1'] + groups['recoil_0_0']
gp = sample(tv, elev_faces, 0.03)
front = gp[gp[:, 2] > TRUN[2] + 0.7]
rear = gp[gp[:, 2] < TRUN[2] - 0.5]
after = maps['rhs_skin'].copy()
cut = (GZ < ZLOW) & ~np.isnan(after) & ~np.isnan(maps['ba'])
after[cut] = np.minimum(after[cut], maps['ba'][cut])


def collides(p, h, theta, phi):
    t, a = math.radians(theta), math.radians(phi)
    q = p - TRUN
    y = q[:, 1] * math.cos(t) + q[:, 2] * math.sin(t) + TRUN[1]
    z = q[:, 2] * math.cos(t) - q[:, 1] * math.sin(t) + TRUN[2]
    x = q[:, 0] + TRUN[0]
    dx, dz = x - RING[0], z - RING[2]
    X = RING[0] + dx * math.cos(a) + dz * math.sin(a)
    Z = RING[2] + dz * math.cos(a) - dx * math.sin(a)
    j = np.round((X - XS[0]) / STEP).astype(int)
    i = np.round((Z - ZS[0]) / STEP).astype(int)
    ok = (np.hypot(X - RING[0], Z - RING[2]) > ring_r + 0.03) & (i >= 0) & (i < len(ZS)) & (j >= 0) & (j < len(XS))
    d = y[ok] - h[i[ok], j[ok]]
    return bool(np.any(d[~np.isnan(d)] < 0.02))


AZ = list(range(0, 360, 15))
clear = {}
# все детали, кроме гнущихся антенн
full = heightmap(bvh(rv, [f for f in rhs_nocrows if not f[0].startswith('rhs|antenna')]))
for name, h in (('rhs', maps['rhs_skin']), ('rhs_lowered', after), ('full', full), ('ba', maps['ba'])):
    dep, ele = [], []
    for phi in AZ:
        best = None
        for k in range(0, 21):               # 0 .. -10 градусов
            if collides(front, h, -0.5 * k, phi):
                break
            best = -0.5 * k
        dep.append(best)
        best = None
        for k in range(0, 31):               # 0 .. +15
            if collides(rear, h, 0.5 * k, phi):
                break
            best = 0.5 * k
        ele.append(best)
    clear[name] = {'az': AZ, 'depression': dep, 'elevation': ele}
R['clearance'] = clear
json.dump(R, open(os.path.join(out, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('measure.json written')

# ---------- ортогональные рендеры ----------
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


GREY = (0.55, 0.58, 0.55)
sets = {
    'rhs': [mesh_obj('rhs', rv, rf, GREY)],
    'ba': [mesh_obj('bah', hv, hf, GREY), mesh_obj('bat', tv, tf, GREY)],
    'turret': [mesh_obj('tur', tv, tf, GREY)],
    'remove': [mesh_obj('keep', rv, [f for f in rf if id(f) not in flag], GREY)] +
              [mesh_obj(k, rv, [f for f in rf if flag.get(id(f)) == k], c)
               for k, c in (('crows', (0.8, 0.04, 0.03)), ('delete', (0.8, 0.04, 0.03)),
                            ('move', (0.95, 0.32, 0.0)), ('panel', (0.95, 0.72, 0.02)))
               if any(v_ == k for v_ in flag.values())],
}
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'

# вид: направление взгляда, «вверх» (оси Blender); u/v листа описаны в stage0_sheets.py
VIEWS = {'side': ((-1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
         'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1))}
# (центр в координатах модели x,y,z; ширина и высота кадра в метрах; пикс/м)
FRAMES = {
    'veh': {'S': 200, 'side': ((0, 2.0, 0.1), (8.4, 4.4)), 'top': ((0, 2.0, 0.1), (8.4, 4.2)),
            'front': ((0, 2.0, 0), (4.4, 4.4)), 'rear': ((0, 2.0, 0), (4.4, 4.4))},
    'tur': {'S': 280, 'side': ((0, 2.5, 0.6), (7.4, 2.2)), 'top': ((0, 2.5, 0.6), (7.4, 3.0)),
            'front': ((0, 2.5, 0), (3.0, 2.2)), 'rear': ((0, 2.5, 0), (3.0, 2.2))},
}
meta = {}
for set_name, objs in sets.items():
    frame = FRAMES['tur' if set_name == 'turret' else 'veh']
    for o in scene.collection.objects:
        if o.type == 'MESH':
            o.hide_render = o not in objs
    for view, (fwd, up) in VIEWS.items():
        if set_name == 'remove' and view not in ('top', 'side'):
            continue
        c, (w, h) = frame[view]
        f, u = Vector(fwd), Vector(up)
        rgt = f.cross(u)
        pos = Vector((c[0], -c[2], c[1])) - f * 25
        m = Matrix((rgt, u, -f)).transposed().to_4x4()
        m.translation = pos
        cam.matrix_world = m
        cam.data.ortho_scale = max(w, h)
        scene.render.resolution_x, scene.render.resolution_y = round(w * frame['S']), round(h * frame['S'])
        scene.render.filepath = os.path.join(out, 'ortho', '%s_%s.png' % (set_name, view))
        bpy.ops.render.render(write_still=True)
        meta['%s_%s' % (set_name, view)] = {'S': frame['S'], 'c': c, 'w': w, 'h': h}
json.dump(meta, open(os.path.join(out, 'ortho', 'meta.json'), 'w'))
print('renders done')
