# Этап 3: раскладывание так, как его считает движок, — по model.cfg и точкам Memory (без Blender).
# Поворот — по правилу правой руки в координатах MLOD вокруг направления от первой точки оси ко второй; сдвиг — в долях
# вектора между точками; анимации одной кости складываются, кости — вдоль скелета. Координаты на выходе — замеры.
import json, re
import numpy as np

import stage2_kin as K

# MLOD -> замеры: (x, y + 1.66, -z), как в tools/common.js
TO_G = K.mat(np.diag([1.0, 1.0, -1.0]), (0.0, 1.66, 0.0))


def _block(text, head):
    at = text.index(head)
    i = text.index('{', at)
    d = 0
    for j in range(i, len(text)):
        d += {'{': 1, '}': -1}.get(text[j], 0)
        if d == 0:
            return text[i + 1:j]
    raise ValueError('нет закрывающей скобки: ' + head)


class Engine:
    def __init__(self, cfg, memory, source='ach_deploy'):
        text = open(cfg, encoding='utf-8').read()
        # первый непустой: model.cfg от Dep3d начинается с пустого skeletonBones[] у class Default
        lists = (re.findall(r'"([^"]*)"', x) for x in re.findall(r'skeletonBones\[\] =\s*\{([^}]*)\}', text))
        bones = next(x for x in lists if x)
        self.parent = dict(zip(bones[0::2], bones[1::2]))
        self.axes = json.load(open(memory, encoding='utf-8'))
        self.anims = {}
        for m in re.finditer(r'class (\w+)\s*\{([^{}]*)\}', _block(text, 'class Animations')):
            p = {k: v.strip().strip('"') for k, v in re.findall(r'(\w+)\s*=\s*([^;]+);', m.group(2))}
            if p.get('source') == source or p.get('source', '').startswith('ach_crew_'):
                self.anims.setdefault(p['selection'], []).append(p)
        for bone in self.anims:
            if bone not in self.parent:
                raise ValueError('кости нет в скелете: ' + bone)

    def local(self, bone, phase):
        M = np.eye(4)
        for a in self.anims.get(bone, []):
            lo, hi = float(a['minValue']), float(a['maxValue'])
            x = float(phase >= 0.9) if a['source'].startswith('ach_crew_') else phase   # расчёт ставит скрипт
            t = min(1.0, max(0.0, (x - lo) / (hi - lo)))
            p0, p1 = (np.array(p, float) for p in self.axes[a['axis']])
            if a['type'] == 'rotation':
                val = float(a['angle0']) + (float(a['angle1']) - float(a['angle0'])) * t
                M = K.rot(p1 - p0, np.degrees(val), p0) @ M
            elif a['type'] == 'translation':
                val = float(a['offset0']) + (float(a['offset1']) - float(a['offset0'])) * t
                M = K.mat(t=(p1 - p0) * val) @ M
            else:
                raise ValueError('тип не поддержан: ' + a['type'])
        return M

    def matrices(self, phase):
        """-> {кость: матрица 4x4 в замерах} для всех костей раскладывания и их предков."""
        done = {}

        def world(b):
            if b not in done:
                p = self.parent.get(b, '')
                done[b] = (world(p) if p else np.eye(4)) @ self.local(b, phase)
            return done[b]

        inv = np.linalg.inv(TO_G)
        return {b: TO_G @ world(b) @ inv for b in self.anims for _ in [world(b)]} | {b: TO_G @ w @ inv for b, w in done.items()}

    def pose(self, model, phase):
        """-> вершины: орудие в походе (по кинематике этапа 2), опоры и откидной верх — по model.cfg."""
        M = self.matrices(phase)
        w = model.pose(0, 1, 0, 0.0)
        for n, i in model.ids.items():
            bone = 'gun_rest' if n == 'rest' else n
            if bone in M:
                w[i] = model.v[i] @ M[bone][:3, :3].T + M[bone][:3, 3]
        return w
