# Подбор поз расчёта M1129: параметрический манекен (rig.py) против поля расстояний до машины (field.py).
# python poses.py <data.json от export.js> <временная папка> <выход poses.json> [имена поз для пересчёта]
# Все координаты — замеры (X влево, Y вверх, Z вперёд). Курс — от носа, влево положительный.
import copy, json, math, os, sys
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig as R
import field as FL
from rig import V, s_of, nrm

DISC, STEP, FLOOR, SEAT, CSEAT = 1.043, 1.25, 0.815, 1.08, 1.11
EYEPIECE = V(-0.235, 1.9027, -1.739)                      # 1,2 см за наглазником на 64°
WHEEL_TOP = V(-0.283, 1.68, -1.65)                        # горизонтальный штурвал, r 0,055
WHEEL_SIDE = V(-0.255, 1.515, -1.995)                     # боковой штурвал, плоскость y-z, r 0,06
GRIP_PISTOL = V(-0.476, 2.70, -0.163)                     # M240B: пистолетная рукоятка (правая ладонь)
GRIP_STOCK = V(-0.4536, 2.787, -0.29)                     # низ приклада (левая ладонь: локоть вниз, лицо открыто)
PROXY_LOADER = V(0.42, 2.103, -2.0)                       # под ванильную FFV vehicle_turnout_2: подошвы на 0,853 ниже
PROXY_5TH, YAW_5TH = V(0.6, 1.921, -0.631), -90.0         # прокси RHS cargo01.001 (Troop Commander)
PROXY_CMD_RHS = V(-0.461, 1.942, -0.616)                  # прокси RHS gunner.001 (поза оператора CROWS)
SHIFT_5TH = 0.19                                          # пятый номер внутри — вперёд по левой скамье
PEL_SEAT = 1.222                                          # сустав таза сидящих на скамье 1,08: бёдра тонут в сиденье, как в позах RHS


def path_set(q, path, val):
    keys = path.split('.')
    d = q
    for k in keys[:-1]:
        d = d[int(k)] if isinstance(d, (list, np.ndarray)) else d[k]
    k = keys[-1]
    if isinstance(d, (list, np.ndarray)):
        d[int(k)] = val
    else:
        d[k] = val


def own_body(man, G):
    """локоть и середина предплечья не в жилете; голени, колени и ступни не друг в друге."""
    J = lambda b: man.joint(G, b)
    res = []
    for s in ('left', 'right'):
        for p, need in ((J(s + 'forearm'), 0.215), ((J(s + 'forearm') + J(s + 'hand')) / 2, 0.200)):
            res.append(max(0.0, need - R.seg_dist(p, p, J('spine'), J('spine3'), 12)) * 7)
    for a, b in (('shin', 'shin'), ('thigh', 'shin'), ('shin', 'thigh')):
        p, q, _ = R.capsule(man, G, a + '_l')
        u, v, _ = R.capsule(man, G, b + '_r')
        res.append(max(0.0, 0.155 - R.seg_dist(p, q, u, v)) * 8)
    return np.array(res)


