# Этап 0 Hawkeye: проверка расчётом — расчёт из четырёх человек, боеукладка, откат против высоты цапф.
# blender -b --factory-startup -P stage0_fit.py -- <папка obj> <папка ba/obj> <выход>
# Запускать после stage0_measure.py: оси и сдвиг образца берутся из <выход>/measure.json.
# men_fit.obj делает tools/stage0_crew.js: наводчик и заряжающий стоя на задней площадке и сидя на скамьях.
import json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S

obj_dir, ba_dir, out = sys.argv[sys.argv.index('--') + 1:][:3]
out = os.path.abspath(out)                 # относительный путь рендера Blender считает от корня диска
R = json.load(open(os.path.join(out, 'measure.json'), encoding='utf-8'))
r3 = lambda a: [round(float(x), 3) for x in a]
TURRET, TRUN, MT = (np.array(R['gun'][k]) for k in ('turret_axis', 'trunnion', 'm119_trunnion'))
RECOIL, BA_ELEV = R['gun']['m119_recoil'], R['gun']['ba_travel_elev']

rv, rf = S.load(os.path.join(obj_dir, 'm1152.obj'))
mv, mf = S.load(os.path.join(obj_dir, 'm119.obj'))
fv, ff = S.load(os.path.join(obj_dir, 'men_fit.obj'))
cv, cf = S.load(os.path.join(obj_dir, 'men_m1152.obj'))
bv, bf = S.ba_parts(os.path.join(ba_dir, 'hull_hawkeye.obj'))
bv = bv + np.array(R['shift_ba'])
hull = S.split_hull(rv, rf)[0]
tree = S.bvh(rv, hull)


def compact(v, faces):
    ids = sorted({i for f in faces for i in f[2]})
    m = {i: k for k, i in enumerate(ids)}
    return v[ids], [(f[0], f[1], [m[i] for i in f[2]]) for f in faces]


gp, gf = compact(mv - MT + TRUN, [f for f in mf if S.node(f) == 'recoil'])
mp, mnt = compact(bv, [f for f in bf if S.node(f) in ('anim_turret_0', 'turret_special2', 'turret_special3')])


def gun(az, elev, kick=0.0, lift=0.0):
    q = S.rot_x(gp - np.array([0, 0, kick]), TRUN, elev) + np.array([0, lift, 0])
    return S.bvh(S.rot_y(q, TURRET, az), gf)


def mount(az):
    return S.bvh(S.rot_y(mp, TURRET, az), mnt)


def man(role):
    return compact(fv, [f for f in ff if S.node(f) == role])


F = {}

# ---------- откат против высоты цапф: какие возвышения свободны ----------
def clear_ranges(blocked, lo=-5, hi=72):
    free, start = [], None
    for e in range(lo, hi + 2):
        ok = e <= hi and e not in blocked
        if ok and start is None:
            start = e
        if not ok and start is not None:
            free.append([start, e - 1])
            start = None
    return free


F['trade'] = []
for lift in (0.0, 0.1, 0.2, 0.3):
    for kick in (0.10, 0.15, 0.20, round(RECOIL, 3)):
        row = {'lift': lift, 'recoil': kick, 'free': {}}
        for az in (0, 30, 45, 60, 90, -45, -90):
            row['free'][az] = clear_ranges({e for e in range(-5, 73) if gun(az, e, kick, lift).overlap(tree)})
        F['trade'].append(row)
        print('trade', lift, kick, row['free'], flush=True)

# ---------- расчёт у орудия: вращается вместе с ним ----------
fire = {r: man(r) for r in ('gunner', 'loader')}
F['crew_fire'] = {}
for role, (p, f) in fire.items():
    base = S.bvh(p, f)
    hits_gun = [[e, k] for e in (-5, 0, 20, 45, 72) for k in (0.0, round(RECOIL, 3)) if gun(0, e, k).overlap(base)]
    free_hull = [az for az in range(-180, 181, 5) if not S.bvh(S.rot_y(p, TURRET, az), f).overlap(tree)]
    F['crew_fire'][role] = {'box': S.box(p, f), 'hits_gun': hits_gun, 'hits_mount': len(mount(0).overlap(base)),
                            'free_azimuths': free_hull, 'radius': round(float(np.hypot(*(p[:, [0, 2]] - TURRET[[0, 2]]).mean(0))), 3)}
    print('crew_fire', role, F['crew_fire'][role], flush=True)

# ---------- походное положение: ствол над кабиной, расчёт на скамьях и в кабине ----------
trav = gun(0, BA_ELEV)
F['travel'] = {'elev': BA_ELEV, 'gun_hits_hull': len(trav.overlap(tree))}
for role in ('gunner_travel', 'loader_travel'):
    p, f = man(role)
    t = S.bvh(p, f)
    F['travel'][role] = {'box': S.box(p, f), 'hits_gun': len(trav.overlap(t)), 'hits_mount': len(mount(0).overlap(t)),
                         'hits_hull': len(t.overlap(tree))}
F['travel']['cab_hits_gun'] = len(trav.overlap(S.bvh(cv, cf)))
# низ ствола над крышей кабины в походном положении
pts = S.rot_x(gp, TRUN, BA_ELEV)
over = pts[(pts[:, 2] > -0.16) & (pts[:, 2] < 0.78)]
F['travel']['barrel_over_roof'] = round(float(over[:, 1].min() - R['cab']['roof_y'][1][1]), 3)
F['travel']['muzzle'] = r3(pts[pts[:, 2].argmax()])

