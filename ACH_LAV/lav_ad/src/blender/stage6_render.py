# Этап 6: серые рендеры собранных LOD'ов, теней, геометрий, Memory и позы костей. Читает JSON из stage6_dump.js.
# blender -b --factory-startup -P stage6_render.py -- <stinger.json> <hydra.json> <выход> [lods shadows geometry memory pose]
# Координаты — замеров (X влево, Y вверх, Z вперёд); в dump z уже с обратным знаком относительно MLOD.
import json, math, os, sys
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scene import Scene

args = sys.argv[sys.argv.index('--') + 1:]
ST, HY, OUT = args[:3]
todo = args[3:] or ['lods', 'shadows', 'geometry', 'memory', 'pose']
D = {'stinger': json.load(open(ST)), 'hydra': json.load(open(HY))}
sc = Scene(OUT)
HULL, TUR, GLASS = (0.40, 0.43, 0.41), (0.66, 0.68, 0.66), (0.16, 0.23, 0.28)
PAL = [(0.85, 0.35, 0.30), (0.30, 0.65, 0.85), (0.85, 0.75, 0.25), (0.45, 0.80, 0.40), (0.75, 0.45, 0.85), (0.90, 0.55, 0.25),
       (0.40, 0.85, 0.75), (0.90, 0.50, 0.65), (0.55, 0.55, 0.90), (0.70, 0.85, 0.35)]
INFO = {}

VIEWS = {
    'a': ((4.9, 4.4, 3.5), (0.15, 2.65, -0.85), 45),         # спереди слева
    'b': ((-4.4, 4.6, -5.6), (0.10, 2.65, -0.95), 45),       # сзади справа
}
WHOLE = {'w': ((5.5, 4.6, 5.5), (0.0, 1.5, 0.0), 45)}
SIZE = (900, 640)


def lod(d, name):
    return d['lods'][name]


def draw(L, groups=None, color_of=None, skip=('proxy',), wire=()):
    v = np.array(L['v'])
    for g, faces in L['groups'].items():
        if g in skip or (groups is not None and g not in groups):
            continue
        col = color_of(g) if color_of else (HULL if g == 'hull' else TUR)
        o = sc.mesh(g, v, [f for f in faces if len(f) >= 3], col)
        if g in wire:
            o.display_type = 'WIRE'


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
    d = b - a
    n = d / (np.linalg.norm(d) + 1e-9)
    up = np.array([0, 1, 0.0]) if abs(n[1]) < 0.9 else np.array([1, 0, 0.0])
    s = np.cross(n, up); s /= np.linalg.norm(s)
    u = np.cross(n, s)
    v, f = [], []
    for p in (a, b):
        for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            v.append(p + w * (dx * s + dy * u))
    f = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    sc.mesh(name, np.array(v), f, color, smooth=False)


# ---------- LOD'ы ----------
def do_lods():
    names = ['res 1', 'res 2', 'res 3', 'res 4', 'res 5', 'res 6']
    for v in ('stinger',):
        for n in names:
            sc.clear()
            L = lod(D[v], n)
            draw(L)
            shot('lod_%s_%s' % (v, n.replace(' ', '')))
            INFO['lod_%s_%s' % (v, n.replace(' ', ''))] = L['faces']
    for n in ('res 1', 'res 3'):
        sc.clear()
        L = lod(D['hydra'], n)
        draw(L)
        shot('lod_hydra_%s' % n.replace(' ', ''))
        INFO['lod_hydra_%s' % n.replace(' ', '')] = L['faces']
    # машина целиком: res 1 и res 6, чтобы видеть, что башня не пропала издали
    for n in ('res 1', 'res 4', 'res 6'):
        sc.clear()
        draw(lod(D['stinger'], n))
        shot('whole_%s' % n.replace(' ', ''), WHOLE, (1100, 760))


