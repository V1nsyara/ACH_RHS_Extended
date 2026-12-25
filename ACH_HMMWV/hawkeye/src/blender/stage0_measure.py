# Этап 0 Hawkeye: замеры RHS M1152, RHS M119 и образца Broken Arrow в одной системе, перебор орудия по
# азимутам и возвышениям, рендеры для листов.
# blender -b --factory-startup -P stage0_measure.py -- <папка obj> <папка ba/obj> <выход>
# Система: X влево, Y вверх от земли, Z вперёд, метры (MLOD RHS с развёрнутым Z). Образец сдвинут по задней оси.
import json, math, os, sys
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S

obj_dir, ba_dir, out = sys.argv[sys.argv.index('--') + 1:][:3]
out = os.path.abspath(out)                 # относительный путь рендера Blender считает от корня диска
os.makedirs(os.path.join(out, 'ortho'), exist_ok=True)
J = lambda p: json.load(open(p, encoding='utf-8'))
r3 = lambda a: [round(float(x), 3) for x in a]

rv, rf = S.load(os.path.join(obj_dir, 'm1152.obj'))
mv, mf = S.load(os.path.join(obj_dir, 'm119.obj'))
rj, mj = J(os.path.join(obj_dir, 'm1152.json')), J(os.path.join(obj_dir, 'm119.json'))
bv, bf = S.ba_parts(os.path.join(ba_dir, 'hull_hawkeye.obj'))
cv, cf = S.ba_crew(os.path.join(ba_dir, 'hull_hawkeye.obj'))
bj = J(os.path.join(ba_dir, 'hull_hawkeye.json'))
bnode = lambda tail: np.array(next(n for n in bj['nodes'] if n['path'].endswith(tail))['pos'])

R = {}
# ---------- колёса и сдвиг образца ----------
rw = np.array([np.mean(rj['memory'][n], 0) for n in ('wheel_1_1_axis', 'wheel_1_2_axis', 'wheel_2_1_axis', 'wheel_2_2_axis')])
bw = np.array([bnode('L002/LR002'), bnode('L003/LR002')])
front, rear = float(rw[[0, 2], 2].mean()), float(rw[[1, 3], 2].mean())
R['wheels'] = {'rhs': {'front_z': round(front, 3), 'rear_z': round(rear, 3), 'base': round(front - rear, 3), 'axis_y': round(float(rw[:, 1].mean()), 3)},
               'ba': {'front_z': round(float(bw[0, 2]), 3), 'rear_z': round(float(bw[1, 2]), 3), 'base': round(float(bw[0, 2] - bw[1, 2]), 3),
                      'axis_y': round(float(bw[:, 1].mean()), 3)}}
for key, pts, verts, faces, names in (('rhs', None, rv, rf, ['wheel_1_1_hide', 'wheel_1_2_hide']), ('ba', None, bv, bf, ['LR002'])):
    b = S.box(verts, [f for f in faces if S.node(f) in names])
    R['wheels'][key]['radius'] = round((b[1][1] - b[0][1]) / 2, 3)
    R['wheels'][key]['outer_x'] = b[1][0]
SHIFT = np.array([0, 0, rear - float(bw[1, 2])])
R['shift_ba'] = r3(SHIFT)
bv, cv = bv + SHIFT, cv + SHIFT
B = lambda *names: [f for f in bf if S.node(f) in names]

# ---------- что на RHS снимается под орудийную установку ----------
R['drop'] = list(S.DROP)
hull, dropped, carrier = S.split_hull(rv, rf)
R['carrier_box'] = S.box(rv, carrier)
tree = S.bvh(rv, hull)
TRI_NODE = [S.node(f) for f in hull for _ in range(len(f[2]) - 2)]     # BVH режет грани веером
TRI_BOX = np.array([[S.used(rv, [f]).min(0), S.used(rv, [f]).max(0)] for f in hull for _ in range(len(f[2]) - 2)])


def hit_box(ids):
    b = TRI_BOX[sorted(ids)]
    return [r3(b[:, 0].min(0)), r3(b[:, 1].max(0))]




def ray(t, o, d, far=10.0):
    h = t.ray_cast(Vector(o), Vector(d), far)[0]
    return None if h is None else [round(h.x, 3), round(h.y, 3), round(h.z, 3)]