class Pose:
    knee_max = 128

    def __init__(self, man, name, base, free, field, extra=None, grips=(), floor=None, margin=0.006, soft_bones=(), starts=10):
        self.man, self.name, self.base, self.free, self.field = man, name, base, free, field
        self.extra, self.grips, self.floor, self.margin, self.starts = extra, grips, floor, margin, starts
        self.idx = np.arange(len(man.bone))
        self.bones = [man.bone[i] for i in self.idx]
        self.soft = np.array([any(b.startswith(s) for s in soft_bones) for b in self.bones])
        self.is_hand = np.array(['hand' in b for b in self.bones])
        self.is_foot = np.array([('foot' in b or 'toe' in b) for b in self.bones])

    def q(self, x):
        q = copy.deepcopy(self.base)
        for (path, *_), v in zip(self.free, x):
            path_set(q, path, float(v))
        return q

    def resolve(self, q):
        """параметры, задающие точки хватов на штурвалах."""
        for s in ('left', 'right'):
            a = q['arm_' + s]
            if 'rim_top' in a:
                t = math.radians(a['rim_top'])
                a['grip'] = WHEEL_TOP + V(math.cos(t) * 0.058, 0.006, math.sin(t) * 0.058)
                p = math.radians(a['fdir'])
                a['f'], a['n'] = V(math.cos(p), -0.35, math.sin(p)), V(0, -1, 0)
            if 'rim_side' in a:
                t = math.radians(a['rim_side'])
                a['grip'] = WHEEL_SIDE + V(-0.022, math.sin(t) * 0.06, math.cos(t) * 0.06)
                a['f'], a['n'] = V(0.55, a['fy'], a['fz']), V(1, 0, 0)
        return q

    def residuals(self, x):
        q = self.resolve(self.q(x))
        G, info = self.man.build(q)
        sk = self.man.skin(G, self.idx)
        d = self.field(sk)
        margin = np.full(len(d), self.margin)
        margin[self.soft] = -0.025                                       # посадка: таз и бёдра на сиденье
        m = sk * R.FLIP
        # точки внутри тела (между кожей и осью кости): корпус RHS незамкнут, и без них часть тела «пролезает» за лист
        ax = self.man.axis(G)[self.idx]
        mid = sk + (ax - sk) * 0.5
        core = sk + (ax - sk) * 0.92
        inner = [mid, core]
        d_in = [self.field(p) for p in inner]
        m_in = [np.full(len(d), 0.012), np.full(len(d), 0.012)]
        m_in[0][self.soft] = -1.0
        for g in self.grips:                                             # ладони на рукоятках: касание задумано
            gp = V(g(q)) if callable(g) else V(g)
            near = self.is_hand & (np.linalg.norm(m - gp, axis=1) < 0.10)
            margin[near] = -0.03
            for mm in m_in:
                mm[near] = -1.0
        if self.floor is not None:
            on = self.is_foot & (m[:, 1] < self.floor + 0.05)
            margin[on] = -1.0
            for mm in m_in:
                mm[self.is_foot & (m[:, 1] < self.floor + 0.07)] = -1.0
        res = [np.maximum(0.0, margin - d) * 6.0]
        res += [np.maximum(0.0, mm - dd) * 4.0 for mm, dd in zip(m_in, d_in)]
        res.append(R.self_overlap(self.man, G) * 22.0)
        res.append(own_body(self.man, G))
        misc = []
        for s in ('left', 'right'):
            misc += [info[s + '_arm_short'] * 25, info[s + '_leg_short'] * 25, info[s + '_ankle_miss'] * 25,
                     max(0.0, info[s + '_wrist_bend'] - 45) / 55, max(0.0, info[s + '_twist'] - 85) / 70,
                     max(0.0, info[s + '_knee_bend'] - self.knee_max) / 40]
        res.append(np.array(misc))
        if self.extra:
            res.append(np.array(self.extra(self.man, G, info, q, m), float))
        res.append(np.array([(v - x0) / (hi - lo) * w for (_, x0, lo, hi, w), v in zip(self.free, x)]))
        return np.concatenate(res)

    def solve(self, seed=1):
        rng = np.random.default_rng(seed)
        x0 = np.array([f[1] for f in self.free], float)
        lo = np.array([f[2] for f in self.free], float)
        hi = np.array([f[3] for f in self.free], float)
        best = None
        for k in range(self.starts):
            x = x0 if k == 0 else np.clip(x0 + rng.normal(0, 0.22, len(x0)) * (hi - lo), lo, hi)
            r = least_squares(self.residuals, x, bounds=(lo, hi), method='trf', x_scale=(hi - lo) * 0.2,
                              diff_step=1e-3, max_nfev=45)
            if best is None or r.cost < best.cost:
                best, bk = r, k
        r = least_squares(self.residuals, best.x, bounds=(lo, hi), method='trf', x_scale=(hi - lo) * 0.1, diff_step=1e-3, max_nfev=150)
        if r.cost > best.cost:
            r = best
        q = self.resolve(self.q(r.x))
        G, info = self.man.build(q)
        d = self.field(self.man.skin(G))
        print('%-16s cost %.4f (старт %d) | точек ближе 0: %d, глубже всего %.1f см' %
              (self.name, r.cost, bk, int((d < 0).sum()), max(0.0, -float(d.min())) * 100), flush=True)
        return G, info, q


def F(path, x0, lo, hi, w=0.12):
    return (path, x0, lo, hi, w)


def body(yaw, pelvis, **kw):
    q = {'yaw': yaw, 'pelvis': list(pelvis), 'lean': 0.0, 'roll': 0.0, 'bend': 0.0, 'side': 0.0, 'twist': 0.0,
         'hpitch': 0.0, 'hyaw': 0.0, 'hroll': 0.0, 'shrug_left': 0.0, 'shrug_right': 0.0, 'reach_left': 0.0, 'reach_right': 0.0}
    q.update(kw)
    return q


def torso_free(lean, bend, twist=(0, -30, 30), side=(0, -18, 18), roll=(0, -12, 12), hp=(0, -40, 40), hy=(0, -45, 45)):
    return [F('lean', *lean), F('bend', *bend), F('twist', *twist), F('side', *side), F('roll', *roll),
            F('hpitch', *hp), F('hyaw', *hy), F('hroll', 0, -22, 22),
            F('shrug_left', 0, -8, 18), F('shrug_right', 0, -8, 18), F('reach_left', 0, -15, 22), F('reach_right', 0, -15, 22)]


def pelvis_free(x, y, z):
    out = []
    for k, v in enumerate((x, y, z)):
        if v is not None:
            out.append(F('pelvis.%d' % k, *v))
    return out


def feet_free(left, right, turn=(-35, 45)):
    out = []
    for s, (x, z) in (('left', left), ('right', right)):
        out += [F('leg_%s.ankle.0' % s, *x), F('leg_%s.ankle.2' % s, *z), F('leg_%s.turn' % s, 8, *turn), F('leg_%s.swivel' % s, 0, -45, 45)]
    return out


