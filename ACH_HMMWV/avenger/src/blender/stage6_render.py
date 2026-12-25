# Этап 6: серые рендеры собранных LOD'ов, теней, геометрий, точек и поз костей. Читает JSON из stage6_dump.js.
# blender -b --factory-startup -P stage6_render.py -- <dump.json> <выход> [lods shadows geometry memory pose]
# Координаты — замеров (X влево, Y вверх, Z вперёд).
import json, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'ACH_LAV', 'lav_ad', 'src', 'blender'))
from scene import Scene

args = sys.argv[sys.argv.index('--') + 1:]
DUMP, OUT = args[:2]
todo = args[2:] or ['lods', 'shadows', 'geometry', 'memory', 'pose']
D = json.load(open(DUMP))['lods']
sc = Scene(OUT)
HULL, TUR = (0.40, 0.43, 0.41), (0.66, 0.68, 0.66)
GOLD = (0.80, 0.62, 0.30)
PAL = [(0.85, 0.35, 0.30), (0.30, 0.65, 0.85), (0.85, 0.75, 0.25), (0.45, 0.80, 0.40), (0.75, 0.45, 0.85), (0.90, 0.55, 0.25),
       (0.40, 0.85, 0.75), (0.90, 0.50, 0.65), (0.55, 0.55, 0.90), (0.70, 0.85, 0.35)]
INFO = {}
VIEWS = {
    'a': ((5.2, 4.2, 4.2), (0.0, 1.75, -0.75), 45),          # спереди слева
    'b': ((-5.0, 4.6, -6.0), (0.0, 1.70, -0.75), 45),        # сзади справа
}
SIZE = (900, 640)


def draw(L, color_of=None, skip=('proxy',), hide=()):
    v = np.array(L['v'])
    for g, faces in L['groups'].items():
        if g in skip or g in hide:
            continue
        col = color_of(g) if color_of else (HULL if g == 'hull' else TUR)
        sc.mesh(g, v, [f for f in faces if len(f) >= 3], col)


def shot(tag, views=VIEWS, size=SIZE):
    for k, (p, t, lens) in views.items():
        sc.shot('%s_%s' % (tag, k), p, t, size, lens=lens)


