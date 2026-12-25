# Этап 5: подбор стоячих поз Hawkeye решателем M1129 (rig.py, poses.py) в поле расстояний своей машины (hk_world.py).
# python hk_poses.py <data.json> <hk.obj> <axes.json> <выход poses.json> <gunner|loader> [процессов] [--warm — от прежнего решения в <выход>]
# Позы — в осях орудия, замеры (X влево, Y вверх, Z вперёд); курс от носа, влево положительный.
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import hk_world as W
import numpy as np
import poses as P                    # решатель M1129
from poses import F, body, feet_free, leg, pelvis_free, torso_free
R = W.R
V = R.V

EYEPIECE = V(0.5808, 2.0203, -2.5648)          # торец окуляра панорамы (ось трубки вдоль Z)
EYE_GAP = 0.030                                # глаз за торцом
TRAV = V(0.4029, 1.7939, -2.5301)              # штурвал поворота: центр, плоскость ⟂ Z
ELEV, ELEV_N = V(0.5202, 1.5740, -2.2599), R.nrm(V(0.968, 0.205, -0.145))     # штурвал подъёма: центр и ось (к наводчику)
RIM = 0.100                                    # середина обода у обоих
ANKLE = W.CLEATS + R.SOLE


def wheel(c, n, up, deg):
    """точка обода: deg 0 — вбок (перпендикуляр к up), 90 — вверх."""
    b = R.nrm(up - n * (up @ n))
    a = np.cross(b, n)
    t = math.radians(deg)
    return c + (a * math.cos(t) + b * math.sin(t)) * RIM, a * math.cos(t) + b * math.sin(t)


class HK(P.Pose):
    leg_gap = 0.018                            # запас ног до подкосов и борта на всём ±20° и предплечий до люльки: у решателя M1129 вес касаний меньше

    def residuals(self, x):
        sk = self.man.skin(self.man.build(self.resolve(self.q(x)))[0])
        low = np.array(['leg' in b or 'foot' in b or 'toe' in b or 'forearm' in b for b in self.bones]) & ~((sk[:, 1] < W.CLEATS + 0.05) & self.is_foot)
        return np.concatenate([super().residuals(x), np.maximum(0.0, self.leg_gap - self.field(sk)) * low * 25.0])

    def resolve(self, q):
        for s in ('left', 'right'):
            a = q['arm_' + s]
            if 'trav' in a:                    # ладонь сзади на ободе, пальцы через обод к ступице
                p, rad = wheel(TRAV, V(0, 0, 1), V(0, 1, 0), a['trav'])
                a['rim'] = list(p)
                a['grip'] = p + V(0, 0, -0.012)
                a['f'], a['n'] = -rad * math.cos(math.radians(a['fan'])) + np.cross(V(0, 0, 1), rad) * math.sin(math.radians(a['fan'])) + V(0, 0, a['dip']), V(0, 0, 1)
            if 'elev' in a:                    # ладонь слева-снаружи на ободе
                p, rad = wheel(ELEV, ELEV_N, V(0, 1, 0), a['elev'])
                a['rim'] = list(p)
                a['grip'] = p + ELEV_N * 0.012
                a['f'] = V(0, 0, 1) * math.cos(math.radians(a['fan'])) + V(0, 1, 0) * math.sin(math.radians(a['fan'])) - ELEV_N * a['dip']
                a['n'] = -ELEV_N
        return q


def deck_out(m, foot, margin=0.004):
    """насколько ступни выходят за настил."""
    x, z = np.abs(m[foot, 0]), m[foot, 2]
    return float(np.maximum(0, np.maximum(x - (W.DECK_X - margin), np.maximum(W.DECK_Z[0] + margin - z, z - W.DECK_Z[1] + margin))).max())