def do_shadows():
    for n in ('Shadow 10000', 'Shadow 10010'):
        sc.clear()
        L = lod(D['stinger'], n)
        draw(L, color_of=lambda g: HULL if g in ('hull', 'proxy') else (0.80, 0.62, 0.30))
        shot('sh_%s' % n.replace(' ', ''))
        INFO['sh_%s' % n.replace(' ', '')] = L['faces']
        sc.clear()
        draw(L, color_of=lambda g: HULL if g in ('hull', 'proxy') else (0.80, 0.62, 0.30))
        shot('shw_%s' % n.replace(' ', ''), WHOLE, (1100, 760))


def do_geometry():
    for n in ('Geometry', 'Fire Geometry', 'Geometry PhysX', 'View Geometry'):
        sc.clear()
        L = lod(D['stinger'], n)
        names = sorted(g for g in L['groups'] if g.startswith('component'))
        col = {g: PAL[i % len(PAL)] for i, g in enumerate(names)}
        draw(L, color_of=lambda g: col.get(g, HULL), skip=('proxy',))
        shot('geo_%s' % n.replace(' ', ''))
        INFO['geo_%s' % n.replace(' ', '')] = L['faces']
        sc.clear()
        draw(L, color_of=lambda g: col.get(g, HULL), skip=('proxy',))
        shot('geow_%s' % n.replace(' ', ''), WHOLE, (1100, 760))


def do_memory():
    for variant in ('stinger', 'hydra'):
        sc.clear()
        draw(lod(D[variant], 'res 4'), color_of=lambda g: (0.5, 0.5, 0.5), skip=('proxy',), wire=set(lod(D[variant], 'res 4')['groups']))
        pts = lod(D[variant], 'Memory')['points']
        hit = lod(D[variant], 'HitPoints')['points']
        n = 0
        for name, p in pts.items():
            low = name.lower()
            if re.match(r'^(osaveze|osahlavne|osavelitele|otocvelitele|osahlavnevelitele|ad_.*_axis|hatch_(gunner|commander)_axis|aerial_\d_axis\d)$', low) and len(p) == 2:
                line(p[0], p[1], 0.008, (0.95, 0.85, 0.2), name)
                marker(p[0], 0.02, (0.95, 0.5, 0.1), name)
            elif low in ('gunnerview', 'commanderview'):
                marker(p[0], 0.06, (0.95, 0.2, 0.2), name)
            elif low in ('muzzle_1', 'chamber_1', 'machinegun', 'dep3d_axis_zaslehrot'):
                marker(p[0], 0.03, (0.3, 0.9, 0.3), name)
            elif re.match(r'^(stinger|hydra)_\d+$', low):
                marker(p[0], 0.02, (0.3, 0.9, 0.9), name)
            elif re.match(r'^(stinger|hydra)_\d+_dir$', low):
                marker(p[0], 0.012, (0.1, 0.5, 0.6), name)
            elif re.match(r'^smoke\d+$', low):
                marker(p[0], 0.02, (0.95, 0.55, 0.2), name)
            elif re.match(r'^smoke\d+_dir$', low):
                marker(p[0], 0.012, (0.6, 0.3, 0.1), name)
        for name, p in hit.items():
            if name in ('vez', 'zbran', 'hitturretcom', 'hitguncom'):
                for q in p:
                    marker(q, 0.025, (0.9, 0.3, 0.9), name)
        # прокси экипажа: короткий катет и высота, как лежат в LOD'е res 1
        L1 = lod(D[variant], 'res 1')
        v = np.array(L1['v'])
        # (маркеры прокси — в факте: треугольники группы proxy; берём те, что выше палубы)
        for f in L1['groups'].get('proxy', []):
            p = v[f]
            if p[:, 1].min() > 2.3:
                for q in p:
                    marker(q, 0.02, (0.3, 0.4, 0.95), 'proxy')
        shot('mem_%s' % variant)
        sc.clear()
        # сверху
        pass