def leg(x, y, z):
    return {'ankle': [x, y, z], 'turn': 8.0, 'swivel': 0.0, 'pitch': 0.0}


def head_fwd(G):
    """направление взгляда головы в замерах."""
    return G['head'][0] @ V(0, 0, -1) * R.FLIP


def on_disc(man, m, bones_is_foot, axis, rmax):
    r = np.hypot(m[:, 0] - axis[0], m[:, 2] - axis[2])
    return float(np.maximum(0.0, r[bones_is_foot] - rmax).max()) * 12


def balance(man, G, k=3.0, slack=0.17):
    a = (man.joint(G, 'leftfoot') + man.joint(G, 'rightfoot')) / 2 * R.FLIP
    c = (man.joint(G, 'pelvis') * 0.55 + man.joint(G, 'spine3') * 0.45) * R.FLIP
    return max(0.0, math.hypot(c[0] - a[0], c[2] - a[2]) - slack) * k


# ======================= позы =======================
def gunner_out(man, W, fields, done):
    ank = DISC + R.SOLE
    q = body(90.0, (-0.60, 1.66, -1.80),
             arm_right={'rim_top': 180.0, 'fdir': 0.0, 'swivel': 0.0, 'fingers': 'drv'},
             arm_left={'rim_side': 80.0, 'fy': 0.1, 'fz': 0.4, 'swivel': 0.0, 'fingers': 'drv'},
             leg_left=leg(-0.50, ank, -2.02), leg_right=leg(-0.48, ank, -1.55))
    free = pelvis_free((-0.60, -0.76, -0.42), (1.66, 1.38, 1.98), (-1.80, -2.08, -1.55))
    free += [F('yaw', 90, 50, 130)] + torso_free((30, 0, 62), (20, -5, 52), hp=(0, -45, 35))
    free += [F('arm_right.rim_top', 180, 95, 265, 0.05), F('arm_right.fdir', 0, -75, 75), F('arm_right.swivel', 0, -70, 90),
             F('arm_left.rim_side', 80, -20, 200, 0.05), F('arm_left.fy', 0.1, -0.9, 0.9), F('arm_left.fz', 0.4, -0.9, 0.9), F('arm_left.swivel', 0, -70, 90)]
    free += feet_free(((-0.50, -0.64, -0.28), (-2.02, -2.28, -1.72)), ((-0.48, -0.64, -0.26), (-1.55, -1.86, -1.34)))

    def extra(man, G, info, q, m):
        e = (man.eye(G) * R.FLIP - EYEPIECE) * 22
        g = head_fwd(G) @ V(1, 0, 0)
        foot = pose.is_foot
        sep = man.joint(G, 'leftfoot') * R.FLIP - man.joint(G, 'rightfoot') * R.FLIP
        return list(e) + [(1 - g) * 2.0, on_disc(man, m, foot, W.axis, 0.668), balance(man, G), max(0.0, 0.26 - np.linalg.norm(sep)) * 8]

    grips = [lambda q: q['arm_right']['grip'], lambda q: q['arm_left']['grip']]
    pose = Pose(man, 'gunner_out', q, free, fields['stand'], extra, grips, floor=DISC, starts=22)
    return pose


def loader_out(man, W, fields, done):
    ank = STEP + R.SOLE
    q = body(-95.0, (0.45, 2.19, -2.08),
             arm_right={'grip': [0.27, 2.53, -2.20], 'f': [-1, 0.35, -0.05], 'n': [0, 0.1, 1], 'swivel': 0.0, 'fingers': 'tc_in'},
             arm_left={'grip': [0.27, 2.53, -1.98], 'f': [-1, 0.35, 0.05], 'n': [0, 0.1, -1], 'swivel': 0.0, 'fingers': 'tc_in'},
             leg_left=leg(0.40, ank, -1.90), leg_right=leg(0.45, ank, -2.19))
    free = pelvis_free((0.45, 0.36, 0.56), (2.19, 2.10, 2.23), (-2.08, -2.24, -1.82))
    free += [F('yaw', -95, -135, -65, 0.3)] + torso_free((7, 0, 22), (6, -5, 22), hp=(10, -25, 35))
    for s, z in (('right', -2.20), ('left', -1.98)):
        free += [F('arm_%s.grip.0' % s, 0.28, 0.24, 0.36), F('arm_%s.grip.1' % s, 2.53, 2.47, 2.62), F('arm_%s.grip.2' % s, z, z - 0.09, z + 0.09),
                 F('arm_%s.swivel' % s, 0, -50, 70)]
    free += feet_free(((0.40, 0.29, 0.54), (-1.90, -2.10, -1.64)), ((0.45, 0.30, 0.55), (-2.19, -2.33, -1.98)))

    def extra(man, G, info, q, m):
        to = nrm(V(-0.03, 2.66, -2.30) - man.eye(G) * R.FLIP)
        foot = pose.is_foot
        out = np.maximum.reduce([0.215 - m[:, 0], m[:, 0] - 0.628, -2.395 - m[:, 2], m[:, 2] + 1.505, np.zeros(len(m))])
        hands = np.maximum(0.0, 0.215 - m[pose.is_hand, 0])
        sep = man.joint(G, 'leftfoot') * R.FLIP - man.joint(G, 'rightfoot') * R.FLIP
        return [(1 - head_fwd(G) @ to) * 1.2, float(out[foot].max()) * 15, float(hands.max()) * 15, balance(man, G, 4, 0.10),
                max(0.0, 0.24 - np.linalg.norm(sep)) * 8]

    pose = Pose(man, 'loader_out', q, free, fields['stand_loader'], extra, floor=STEP, starts=14)
    return pose