def marker(c, r, color, name='m'):
    x, y, z = c
    v = [(x + r, y, z), (x - r, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)]
    f = [[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]
    sc.mesh(name, np.array(v), f, color, smooth=False)


def line(a, b, w, color, name='l'):
    a, b = np.array(a, float), np.array(b, float)
    n = (b - a) / (np.linalg.norm(b - a) + 1e-9)
    up = np.array([0, 1, 0.0]) if abs(n[1]) < 0.9 else np.array([1, 0, 0.0])
    s = np.cross(n, up); s /= np.linalg.norm(s)
    u = np.cross(n, s)
    v = [p + w * (dx * s + dy * u) for p in (a, b) for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    f = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    sc.mesh(name, np.array(v), f, color, smooth=False)


def do_lods():
    for n in ('res 1', 'res 2', 'res 3', 'res 4', 'View Pilot'):
        sc.clear()
        draw(D[n])
        tag = 'lod_' + n.replace(' ', '')
        shot(tag)
        INFO[tag] = D[n]['faces']


def do_shadows():
    for n in ('Shadow 10000', 'Shadow 10010'):
        sc.clear()
        draw(D[n], color_of=lambda g: HULL if g == 'hull' else GOLD)
        tag = 'sh_' + n.replace(' ', '')
        shot(tag)
        INFO[tag] = D[n]['faces']


def do_geometry():
    for n in ('Geometry', 'Fire Geometry', 'Geometry PhysX', 'View Geometry'):
        sc.clear()
        L = D[n]
        names = sorted(g for g in L['groups'] if g.startswith('t_'))
        col = {g: PAL[i % len(PAL)] for i, g in enumerate(names)}
        draw(L, color_of=lambda g: col.get(g, HULL))
        tag = 'geo_' + n.replace(' ', '')
        shot(tag)
        INFO[tag] = L['faces']


def wire(L):
    """рёбра res 4 тонкими брусками: чтобы точки внутри были видны."""
    v = np.array(L['v'])
    done = set()
    for g, faces in L['groups'].items():
        if g == 'proxy':
            continue
        for f in faces:
            for i, j in zip(f, f[1:] + f[:1]):
                k = (min(i, j), max(i, j))
                if k not in done and np.linalg.norm(v[i] - v[j]) > 0.12:
                    done.add(k)
                    line(v[i], v[j], 0.0025, (0.62, 0.62, 0.62))


def do_memory():
    sc.clear()
    wire(D['res 4'])
    pts = D['Memory']['points']
    for name, p in pts.items():
        low = name.lower()
        if re.match(r'^(osaveze|osahlavne|zaslehrot_axis|aerial_\d_[xy])$', low) and len(p) == 2:
            line(p[0], p[1], 0.012, (0.95, 0.80, 0.10), name)
            marker(p[0], 0.03, (0.95, 0.5, 0.1), name)
        elif low == 'gunnerview':
            marker(p[0], 0.08, (0.95, 0.15, 0.15), name)
        elif low in ('usti hlavne', 'konec hlavne'):
            marker(p[0], 0.045, (0.2, 0.85, 0.2), name)
        elif re.match(r'^stinger_\d+$', low):
            marker(p[0], 0.04, (0.1, 0.8, 0.9), name)
        elif re.match(r'^stinger_\d+_dir$', low):
            marker(p[0], 0.025, (0.05, 0.4, 0.55), name)
        elif low in ('pos_gunner', 'pos_gunner_dir'):
            marker(p[0], 0.08, (0.2, 0.3, 0.95), name)
    for name, p in D['HitPoints']['points'].items():
        if name in ('vez', 'zbran'):
            for q in p:
                marker(q, 0.04, (0.9, 0.25, 0.9) if name == 'vez' else (0.95, 0.55, 0.2), name)
    shot('mem')
    # прокси наводчика и вспышки: сами треугольники
    v = np.array(D['res 1']['v'])
    for f in D['res 1']['groups'].get('proxy', []):
        p = v[f]
        if p[:, 1].max() > 2.1:
            sc.mesh('proxy', v, [f], (0.2, 0.3, 0.95), smooth=False)
    shot('mem_px')


def do_pose():
    # позы по точкам Memory собранной модели; знак угла rotationX подобран по росту дульного среза
    L = D['res 1']
    P = {k: [np.array(p) for p in v] for k, v in D['Memory']['points'].items()}
    V = np.array(L['v'])

    def rot(pts, c, e, deg):
        k = np.array(e, float)
        t = math.radians(deg)
        q = pts - c
        return q * math.cos(t) + np.cross(k, q) * math.sin(t) + np.outer(q @ k, k) * (1 - math.cos(t)) + c

    elev_c = (P['osahlavne'][0] + P['osahlavne'][1]) / 2
    turn_c = (P['osaveze'][0] + P['osaveze'][1]) / 2
    muzzle = P['usti hlavne'][0]
    sign = 1 if rot(muzzle[None], elev_c, (1, 0, 0), 10)[0][1] > muzzle[1] else -1
    gun = ['otochlaven', 'zasleh'] + ['av_stg%d' % i for i in range(1, 9)]

    def pose(name, az=0, el=0, hide=()):
        sc.clear()
        for g, faces in L['groups'].items():
            if g == 'proxy' or g in hide:
                continue
            full = V.copy()
            ids = sorted({i for f in faces for i in f})
            pts = V[ids]
            if g in gun:
                pts = rot(pts, elev_c, (1, 0, 0), sign * el)
            if g != 'hull':
                pts = rot(pts, turn_c, (0, 1, 0), az)
            full[ids] = pts
            sc.mesh(g, full, faces, HULL if g == 'hull' else TUR)
        shot('pose_' + name)

    pose('rest')
    pose('elev70', el=70)
    pose('elev-10', el=-10)
    pose('az90', az=90, el=-10)
    pose('az180', az=180, el=-10)
    pose('fired', el=20, hide=('av_stg1', 'av_stg5', 'av_stg2', 'av_stg6'))


if 'lods' in todo: do_lods()
if 'shadows' in todo: do_shadows()
if 'geometry' in todo: do_geometry()
if 'memory' in todo: do_memory()
if 'pose' in todo: do_pose()
json.dump(INFO, open(os.path.join(OUT, 'info.json'), 'w'))
print('RENDERS DONE', OUT)
