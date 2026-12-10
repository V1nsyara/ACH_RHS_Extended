# Параметрический манекен Армы (Male.p3d + скелет OFP2) для поз экипажа M1129. Только numpy: нужен и Blender'у.
# Пространство S — MLOD машины: X влево, Y вверх, Z назад, т. е. замеры с обратным Z (S = замер * (1, 1, -1)).
# Матрица кости — (R, t): точка в позе привязки -> точка в позе. Курс yaw — направление лица от носа, влево положительный.
import json
import numpy as np

FLIP = np.array([1.0, 1.0, -1.0])
I3 = np.eye(3)


def V(*a):
    return np.array(a[0] if len(a) == 1 else a, float)


def s_of(m):
    """точка/направление замеров -> S (и обратно)."""
    return np.asarray(m, float) * FLIP


def nrm(a):
    return a / np.linalg.norm(a)


def rot(axis, deg):
    x, y, z = nrm(np.asarray(axis, float))
    a = np.radians(deg)
    c, s, C = np.cos(a), np.sin(a), 1 - np.cos(a)
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


Rx = lambda d: rot((1, 0, 0), d)
Ry = lambda d: rot((0, 1, 0), d)
Rz = lambda d: rot((0, 0, 1), d)


def mul(A, B):
    return (A[0] @ B[0], A[0] @ B[1] + A[1])


def inv(A):
    return (A[0].T, -A[0].T @ A[1])


def app(A, p):
    return A[0] @ p + A[1]


def about(R, p):
    return (R, p - R @ p)


def part_rot(R, f):
    """доля f поворота R."""
    c = np.clip((np.trace(R) - 1) / 2, -1, 1)
    a = np.arccos(c)
    if a < 1e-6:
        return I3.copy()
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    if np.linalg.norm(ax) < 1e-3:                    # около 180°: ось — из симметричной части
        S = (R + I3) / 2
        ax = S[:, int(np.argmax(np.diag(S)))]
    return rot(ax, np.degrees(a) * f)


def frame(d, r):
    """ортонормированная тройка столбцами: опорное направление r (перпендикуляр к d), d, их произведение."""
    d = nrm(d)
    r = r - d * (r @ d)
    if np.linalg.norm(r) < 1e-6:
        r = np.cross(d, (0.3, 0.5, 0.8))
    r = nrm(r)
    return np.stack([r, d, np.cross(r, d)], 1)


def seg(bind_a, bind_b, bind_r, a, b, r):
    R = frame(b - a, r) @ frame(bind_b - bind_a, bind_r).T
    return (R, a - R @ bind_a)


SIDES = ('left', 'right')
EYE = V(-0.032, 0.742, -0.085)        # правый глаз в позе привязки
PALM_F, PALM_N = 0.075, 0.028         # центр ладони от запястья: вдоль пальцев и от тыла к ладони
SOLE = 0.117                          # подошва ниже голеностопа (ступня плашмя); носок на 0,13 впереди, пятка 0,065 сзади


def seg_point(p, a, b):
    d = b - a
    L = d @ d
    t = np.clip(((p - a) @ d) / L, 0, 1) if L > 1e-12 else np.zeros(len(p))
    return a + t[:, None] * d


