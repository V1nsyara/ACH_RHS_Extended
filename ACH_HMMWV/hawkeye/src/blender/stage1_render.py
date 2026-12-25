# Этап 1: рендеры корпуса до и после, крупные планы, проверка дыр (отсечение задних граней), все LOD.
# blender -b --factory-startup -P stage1_render.py -- <папка с old_*.obj и new_*.obj от tools/stage1_obj.js> <выход> <папка obj замеров> <measure.json>
# Орудие (M119, цапфы +0,2 м) и сидящие на скамьях — те же положения, что в stage1_check.py.
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S

src, out, obj_dir, meas = (os.path.abspath(a) for a in sys.argv[sys.argv.index('--') + 1:][:4])
os.makedirs(out, exist_ok=True)
scene, cam = S.setup()
GREY, SAND, ORANGE, BODY = (.56, .58, .55), (.82, .66, .28), (.9, .42, .18), (.42, .6, .78)
every = []
cache = {}


def load(name, color=None):
    """-> объекты сцены из <name>.obj: rhs, new, rest разными цветами (color — всё одним)."""
    if (name, color) not in cache:
        v, faces = S.load(os.path.join(src, name + '.obj'))
        objs = []
        for kind, c in (('rhs', GREY), ('new', SAND), ('rest', ORANGE)):
            part = [f for f in faces if S.node(f) == kind]
            if part:
                objs.append(S.mesh_obj(scene, name + '_' + kind, v, part, color or c))
        every.extend(objs)
        cache[(name, color)] = objs
    return cache[(name, color)]


def shot(tag, objs, pos, target, size=(1400, 950), ortho=None, lens=60, cull=True):
    scene.display.shading.show_backface_culling = cull
    S.shot(scene, cam, every, os.path.join(out, tag + '.png'), objs, pos, target, size, ortho=ortho, lens=lens)


VIEWS = {'q_front': dict(pos=(6.8, 4.6, 7.2), target=(0, 1.0, -0.2)), 'q_rear': dict(pos=(-6.0, 4.8, -8.2), target=(0, 1.0, -0.6)),
         'side': dict(pos=(25, 1.5, -0.2), target=(0, 1.5, -0.2), ortho=6.2, size=(1600, 800)),
         'top': dict(pos=(0, 25, -0.2), target=(0, 0, -0.2), ortho=6.2, size=(1600, 800)),
         'rear': dict(pos=(0, 1.3, -25), target=(0, 1.3, 0), ortho=3.6, size=(1000, 800))}
for tag in ('old', 'new'):
    for name, v in VIEWS.items():
        shot(tag + '_' + name, load(tag + '_res1'), **v)
new = load('new_res1')
shot('d_tail', new, (-2.3, 1.7, -5.0), (-0.1, 0.65, -2.35), lens=62)
shot('d_tail_l', new, (2.9, 1.1, -4.4), (0.3, 0.6, -2.35), lens=70)
shot('d_under', new, (-1.9, 0.25, -4.3), (-0.2, 0.6, -2.3), lens=55)
shot('d_bed', new, (-0.3, 4.4, -3.9), (0, 0.9, -0.9), lens=55)
shot('d_seat', new, (0.0, 2.5, -2.4), (-0.75, 1.05, -0.45), lens=55)
shot('d_rest', new, (-1.3, 2.75, 1.4), (0, 1.88, 0.22), lens=75)
shot('d_rest_front', new, (0, 1.95, 2.4), (0, 1.9, 0.25), lens=140)
shot('d_cab_in', load('new_pilot'), (0.15, 1.55, 0.55), (-0.35, 1.45, -0.4), lens=18)
# дыры: вид изнутри кузова и снизу-сзади, прежняя модель рядом
for tag in ('old', 'new'):
    shot(tag + '_h_in', load(tag + '_res1'), (0, 1.75, -2.1), (0, 1.0, 0.3), lens=20)
# остальные LOD: прежний и новый
for lod in ('res2', 'res3', 'cargo', 'pilot', 'shadow', 'fire', 'viewg', 'geo'):
    cull = lod in ('res2', 'res3', 'cargo', 'pilot')
    for tag in ('old', 'new'):
        shot('lod_%s_%s' % (lod, tag), load(tag + '_' + lod), **VIEWS['q_rear'], cull=cull)
shot('lod_physx_new', load('new_physx'), **VIEWS['q_rear'], cull=False)
shot('lod_res0_new', load('new_res0'), **VIEWS['q_rear'])
shot('lod_geo_side', load('new_geo', BODY), **VIEWS['side'], cull=False)

# ---------- орудие и расчёт ----------
R = json.load(open(meas, encoding='utf-8'))
TURRET, TRUN0, MT = (np.array(R['gun'][k]) for k in ('turret_axis', 'trunnion', 'm119_trunnion'))
TRUN = TRUN0 + [0, 0.2, 0]
GUN, MAN = (.3, .55, .9), (.45, .72, .45)
mv, mf = S.load(os.path.join(obj_dir, 'm119.obj'))
gun_faces = [f for f in mf if S.node(f) in ('recoil', 'otochlaven')]


def gun(tag, az, elev):
    v = S.rot_y(S.rot_x(mv - MT + TRUN, TRUN, elev), TURRET, az)
    o = S.mesh_obj(scene, tag, v, gun_faces, GUN)
    every.append(o)
    return o


travel = gun('gun_travel', 0, 1.0)
shot('g_travel_side', new + [travel], (25, 1.45, -0.4), (0, 1.45, -0.4), size=(1600, 800), ortho=6.4, cull=False)
shot('g_travel_rest', new + [travel], (-1.2, 2.5, 1.6), (0, 1.9, 0.2), lens=70, cull=False)
shot('g_travel_q', new + [travel], (-6.0, 4.8, -8.2), (0, 1.1, -0.6))
# опора сложена: ствол проходит над ней
v, faces = S.load(os.path.join(src, 'new_res1.obj'))
rest = [f for f in faces if S.node(f) == 'rest']
w = v.copy()
i = sorted({i for f in rest for i in f[2]})
dy, dz = v[i, 1] - 1.875, v[i, 2] - 0.270
w[i, 1], w[i, 2] = 1.875 + dz, 0.270 - dy
folded = load('new_res1')[:2] + [S.mesh_obj(scene, 'rest_folded', w, rest, ORANGE)]
every.append(folded[-1])
shot('g_folded', folded + [gun('gun_low', 5, 1.0)], (-1.2, 2.5, 1.6), (0, 1.9, 0.2), lens=70, cull=False)
fv, ff = S.load(os.path.join(obj_dir, 'men_fit.obj'))
men = []
for role, side in (('gunner_travel', 1), ('loader_travel', -1)):
    men.append(S.mesh_obj(scene, role, fv + np.array([-0.03 * side, -0.095, -0.033]), [f for f in ff if S.node(f) == role], MAN))
every.extend(men)
shot('m_seat_q', new + men + [travel], (-4.2, 4.0, -5.4), (0, 1.3, -0.7), lens=65, cull=False)
shot('m_seat_rear', new + men + [travel], (0, 1.6, -25), (0, 1.6, 0), size=(1100, 900), ortho=3.0, cull=False)
print('renders done')
