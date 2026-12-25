# Этап 5: рендеры расчёта и боеукладки.
# blender -b --factory-startup -P stage5_render.py -- <s5> <PNG своих, этап 4> <PNG RHS> <axes.json> <выход> flat|wdl|des
# flat — цвета по частям и манекены (Workbench), wdl и des — с краской (paint_scene.py). Нужны s5/{hk.obj,data.json,dump.json,tex}.
import os, sys
import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S
import stage2_kin as K
import stage5_crew as C5

s5, own_png, rhs_png, axes, out, part = sys.argv[sys.argv.index('--') + 1:][:6]
s5, own_png, rhs_png, out = (os.path.abspath(p) for p in (s5, own_png, rhs_png, out))
os.makedirs(out, exist_ok=True)
obj = os.path.join(s5, 'hk.obj')
KIN = K.Model(obj, axes)
CREW = C5.Crew(os.path.join(s5, 'data.json'), os.path.join(s5, 'dump.json'), axes)
MEN = {'gunner': (.36, .52, .28), 'loader': (.28, .42, .66), 'driver': (.62, .45, .30), 'commander': (.58, .34, .50)}
Q, SQ = (1200, 900), (900, 900)
SIT = {'gunner': 'sit', 'loader': 'sit', 'driver': 'live', 'commander': 'live'}
STAND = dict(SIT, gunner='stand', loader='stand')
SIT_DEAD = {'gunner': 'sit_dead', 'loader': 'sit_dead', 'driver': 'dead', 'commander': 'dead'}
STAND_DEAD = dict(SIT_DEAD, gunner='stand_dead', loader='stand_dead')


def men(states, deploy, az):
    return {w: CREW.pose(w, s, deploy, az)[1] for w, s in states.items()}


BACK, TOP = ((2.7, 2.7, -6.3), (0, 1.35, -2.5), 50), ((0, 7.2, -4.4), (0, 0.8, -2.5), 60)
# тег: (азимут, возвышение, ход, состояния, срез кабины, {вид: (откуда, куда, объектив, размер)})
FLAT = {
    'fire': (0, 20, 1, STAND, False, {
        'left': ((4.0, 2.0, -4.6), (.1, 1.35, -2.6), 52, Q), 'right': ((-3.8, 2.2, -4.7), (0, 1.35, -2.7), 52, Q),
        'handL': ((1.55, 1.75, -2.75), (.52, 1.60, -2.30), 60, Q),
        'eye': ((1.35, 2.20, -3.05), (.55, 1.98, -2.62), 60, Q), 'eyeside': ((1.75, 2.02, -2.62), (.58, 2.0, -2.62), 80, Q),
        'feet': ((1.5, 1.45, -4.6), (.05, .60, -2.95), 58, Q), 'feettop': ((0, 3.6, -3.05), (0, .56, -2.95), 60, Q),
        'loader': ((-1.9, 2.5, -4.4), (-.15, 1.5, -2.7), 55, Q)}),
    'hands': (0, 20, 1, dict(SIT, gunner='stand'), False, {'right': ((-.75, 2.15, -3.05), (.42, 1.77, -2.55), 62, Q)}),
    'cut_travel': (0, 1, 0, SIT, True, {'cab': ((2.5, 3.3, 1.6), (0, 1.25, -.25), 48, Q), 'bed': ((-2.7, 3.7, -4.0), (0, 1.35, -.9), 52, Q)}),
    'cut_fire': (0, 5, 1, STAND, True, {'cab': ((-3.0, 3.1, 1.9), (0, 1.35, -.3), 48, Q), 'side': ((5.6, 2.2, -.8), (0, 1.35, -.8), 48, Q)}),
    'dead_travel': (0, 1, 0, SIT_DEAD, True, {'bed': ((-2.7, 3.7, -4.0), (0, 1.35, -.9), 52, Q), 'cab': ((2.5, 3.3, 1.6), (0, 1.25, -.25), 48, Q)}),
    'dead_fire': (0, 10, 1, STAND_DEAD, False, {'back': ((1.8, 3.0, -6.0), (0, 1.0, -2.8), 55, Q), 'top': ((0, 5.2, -3.6), (0, .6, -2.95), 60, Q)}),
    'dead_g': (0, 10, 1, dict(STAND, gunner='stand_dead'), False, {'back': ((1.8, 2.8, -6.0), (0, 1.15, -2.8), 55, Q)}),
    'dead_l': (0, 10, 1, dict(STAND, loader='stand_dead'), False, {'back': ((-1.8, 2.8, -6.0), (0, 1.15, -2.8), 55, Q)}),
}
for _az in (-45, -20, 0, 20, 45):
    FLAT['az%+d' % _az] = (_az, 20, 1, STAND, False, {'back': (*BACK, SQ), 'top': (*TOP, SQ)})