# ---------- кузов и кабина ----------
def down(x, z, top):
    h = ray(tree, (x, top, z), (0, -1, 0))
    return h[1] if h else None


R['bed_floor'] = [{'z': z, **{str(x): down(x, z, 1.6) for x in (0.0, 0.4, 0.8, 1.0)}} for z in (-0.3, -0.7, -1.1, -1.6, -2.0, -2.3)]
FLOOR = down(0.4, -1.6, 1.6)
R['bed'] = {'floor': FLOOR}
R['height_map'] = {'x': [round(float(x), 2) for x in np.arange(-1.2, 1.21, 0.2)],
                   'z': {round(float(z), 2): [down(float(x), float(z), 2.0) for x in np.arange(-1.2, 1.21, 0.2)] for z in np.arange(-0.2, -2.81, -0.2)}}
for name, y in (('low', FLOOR + 0.12), ('high', FLOOR + 0.3)):
    R['bed']['half_width_' + name] = [{'z': z, 'left': (ray(tree, (0, y, z), (1, 0, 0)) or [None])[0],
                                       'right': (ray(tree, (0, y, z), (-1, 0, 0)) or [None])[0]} for z in (-0.4, -1.0, -1.6, -2.1)]
R['bed']['front_wall_z'] = (ray(tree, (0.3, FLOOR + 0.15, -1.2), (0, 0, 1)) or [0, 0, None])[2]
R['bed']['tail_z'] = (ray(tree, (0.3, FLOOR - 0.1, -4.0), (0, 0, 1)) or [0, 0, None])[2]
R['cab'] = {'roof_y': [[z, down(0.3, z, 4)] for z in (0.0, 0.2, 0.4, 0.6, 0.75)],
            'roof_rear_z': next((round(float(z), 2) for z in np.arange(-0.8, 0.8, 0.02) if (down(0.3, float(z), 4) or 0) > 1.7), None),
            'roof_front_z': next((round(float(z), 2) for z in np.arange(1.6, -0.2, -0.02) if (down(0.3, float(z), 4) or 0) > 1.7), None)}
R['rhs_box'] = S.box(rv, hull)
R['nodes_rhs'] = {n: S.box(rv, [f for f in rf if S.node(f) == n]) for n in sorted({S.node(f) for f in rf})}
R['nodes_ba'] = {n: S.box(bv, B(n)) for n in sorted({S.node(f) for f in bf})}
R['crew_ba'] = S.box(cv, cf)

# ---------- орудие: оси образца и M119 ----------
TURRET = bnode('root/body/turret_0') + SHIFT
TRUN = bnode('anim_turret_0/weapon_0') + SHIFT
MUZ = bnode('weapon_0/shell_spawn_0') + SHIFT
d = MUZ - TRUN
BA_ELEV = math.degrees(math.atan2(0.11, 0.99))          # forward узла weapon_0
mt = np.mean(mj['memory']['osahlavne'], 0)
mt[0] = 0
M_MUZ = np.array(mj['memory']['usti hlavne'][0])
M_AX = np.array(mj['memory']['konec hlavne'][0])
rec = [f for f in mf if S.node(f) == 'recoil']
rb = S.box(mv, rec)
ax = np.array(mj['memory']['recoil_axis'])
RECOIL = 0.3 * float(np.linalg.norm(ax[1] - ax[0]))     # offset1 = -0.3 в длинах оси (model.cfg M119)
R['gun'] = {'turret_axis': r3(TURRET), 'trunnion': r3(TRUN), 'ba_travel_elev': round(BA_ELEV, 1),
            'ba_muzzle_from_trunnion': round(float(np.hypot(d[1], d[2])), 3),
            'm119_trunnion': r3(mt), 'm119_muzzle_from_trunnion': round(float(M_MUZ[2] - mt[2]), 3),
            'm119_breech_behind_trunnion': round(float(mt[2] - rb[0][2]), 3), 'm119_barrel_above_trunnion': round(float(M_MUZ[1] - mt[1]), 3),
            'm119_recoil': round(RECOIL, 3), 'm119_breech_box': rb}