class Man:
    def __init__(self, data_json):
        D = json.load(open(data_json, encoding='utf-8'))
        self.parent = D['parent']
        self.P = {k: V(v) for k, v in D['pivot'].items()}
        self.refs = D['refs']
        pts = np.array(D['points'])
        self.faces = D['faces']
        used = sorted({i for f in self.faces for i in f})
        remap = {i: k for k, i in enumerate(used)}
        self.pts = pts[used]
        self.bone = [D['bone'][i] for i in used]
        self.tris = []
        for f in self.faces:
            for k in range(1, len(f) - 1):
                self.tris.append((remap[f[0]], remap[f[k]], remap[f[k + 1]]))
        # треугольники разбиты пополам по сторонам: у низкополигонального манекена между вершинами проходят тонкие детали.
        # Середина стороны после позы — среднее двух вершин (так её и рисует движок).
        mids, tris = {}, []
        n0 = len(self.pts)

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in mids:
                mids[k] = n0 + len(mids)
            return mids[k]
        for a, b, c in self.tris:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            tris += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        self.mids = np.array(list(mids))
        self.tris = np.array(tris)
        self.bone += [self.bone[a] for a, _ in mids]
        self.groups = {}
        for i, b in enumerate(self.bone):
            self.groups.setdefault(b, []).append(i)
        self.groups = {b: np.array(v) for b, v in self.groups.items()}
        self.hand_bind = {}
        for s in SIDES:
            f = nrm(self.P[s + 'handmiddle1'] - self.P[s + 'hand'])
            t = V(0, 0, -1)
            n = np.cross(t, f) if s == 'left' else np.cross(f, t)
            n = nrm(n - f * (n @ f))
            self.hand_bind[s] = (f, n)

    # ---------- исходные позы RTM ----------
    def ref(self, name, frame_=0):
        r = self.refs[name]
        fr = r['frames'][frame_]
        return {b: (np.array(m['R'], float), V(m['t'])) for b, m in zip(r['names'], fr)}

    @staticmethod
    def place(G, proxy_m, yaw):
        """поза RTM (относительно прокси) -> S; proxy_m — прокси в замерах."""
        P = (Ry(-yaw), s_of(proxy_m))
        return {b: mul(P, g) for b, g in G.items()}

    @staticmethod
    def relative(G, proxy_m, yaw):
        """поза в S -> пространство RTM относительно прокси."""
        P = inv((Ry(-yaw), s_of(proxy_m)))
        return {b: mul(P, g) for b, g in G.items()}

    # ---------- скиннинг ----------
    def skin(self, G, idx=None):
        n0 = len(self.pts)
        out = np.empty((n0 + len(self.mids), 3))
        for b, ids in self.groups.items():
            ids = ids[ids < n0]
            g = G.get(b, G['pelvis'])
            out[ids] = self.pts[ids] @ g[0].T + g[1]
        out[n0:] = (out[self.mids[:, 0]] + out[self.mids[:, 1]]) / 2
        return out if idx is None else out[idx]

    def joint(self, G, b):
        return app(G[b], self.P[b])

    def eye(self, G):
        return app(G['head'], EYE)

    def app_head(self, G):
        """середина головы со шлемом."""
        return app(G['head'], self.P['head'] + V(0, 0.07, -0.015))

    def axis(self, G):
        """для каждой вершины — ближайшая точка оси своей кости (в S): от неё меряется глубина касания."""
        v = self.skin(G)
        J = lambda b: self.joint(G, b)
        end = lambda b, q: app(G[b], np.asarray(q, float))
        axis = np.zeros_like(v)
        spine = ['pelvis', 'spine', 'spine1', 'spine2', 'spine3', 'neck']
        for b, ids in self.groups.items():
            p = v[ids]
            s = 'left' if b.startswith('left') else 'right'
            sg = 1.0 if s == 'left' else -1.0
            t = b.replace('left', '').replace('right', '')
            if b in ('head', 'neck', 'neck1'):
                a = end('head', self.P['head'] + np.array([0, 0.07, -0.015]))
                seg = [(J('neck'), a)]
            elif t.startswith('arm'):
                seg = [(J(s + 'arm'), J(s + 'forearm'))]
            elif t.startswith('forearm'):
                seg = [(J(s + 'forearm'), J(s + 'hand'))]
            elif t.startswith('hand'):
                if t == 'hand' or t == 'handring':
                    seg = [(J(s + 'hand'), J(s + 'handmiddle1'))]
                else:
                    n = b[:-1] + str(int(b[-1]) + 1)
                    seg = [(J(b), J(n) if n in self.P else J(b) + (J(b) - J(b[:-1] + str(int(b[-1]) - 1))) * 0.8)]
            elif t.startswith('upleg'):
                seg = [(J(s + 'upleg'), J(s + 'leg'))]
            elif t.startswith('leg'):
                seg = [(J(s + 'leg'), J(s + 'foot'))]
            elif t.startswith('foot'):
                seg = [(J(s + 'foot'), J(s + 'toebase'))]
            elif t.startswith('toe'):
                seg = [(J(s + 'toebase'), end(s + 'toebase', [sg * 0.174, -1.01, -0.12]))]
            elif b.endswith('shoulder'):
                seg = [(J('spine3'), J(s + 'arm'))]
            elif b == 'pelvis':
                seg = [(J('leftupleg'), J('rightupleg')), (J('pelvis'), J('spine'))]
            else:
                seg = [(J(a), J(c)) for a, c in zip(spine, spine[1:])]
            cand = np.stack([seg_point(p, a, c) for a, c in seg])
            best = np.argmin(((cand - p[None]) ** 2).sum(-1), axis=0)
            axis[ids] = cand[best, np.arange(len(p))]
        return axis

    # ---------- построение позы ----------
    def build(self, q):
        """q: dict параметров позы (см. poses.py). Возвращает (G в S, info)."""
        P = self.P
        G, info = {}, {}
        face = Ry(-q['yaw'])
        R = face @ Rx(-q['lean']) @ Rz(-q.get('roll', 0.0))
        G['pelvis'] = (R, s_of(q['pelvis']))          # опорная точка таза — начало скелета
        inc = Rx(-q['bend'] / 4) @ Rz(-q.get('side', 0.0) / 4) @ Ry(-q.get('twist', 0.0) / 4)
        prev = 'pelvis'
        for b in ('spine', 'spine1', 'spine2', 'spine3'):
            G[b] = mul(G[prev], about(inc, P[b]))
            prev = b
        head = Ry(-q.get('hyaw', 0.0)) @ Rx(-q.get('hpitch', 0.0)) @ Rz(-q.get('hroll', 0.0))
        n0 = part_rot(head, 0.3)
        G['neck'] = mul(G['spine3'], about(n0, P['neck']))
        G['neck1'] = mul(G['neck'], about(part_rot(head, 0.25), P['neck1']))
        rest = (G['spine3'][0] @ head)
        local = G['neck1'][0].T @ rest
        G['head'] = mul(G['neck1'], about(local, P['head']))
        for s in SIDES:
            sg = 1.0 if s == 'left' else -1.0
            sh = Rz(sg * q.get('shrug_' + s, 0.0)) @ Ry(sg * q.get('reach_' + s, 0.0))
            G[s + 'shoulder'] = mul(G['spine3'], about(sh, P[s + 'shoulder']))
        for s in SIDES:
            self._leg(G, s, q, face, info)
        for s in SIDES:
            self.arm(G, s, q['arm_' + s], info)
        G['weapon'] = G['launcher'] = G['spine1']
        G['camera'] = G['pelvis']
        for b in self.P:
            if b.startswith('face_') or b.startswith('eye'):
                G[b] = G['head']
        return G, info

    def arm(self, G, s, a, info):
        """рука s по описанию a: хват ('grip' — центр ладони), 'onleg' (на своём бедре), 'hang' (запястье от плеча)."""
        P = self.P
        sg = 1.0 if s == 'left' else -1.0
        chest = G['spine3'][0]
        Sh = app(G[s + 'shoulder'], P[s + 'arm'])
        if 'onleg' in a:
            H, Kn = self.joint(G, s + 'upleg') * FLIP, self.joint(G, s + 'leg') * FLIP
            grip = H + (Kn - H) * a['onleg'] + V(0, a.get('above', 0.088), 0) + V(a.get('dx', 0.0), 0, a.get('dz', 0.0))
            fwd = nrm(Kn - H)
            a = dict(a, grip=grip, f=fwd + V(0, -0.15, 0), n=V(0, -1, 0))
        if 'hang' in a:
            a = dict(a, wrist=Sh * FLIP + V(a['hang']))
        f_b, n_b = self.hand_bind[s]
        L1 = np.linalg.norm(P[s + 'forearm'] - P[s + 'arm'])
        L2 = np.linalg.norm(P[s + 'hand'] - P[s + 'forearm'])
        f = nrm(s_of(a['f']))
        n = s_of(a['n'])
        n = nrm(n - f * (n @ f))
        Rh = frame(f, n) @ frame(f_b, n_b).T
        if 'grip' in a:
            W = s_of(a['grip']) - Rh @ (f_b * PALM_F + n_b * PALM_N)
        else:
            W = s_of(a['wrist'])
        want = W.copy()
        d = W - Sh
        dist = np.linalg.norm(d)
        reach = np.clip(dist, abs(L1 - L2) + 0.03, L1 + L2 - 1e-4)
        u = d / dist
        k = (L1 * L1 - L2 * L2 + reach * reach) / (2 * reach)
        h = np.sqrt(max(0.0, L1 * L1 - k * k))
        base = chest @ nrm(V(0.55 * sg, -0.65, 0.5))
        base = base - u * (base @ u)
        pole = nrm(base)
        pole = rot(u, a.get('swivel', 0.0) * sg) @ pole
        E = Sh + u * k + pole * h
        W = Sh + u * reach
        back = V(0, 0, 1)
        up = seg(P[s + 'arm'], P[s + 'forearm'], back, Sh, E, pole)
        fo = seg(P[s + 'forearm'], P[s + 'hand'], back, E, W, pole)
        G[s + 'arm'] = G[s + 'armroll'] = up
        G[s + 'forearm'] = fo
        axis = nrm(W - E)
        carried = fo[0] @ n_b
        ca = carried - axis * (carried @ axis)
        wa = n - axis * (n @ axis)
        tw = 0.0
        if np.linalg.norm(wa) > 1e-3 and np.linalg.norm(ca) > 1e-3:
            tw = np.degrees(np.arctan2(np.cross(nrm(ca), nrm(wa)) @ axis, nrm(ca) @ nrm(wa)))
        G[s + 'forearmroll'] = mul(about(rot(axis, 0.55 * tw), E), fo)
        G[s + 'hand'] = (Rh, W - Rh @ P[s + 'hand'])
        ref = self.ref(a.get('fingers', 'm240'))
        inv_h = inv(ref[s + 'hand'])
        for b in self.P:
            if b.startswith(s + 'hand') and b != s + 'hand':
                G[b] = mul(G[s + 'hand'], mul(inv_h, ref[b])) if b in ref else G[s + 'hand']
        info[s + '_arm_short'] = max(0.0, dist - (L1 + L2 - 0.004))
        info[s + '_wrist_miss'] = float(np.linalg.norm(want - W))
        info[s + '_wrist_bend'] = float(np.degrees(np.arccos(np.clip(f @ axis, -1, 1))))
        info[s + '_twist'] = float(abs(tw))
        info[s + '_elbow'] = E

    def _leg(self, G, s, q, face, info):
        P = self.P
        sg = 1.0 if s == 'left' else -1.0
        H = app(G['pelvis'], P[s + 'upleg'])
        l = q['leg_' + s]
        A = s_of(l['ankle'])
        L1 = np.linalg.norm(P[s + 'leg'] - P[s + 'upleg'])
        L2 = np.linalg.norm(P[s + 'foot'] - P[s + 'leg'])
        d = A - H
        dist = np.linalg.norm(d)
        reach = np.clip(dist, 0.22, L1 + L2 - 1e-4)
        u = d / dist
        k = (L1 * L1 - L2 * L2 + reach * reach) / (2 * reach)
        h = np.sqrt(max(0.0, L1 * L1 - k * k))
        foot_yaw = Ry(-(q['yaw'] + sg * l.get('turn', 0.0)))
        base = foot_yaw @ V(0, 0, -1) + G['pelvis'][0] @ V(0.15 * sg, 0.25, -0.2)
        if 'pole' in l:
            base = s_of(l['pole'])
        base = base - u * (base @ u)
        pole = rot(u, -l.get('swivel', 0.0) * sg) @ nrm(base)
        K = H + u * k + pole * h
        A2 = H + u * reach
        fwd = V(0, 0, -1)
        G[s + 'upleg'] = G[s + 'uplegroll'] = seg(P[s + 'upleg'], P[s + 'leg'], fwd, H, K, pole)
        G[s + 'leg'] = G[s + 'legroll'] = seg(P[s + 'leg'], P[s + 'foot'], fwd, K, A2, pole)
        pitch = l.get('pitch', 0.0)
        Rf = foot_yaw @ Rx(-pitch)
        G[s + 'foot'] = (Rf, A2 - Rf @ P[s + 'foot'])
        G[s + 'toebase'] = mul(G[s + 'foot'], about(Rx(pitch), P[s + 'toebase']))
        info[s + '_leg_short'] = max(0.0, dist - (L1 + L2 - 0.004))
        info[s + '_ankle_miss'] = float(np.linalg.norm(A - A2))
        info[s + '_knee'] = K
        info[s + '_knee_bend'] = float(np.degrees(np.arccos(np.clip(nrm(K - H) @ nrm(A2 - K), -1, 1))))