for _az in (-20, 20):
    FLAT['dead_az%+d' % _az] = (_az, 10, 1, STAND_DEAD, False, {'top': (*TOP, SQ)})
for _el in (-5, 72):
    FLAT['el%+d' % _el] = (0, _el, 1, STAND, False, {'left': ((4.0, 2.0, -4.6), (.1, 1.45, -2.4), 48, Q), 'right': ((-3.8, 2.2, -4.7), (0, 1.45, -2.4), 48, Q)})
for _d in (0, 80, 84, 88, 90, 94, 100):
    FLAT['mv%03d' % _d] = (0, 0, _d / 100, SIT if _d < 90 else STAND, False, {'q': ((4.6, 3.6, -6.2), (0, 1.25, -1.6), 48, SQ)})


def cut(faces, v):
    """срез кабины: без крыши и дверей, чтобы было видно сидящих."""
    r = []
    for f in faces:
        c = v[f[2]].mean(0)
        if not (c[2] > -.62 and c[2] < 1.2 and (c[1] > 1.62 or abs(c[0]) > .92)):
            r.append(f)
    return r


HIDE = {'hands': ('otochlaven', 'recoil')}                      # ствол загораживает правую руку


def flat():
    scene, cam = S.setup()
    for tag, (az, el, deploy, states, sliced, cams) in FLAT.items():
        v = KIN.pose(az, el, 0.0, deploy, None if 0 < deploy < 1 else deploy > 0)
        obs = [S.mesh_obj(scene, n, v, cut(f, v) if sliced else f, K.color(n)) for n, f in KIN.groups.items() if n not in HIDE.get(tag, ())]
        obs += [S.mesh_obj(scene, w, p, CREW.faces, MEN[w]) for w, p in men(states, deploy, az).items()]
        for name, (pos, target, lens, size) in cams.items():
            S.shot(scene, cam, obs, os.path.join(out, '%s_%s.png' % (tag, name)), obs, pos, target, size, lens=lens)
        for o in obs:
            bpy.data.objects.remove(o)


PAINT = [('p_travel_rear', 'travel', (-4.6, 4.2, -6.6), (0, 1.25, -.9), 55, (1500, 1000), (42, 0, 212)),
         ('p_travel_left', 'travel', (5.4, 3.7, -5.4), (0, 1.25, -.8), 55, (1500, 1000), (46, 0, 120)),
         ('p_fire_left', 'fire', (5.6, 3.0, -7.0), (0, 1.35, -1.9), 55, (1500, 1000), (46, 0, 130)),
         ('p_fire_right', 'fire', (-5.4, 3.2, -6.8), (0, 1.35, -1.9), 55, (1500, 1000), (44, 0, 215)),
         ('p_gun', 'fire', (2.7, 2.7, -4.8), (.15, 1.55, -2.5), 52, (1500, 1000), (46, 0, 130)),
         ('p_ammo_front', 'bare', (2.3, 2.75, -1.0), (0, 1.0, -1.1), 62, (1500, 1000), (40, 0, 90)),
         ('p_ammo_left', 'bare', (2.5, 2.45, -2.1), (.86, 1.34, -1.25), 75, (1500, 1000), (44, 0, 100)),
         ('p_ammo_right', 'bare', (-2.5, 2.45, -2.1), (-.86, 1.34, -1.25), 75, (1500, 1000), (44, 0, 240))]
POSES = {'travel': (0, 1, 0, SIT), 'fire': (0, 25, 1, STAND), 'bare': (0, 25, 1, {})}


def paint(scheme):
    import paint_scene as P
    P.use(rhs_png, own_png, os.path.join(s5, 'tex'))
    data = P.read(obj)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, cache, sets = bpy.context.scene, {}, {}
    for name, (az, el, deploy, states) in POSES.items():
        verts, posed = P.posed(KIN, data, az, el, deploy)
        sets[name] = P.build(posed, scheme, cache, verts)
        for w, p in men(states, deploy, az).items():
            me = bpy.data.meshes.new(w)
            me.from_pydata([(q[0], -q[2], q[1]) for q in p.tolist()], [], [f[2] for f in CREW.faces])
            me.shade_smooth()
            me.materials.append(P.material(cache, color=tuple(c * .55 for c in MEN[w]), rough=.85))
            o = bpy.data.objects.new(w, me)
            scene.collection.objects.link(o)
            sets[name].append(o)
    sun, cam = P.studio(scene, cache)
    for tag, pose, pos, target, lens, size, rot in PAINT:
        for name, group in sets.items():
            for o in group:
                o.hide_render = name != pose
        P.aim(scene, sun, cam, pos, target, lens, size, rot, os.path.join(out, '%s_%s.png' % (tag, scheme)))
    print('нет PNG (грани скрыты):', sorted(P.MISSING))


flat() if part == 'flat' else paint(part)
print('RENDERS DONE')
