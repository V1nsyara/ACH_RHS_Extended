# Этап 2: пересечения своей башни в движении — с корпусом, сама с собой, пулемёт командира, голова водителя.
# blender -b --factory-startup -P stage2_check.py -- <turret.obj> <pivots.json> <корпус res1.obj без антенн> <men_out.obj> <выход.json>
# Проверяется взаимное пересечение треугольников (BVH), без запаса. Азимут от носа влево.
import json, math, sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, pivots_json, hull_obj, men_obj, out = args[:5]
m2_obj = args[5] if len(args) > 5 else None          # пулемёт M2 из RHS: переносится по pivots.json
P = json.load(open(pivots_json, encoding='utf-8'))
AX = np.array(P['turret_axis'])
TR = np.array(P['trunnion'])
CM = np.array(P['cmdr_axis'])


def read(path, keep=lambda n: True):
    """OBJ -> {объект: (вершины Nx3, треугольники)}."""
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f ') and keep(name):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            objs.setdefault(name, []).extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    V = np.array(v)
    res = {}
    for n, tris in objs.items():
        used = sorted({i for t in tris for i in t})
        remap = {i: k for k, i in enumerate(used)}
        res[n] = (V[used], [tuple(remap[i] for i in t) for t in tris])
    return res


def tree(meshes):
    """общий BVH и номер объекта для каждого треугольника."""
    verts, tris, owner = [], [], []
    for name, (v, t) in meshes:
        b = len(verts)
        verts.extend(Vector(p) for p in v)
        tris.extend(tuple(b + i for i in x) for x in t)
        owner.extend([name] * len(t))
    return BVHTree.FromPolygons(verts, tris, epsilon=0.0), owner


def yaw(v, centre, deg):
    a = math.radians(deg)
    q = v - centre
    x = q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a)
    z = q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)
    return np.stack([x, q[:, 1], z], 1) + centre


def pitch(v, deg):
    """поворот вокруг оси цапф: + вверх."""
    a = math.radians(deg)
    q = v - TR
    y = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a)
    z = q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)
    return np.stack([q[:, 0], y, z], 1) + TR


T = read(turret_obj)
if m2_obj:
    off = np.array(P['m2_rhs']['offset'])
    for n, (v, t) in read(m2_obj).items():
        T['cmdr_gun|m2_rhs'] = (v + off, t)
bone = lambda n: n.split('|')[0]
part = lambda n: n.split('|')[1]
BASE = [n for n in T if bone(n) in ('otocvez', 'hatch_gunner', 'hatch_commander')]
CMDR = [n for n in T if bone(n) in ('cmdr_turret', 'cmdr_gun')]         # вертлюг со щитом и пулемёт
ELEV = [n for n in T if bone(n) in ('otochlaven', 'recoil')]
hull = read(hull_obj, lambda n: 'muzzleflash' not in n)
HT, _ = tree(hull.items())
R = {}


def hits(a_meshes, b_tree, b_owner=None):
    ta, oa = tree(a_meshes)
    res = set()
    for i, j in ta.overlap(b_tree):
        res.add((oa[i], b_owner[j] if b_owner else 'корпус'))
    return res


# ---------- 1. вращающееся основание и башенка командира против корпуса ----------
rot = {}
for az in range(0, 360, 3):
    for a, _ in hits([(n, (yaw(T[n][0], AX, az), T[n][1])) for n in BASE + CMDR], HT):
        rot.setdefault(part(a), []).append(az)
R['base_vs_hull'] = rot

# ---------- 2. орудие против корпуса ----------
swing = [n for n in ELEV if part(n) != 'chute']          # лоток внутри погона: салон переделывается на этапе 5
AZ = list(range(0, 360, 15))
dep, ele = [], []
worst = {}
for az in AZ:
    for key, angles, res in (('dep', [-0.5 * k for k in range(0, 21)], dep), ('ele', [0.5 * k for k in range(0, 31)], ele)):
        best = None
        for th in angles:
            h = hits([(n, (yaw(pitch(T[n][0], th), AX, az), T[n][1])) for n in swing], HT)
            if h:
                worst['%s_%d' % (key, az)] = {'angle': th, 'parts': sorted({part(a) for a, _ in h})}
                break
            best = th
        res.append(best)
R['gun_vs_hull'] = {'az': AZ, 'depression': dep, 'elevation': ele, 'first_hit': worst}

# ---------- 3. качающийся блок против самой башни ----------
static = [(n, T[n]) for n in BASE + CMDR]
ST, so = tree(static)
at = lambda th: {(part(a), part(b)) for a, b in hits([(n, (pitch(T[n][0], th), T[n][1])) for n in ELEV], ST, so)}
zero = at(0)
R['self_at_zero'] = sorted(zero)
new = {}
for angles in ([-0.5 * k for k in range(1, 21)], [0.5 * k for k in range(1, 31)]):
    for th in angles:
        for pair in at(th) - zero:
            new.setdefault('%s / %s' % pair, th)
R['self_new'] = new

# ---------- 4. башенка командира с M2: до каких углов поворачивается ----------
others = [n for n in BASE + ELEV]
M2 = {}
for th in (-5, 0, 10):
    ot, oo = tree([(n, (pitch(T[n][0], th) if n in ELEV else T[n][0], T[n][1])) for n in others])
    turn = lambda az: {(part(a), part(b)) for a, b in hits([(n, (yaw(T[n][0], CM, az), T[n][1])) for n in CMDR], ot, oo)}
    z = turn(0)
    lim = {}
    for sign, key in ((1, 'left'), (-1, 'right')):
        lim[key] = 180
        for az in range(3, 181, 3):
            n_ = turn(sign * az) - z
            if n_:
                lim[key] = az - 3
                lim[key + '_hit'] = sorted('%s / %s' % p for p in n_)[:4]
                break
    M2[str(th)] = lim
R['m2_turn'] = M2

# ---------- 5. голова водителя в открытом люке ----------
men = read(men_obj, lambda n: n == 'driver')['driver'][0]            # манекен tools/crew.js, координаты замеров
head = men[(np.hypot(men[:, 0] - 0.438, men[:, 2] - 1.85) < 0.30) & (men[:, 1] > 1.80)]
R['head_top'] = round(float(head[:, 1].max()), 3)
close = {}
for th in (0, -2.5, -5, -7.5):
    best = (9.0, None)
    for az in range(-45, 76, 1):
        gt, _ = tree([(n, (yaw(pitch(T[n][0], th), AX, az), T[n][1])) for n in swing])
        d = min(gt.find_nearest(Vector(p))[3] for p in head[::3])
        if d < best[0]:
            best = (d, az)
    close[str(th)] = {'distance': round(best[0], 3), 'az': best[1]}
R['head_distance'] = close
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False))
