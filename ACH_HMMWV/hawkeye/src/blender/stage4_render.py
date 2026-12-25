# Этап 4: рендеры окрасок. Hawkeye (краска RHS на кузове, свой атлас и перекрашенное орудие) в походе и в бою, и рядом
# исходная RHS M1152; свет один. Это рендер Blender, а не игра: карты _as и _smdi не учитываются.
# blender -b --factory-startup -P stage4_render.py -- <hk.obj> <rhs.obj> <axes.json> <PNG своих> <PNG RHS> <выход> [теги]
# Задние грани прозрачны, как в игре. Поза орудия и опор — stage2_kin.py по models/axes.json.
import os, sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage2_kin as K
import paint_scene as P
from paint_scene import MISSING, build, read

args = sys.argv[sys.argv.index('--') + 1:]
own_obj, rhs_obj, axes, own_png, rhs_png, out = (os.path.abspath(a) for a in args[:6])
TAGS = args[6:]
P.use(rhs_png, own_png)
os.makedirs(out, exist_ok=True)
OWN, RHS = read(own_obj), read(rhs_obj)
KIN = K.Model(own_obj, axes)

POSES = {'travel': (0.0, 1.0, 0.0), 'fire': (0.0, 30.0, 1.0)}
Q = (1500, 1000)
# (тег, поза, откуда, куда, объектив, размер, солнце, что ещё показать)
SHOTS = [
    ('front', 'travel', (6.6, 3.9, 7.4), (0, 1.25, -0.3), 62, Q, (48, 0, 38), None),
    ('rear', 'travel', (-5.6, 4.6, -8.0), (0, 1.2, -0.8), 62, Q, (46, 0, 215), None),
    ('left', 'travel', (11.0, 2.3, -0.6), (0, 1.25, -0.6), 62, (1700, 900), (46, 0, 75), None),
    ('frontD', 'fire', (7.4, 4.6, 8.4), (0, 1.35, -0.5), 62, Q, (48, 0, 38), None),
    ('rearD', 'fire', (-6.4, 5.4, -9.0), (0, 1.3, -1.2), 62, Q, (46, 0, 215), None),
    ('leftD', 'fire', (12.5, 2.8, -0.8), (0, 1.45, -0.8), 62, (1700, 900), (46, 0, 75), None),
    ('c_stern', 'travel', (-2.6, 2.6, -5.6), (-0.1, 1.15, -2.4), 60, Q, (44, 0, 205), None),
    ('c_bed', 'travel', (-2.7, 3.9, -3.9), (0.0, 1.20, -1.2), 55, Q, (38, 0, 210), None),
    ('c_side', 'travel', (3.9, 2.2, -3.4), (0.9, 1.05, -1.4), 58, Q, (48, 0, 65), None),
    ('c_nose', 'travel', (2.9, 1.9, 5.4), (0.4, 0.85, 2.3), 62, Q, (46, 0, 30), None),
    ('c_gun', 'fire', (3.3, 3.3, -4.1), (0.1, 1.75, -1.6), 52, Q, (42, 0, 130), None),
    ('c_gunR', 'fire', (-3.4, 3.4, -1.0), (0.0, 1.85, -1.5), 52, Q, (44, 0, 300), None),
    ('c_deck', 'fire', (-3.2, 3.1, -6.0), (0.0, 0.7, -2.9), 55, Q, (40, 0, 220), None),
    ('c_jack', 'fire', (3.6, 2.0, 5.0), (0.9, 0.6, 2.2), 62, Q, (46, 0, 30), None),
    ('s_jack', 'travel', (2.6, 1.15, 2.75), (1.02, 0.90, 2.41), 90, (900, 700), (50, 0, 80), None),
    ('s_spade', 'travel', (2.9, 1.6, -3.0), (0.74, 1.40, -2.58), 80, (900, 700), (50, 0, 70), None),
    ('s_locker', 'travel', (-0.42, 1.80, -0.95), (0.72, 1.03, -0.47), 40, (900, 700), (30, 0, 250), None),
    ('s_cheek', 'travel', (1.55, 1.95, -1.0), (0.29, 1.38, -1.83), 70, (900, 700), (44, 0, 60), None),
    ('s_beam', 'travel', (0.9, 1.2, 4.3), (0.4, 0.68, 2.48), 90, (900, 700), (46, 0, 20), None),
    ('pairf', 'travel', (-4.6, 6.2, 13.4), (1.8, 1.0, -0.4), 56, (1900, 900), (48, 0, -25), 3.6),
    ('pairr', 'travel', (4.6, 6.8, -13.6), (-1.8, 1.0, -0.6), 56, (1900, 900), (48, 0, 150), -3.6),
]

for scheme in ('wdl', 'des'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cache = {}
    own = {}
    for name, (az, elev, deploy) in POSES.items():
        verts, data = P.posed(KIN, OWN, az, elev, deploy)
        own[name] = build(data, scheme, cache, verts)
    rhs = build(RHS, scheme, cache, RHS[0])
    everything = rhs + [o for s in own.values() for o in s]

    sun, cam = P.studio(scene, cache)

    for tag, pose, pos, target, lens, size, sunrot, rhs_at in SHOTS:
        if TAGS and not any(tag.startswith(t) for t in TAGS):
            continue
        visible = set(own[pose])
        if rhs_at is not None:
            visible |= set(rhs)
            for o in rhs:
                o.location.x = rhs_at
        for o in everything:
            o.hide_render = o not in visible
        P.aim(scene, sun, cam, pos, target, lens, size, sunrot, os.path.join(out, '%s_%s.png' % (tag, scheme)))
    print('окраска', scheme, 'готова', flush=True)
print('нет PNG (грани скрыты):', sorted(MISSING))
print('RENDERS DONE')