def seated(man, name, yaw, pelvis, px, pz, feet_x, field, fx=(0.30, 0.45), kia=None):
    ank = FLOOR + R.SOLE
    side = 1.0 if yaw > 0 else -1.0                       # +1: лицом влево (+x), левая ступня сзади по z
    q = body(yaw, pelvis,
             arm_right={'onleg': 0.62, 'swivel': 0.0, 'dz': 0.0, 'dx': 0.0, 'fingers': 'tc_in'},
             arm_left={'onleg': 0.62, 'swivel': 0.0, 'dz': 0.0, 'dx': 0.0, 'fingers': 'tc_in'},
             leg_left=leg(feet_x, ank, pelvis[2] - 0.12 * side), leg_right=leg(feet_x, ank, pelvis[2] + 0.12 * side))
    free = pelvis_free((pelvis[0],) + px, None, (pelvis[2],) + pz)
    free += [F('yaw', yaw, yaw - 28, yaw + 28, 0.25)]
    if kia is None:
        free += torso_free((3, -8, 22), (8, -4, 28), hp=(0, -20, 28))
        for s in ('right', 'left'):
            free += [F('arm_%s.onleg' % s, 0.62, 0.30, 0.88), F('arm_%s.swivel' % s, 0, -60, 60)]
        free += feet_free(((feet_x, fx[0], fx[1]), (q['leg_left']['ankle'][2], pelvis[2] - 0.28, pelvis[2] + 0.28)),
                          ((feet_x, fx[0], fx[1]), (q['leg_right']['ankle'][2], pelvis[2] - 0.28, pelvis[2] + 0.28)), turn=(-25, 35))
    else:
        for k in ('pelvis', 'yaw', 'leg_left', 'leg_right'):
            q[k] = copy.deepcopy(kia[k])
        free = torso_free((26, 16, 48), (34, 22, 50), twist=(8, -30, 30), side=(10, -22, 22), hp=(42, 28, 55), hy=(15, -40, 40))
        for s in ('right', 'left'):
            sg = 1 if s == 'left' else -1
            q['arm_' + s] = {'hang': [0.15 * side, -0.52, 0.05 * sg * side], 'f': [0.2 * side, -1, 0], 'n': [0, 0, -sg * side], 'swivel': 0.0, 'fingers': 'tc_in'}
            free += [F('arm_%s.hang.0' % s, 0.15 * side, -0.3, 0.45), F('arm_%s.hang.1' % s, -0.50, -0.56, -0.28),
                     F('arm_%s.hang.2' % s, 0.05 * sg * side, -0.3, 0.3), F('arm_%s.swivel' % s, 0, -60, 60)]

    def extra(man, G, info, q, m):
        top = float(m[:, 1].max())
        sep = man.joint(G, 'leftfoot') * R.FLIP - man.joint(G, 'rightfoot') * R.FLIP
        kn = np.linalg.norm(man.joint(G, 'leftleg') - man.joint(G, 'rightleg'))
        out = [max(0.0, top - 2.03) * 20, max(0.0, 0.19 - np.linalg.norm(sep)) * 8, max(0.0, 0.17 - kn) * 8]
        if kia is None:
            out.append((1 - head_fwd(G) @ V(side, 0, 0)) * 0.5)
        return out

    return Pose(man, name, q, free, field, extra, floor=FLOOR, soft_bones=('pelvis', 'leftupleg', 'rightupleg'), starts=10)