def do_pose():
    # поза костей по Memory: проверяет, что грани и оси согласованы; знак угла rotationX — только для картинки (по росту дульного среза)
    d = D['stinger']
    L = lod(d, 'res 1')
    P = {k: [np.array([p[0], p[1], -p[2]]) for p in v] for k, v in lod(d, 'Memory')['points'].items()}   # обратно в MLOD (z назад)
    V = np.array(L['v'])
    Vm = V * np.array([1, 1, -1])

    def rodrigues(pts, a, b, deg):
        k = (b - a) / np.linalg.norm(b - a)
        t = math.radians(deg)
        q = pts - a
        r = q * math.cos(t) + np.cross(k, q) * math.sin(t) + np.outer(q @ k, k) * (1 - math.cos(t))
        return r + a

    def rot_fixed(pts, axis_pts, kind, deg):             # rotationX / rotationY: ось на оси через центр пары точек
        c = (axis_pts[0] + axis_pts[1]) / 2
        e = {'x': np.array([1, 0, 0.0]), 'y': np.array([0, 1, 0.0])}[kind]
        return rodrigues(pts, c, c + e, deg)

    muzzle = P['muzzle_1'][0]

    def gun_sign():
        up = rot_fixed(muzzle[None], P['osahlavne'], 'x', 10)[0]
        return 1 if up[1] > muzzle[1] else -1

    def pose(name, az=0, el=0, hg=0, hc=0, spin=0, hide=()):
        sc.clear()
        s = gun_sign()
        out = {}
        for g, faces in L['groups'].items():
            ids = sorted({i for f in faces for i in f})
            pts = Vm[ids].copy()
            def apply(pts, g):
                if g in ('otochlaven',) or g.startswith(('ad_stg', 'ad_rkt')):
                    pts = rot_fixed(pts, P['osahlavne'], 'x', s * el)
                elif g == 'ad_barrels':
                    pts = rodrigues(pts, P['ad_barrels_axis'][0], P['ad_barrels_axis'][1], spin)
                    pts = rot_fixed(pts, P['osahlavne'], 'x', s * el)
                elif g == 'ad_link':
                    pts = rot_fixed(pts, P['ad_link_axis'], 'x', s * el)
                elif g == 'ad_rod':
                    pts = rot_fixed(pts, P['ad_rod_axis'], 'x', -s * el)
                    pts = rot_fixed(pts, P['osahlavne'], 'x', s * el)
                elif g == 'hatch_gunner':
                    pts = rodrigues(pts, P['hatch_gunner_axis'][0], P['hatch_gunner_axis'][1], hg)
                elif g == 'hatch_commander':
                    pts = rodrigues(pts, P['hatch_commander_axis'][0], P['hatch_commander_axis'][1], hc)
                return pts
            pts = apply(pts, g)
            if g in ('otocvez', 'hatch_gunner', 'hatch_commander', 'otochlaven', 'ad_barrels', 'ad_link', 'ad_rod') or g.startswith(('ad_stg', 'ad_rkt')) or g.startswith('aerial'):
                pts = rot_fixed(pts, P['osaveze'], 'y', az)
            out[g] = (ids, pts)
        for g, (ids, pts) in out.items():
            if g in hide or g == 'proxy':
                continue
            full = V.copy()
            full[ids] = pts * np.array([1, 1, -1])
            col = HULL if g == 'hull' else TUR
            sc.mesh(g, full, [f for f in L['groups'][g]], col)
        shot('pose_%s' % name, {'a': VIEWS['a'], 'b': VIEWS['b']})
    pose('rest')
    pose('elev65', el=65)
    pose('elev-8', el=-8)
    pose('az90_hatches', az=90, hg=90, hc=108)
    pose('fired', el=20, spin=36, hide=('ad_stg1', 'ad_stg2', 'ad_stg5', 'ad_stg6'))


import re
if 'lods' in todo: do_lods()
if 'shadows' in todo: do_shadows()
if 'geometry' in todo: do_geometry()
if 'memory' in todo: do_memory()
if 'pose' in todo: do_pose()
json.dump(INFO, open(os.path.join(OUT, 'info.json'), 'w'))
print('готово', OUT)
