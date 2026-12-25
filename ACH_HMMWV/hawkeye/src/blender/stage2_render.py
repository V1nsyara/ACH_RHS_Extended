# Этап 2: рендеры орудийной установки и опор. Кинематика — stage2_kin.py по models/axes.json, расчёт — как в stage2_check.py.
# blender -b --factory-startup -P stage2_render.py -- <gun_res1.obj> <axes.json> <men_fit.obj> <папка рендеров>
# Задние грани отсекаются, как в игре: дыра в модели видна дырой.
import os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S
import stage2_kin as K
from stage2_kin import color

obj, axes, men_obj, out = (os.path.abspath(a) for a in sys.argv[sys.argv.index('--') + 1:][:4])
os.makedirs(out, exist_ok=True)
m = K.Model(obj, axes)
mv, mf = S.load(men_obj)
scene, cam = S.setup()
every, cache = [], {}

HULL = ('rhs', 'new', 'rest')
MOUNT = ('ach_mount',) + K.GUN_BONES
ALL = tuple(m.groups)
MAN, AXIS = (.45, .72, .45), (1.0, .1, .1)


def model(az=0.0, elev=1.0, kick=0.0, deploy=0.0, folded=None, names=ALL):
    """-> объекты модели в данном положении (опора ствола откинута, когда орудие разложено)."""
    folded = deploy > 0 if folded is None else folded
    key = (az, elev, kick, deploy, folded)
    if key not in cache:
        cache[key] = (m.pose(az, elev, kick, deploy, folded), {})
    v, objs = cache[key]
    for n in names:
        if n not in objs and n in m.groups:
            objs[n] = S.mesh_obj(scene, '%s_%d' % (n, len(every)), v, m.of(n), color(n))
            every.append(objs[n])
    return [objs[n] for n in names if n in objs]


def man(role, shift, az=0.0):
    faces = [f for f in mf if S.node(f) == role]
    p = mv + np.array(shift)
    if az:
        axis = np.array(m.A['gun']['otocvez']['pivot'])
        p = (p - axis) @ K.rotm([0, 1, 0], az).T + axis
    o = S.mesh_obj(scene, '%s_%d' % (role, len(every)), p, faces, MAN)
    every.append(o)
    return o


def standing(az=0.0):
    return [man('gunner', (-0.03, 0, 0), az), man('loader', (0, 0, -0.05), az)]


def seated():
    return [man(r + '_travel', (-0.03 * s, -0.095, -0.033)) for r, s in (('gunner', 1), ('loader', -1))]