def cmd_out(man, W, fields, done):
    ank = CSEAT + R.SOLE
    q = body(0.0, (-0.455, 2.15, -0.70),
             arm_right={'grip': list(GRIP_PISTOL), 'f': [0.2, -0.25, 1], 'n': [1, 0.1, -0.1], 'swivel': 0.0, 'fingers': 'm240'},
             arm_left={'grip': list(GRIP_STOCK), 'f': [-0.85, 0.15, 0.5], 'n': [0, 1, 0], 'swivel': 0.0, 'fingers': 'm240'},
             leg_left=leg(-0.37, ank, -0.58), leg_right=leg(-0.54, ank, -0.59))
    q['tip'] = 0.0
    free = pelvis_free((-0.455, -0.54, -0.37), (2.15, 2.06, 2.24), (-0.70, -0.82, -0.60))
    free += [F('yaw', 0, -22, 22)] + torso_free((8, -5, 25), (8, -8, 30), hp=(8, -25, 38), hy=(0, -30, 30))
    free += [F('arm_right.swivel', 0, -60, 70), F('arm_left.swivel', 0, -60, 80), F('tip', 8, 0, 34, 0.35),
             F('arm_left.f.0', -0.85, -1, 0.1), F('arm_left.f.2', 0.5, 0.1, 1)]
    free += [F('leg_left.ankle.0', -0.37, -0.42, -0.32), F('leg_left.ankle.2', -0.58, -0.63, -0.54), F('leg_left.turn', 8, -20, 30), F('leg_left.swivel', 0, -35, 35),
             F('leg_right.ankle.0', -0.54, -0.57, -0.47), F('leg_right.ankle.2', -0.59, -0.63, -0.54), F('leg_right.turn', 8, -20, 30), F('leg_right.swivel', 0, -35, 35)]

    class Tip(Pose):
        def q(self, x):
            q = super().q(x)
            p = math.radians(q['tip'])
            for s in ('left', 'right'):                  # на носках: носок подошвы остаётся на сиденье
                q['leg_' + s]['pitch'] = q['tip']
                q['leg_' + s]['ankle'][1] = CSEAT + R.SOLE * math.cos(p) + 0.113 * math.sin(p)
            return q

    def extra(man, G, info, q, m):
        e = man.eye(G) * R.FLIP
        sh = man.joint(G, 'rightarm') * R.FLIP
        look = head_fwd(G)
        want_sh = V(-0.555, 2.70, -0.535)
        want_eye = V(-0.40, 2.915, -0.50)
        return list((e - want_eye) * 3.0) + list((sh - want_sh) * 3.0) + [(1 - look @ V(0, -0.1, 0.995)) * 1.5, balance(man, G, 3, 0.14)]

    return Tip(man, 'commander_out', q, free, fields['cmd'], extra, grips=[GRIP_PISTOL, GRIP_STOCK], floor=CSEAT, starts=16)


def gunner_kia(man, W, fields, done):
    live = done['gunner_out'][2]
    q = body(live['yaw'], (live['pelvis'][0], 1.42, live['pelvis'][2]), leg_left=copy.deepcopy(live['leg_left']), leg_right=copy.deepcopy(live['leg_right']))
    free = pelvis_free((live['pelvis'][0], -0.76, -0.40), (1.36, 1.24, 1.50), (live['pelvis'][2], -2.14, -1.55))
    free += [F('yaw', live['yaw'], live['yaw'] - 25, live['yaw'] + 25)]
    free += torso_free((30, 8, 60), (32, 15, 52), twist=(0, -35, 35), side=(10, -25, 25), hp=(40, 22, 55), hy=(20, -45, 45))
    for s in ('right', 'left'):
        sg = 1 if s == 'left' else -1
        q['arm_' + s] = {'hang': [0.12, -0.50, -0.10 * sg], 'f': [0.15, -1, 0], 'n': [0, 0, sg], 'swivel': 0.0, 'fingers': 'tc_in'}
        free += [F('arm_%s.hang.0' % s, 0.12, -0.30, 0.42), F('arm_%s.hang.1' % s, -0.48, -0.56, -0.22),
                 F('arm_%s.hang.2' % s, -0.10 * sg, -0.36, 0.36), F('arm_%s.swivel' % s, 0, -60, 60)]

    def extra(man, G, info, q, m):
        low = float((m[:, 1] - DISC).min())
        hc = man.app_head(G) * R.FLIP - WHEEL_TOP
        r = np.hypot(m[:, 0] - W.axis[0], m[:, 2] - W.axis[2])          # боеукладка начинается с 0,80 от оси круга
        return [float(np.maximum(0.0, r - 0.775).max()) * 14, max(0.0, -low - 0.012) * 20, balance(man, G, 1.5, 0.30), max(0.0, man.joint(G, 'head')[1] - 1.70) * 14,
                max(0.0, 0.17 - float(np.linalg.norm(hc))) * 20]

    return Pose(man, 'gunner_out_kia', q, free, fields['stand'], extra, floor=DISC, margin=0.0, starts=14)