# ---------- расчёт у орудия стоит на месте (прокси не в кости башни), орудие поворачивается ----------
for role, (p, f) in fire.items():
    base = S.bvh(p, f)
    F['crew_fire'][role]['static_hit_azimuths'] = [az for az in range(-95, 96, 5)
                                                  if any(gun(az, e, RECOIL).overlap(base) for e in range(-5, 73, 3)) or mount(az).overlap(base)]
    print('static', role, F['crew_fire'][role]['static_hit_azimuths'], flush=True)

# ---------- подбор мест у орудия: непрерывный сектор вокруг нуля без пересечения с корпусом и орудием ----------
def sector(p, f):
    lim = []
    for sign in (1, -1):
        az = 0
        while az < 180 and not S.bvh(S.rot_y(p, TURRET, sign * (az + 5)), f).overlap(tree):
            az += 5
        lim.append(sign * az)
    return [lim[1], lim[0]]


F['places'] = []
base_xz = {'gunner': (0.55, -2.85), 'loader': (-0.45, -3.15)}
for role, xs, zs in (('gunner', (0.45, 0.55, 0.65), (-2.45, -2.60, -2.85)), ('loader', (-0.40, -0.50, -0.60), (-2.90, -3.05, -3.20))):
    p0, f = fire[role]
    for x in xs:
        for z in zs:
            p = p0 + np.array([x - base_xz[role][0], 0, z - base_xz[role][1]])
            t = S.bvh(p, f)
            if S.bvh(p, f).overlap(tree) or any(gun(0, e, k).overlap(t) for e in (-5, 0, 20, 45, 72) for k in (0.0, round(RECOIL, 3))) or mount(0).overlap(t):
                continue
            F['places'].append({'role': role, 'x': x, 'z': z, 'sector': sector(p, f)})
            print('place', F['places'][-1], flush=True)

# ---------- боеукладка: центральный ящик перед установкой и два на колёсных арках ----------
def cuboid(lo, hi):
    v = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float)
    faces = [('box|ammo', '', q) for q in ([0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3])]
    return v, faces


# цилиндр подъёма образца (turret_special2/3, ширина 0,1 м) тянется вперёд до z -0,73: свой механизм ставить не туда
pp, pedestal = compact(bv, [f for f in bf if S.node(f) == 'anim_turret_0'])
men_travel = [S.bvh(*man(r)) for r in ('gunner_travel', 'loader_travel')]
floor, well = R['bed']['floor'], 1.217
F['ammo'] = {}
for name, lo, hi in (('centre', (-0.47, floor + 0.01, -1.32), (0.47, floor + 0.49, -0.90)),
                     ('side_l', (0.72, well + 0.01, -1.66), (1.04, well + 0.31, -0.86)),
                     ('side_r', (-1.04, well + 0.01, -1.66), (-0.72, well + 0.31, -0.86))):
    box = S.bvh(*cuboid(lo, hi))
    hits = {az: [e for e in range(-5, 73) if gun(az, e, RECOIL).overlap(box)] for az in range(-90, 91, 5)}
    F['ammo'][name] = {'box': [r3(lo), r3(hi)], 'hits_hull': len(box.overlap(tree)),
                       'pedestal_azimuths': [az for az in range(-90, 91, 5) if S.bvh(S.rot_y(pp, TURRET, az), pedestal).overlap(box)],
                       'gun_hits': {az: [e[0], e[-1]] for az, e in hits.items() if e},      # азимут: от и до по возвышению
                       'gun_travel': len(trav.overlap(box)), 'crew_travel': sum(len(t.overlap(box)) for t in men_travel)}
    print('ammo', name, F['ammo'][name], flush=True)
print('travel', F['travel'], flush=True)
json.dump(F, open(os.path.join(out, 'fit.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('FIT done')

# ---------- рендеры: поход и стрельба ----------
scene, cam = S.setup()
GREY, BLUE, SAND, GREEN, MAN, AMMO = (.56, .58, .55), (.14, .42, .82), (.72, .58, .28), (.25, .58, .34), (.82, .66, .55), (.55, .27, .5)
mk = lambda n, v, f, c: S.mesh_obj(scene, n, v, f, c)
B = lambda *names: [f for f in bf if S.node(f) in names]
car = [mk('rhs', rv, hull, GREY)]
gun_ba = [mk('gun', bv, B('weapon_0', 'recoil_0', 'turret_special', 'turret_special1', 'turret_special4', 'turret_special5', 'weapon_holder'), BLUE),
          mk('mount', bv, B('anim_turret_0', 'turret_special2', 'turret_special3'), SAND),
          mk('sup', bv, B('opora_pered_L', 'opora_pered_R', 'Special1', 'Special10', 'Special_opora_L', 'Special_opora_R', 'Special_opora1_1_L',
                          'Special_opora1_1_R', 'Special_opora2_L', 'Special_opora2_R', 'Special7', 'Special6', 'Special11'), GREEN)]
boxes = [mk(k, *cuboid(*v['box']), AMMO) for k, v in F['ammo'].items()]
cab = [mk('cab', cv, cf, MAN)]
travel = [mk(r, *man(r), MAN) for r in ('gunner_travel', 'loader_travel')]
fire_men = [mk(r, *man(r), MAN) for r in ('gunner', 'loader')]
every = car + gun_ba + boxes + cab + travel + fire_men
o = os.path.join(out, 'ortho')
S.views(scene, cam, every, o, 'travel', car + gun_ba[:2] + boxes + cab + travel)      # опоры в походе складываются, в образце они разложены
S.views(scene, cam, every, o, 'fire', car + gun_ba + boxes + cab + fire_men)
print('renders done')