def gunner(man, field, starts):
    q = body(0.0, (0.55, 1.36, -2.95),
             arm_right={'trav': 200.0, 'fan': 0.0, 'dip': 0.2, 'swivel': 0.0, 'fingers': 'drv'},
             arm_left={'elev': 120.0, 'fan': 0.0, 'dip': 0.2, 'swivel': 0.0, 'fingers': 'drv'},
             leg_left=leg(0.52, ANKLE, -2.86), leg_right=leg(0.28, ANKLE, -3.10))
    free = pelvis_free((0.52, 0.30, 0.72), (1.36, 1.05, 1.62), (-2.95, -3.30, -2.72))
    free += [F('yaw', 0, -40, 40)] + torso_free((22, -5, 50), (18, -5, 45), hp=(-10, -40, 35))
    free += [F('arm_right.trav', 270, 150, 390, 0.04), F('arm_right.fan', 0, -80, 80), F('arm_right.dip', 0.2, -0.2, 0.8), F('arm_right.swivel', 0, -70, 90),
             F('arm_left.elev', 110, 20, 230, 0.04), F('arm_left.fan', 0, -60, 60), F('arm_left.dip', 0.2, -0.2, 0.8), F('arm_left.swivel', 0, -70, 90)]
    free += feet_free(((0.50, 0.30, 0.56), (-2.90, -3.25, -2.70)), ((0.28, 0.12, 0.45), (-3.10, -3.35, -2.75)))

    def extra(man, G, info, q, m):
        e = (man.eye(G) * R.FLIP - (EYEPIECE - V(0, 0, EYE_GAP))) * 25
        a, b = man.joint(G, 'leftfoot') * R.FLIP, man.joint(G, 'rightfoot') * R.FLIP
        return list(e) + [(1 - P.head_fwd(G) @ V(0, 0, 1)) * 4.0, deck_out(m, pose.is_foot) * 14, P.balance(man, G),
                          max(0.0, 0.24 - np.linalg.norm(a - b)) * 8]
    pose = HK(man, 'gunner', q, free, field, extra, [lambda q: q['arm_right']['grip'], lambda q: q['arm_left']['grip']],
              floor=W.CLEATS, starts=starts)
    return pose


def loader(man, field, starts):
    """стоит справа от казённика лицом к нему, руки у пояса пустые."""
    q = body(20.0, (-0.42, 1.556, -3.12),
             arm_right={'hang': [0.17, -0.42, 0.17], 'f': [0.74, -0.1, 0.74], 'n': [0.7, -0.6, -0.2], 'swivel': 0.0, 'fingers': 'tc_in'},
             arm_left={'hang': [-0.02, -0.42, 0.24], 'f': [-0.06, -0.1, 1.0], 'n': [-0.7, -0.6, 0.2], 'swivel': 0.0, 'fingers': 'tc_in'},
             leg_left=leg(-0.28, ANKLE, -3.02), leg_right=leg(-0.50, ANKLE, -3.18))
    free = pelvis_free((-0.42, -0.52, -0.30), (1.556, 1.545, 1.566), (-3.12, -3.32, -2.95))
    free += [F('yaw', 20, 0, 45, 0.2)] + torso_free((3, -2, 12), (6, -2, 18), twist=(0, -12, 12), side=(0, -6, 6), roll=(0, -3, 3), hp=(14, 0, 32), hy=(8, -30, 40))
    for s, h in (('right', (0.17, -0.42, 0.17)), ('left', (-0.02, -0.42, 0.24))):
        free += [F('arm_%s.hang.%d' % (s, k), h[k], h[k] - 0.07, h[k] + 0.07, 0.3) for k in range(3)] + [F('arm_%s.swivel' % s, 0, -30, 40)]
    free += feet_free(((-0.30, -0.42, -0.14), (-3.04, -3.28, -2.80)), ((-0.50, -0.56, -0.36), (-3.16, -3.34, -2.86)), turn=(-10, 25))

    def extra(man, G, info, q, m):
        a, b = man.joint(G, 'leftfoot') * R.FLIP, man.joint(G, 'rightfoot') * R.FLIP
        to = R.nrm(V(0.0, 1.85, -2.70) - man.eye(G) * R.FLIP)
        return [(1 - P.head_fwd(G) @ to) * 1.5, deck_out(m, pose.is_foot) * 14, P.balance(man, G, 4, 0.06), max(0.0, 0.24 - np.linalg.norm(a - b)) * 8,
                max(0.0, max(info['left_knee_bend'], info['right_knee_bend']) - 22) / 20]
    pose = HK(man, 'loader', q, free, field, extra, floor=W.CLEATS, starts=starts)
    return pose