def loader_kia(man, W, fields, done):
    ank = STEP + R.SOLE
    q = body(0.0, (0.48, 1.39, -2.22), leg_left=leg(0.52, ank, -1.80), leg_right=leg(0.34, ank, -1.82))
    free = pelvis_free((0.48, 0.36, 0.56), None, (-2.22, -2.32, -1.75))
    free += [F('yaw', 0, -180, 40, 0.03)]
    free += torso_free((10, -12, 40), (30, 10, 50), twist=(0, -35, 35), side=(10, -28, 28), hp=(42, 25, 55), hy=(20, -45, 45))
    for s_, x, z in (('left', 0.52, -1.80), ('right', 0.34, -1.82)):
        free += [F('leg_%s.ankle.0' % s_, x, 0.24, 0.62, 0.03), F('leg_%s.ankle.2' % s_, z, -2.37, -1.55, 0.03),
                 F('leg_%s.turn' % s_, 8, -35, 45), F('leg_%s.swivel' % s_, 0, -55, 55)]
    for s_ in ('right', 'left'):
        sg = 1 if s_ == 'left' else -1
        q['arm_' + s_] = {'hang': [0.12 * sg, -0.44, 0.18], 'f': [0, -1, 0.5], 'n': [-sg, 0, 0], 'swivel': 0.0, 'fingers': 'tc_in'}
        free += [F('arm_%s.hang.0' % s_, 0.12 * sg, -0.40, 0.40, 0.03), F('arm_%s.hang.1' % s_, -0.42, -0.55, -0.15),
                 F('arm_%s.hang.2' % s_, 0.18, -0.40, 0.45, 0.03), F('arm_%s.swivel' % s_, 0, -70, 70)]

    def extra(man, G, info, q, m):
        r = np.hypot(m[:, 0] - W.axis[0], m[:, 2] - W.axis[2])
        foot = pose.is_foot
        out = np.maximum.reduce([0.215 - m[:, 0], m[:, 0] - 0.64, -2.40 - m[:, 2], m[:, 2] + 1.50, np.zeros(len(m))])
        deck = (m[:, 0] > 0.215) & (m[:, 0] < 0.63) & (m[:, 2] > -2.38) & (m[:, 2] < -1.52)
        return [float(out[foot].max()) * 10, float(np.maximum(0.0, STEP - 0.015 - m[deck, 1]).max(initial=0.0)) * 15,
                float(np.maximum(0.0, r - 0.74).max()) * 8, max(0.0, man.joint(G, 'head')[1] - 2.0) * 6,
                max(0.0, info['left_knee_bend'] - 128) * -0.0]

    pose = Pose(man, 'loader_out_kia', q, free, fields['stand_loader'], extra, floor=STEP, margin=0.008, soft_bones=('pelvis',), starts=24)
    pose.knee_max = 150
    return pose


def cmd_kia(man, W, fields, done):
    live = done['commander_out'][2]
    ank = CSEAT + R.SOLE
    q = body(0.0, (-0.455, 1.86, -0.70), leg_left=leg(live['leg_left']['ankle'][0], ank, live['leg_left']['ankle'][2]),
             leg_right=leg(live['leg_right']['ankle'][0], ank, live['leg_right']['ankle'][2]))
    free = pelvis_free((-0.455, -0.55, -0.36), (1.98, 1.86, 2.08), (-0.69, -0.82, -0.58))
    free += [F('yaw', 0, -45, 45)] + torso_free((10, -5, 30), (22, 8, 45), twist=(10, -35, 35), side=(12, -28, 28), hp=(44, 30, 55), hy=(20, -45, 45))
    free += feet_free(((live['leg_left']['ankle'][0], -0.42, -0.32), (live['leg_left']['ankle'][2], -0.63, -0.54)),
                      ((live['leg_right']['ankle'][0], -0.57, -0.47), (live['leg_right']['ankle'][2], -0.63, -0.54)))
    for s in ('right', 'left'):
        sg = 1 if s == 'left' else -1
        q['arm_' + s] = {'hang': [0.05 * sg, -0.52, 0.08], 'f': [0, -1, 0.2], 'n': [-sg, 0, 0], 'swivel': 0.0, 'fingers': 'tc_in'}
        free += [F('arm_%s.hang.0' % s, 0.05 * sg, -0.30, 0.30, 0.05), F('arm_%s.hang.1' % s, -0.40, -0.56, -0.05, 0.05),
                 F('arm_%s.hang.2' % s, 0.22, -0.25, 0.48, 0.05), F('arm_%s.swivel' % s, 0, -70, 70)]

    def extra(man, G, info, q, m):
        h = man.joint(G, 'head') * R.FLIP
        return [max(0.0, h[1] - 2.55) * 6, max(0.0, h[2] + 0.30) * 6]

    return Pose(man, 'commander_out_kia', q, free, fields['cmd_kia'], extra, floor=CSEAT, margin=0.004, soft_bones=('pelvis', 'leftupleg', 'rightupleg'), starts=16)


def feet_to_floor(man, G, yaw, floor):
    sk = man.skin(G) * R.FLIP
    for s in ('left', 'right'):
        low = float(sk[man.groups[s + 'foot'], 1].min())
        a = man.joint(G, s + 'foot') * R.FLIP
        f = G[s + 'foot'][0] @ V(0, 0, -1) * R.FLIP
        turn = (math.degrees(math.atan2(f[0], f[2])) - yaw + 180) % 360 - 180
        sg = 1.0 if s == 'left' else -1.0
        ankle = [max(a[0], 0.33), floor + R.SOLE, a[2]]
        man._leg(G, s, {'yaw': yaw, 'leg_' + s: {'ankle': ankle, 'turn': sg * turn, 'swivel': 0.0}}, R.Ry(-yaw), {})
        print('  %s %s: ступня опущена на %.0f мм' % (s, 'пятый номер', (low - floor) * 1000))


