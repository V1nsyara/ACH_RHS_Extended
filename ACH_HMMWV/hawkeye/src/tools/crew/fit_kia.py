# Этап 5: место готовой ванильной позы убитого (KIA_passenger_flatground) на площадке.
# python fit_kia.py <data.json> <hk.obj> <axes.json> <gunner|loader> <своя живая поза.json> <выход.json> <позы соседа.json ...> [--yaw=от:до]
# Ищется место и курс рядом с живым: тело лежит на настиле и не входит ни в опоры, ни в орудие (весь ±20°), ни в соседа (живого и убитого).
import json, sys
import hk_world as W
import numpy as np
R = W.R
NAME = 'passenger_flatground_kia'


def full(man, name, frame=-1):
    """поза с недостающими костями от родителя."""
    G = man.ref(name, frame % len(man.refs[name]['frames']))
    for b in man.P:
        p = b
        while p and p not in G:
            p = man.parent.get(p)
        G[b] = G[p] if p else G['spine3']
    return G


def load(path):
    return {b: (np.array(x[0]), np.array(x[1])) for b, x in json.load(open(path, encoding='utf-8'))['G'].items()}


def main():
    yaws = next((a[6:].split(':') for a in sys.argv if a.startswith('--yaw=')), (-60, 60))
    data, obj, axes, who, own, out, *mates = [a for a in sys.argv[1:] if not a.startswith('--')]
    man = R.Man(data)
    f = W.World(obj, axes).station(W.SWEEP, els=(-5, 10, 30, 50, 72))
    cloud = W.FL.Union(*[W.FL.Cloud(man, load(m)) for m in mates])
    c = man.joint(load(own), 'pelvis') * R.FLIP
    G = full(man, NAME)
    base = man.skin(G)
    best = None
    rad = lambda y: man.place({'x': (np.eye(3), np.zeros(3))}, (0, 0, 0), y)['x'][0]
    for yaw in range(int(yaws[0]), int(yaws[1]) + 1, 10):
        v = base @ rad(yaw).T * R.FLIP
        low = np.percentile(v[:, 1], 0.7)
        cx, cz = (v[:, 0].min() + v[:, 0].max()) / 2, (v[:, 2].min() + v[:, 2].max()) / 2
        for x in np.arange(0.20, 0.47, 0.03) * np.sign(c[0]):
            for z in np.arange(-3.20, -2.88, 0.04):
                t = np.array([x - cx, W.CLEATS - low, z - cz])
                q = v + t
                s = q * R.FLIP
                up = q[:, 1] > W.CLEATS + 0.03
                d, dm = f(s), cloud(s)
                hit = int((up & (d < 0.010)).sum())
                man_ = int((dm < 0.012).sum())
                over = np.maximum(0, np.maximum(np.abs(q[~up, 0]) - W.DECK_X, np.maximum(W.DECK_Z[0] - q[~up, 2], q[~up, 2] - W.DECK_Z[1]))).max()
                cost = hit * 1.0 + man_ * 1.0 + over * 150 + abs(yaw) * 0.01 + abs(x - c[0]) * 6
                if best is None or cost < best[0]:
                    best = (cost, hit, man_, float(over), yaw, t)
    cost, hit, man_, over, yaw, t = best
    print('%s: касаний машины %d, соседа %d, опора за край настила %.3f м, курс %d, прокси %s' % (who, hit, man_, over, yaw, np.round(t, 3)))
    json.dump({'state': 'KIA_passenger_flatground', 'rtm': NAME, 'proxy': [round(float(a), 4) for a in t], 'yaw': yaw,
               'G': {b: [m[0].tolist(), m[1].tolist()] for b, m in man.place(G, t, yaw).items()}}, open(out, 'w'))


if __name__ == '__main__':
    main()
