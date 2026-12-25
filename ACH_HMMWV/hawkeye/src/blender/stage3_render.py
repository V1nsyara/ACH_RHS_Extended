# Этап 3: рендеры раскладывания. Позы — stage3_kin.py: по model.cfg и точкам Memory, как их считает движок.
# blender -b --factory-startup -P stage3_render.py -- <gun_res1.obj> <axes.json> <model.cfg> <memory.json> <папка рендеров>
# Задние грани отсекаются, как в игре: дыра в модели видна дырой.
import os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S
import stage2_kin as K
import stage3_kin as K3

obj, axes, cfg, mem, out = (os.path.abspath(a) for a in sys.argv[sys.argv.index('--') + 1:][:5])
os.makedirs(out, exist_ok=True)
m = K.Model(obj, axes)
eng = K3.Engine(cfg, mem)
scene, cam = S.setup()
scene.display.shading.show_backface_culling = True
every, cache = [], {}
AXIS = (1.0, .1, .1)


def model(phase):
    """-> объекты модели на данной доле раскладывания."""
    if phase not in cache:
        v = eng.pose(m, phase)
        cache[phase] = [S.mesh_obj(scene, '%s_%d' % (n, len(every) + i), v, m.of(n), K.color(n)) for i, n in enumerate(m.groups)]
        every.extend(cache[phase])
    return cache[phase]


def shot(tag, objs, pos, target, size=(1400, 950), ortho=None, lens=60):
    S.shot(scene, cam, every, os.path.join(out, tag + '.png'), objs, pos, target, size, ortho=ortho, lens=lens)


def rod(a, b, r=0.012):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, [0, 1, 0] if abs(d[1]) < 0.9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    ring = [u * np.cos(t) * r + w * np.sin(t) * r for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    pts = np.array([a + p for p in ring] + [b + p for p in ring])
    faces = [('', '', [k, (k + 1) % 8, (k + 1) % 8 + 8, k + 8]) for k in range(8)]
    faces += [('', '', list(range(8))[::-1]), ('', '', list(range(8, 16)))]
    o = S.mesh_obj(scene, 'axis_%d' % len(every), pts, faces, AXIS)
    every.append(o)
    return o


def axis_rods(phase):
    """Оси анимаций из Memory: отрезок от первой точки ко второй, перенесённый вместе с родителем кости."""
    M = eng.matrices(phase)
    rods, done = [], set()
    for bone, anims in eng.anims.items():
        a = anims[0]
        p = eng.parent.get(bone, '')
        P = M[p] if p else np.eye(4)
        g = [K3.TO_G[:3, :3] @ np.array(q) + K3.TO_G[:3, 3] for q in eng.axes[a['axis']]]
        g = [P[:3, :3] @ q + P[:3, 3] for q in g]
        u = g[1] - g[0]
        half = 0.78 if bone.startswith('platform') else 0.16
        c = g[0]
        if a['type'] == 'translation':                                  # у сдвига точка не важна: ставим отрезок в саму деталь
            if bone not in m.ids:
                continue
            c = eng.pose(m, phase)[m.ids[bone]].mean(0)
            half = 0.25
        rods.append(rod(c - u * half, c + u * half))
    return rods


Q_R = dict(pos=(-7.6, 6.0, -10.4), target=(0, 1.2, -0.8), size=(1200, 850))
Q_F = dict(pos=(8.6, 5.8, 9.1), target=(0, 1.2, -0.4), size=(1200, 850))
SIDE = dict(pos=(25, 1.4, -0.6), target=(0, 1.4, -0.6), ortho=7.4, size=(1800, 760))
TOP = dict(pos=(0, 25, -0.6), target=(0, 0, -0.6), ortho=7.4, size=(1800, 1000))

SEQ = (0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0)
for k, f in enumerate(SEQ):
    objs = model(f)
    shot('q_rear_%d' % k, objs, **Q_R)
    shot('q_front_%d' % k, objs, **Q_F)
    shot('side_%d' % k, objs, **SIDE)

# подкосы: крупно сзади-слева и сверху
for k, f in enumerate((0.0, 0.2, 0.35, 0.45, 0.55, 0.65)):
    objs = model(f)
    shot('br_q_%d' % k, objs, (4.9, 3.2, -6.4), (0.8, 0.95, -3.0), size=(1000, 800), lens=52)
    shot('br_top_%d' % k, objs, (0.9, 20, -3.0), (0.9, 0, -3.0), size=(900, 800), ortho=2.8)

# откидной верх опоры ствола
for k, f in enumerate((0.0, 0.89, 0.93, 1.0)):
    shot('gr_%d' % k, model(f), (1.55, 2.55, 1.55), (0, 1.9, 0.27), size=(900, 750), lens=170)
# домкраты, подножка, площадка
for k, f in enumerate((0.0, 0.2, 0.35)):
    shot('jk_%d' % k, model(f), (3.9, 2.0, 6.0), (0.7, 0.62, 2.2), size=(900, 750), lens=55)
for k, f in enumerate((0.0, 0.15, 0.3)):
    shot('st_%d' % k, model(f), (4.4, 2.2, -3.2), (1.0, 0.8, -1.5), size=(900, 750), lens=70)
for k, f in enumerate((0.55, 0.68, 0.8)):
    shot('pl_%d' % k, model(f), (-4.2, 2.6, -6.2), (0, 0.6, -3.0), size=(900, 750), lens=65)

# оси
for tag, f in (('t', 0.0), ('d', 1.0)):
    objs = model(f)
    rods = axis_rods(f)
    for name, view in (('side', SIDE), ('top', TOP)):
        shot('x_%s_%s' % (name, tag), objs, **view)
        shot('x_%s_%s_axes' % (name, tag), rods, **view)
print('renders done')