MAKE = {'gunner': gunner, 'loader': loader}


def value(q, path):
    for k in path.split('.'):
        q = q[int(k)] if isinstance(q, list) else q[k]
    return q


def run(a):
    data, field, who, seed, starts, warm = a
    from scipy.optimize import least_squares
    man = R.Man(data)
    f = W.FL.Field.__new__(W.FL.Field)
    z = np.load(field)
    f.lo, f.h, f.d = z['lo'], float(z['h']), z['d']
    pose = MAKE[who](man, f, starts)
    # одна точка старта на вызов: старты независимы и идут параллельно
    lo, hi, x0 = (np.array([t[k] for t in pose.free], float) for k in (2, 3, 1))
    if warm:                                   # прежнее решение, вокруг него — небольшой разброс
        x0 = np.clip(np.array([value(warm, t[0]) for t in pose.free], float), lo, hi)
    x = x0 if seed == 0 else np.clip(x0 + np.random.default_rng(seed).normal(0, 0.05 if warm else 0.22, len(x0)) * (hi - lo), lo, hi)
    r = least_squares(pose.residuals, x, bounds=(lo, hi), method='trf', x_scale=(hi - lo) * 0.2, diff_step=1e-3, max_nfev=60)
    q = pose.resolve(pose.q(r.x))
    G, info = man.build(q)
    return float(r.cost), seed, G, info, q


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, np.ndarray)):
        return [clean(v) for v in o]
    return round(float(o), 7) if isinstance(o, (float, np.floating)) else o


if __name__ == '__main__':
    data, obj, axes, out, who = sys.argv[1:6]
    n = int(sys.argv[6]) if len(sys.argv) > 6 else 6
    warm = json.load(open(out, encoding='utf-8'))['q'] if '--warm' in sys.argv else None
    cache = out + '.%s.npz' % who
    f = W.World(obj, axes).station(W.SWEEP)
    np.savez(cache, lo=f.lo, h=f.h, d=f.d)
    with ProcessPoolExecutor(n) as ex:
        res = sorted(ex.map(run, [(data, cache, who, s, 1, warm) for s in range(n if warm else 2 * n)]), key=lambda r: r[0])
    os.remove(cache)
    cost, seed, G, info, q = res[0]
    print(who, 'цена %.4f, старт %d; остальные %s' % (cost, seed, ' '.join('%.3f' % r[0] for r in res[1:])))
    man = R.Man(data)
    sk = man.skin(G)
    d = f(sk)
    foot = np.array([('foot' in b or 'toe' in b) for b in man.bone])
    m = sk * R.FLIP
    body_ = ~(foot & (m[:, 1] < W.CLEATS + 0.05))
    J = lambda b: np.round(man.joint(G, b) * R.FLIP, 3)
    print(' вошло точек (без подошв)', int((d[body_] <= 0.005).sum()), sorted({man.bone[i] for i in np.where(body_ & (d <= 0.005))[0]}))
    print(' глаз', np.round(man.eye(G) * R.FLIP, 4), 'взгляд', np.round(P.head_fwd(G), 3), 'таз', J('pelvis'), 'ступни', J('leftfoot'), J('rightfoot'), 'за край %.3f' % deck_out(m, foot, 0))
    print(' ', {k: (round(float(v), 3) if np.ndim(v) == 0 else None) for k, v in info.items() if np.ndim(v) == 0})
    json.dump(clean({'G': {b: [x[0], x[1]] for b, x in G.items()}, 'q': q, 'cost': cost}), open(out, 'w', encoding='utf-8'))