gv_ba = bv.copy()
gun_ba_faces = B('weapon_0', 'recoil_0', 'turret_special', 'turret_special1', 'turret_special4', 'turret_special5')
ids = sorted({i for f in gun_ba_faces for i in f[2]})
gv_ba[ids] = S.rot_x(bv[ids], TRUN, -BA_ELEV)           # ствол образца в ноль
gv_m = mv - mt + TRUN                                   # M119: цапфы на цапфы образца
GUNS = {'m119': (gv_m, rec), 'ba': (gv_ba, gun_ba_faces)}
mount_faces = B('anim_turret_0', 'turret_special2', 'turret_special3')

# перебор: азимут 0 — ствол вперёд над кабиной, 180 — назад
ELEVS = list(range(-5, 73))


def compact(v, faces):
    """Только свои вершины: BVH по всей сетке образца строился бы тысячи раз."""
    ids = sorted({i for f in faces for i in f[2]})
    m = {i: k for k, i in enumerate(ids)}
    return v[ids], [(f[0], f[1], [m[i] for i in f[2]]) for f in faces]


R['sweep'] = {}
for key, (gv, gf) in GUNS.items():
    pts, fs = compact(gv, gf)
    for kick in (0.0, RECOIL):
        res = {}
        base = [S.rot_x(pts - np.array([0, 0, kick]), TRUN, e) for e in ELEVS]
        for az in range(0, 360, 5):
            bad, hits, tris = [], set(), set()
            for e, q in zip(ELEVS, base):
                ov = S.bvh(S.rot_y(q, TURRET, az), fs).overlap(tree)
                if ov:
                    bad.append(e)
                    hits |= {TRI_NODE[j] for _, j in ov}
                    tris |= {j for _, j in ov}
            lo = -5 if not bad else (bad[-1] + 1 if bad[-1] < 72 else None)
            res[az] = {'min_elev': lo, 'blocked': bad, 'hits': sorted(hits), 'where': hit_box(tris) if tris else None}
        R['sweep'][key + ('_recoil' if kick else '')] = res
        print(key, kick, {a: v['min_elev'] for a, v in res.items() if a % 15 == 0}, flush=True)
res = {}
pts, fs = compact(bv, mount_faces)
for az in range(0, 360, 5):
    ov = S.bvh(S.rot_y(pts, TURRET, az), fs).overlap(tree)
    if ov:
        res[az] = hit_box({j for _, j in ov})
R['sweep']['mount_vs_hull'] = res

# низ казённика (с откатом) над полом кузова по возвышению и азимуту 180
rids = sorted({i for f in rec for i in f[2]})
R['breech_low'] = [[e, round(float(S.rot_x(gv_m[rids] - [0, 0, RECOIL], TRUN, e)[:, 1].min()), 3)] for e in (0, 20, 45, 60, 72)]
R['muzzle_reach'] = [[az, r3(S.rot_y(np.array([TRUN + [0, 0.033, R['gun']['m119_muzzle_from_trunnion']]]), TURRET, az)[0])] for az in (0, 90, 180)]
R['breech_at'] = [[az, r3(S.rot_y(np.array([TRUN - [0, 0, R['gun']['m119_breech_behind_trunnion']]]), TURRET, az)[0])] for az in (0, 30, 45, 90, 180)]
R['mount_radius'] = round(float(np.hypot(*(S.used(bv, mount_faces)[:, [0, 2]] - TURRET[[0, 2]]).T).max()), 3)

# ---------- опоры, площадка и колёса ----------
steer = math.radians(38)                                # wheel_x_steering в model.cfg: 0,663 рад
wheel = S.used(rv, [f for f in rf if S.node(f) == 'wheel_1_1_hide'])
pivot = np.array([np.mean(rj['memory']['wheel_1_1_steering_axis'], 0)])[0]
sw = np.concatenate([S.rot_y(wheel, pivot, a) for a in np.linspace(-38, 38, 39)])
R['front_wheel_sweep'] = [r3(sw.min(0)), r3(sw.max(0))]
R['front_wheel_damper'] = 0.12                          # ход подвески из model.cfg, ±
R['rear_wheel_box'] = S.box(rv, [f for f in rf if S.node(f) == 'wheel_1_2_hide'])
R['front_bumper_z'] = R['rhs_box'][1][2]
supports = {'front_jacks': B('opora_pered_L', 'opora_pered_R', 'Special1', 'Special10'),
            'rear_spades': B('Special_opora_L', 'Special_opora_R', 'Special_opora1_1_L', 'Special_opora1_1_R', 'Special_opora2_L', 'Special_opora2_R'),
            'platform': B('Special7'), 'side_steps': B('Special6', 'Special11')}
