# Этап 2: кинематика орудия и опор по models/axes.json (пишет tools/gun_build.js). Без Blender.
# Координаты: X влево, Y вверх от земли, Z вперёд. Модель — походное положение, возвышение 0.
import json, math
import numpy as np

import stage0_geom as G

GUN_BONES = ('otocvez', 'otochlaven', 'recoil', 'handleelev', 'handleelevw', 'cyl_body', 'cyl_rod')


# цвета по частям: серое — RHS, песочное — корпус этапа 1, остальное — этап 2
COLORS = {
    'rhs': (.56, .58, .55), 'new': (.82, .66, .28), 'rest': (.9, .42, .18), 'ach_mount': (.55, .40, .24), 'ach_ammo': (.62, .60, .36),
    'otocvez': (.25, .45, .78), 'handleelev': (.95, .9, .35), 'handleelevw': (.95, .9, .35),
    'otochlaven': (.45, .72, .9), 'recoil': (.50, .36, .70), 'cyl_body': (.82, .22, .20), 'cyl_rod': (.95, .66, .62),
    'jack': (.30, .62, .34), 'jack_leg': (.60, .85, .45), 'spade_yaw': (.45, .25, .45), 'spade': (.70, .42, .70),
    'brace': (.88, .35, .55), 'brace_rod': (.98, .70, .80), 'platform': (.95, .55, .15), 'platform_legs': (.98, .78, .40),
    'step': (.10, .55, .55), 'step_plate': (.35, .80, .78),
}
def color(node):
    return COLORS.get(node) or COLORS.get(node.rsplit('_', 1)[0]) or (.8, .8, .8)


def rotm(axis, deg):
    x, y, z = np.array(axis, float) / np.linalg.norm(axis)
    a = math.radians(deg)
    c, s, k = math.cos(a), math.sin(a), 1 - math.cos(a)
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s],
                     [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def mat(R=None, t=(0, 0, 0)):
    m = np.eye(4)
    if R is not None:
        m[:3, :3] = R
    m[:3, 3] = t
    return m


def rot(axis, deg, pivot):
    R = rotm(axis, deg)
    p = np.array(pivot, float)
    return mat(R, p - R @ p)


class Model:
    def __init__(self, obj, axes):
        self.v, self.faces = G.load(obj)
        self.A = json.load(open(axes, encoding='utf-8'))
        self.groups = {}
        for f in self.faces:
            self.groups.setdefault(G.node(f), []).append(f)
        self.ids = {n: np.array(sorted({i for f in fs for i in f[2]})) for n, fs in self.groups.items()}
        self.support = [n for n in self.A['deploy'] if n in self.groups]
        T = self.A['cylinder']['table']
        self.cyl = {k: (np.array([r['e'] for r in T]), np.array([r[k] for r in T])) for k in ('body', 'rod', 'length')}

    def of(self, *names):
        return [f for n in names for f in self.groups.get(n, [])]

    def local(self, name, deploy):
        """Своё преобразование кости опор при общем ходе раскладывания deploy (0..1)."""
        b = self.A['deploy'][name]
        a, c = b['phase']
        full = b['angle'] if b['kind'] == 'rot' else float(np.linalg.norm(b['shift']))
        if 'track' in b:
            val = float(np.interp(deploy, [t[0] for t in b['track']], [t[1] for t in b['track']]))
        else:
            val = full * min(1.0, max(0.0, (deploy - a) / (c - a)))
        if b['kind'] == 'rot':
            return rot(b['axis'], val, b['pivot'])
        return mat(t=np.array(b['shift']) / full * val)

    def matrices(self, az=0.0, elev=0.0, kick=0.0, deploy=0.0):
        g, D = self.A['gun'], self.A['deploy']
        M = {}
        M['otocvez'] = rot(g['otocvez']['axis'], az, g['otocvez']['pivot'])
        M['otochlaven'] = M['otocvez'] @ rot(g['otochlaven']['axis'], g['otochlaven']['perElevationDegree'] * elev, g['otochlaven']['pivot'])
        M['recoil'] = M['otochlaven'] @ mat(t=np.array(g['recoil']['shift']) * (kick / -g['recoil']['shift'][2]))
        M['handleelev'] = M['handleelevw'] = M['otocvez']
        M['cyl_body'] = M['otocvez'] @ rot([1, 0, 0], np.interp(elev, *self.cyl['body']), g['cyl_body']['pivot'])
        M['cyl_rod'] = M['otochlaven'] @ rot([1, 0, 0], np.interp(elev, *self.cyl['rod']), g['cyl_rod']['pivot'])

        def bone(n):
            if n not in M:
                b = D[n]
                P = bone(b['parent']) if b['parent'] else np.eye(4)
                M[n] = P @ self.local(n, deploy)
            return M[n]

        for n in D:
            bone(n)
        return M

    def pose(self, az=0.0, elev=0.0, kick=0.0, deploy=0.0, folded=False):
        """-> вершины всех частей в данном положении.
        folded: True — верх опоры ствола откинут, False — стоит, None — по ходу раскладывания."""
        M = self.matrices(az, elev, kick, deploy)
        w = self.v.copy()
        for n, i in self.ids.items():
            if n in M:
                w[i] = self.v[i] @ M[n][:3, :3].T + M[n][:3, 3]
        if folded is not False and 'rest' in self.ids:
            i = self.ids['rest']
            L = self.local('gun_rest', 1.0 if folded else deploy)
            w[i] = self.v[i] @ L[:3, :3].T + L[:3, 3]
        return w

    def crew(self, who, deploy, az=0.0):
        """место прокси наводчика или заряжающего при ходе deploy и азимуте az -> (точка, курс лица)."""
        c = self.A['crew'][who]
        at = np.array([np.interp(deploy, [t for t, _ in c['path']], [p[k] for _, p in c['path']]) for k in range(3)])
        yaw = float(np.interp(deploy, c['turn'], [c['bench_yaw'], c['stand_yaw']]))
        g = self.A['gun'][self.A['crew']['parent']]
        T = rot(g['axis'], az, g['pivot'])
        return T[:3, :3] @ at + T[:3, 3], yaw + az

    def joints(self, deploy):
        """Оси всех шарниров опор в данном положении (точка, направление): пересечения рядом с ними задуманы."""
        M = self.matrices(deploy=deploy)
        out = []
        rots = [b for b in self.A['deploy'].values() if b['kind'] == 'rot']
        for b in rots + self.A['joints']:
            P = M[b['parent']] if b['parent'] else np.eye(4)
            out.append((P[:3, :3] @ np.array(b['pivot']) + P[:3, 3], P[:3, :3] @ np.array(b['axis'])))
        return out