def mid_pose(man, W, fields, done, who):
    """середина хода «изнутри наружу»: стоит в полуприседе на круге у передней кромки проёма."""
    if who == 'gunner':
        floor, yaw, pel, feet = DISC, 90.0, (-0.56, 1.72, -1.55), ((-0.46, -1.70), (-0.46, -1.45))
        px, py, pz = (-0.68, -0.44), (1.55, 1.92), (-1.70, -1.42)
    else:
        floor, yaw, pel, feet = STEP, -90.0, (0.47, 1.85, -1.68), ((0.40, -1.62), (0.40, -1.86))
        px, py, pz = (0.36, 0.58), (1.65, 2.05), (-1.85, -1.55)
    ank = floor + R.SOLE
    q = body(yaw, pel, leg_left=leg(feet[0][0], ank, feet[0][1]), leg_right=leg(feet[1][0], ank, feet[1][1]))
    free = pelvis_free((pel[0], *px), (pel[1], *py), (pel[2], *pz)) + [F('yaw', yaw, yaw - 35, yaw + 35)]
    free += torso_free((12, -5, 45), (12, -5, 40))
    for s_ in ('right', 'left'):
        sg = 1 if s_ == 'left' else -1
        side = 1.0 if yaw > 0 else -1.0
        q['arm_' + s_] = {'hang': [0.25 * side, -0.28, 0.0], 'f': [side, -0.3, 0], 'n': [0, -1, 0], 'swivel': 0.0, 'fingers': 'tc_in'}
        free += [F('arm_%s.hang.0' % s_, 0.25 * side, -0.35, 0.35), F('arm_%s.hang.1' % s_, -0.28, -0.50, -0.05),
                 F('arm_%s.hang.2' % s_, 0.0, -0.30, 0.30), F('arm_%s.swivel' % s_, 0, -60, 60)]
    free += feet_free(((feet[0][0], feet[0][0] - 0.14, feet[0][0] + 0.12), (feet[0][1], feet[0][1] - 0.2, feet[0][1] + 0.2)),
                      ((feet[1][0], feet[1][0] - 0.14, feet[1][0] + 0.12), (feet[1][1], feet[1][1] - 0.2, feet[1][1] + 0.2)))
    return Pose(man, who + '_mid', q, free, fields['stand'], lambda man, G, info, q, m: [balance(man, G, 2, 0.15)], floor=floor, starts=14)


