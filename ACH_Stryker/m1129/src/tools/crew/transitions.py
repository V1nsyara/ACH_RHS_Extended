# Переходы «высунуться / забраться» своих поз: не прямая интерполяция (ноги шли сквозь круг и сиденья), а через
# промежуточную позу (poses.py, *_mid), ступни переносятся поверху (обратная кинематика), у командира руки в середине поджаты.
# Крайние кадры равны позам. Пишет кадры TurnOut (изнутри наружу) в poses.json, ключ "_transitions".
# python transitions.py <data.json> <poses.json>
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig as R
from rig import V, s_of, nrm, mul, inv, app, part_rot

N = 21
# переход: позы по порядку «изнутри наружу», подъём ступней в середине каждого отрезка, м, поджать руки
SPEC = {'Gunner_TurnOut': (('gunner_in', 'gunner_mid', 'gunner_out'), (0.30, 0.05), 0.0),
        'Loader_TurnOut': (('loader_in', 'loader_mid', 'loader_out'), (0.45, 0.10), 0.0),
        'Cmdr_TurnOut': (('commander_in', 'commander_out'), (0.22,), 0.85)}


def order(man):
    done, out = set(), []

    def add(b):
        if b in done:
            return
        p = man.parent.get(b)
        if p and p in man.P:
            add(p)
        done.add(b)
        out.append(b)
    for b in man.P:
        add(b)
    return out


def blend(man, A, B, t, bones):
    """интерполяция локальных поворотов между двумя позами (в S)."""
    G = {}
    for b in bones:
        if b not in A or b not in B:
            continue
        p = man.parent.get(b)
        if p and p in G:
            la, lb = mul(inv(A[p]), A[b]), mul(inv(B[p]), B[b])
        else:
            la, lb, p = A[b], B[b], None
        Rl = la[0] @ part_rot(la[0].T @ lb[0], t)
        if p:
            # поворот вокруг сустава: положение сустава в родителе тоже интерполируется
            j = app(la, man.P[b]) * (1 - t) + app(lb, man.P[b]) * t
            G[b] = mul(G[p], (Rl, j - Rl @ man.P[b]))
        else:
            j = app(la, man.P[b]) * (1 - t) + app(lb, man.P[b]) * t
            G[b] = (Rl, j - Rl @ man.P[b])
    return G


def foot_dir(G, s):
    return G[s + 'foot'][0] @ V(0, 0, -1) * R.FLIP


def inbetween(man, A, B, s, step, tuck, bones):
    """кадр отрезка A -> B на доле s: интерполяция локальных поворотов, ступни поверху."""
    t = s
    G = blend(man, A, B, t, bones)
    if not 0.0 < t < 1.0:
        return G
    bump = math.sin(math.pi * t)
    H = dict(G)
    for side in ('left', 'right'):
        a = man.joint(A, side + 'foot') * R.FLIP
        b = man.joint(B, side + 'foot') * R.FLIP
        ank = a + (b - a) * np.array([t, min(1.0, t / 0.6), t]) if b[1] > a[1] else a + (b - a) * t
        ank = ank + V(0, step * bump, 0)
        f = nrm(foot_dir(A, side) * (1 - t) + foot_dir(B, side) * t)
        across = man.joint(G, 'rightupleg') * R.FLIP - man.joint(G, 'leftupleg') * R.FLIP
        yaw = (math.degrees(math.atan2(-across[2], across[0])) + 180) % 360 - 180
        fy = math.degrees(math.atan2(f[0], f[2]))
        sg = 1.0 if side == 'left' else -1.0
        knee = man.joint(G, side + 'leg') * R.FLIP
        hip = man.joint(G, side + 'upleg') * R.FLIP
        old = man.joint(G, side + 'foot') * R.FLIP
        q = {'yaw': yaw, 'leg_' + side: {'ankle': ank, 'turn': sg * ((fy - yaw + 180) % 360 - 180), 'swivel': 0.0,
                                         'pole': knee - (hip + old) / 2}}
        man._leg(H, side, q, R.Ry(-yaw), {})
    if tuck:
        chest = G['spine3'][0]
        for side in ('left', 'right'):
            w = tuck * bump
            f_b, n_b = man.hand_bind[side]
            wrist = man.joint(G, side + 'hand') * R.FLIP
            sh = man.joint(G, side + 'arm') * R.FLIP
            sg = 1.0 if side == 'left' else -1.0
            near = sh + (chest @ s_of(V(-0.10 * sg, -0.30, 0.22))) * R.FLIP
            h = G[side + 'hand'][0]
            rel = {b: mul(inv(H[side + 'hand']), H[b]) for b in H if b.startswith(side + 'hand') and b != side + 'hand'}
            man.arm(H, side, {'wrist': wrist * (1 - w) + near * w, 'f': (h @ f_b) * R.FLIP, 'n': (h @ n_b) * R.FLIP,
                              'swivel': -25.0 * w, 'fingers': 'tc_in'}, {})
            for b, g in rel.items():
                H[b] = mul(H[side + 'hand'], g)
    return blend(man, G, H, min(1.0, bump * 2.0), bones)              # у ключевых поз — плавный выход на свои ноги


def frames(man, keys, steps, tuck):
    bones = order(man)
    segs = len(keys) - 1
    out = []
    for i in range(N):
        s = i / (N - 1)
        t = s * s * (3 - 2 * s) * segs
        k = min(segs - 1, int(t))
        out.append(inbetween(man, keys[k], keys[k + 1], t - k, steps[k], tuck, bones))
    out[0], out[-1] = keys[0], keys[-1]
    return out


I3 = np.eye(3)


def main():
    data, path = sys.argv[1:3]
    man = R.Man(data)
    P = json.load(open(path, encoding='utf-8'))
    P.pop('_transitions', None)

    def load(n):
        o = P[n]
        return man.place({b: (np.array(g[0]), np.array(g[1])) for b, g in o['G'].items()}, o['proxy'], o['yaw'])
    res = {}
    for name, (keys, steps, tuck) in SPEC.items():
        fr = frames(man, [load(k) for k in keys], steps, tuck)
        o = P[keys[-1]]
        res[name] = [{k: [np.round(g[0], 7).tolist(), np.round(g[1], 6).tolist()] for k, g in man.relative(G, o['proxy'], o['yaw']).items()} for G in fr]
        print(name, 'кадров', len(fr))
    P['_transitions'] = res
    json.dump(P, open(path, 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
