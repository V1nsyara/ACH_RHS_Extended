# Этап 6: вся кинематика по готовому model.cfg и точкам Memory (обычно — из ODOL): раскладывание, поворот, возвышение,
# откат, цилиндры. Без Blender. Знаки rotationX/rotationY — принятые у RHS M119 и Avenger: плюс — ствол вверх и влево.
import json, math
import numpy as np

import stage2_kin as K
import stage3_kin as K3

KICK = 0.99                                                    # доля recoil_source, где ствол дальше всего сзади


class Engine(K3.Engine):
    def __init__(self, cfg, memory):
        super().__init__(cfg, memory, None)
        import re
        text = open(cfg, encoding='utf-8').read()
        own = text[text.lower().index('class ach_hmmwv_hawkeye'):] if 'class CfgModels' in text else text
        own = own[own.lower().index('skeletonname'):]
        self.anims = {}
        for m in re.finditer(r'class (\w+)\s*\{([^{}]*)\}', K3._block(own, 'class Animations')):
            p = {k: v.strip().strip('"') for k, v in re.findall(r'(\w+)\s*=\s*([^;]+);', m.group(2))}
            p['name'] = m.group(1)
            if p.get('source', '').lower() in ('ach_deploy', 'ach_crew_gunner', 'ach_crew_loader', 'maingun', 'mainturret', 'recoil_source') and p['selection'].lower() != 'handleelev':
                self.anims.setdefault(p['selection'].lower(), []).append(p)
        self.axes = {k.lower(): v for k, v in self.axes.items()}
        self.parent = {k.lower(): v.lower() for k, v in self.parent.items()}

    def local6(self, bone, phase):
        M = np.eye(4)
        for a in self.anims.get(bone, []):
            lo, hi, x = float(a['minValue']), float(a['maxValue']), phase[a['source'].lower()]
            t = min(1.0, max(0.0, (x - lo) / (hi - lo)))
            p0, p1 = (np.array(p, float) for p in self.axes[a['axis'].lower()])
            kind = a['type'].lower()
            if kind == 'translation':
                val = float(a['offset0']) + (float(a['offset1']) - float(a['offset0'])) * t
                M = K.mat(t=(p1 - p0) * val) @ M
                continue
            val = math.degrees(float(a['angle0']) + (float(a['angle1']) - float(a['angle0'])) * t)
            if kind == 'rotation':
                M = K.rot(p1 - p0, val, p0) @ M
            elif kind == 'rotationx':                          # MLOD: ствол смотрит в −z, вверх — плюс вокруг +x
                M = K.rot([1, 0, 0], val, p0) @ M
            elif kind == 'rotationy':
                M = K.rot([0, 1, 0], -val, p0) @ M             # MLOD зеркален замерам: влево — минус вокруг y
            else:
                raise ValueError('тип не поддержан: ' + a['type'])
        return M

    def world(self, az, elev, kick, deploy):
        phase = {'ach_deploy': deploy, 'maingun': math.radians(elev), 'mainturret': math.radians(az), 'recoil_source': KICK if kick else 0.0}
        phase['ach_crew_gunner'] = phase['ach_crew_loader'] = float(deploy >= 0.9)   # расчёт ставит скрипт
        done = {}

        def bone(b):
            if b not in done:
                p = self.parent.get(b, '')
                done[b] = (bone(p) if p else np.eye(4)) @ self.local6(b, phase)
            return done[b]

        inv = np.linalg.inv(K3.TO_G)
        return {b: K3.TO_G @ bone(b) @ inv for b in self.parent}


class OdolModel(K.Model):
    """Model этапа 2, но положения частей — из model.cfg: те же рендеры и проверки берут его вместо Model."""
    def __init__(self, obj, axes, cfg, memory):
        super().__init__(obj, axes)
        self.E = Engine(cfg, memory)

    def matrices(self, az=0.0, elev=0.0, kick=0.0, deploy=0.0):
        W = self.E.world(az, elev, kick, deploy)
        M = {n: W[n] for n in self.ids if n in W}
        if 'rest' in self.ids:
            M['rest'] = W['gun_rest']
        return M

    def pose(self, az=0.0, elev=0.0, kick=0.0, deploy=0.0, folded=None):
        M = self.matrices(az, elev, kick, deploy)
        w = self.v.copy()
        for n, i in self.ids.items():
            if n in M:
                w[i] = self.v[i] @ M[n][:3, :3].T + M[n][:3, 3]
        return w

    def local(self, name, deploy):
        return K3.TO_G @ self.E.local6(name, {'ach_deploy': deploy, 'maingun': 0, 'mainturret': 0, 'recoil_source': 0}) @ np.linalg.inv(K3.TO_G)
