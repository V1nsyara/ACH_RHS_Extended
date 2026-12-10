# Этап 6: серые рендеры собранных LOD'ов, теней, геометрий, Memory и HitPoints. Читает JSON из stage6_dump.js.
# blender -b --factory-startup -P stage6_render.py -- <model.json> <выход> [lods shadows geometry points]
# Координаты — замеров (X влево, Y вверх, Z вперёд). Цвета: донор серый, своя геометрия синяя, броня оранжевая, ПКТ золотой.
import json, math, os, sys
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scene import Scene

args = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = args[:2]
todo = args[2:] or ['lods', 'shadows', 'geometry', 'points', 'close']
D = json.load(open(SRC))['lods']
sc = Scene(OUT)
DONOR, OWN, ARM, GUN, GLASS = (0.52, 0.54, 0.52), (0.30, 0.55, 0.88), (0.93, 0.56, 0.20), (0.86, 0.76, 0.25), (0.12, 0.18, 0.24)
SH_OWN = (0.80, 0.62, 0.30)
PAL = [(0.85, 0.35, 0.30), (0.30, 0.65, 0.85), (0.85, 0.75, 0.25), (0.45, 0.80, 0.40), (0.75, 0.45, 0.85), (0.90, 0.55, 0.25),
       (0.40, 0.85, 0.75), (0.90, 0.50, 0.65), (0.55, 0.55, 0.90), (0.70, 0.85, 0.35)]
COL = {'donor': DONOR, 'own': OWN, 'armour': ARM, 'gun': GUN, 'glass': GLASS, 'rest': DONOR}
INFO = {}

WHOLE = {'a': ((7.0, 5.2, 8.6), (0.0, 1.5, 0.3), 42), 'b': ((-7.4, 5.4, -8.0), (0.0, 1.6, -0.2), 42)}
TURRET = {'a': ((-3.6, 4.2, -4.4), (-0.35, 2.45, -0.95), 42),        # сзади справа: панорама, антенна, модуль
          'b': ((3.4, 4.4, 4.0), (0.05, 2.15, 0.7), 42),             # спереди слева: скулы, трубы, броня башни
          'c': ((0.0, 8.2, -0.6), (0.0, 2.2, -0.3), 40)}             # сверху
TOP = {'t': ((0.0, 11.0, 0.5), (0.0, 1.5, 0.3), 36)}
SIZE = (900, 640)


def draw(L, color_of=None, skip=('proxy',), alpha=None):
    v = np.array(L['v'])
    for g, faces in L['groups'].items():
        if g in skip:
            continue
        col = color_of(g) if color_of else COL.get(g, DONOR)
        sc.mesh(g, v, [f for f in faces if len(f) >= 3], col)


def shot(tag, views, size=SIZE):
    for k, (p, t, lens) in views.items():
        sc.shot('%s_%s' % (tag, k), p, t, size, lens=lens)


def marker(c, r, color, name='m'):
    x, y, z = c
    v = [(x + r, y, z), (x - r, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)]
    f = [[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]
    sc.mesh(name, np.array(v), f, color, smooth=False)


def do_lods():
    for n in ('res 1', 'res 2', 'res 4', 'res 8'):
        tag = n.replace(' ', '')
        sc.clear(); draw(D[n]); shot('lod_%s' % tag, WHOLE)
        INFO['lod_%s' % tag] = D[n]['faces']
        if n != 'res 8':
            sc.clear(); draw(D[n]); shot('zoom_%s' % tag, TURRET, (900, 700))
        else:
            sc.clear(); draw(D[n]); shot('zoom_%s' % tag, {'a': TURRET['a'], 'b': TURRET['b']}, (900, 700))


def do_shadows():
    for n in ('Shadow 10000', 'Shadow 10010'):
        tag = n.replace(' ', '')
        sc.clear(); draw(D[n], color_of=lambda g: {'own': SH_OWN, 'armour': ARM}.get(g, DONOR)); shot('sh_%s' % tag, WHOLE)
        sc.clear(); draw(D[n], color_of=lambda g: {'own': SH_OWN, 'armour': ARM}.get(g, DONOR)); shot('shz_%s' % tag, TURRET, (900, 700))
        INFO['sh_%s' % tag] = D[n]['faces']


def do_geometry():
    for n in ('Geometry', 'Geometry PhysX', 'Fire Geometry'):
        tag = n.replace(' ', '')
        L = D[n]
        names = sorted(g for g in L['groups'] if g.startswith('new_component'))
        col = {g: PAL[i % len(PAL)] for i, g in enumerate(names)}
        sc.clear(); draw(L, color_of=lambda g: col.get(g, (0.50, 0.50, 0.50)), skip=('proxy',)); shot('geo_%s' % tag, WHOLE)
        sc.clear(); draw(L, color_of=lambda g: col.get(g, (0.50, 0.50, 0.50)), skip=('proxy',)); shot('geoz_%s' % tag, TURRET, (900, 700))
        sc.clear(); draw(L, color_of=lambda g: col.get(g, (0.50, 0.50, 0.50)), skip=('proxy',)); shot('geot_%s' % tag, TOP, (900, 700))
        INFO['geo_%s' % tag] = L['faces']


def do_points():
    M, H = D['Memory']['points'], D['HitPoints']['points']
    groups = {
        'axes': ((0.9, 0.2, 0.2), ['ach_pano_axis', 'ach_mod_axis', 'ach_mod_gun_axis', 'osa_antena3', 'osa_antena4']),
        'cam': ((0.2, 0.85, 0.3), ['ach_pano_view', 'ach_mod_view']),
        'gun': ((0.95, 0.85, 0.2), ['usti hlavne3', 'konec hlavne3', 'ach_mod_eject_pos', 'ach_mod_eject_dir']),
        'smoke': ((0.2, 0.8, 0.85), ['smoke%d' % k for k in range(1, 7)] + ['smoke%d_dir' % k for k in range(1, 7)]),
    }
    for view, setup in (('a', TURRET['a']), ('b', TURRET['b']), ('c', TURRET['c'])):
        sc.clear()
        draw(D['res 1'], color_of=lambda g: (0.38, 0.40, 0.38) if g != 'armour' else (0.55, 0.40, 0.30))
        for _, (col, names) in groups.items():
            for n in names:
                for p in M.get(n, []):
                    marker(p, 0.035, col)
        for n in ('ach_pano', 'ach_module'):
            for p in H.get(n, []):
                marker(p, 0.03, (0.80, 0.35, 0.90))
        sc.shot('pts_%s' % view, *setup[:2], (900, 700), lens=setup[2])


CLOSE = {'ant': ((-2.3, 3.5, -1.5), (-1.05, 2.5, -0.6), 40),      # корень правой антенны (штырь RHS вырезан): нет ли дыры и остатков
         'antl': ((2.3, 3.5, -1.5), (0.95, 2.5, -0.6), 40),      # левая антенна RHS — для сравнения
         'mast': ((-2.6, 3.0, -2.6), (-0.95, 2.3, -1.0), 45)}    # тумба панорамы и её корень на башне


def do_close():
    for n in ('res 1', 'res 4'):
        sc.clear(); draw(D[n]); shot('close_%s' % n.replace(' ', ''), CLOSE, (900, 700))


for t in todo:
    {'lods': do_lods, 'shadows': do_shadows, 'geometry': do_geometry, 'points': do_points, 'close': do_close}[t]()
json.dump(INFO, open(os.path.join(OUT, 'info.json'), 'w'))