def main():
    data, tmp, out = sys.argv[1:4]
    only = sys.argv[4:]
    man = R.Man(data)
    W = FL.World(tmp)
    old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
    old.pop('_transitions', None)                            # после пересчёта поз переходы строит заново transitions.py
    cache = {}

    def fld(key, make):
        if key not in cache:
            print('поле', key, flush=True)
            cache[key] = make()
        return cache[key]

    class Fields(dict):
        def __getitem__(self, k):
            if k == 'stand':
                return fld('stand', lambda: FL.stand_world(W))
            if k == 'stand_loader':                                     # плюс подобранный наводчик
                return fld('stand_loader', lambda: FL.Union(self['stand'], FL.Cloud(man, done['gunner_out'][0])))
            if k == 'seat':
                return fld('seat', lambda: FL.seat_world(W))
            if k == 'cmd':
                return fld('cmd', lambda: FL.cmd_world(W))
            if k == 'cmd_kia':                                          # мёртвый не должен мешать и поднятому пулемёту
                return fld('cmd_kia', lambda: FL.Union(self['cmd'], FL.cmd_gun(W, 10.0), FL.cmd_gun(W, 20.0)))
            raise KeyError(k)

    fields = Fields()
    done = {}

    def stored(name):
        o = old[name]
        G = {b: (np.array(g[0]), np.array(g[1])) for b, g in o['G'].items()}
        S = man.place(G, o['proxy'], o['yaw'])
        return S, {}, o['q']

    def put(name, G, q, proxy, yaw, bone, role, state):
        rel = man.relative(G, proxy, yaw)
        old[name] = {'role': role, 'state': state, 'proxy': [round(float(v), 3) for v in proxy], 'yaw': yaw, 'bone': bone,
                     'G': {b: [np.round(g[0], 7).tolist(), np.round(g[1], 6).tolist()] for b, g in rel.items()},
                     'q': json.loads(json.dumps(q, default=lambda a: np.asarray(a).tolist()))}

    def run(name, make, proxy, yaw, bone, role, state):
        if only and name not in only and name in old:
            done[name] = stored(name)
            return
        pose = make()
        G, info, q = pose.solve(seed=sum(map(ord, name)))
        done[name] = (G, info, q)
        p = proxy(G, q) if callable(proxy) else proxy
        put(name, G, q, p, yaw, bone, role, state)

    rnd = lambda v: [round(float(a), 2) for a in v]

    def fixed_proxy(name, make_default):
        return lambda G, q: old[name]['proxy'] if (only and name in old) else make_default(G, q)

    # ---- наводчик: прокси = таз стоящей позы
    run('gunner_out', lambda: gunner_out(man, W, fields, done), lambda G, q: rnd(q['pelvis']), 90.0, 'otocvez', 'gunner', 'out')
    gp = old['gunner_out']['proxy']
    run('gunner_out_kia', lambda: gunner_kia(man, W, fields, done), gp, 90.0, 'otocvez', 'gunner', 'out_kia')
    run('loader_out', lambda: loader_out(man, W, fields, done), PROXY_LOADER, -90.0, 'otocvez', 'loader', 'out')
    run('loader_out_kia', lambda: loader_kia(man, W, fields, done), PROXY_LOADER, -90.0, 'otocvez', 'loader', 'out_kia')

    run('gunner_mid', lambda: mid_pose(man, W, fields, done, 'gunner'), gp, 90.0, 'otocvez', 'gunner', 'mid')
    run('loader_mid', lambda: mid_pose(man, W, fields, done, 'loader'), PROXY_LOADER, -90.0, 'otocvez', 'loader', 'mid')

    # ---- пятый номер внутри: поза RHS TC_in, сдвинутая вперёд по скамье; прокси RHS без изменений
    for name, ref, state in (('cargo_in', 'tc_in', 'in'), ('cargo_in_kia', 'tc_in_kia', 'in_kia')):
        G = man.place(man.ref(ref), PROXY_5TH + V(0, 0, SHIFT_5TH), YAW_5TH)
        feet_to_floor(man, G, YAW_5TH, FLOOR)                  # в позе RHS ступни на 6–9 см выше пола
        done[name] = (G, {}, {'shift_z': SHIFT_5TH, 'source': ref})
        put(name, G, done[name][2], PROXY_5TH, YAW_5TH, '', 'cargo5', state)

    # ---- сидящие на передних скамьях; каждый следующий обходит уже посаженных
    def seat_field(*names):
        return FL.Union(fields['seat'], *[FL.Cloud(man, done[n][0]) for n in names])

    run('loader_in', lambda: seated(man, 'loader_in', -90.0, (0.56, PEL_SEAT, -1.16), (0.50, 0.70), (-1.24, -1.00), 0.33, seat_field('cargo_in'), fx=(0.29, 0.37)),
        PROXY_LOADER, -90.0, 'otocvez', 'loader', 'in')
    run('loader_in_kia', lambda: seated(man, 'loader_in_kia', -90.0, (0.56, PEL_SEAT, -1.16), (0.50, 0.70), (-1.24, -1.00), 0.33,
                                        seat_field('cargo_in'), kia=done['loader_in'][2]), PROXY_LOADER, -90.0, 'otocvez', 'loader', 'in_kia')

    # ---- командир внутри: поза оператора CROWS RHS на его месте, руки переложены на бёдра (пульта CROWS нет)
    for name, ref, state in (('commander_in', 'cmd_in', 'in'), ('commander_in_kia', 'cmd_in_kia', 'in_kia')):
        G = man.place(man.ref(ref), PROXY_CMD_RHS, 0.0)
        if state == 'in':
            for s in ('left', 'right'):
                info = {}
                man.arm(G, s, {'onleg': 0.66, 'above': 0.095, 'swivel': 10.0, 'fingers': 'tc_in'}, info)
        done[name] = (G, {}, {'source': ref, 'proxy_rhs': list(PROXY_CMD_RHS)})

    run('gunner_in', lambda: seated(man, 'gunner_in', 90.0, (-0.55, PEL_SEAT, -1.14), (-0.70, -0.46), (-1.30, -0.98), -0.29, seat_field('commander_in'), fx=(-0.30, -0.27)),
        gp, 90.0, 'otocvez', 'gunner', 'in')
    run('gunner_in_kia', lambda: seated(man, 'gunner_in_kia', 90.0, (-0.55, PEL_SEAT, -1.14), (-0.70, -0.46), (-1.30, -0.98), -0.29,
                                        seat_field('commander_in'), kia=done['gunner_in'][2]), gp, 90.0, 'otocvez', 'gunner', 'in_kia')

    # ---- командир за M240B
    run('commander_out', lambda: cmd_out(man, W, fields, done), lambda G, q: rnd(q['pelvis']), 0.0, 'mg_turret', 'commander', 'out')
    cp = old['commander_out']['proxy']
    run('commander_out_kia', lambda: cmd_kia(man, W, fields, done), cp, 0.0, 'mg_turret', 'commander', 'out_kia')
    for name, state in (('commander_in', 'in'), ('commander_in_kia', 'in_kia')):
        put(name, done[name][0], done[name][2], cp, 0.0, 'mg_turret', 'commander', state)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(old, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    for n, o in old.items():
        G = {b: (np.array(g[0]), np.array(g[1])) for b, g in o['G'].items()}
        S = man.place(G, o['proxy'], o['yaw'])
        m = man.skin(S) * R.FLIP
        print('%-18s прокси %s | y %.3f..%.3f | таз %s глаз %s' % (n, o['proxy'], m[:, 1].min(), m[:, 1].max(),
              np.round(man.joint(S, 'pelvis') * R.FLIP, 2).tolist(), np.round(man.eye(S) * R.FLIP, 3).tolist()))


if __name__ == '__main__':
    main()