wheels_f = [f for f in rf if S.node(f).startswith('wheel_')]
wt = S.bvh(rv, wheels_f)
R['supports'] = {k: {'box': S.box(bv, v), 'hits_wheels': len(S.bvh(bv, v).overlap(wt)), 'hits_hull': len(S.bvh(bv, v).overlap(tree))} for k, v in supports.items()}

json.dump(R, open(os.path.join(out, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('MEASURE', json.dumps({k: v for k, v in R.items() if k not in ('sweep', 'nodes_rhs', 'nodes_ba')}, ensure_ascii=False))

# ---------- рендеры ----------
scene, cam = S.setup()
GREY, CAB, DOOR = (.56, .58, .55), (.44, .47, .44), (.5, .46, .4)
RED, BLUE, SAND, GREEN, MAN, DROPC = (.82, .3, .2), (.14, .42, .82), (.72, .58, .28), (.25, .58, .34), (.82, .66, .55), (.85, .2, .2)
mk = lambda n, v, f, c: S.mesh_obj(scene, n, v, f, c)
r_keep = [mk('rhs', rv, [f for f in hull if not S.node(f).startswith(('wheel_', 'door_'))], GREY),
          mk('rhs_wheels', rv, [f for f in hull if S.node(f).startswith('wheel_')], CAB),
          mk('rhs_doors', rv, [f for f in hull if S.node(f).startswith('door_')], DOOR)]
r_drop = [mk('rhs_drop', rv, dropped, DROPC)]
r_full = [mk('rhs_full', rv, rf, GREY)]
ba_hull = [mk('ba_body', bv, B('body'), GREY), mk('ba_wheels', bv, B('L002', 'L003', 'LR002', 'R002', 'R003', 'RR002'), CAB)]
ba_gun = [mk('ba_gun', bv, gun_ba_faces + B('weapon_holder'), BLUE)]
ba_mount = [mk('ba_mount', bv, mount_faces, SAND)]
ba_sup = [mk('ba_sup', bv, sum(supports.values(), []), GREEN)]
ba_men = [mk('ba_men', cv, cf, MAN)]
men = []
for name in ('men_m1152', 'men_m119'):
    v, f = S.load(os.path.join(obj_dir, name + '.obj'))
    men.append((v, f))
cab_men = [mk('men_cab', men[0][0], men[0][1], MAN)]
m119_all = [mk('m119', mv, [f for f in mf if S.node(f) != 'muzzleflash'], GREY), mk('m119_men', men[1][0], men[1][1], MAN)]
every = r_keep + r_drop + r_full + ba_hull + ba_gun + ba_mount + ba_sup + ba_men + cab_men + m119_all
o = os.path.join(out, 'ortho')
S.views(scene, cam, every, o, 'ba', ba_hull + ba_gun + ba_mount + ba_sup + ba_men)
S.views(scene, cam, every, o, 'rhs', r_full)
S.views(scene, cam, every, o, 'cut', r_keep + r_drop)
S.views(scene, cam, every, o, 'fit', r_keep + ba_gun + ba_mount + ba_sup + cab_men + ba_men)
S.views(scene, cam, every, o, 'm119', m119_all)
# крупно: корма образца и кузов RHS без навесного
for tag, objs in (('z_ba', ba_hull + ba_gun + ba_mount + ba_sup), ('z_rhs', r_keep), ('z_fit', r_keep + ba_gun + ba_mount + ba_sup + ba_men)):
    S.shot(scene, cam, every, os.path.join(o, tag + '.png'), objs, (-4.6, 4.2, -6.4), (0, 1.0, -1.8), (1400, 1000), lens=62)
    S.shot(scene, cam, every, os.path.join(o, tag + '_l.png'), objs, (5.2, 3.4, -5.2), (0, 1.0, -1.8), (1400, 1000), lens=62)
print('renders done')