# ---------- «капсулы» своего тела: расстояния между отрезками ----------
CAPS = {
    'torso': ('spine', 'spine3', 0.150), 'chest': ('spine2', 'neck', 0.140), 'head': ('head', None, 0.105),
    'uarm_l': ('leftarm', 'leftforearm', 0.048), 'farm_l': ('leftforearm', 'lefthand', 0.040),
    'uarm_r': ('rightarm', 'rightforearm', 0.048), 'farm_r': ('rightforearm', 'righthand', 0.040),
    'thigh_l': ('leftupleg', 'leftleg', 0.078), 'shin_l': ('leftleg', 'leftfoot', 0.058),
    'thigh_r': ('rightupleg', 'rightleg', 0.078), 'shin_r': ('rightleg', 'rightfoot', 0.058),
}
PAIRS = [(a, b) for a in ('farm_l', 'farm_r') for b in ('torso', 'chest', 'head', 'thigh_l', 'thigh_r', 'shin_l', 'shin_r')] + \
        [('farm_l', 'farm_r'), ('uarm_l', 'head'), ('uarm_r', 'head'), ('uarm_l', 'thigh_l'), ('uarm_r', 'thigh_r'),
         ('thigh_l', 'shin_r'), ('thigh_r', 'shin_l'), ('shin_l', 'shin_r'), ('torso', 'shin_l'), ('torso', 'shin_r')]


def capsule(man, G, name):
    a, b, r = CAPS[name]
    p = man.joint(G, a)
    if b is None:
        p = app(G['head'], man.P['head'] + V(0, 0.07, -0.015))
        return p, p, r
    q = man.joint(G, b)
    if name.startswith('farm'):                  # до костяшек
        s = 'left' if name.endswith('l') else 'right'
        q = app(G[s + 'hand'], man.P[s + 'handmiddle1'])
    if name.startswith('thigh'):                 # верх бедра сливается с тазом
        p = p + (q - p) * 0.22
    return p, q, r


def seg_dist(a, b, c, d, n=9):
    t = np.linspace(0, 1, n)[:, None]
    p = a + (b - a) * t
    q = c + (d - c) * t
    return float(np.sqrt(((p[:, None, :] - q[None, :, :]) ** 2).sum(-1).min()))


def self_overlap(man, G):
    C = {k: capsule(man, G, k) for k in CAPS}
    res = []
    for a, b in PAIRS:
        res.append(max(0.0, C[a][2] + C[b][2] - seg_dist(C[a][0], C[a][1], C[b][0], C[b][1])))
    return np.array(res)