def rod(a, b, r=0.022):
    """Стержень-ось для листа осей."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, [0, 1, 0] if abs(d[1]) < 0.9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    n = 8
    ring = [u * np.cos(t) * r + w * np.sin(t) * r for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    pts = np.array([a + p for p in ring] + [b + p for p in ring])
    faces = [('', '', [k, (k + 1) % n, (k + 1) % n + n, k + n]) for k in range(n)]
    faces += [('', '', list(range(n))[::-1]), ('', '', list(range(n, 2 * n)))]
    o = S.mesh_obj(scene, 'axis_%d' % len(every), pts, faces, AXIS)
    every.append(o)
    return o


def axis_rods(deploy):
    """Оси всех поворотных костей и направления выдвижных."""
    M = m.matrices(0, 1.0 if not deploy else 0.0, 0.0, deploy)
    out_ = []
    g = m.A['gun']
    out_.append(rod((0, 0.75, g['otocvez']['pivot'][2]), (0, 2.75, g['otocvez']['pivot'][2])))
    for name, half in (('otochlaven', 0.75), ('cyl_body', 0.48), ('cyl_rod', 0.48)):
        p = np.array(g[name]['pivot'])
        P = M[g[name]['parent']]
        c = P[:3, :3] @ p + P[:3, 3]
        out_.append(rod(c - [half, 0, 0], c + [half, 0, 0]))
    for name, b in m.A['deploy'].items():
        P = M[b['parent']] if b['parent'] else np.eye(4)
        L = M[name]
        ids = m.ids.get('rest' if name == 'gun_rest' else name)
        if ids is None:                                                # служебные кости подкоса без своей геометрии
            continue
        if b['kind'] == 'rot':
            c = P[:3, :3] @ np.array(b['pivot']) + P[:3, 3]
            a = P[:3, :3] @ np.array(b['axis'])
            mid = (m.v[ids] @ L[:3, :3].T + L[:3, 3]).mean(0)
            c = c + a * ((mid - c) @ a)
            half = 0.20
            if name.startswith('platform'):
                half = 0.78
            out_.append(rod(c - a * half, c + a * half))
        else:
            c = (m.v[ids] @ L[:3, :3].T + L[:3, 3]).mean(0)
            d = P[:3, :3] @ np.array(b['shift'])
            out_.append(rod(c - d / 2, c + d / 2, 0.022))
    return out_


def shot(tag, objs, pos, target, size=(1400, 950), ortho=None, lens=60, cull=True):
    scene.display.shading.show_backface_culling = cull
    S.shot(scene, cam, every, os.path.join(out, tag + '.png'), objs, pos, target, size, ortho=ortho, lens=lens)


Q_F = dict(pos=(8.6, 5.8, 9.1), target=(0, 1.3, -0.4))
Q_R = dict(pos=(-7.6, 6.0, -10.4), target=(0, 1.3, -0.8))
SIDE = dict(pos=(25, 1.7, -0.6), target=(0, 1.7, -0.6), ortho=7.4, size=(1800, 900))
TOP = dict(pos=(0, 25, -0.6), target=(0, 0, -0.6), ortho=7.4, size=(1800, 1000))
REAR = dict(pos=(0, 1.3, -25), target=(0, 1.3, 0), ortho=4.6, size=(1100, 850))
FRONT = dict(pos=(0, 1.3, 25), target=(0, 1.3, 0), ortho=4.6, size=(1100, 850))

# ---------- общий вид ----------
for tag, pose in (('t', dict(elev=1.0, deploy=0.0)), ('d', dict(elev=20.0, deploy=1.0))):
    objs = model(**pose)
    for name, view in (('q_rear', Q_R), ('q_front', Q_F), ('side', SIDE), ('top', TOP), ('rear', REAR), ('front', FRONT)):
        shot('%s_%s' % (tag, name), objs, **view)

# ---------- узлы: тумба, поворотная и качающаяся части ----------
mount = model(elev=1.0, names=MOUNT)
shot('u_left', mount, (3.2, 2.5, -1.6), (0, 1.55, -1.85), lens=75)
shot('u_right', mount, (-3.2, 2.5, -1.6), (0, 1.55, -1.85), lens=75)
shot('u_rear', mount, (-1.5, 2.9, -4.9), (0, 1.55, -2.0), lens=75)
shot('u_front', mount, (1.7, 2.9, 1.5), (0, 1.5, -1.7), lens=75)
shot('u_side', mount, (20, 1.7, -1.3), (0, 1.7, -1.3), ortho=4.2, size=(1600, 900))
ped = model(names=('ach_mount', 'new', 'rhs'))
shot('u_bed', ped, (-0.9, 4.6, -3.9), (0, 0.9, -1.5), lens=55)
# цилиндры: пол-лафета убрано не бывает, поэтому вид изнутри кузова без стенок
for e in (1, 30, 72):                                      # прямо по носу ниже +1° нельзя
    shot('e_%d' % (e + 5), model(elev=float(e), deploy=1.0), (25, 2.55, -1.6), (0, 2.55, -1.6), ortho=6.4, size=(1100, 900))
shot('r_0', model(elev=30.0, deploy=1.0, names=MOUNT), (20, 1.9, -1.9), (0, 1.9, -1.9), ortho=4.4, size=(1400, 800))
shot('r_1', model(elev=30.0, kick=0.2, deploy=1.0, names=MOUNT), (20, 1.9, -1.9), (0, 1.9, -1.9), ortho=4.4, size=(1400, 800))
for az in (-45, 45):
    shot('az_%d' % (az + 45), model(az=float(az), elev=5.0, deploy=1.0), **dict(TOP, size=(1300, 900)))

# ---------- опоры: поход и разложенное ----------
for tag, pose in (('t', dict(elev=1.0, deploy=0.0)), ('d', dict(elev=1.0, deploy=1.0))):
    objs = model(**pose)
    shot('s_jack_' + tag, objs, (3.6, 2.0, 5.6), (0.55, 0.75, 2.2), lens=65)
    shot('s_spade_' + tag, objs, (5.0, 2.8, -6.4), (0.5, 0.7, -2.9), lens=62)
    shot('s_under_' + tag, objs, (-3.0, 1.0, -5.6), (-0.2, 0.7, -2.7), lens=55)
    shot('s_step_' + tag, objs, (4.4, 2.2, -3.2), (1.0, 0.8, -1.5), lens=70)
mid = model(elev=1.0, deploy=0.5)
shot('s_mid_rear', mid, **Q_R)
shot('s_mid_front', mid, **Q_F)

# ---------- оси ----------
for tag, deploy in (('t', 0.0), ('d', 1.0)):
    objs = model(elev=1.0 if not deploy else 0.0, deploy=deploy)
    rods = axis_rods(deploy)
    for name, view in (('side', SIDE), ('top', TOP)):
        shot('x_%s_%s' % (name, tag), objs, **view)
        shot('x_%s_%s_axes' % (name, tag), rods, **view)

# ---------- расчёт ----------
fire = model(elev=30.0, deploy=1.0)
men = standing()
shot('m_q', fire + men, (-4.6, 3.6, -6.4), (0, 1.5, -2.2), lens=70, cull=False)
shot('m_side', fire + men, (25, 1.5, -2.2), (0, 1.5, -2.2), ortho=4.4, size=(1200, 900), cull=False)
shot('m_top', model(elev=0.0, deploy=1.0) + men, (0, 25, -2.3), (0, 0, -2.3), ortho=4.6, size=(1200, 900), cull=False)
shot('m_az20', model(az=20.0, elev=30.0, deploy=1.0) + standing(20.0), (0, 25, -2.3), (0, 0, -2.3), ortho=4.6, size=(1200, 900), cull=False)
shot('m_seat', model(elev=1.0) + seated(), (-4.4, 4.2, -5.8), (0, 1.4, -0.9), lens=68, cull=False)
print('renders done')
