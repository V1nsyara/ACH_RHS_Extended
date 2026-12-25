# Этап 6: движение всех частей по ODOL против расчётной кинематики (axes.json), без Blender (нужен numpy).
# python stage6_kin_check.py <папка с <lod>.obj из ODOL> <axes.json> <model.cfg из ODOL> <memory.json> <выход.json>
import itertools, json, os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage2_kin as K
import stage6_kin as K6

folder, axes, cfg, mem, out = sys.argv[1:6]
R, worst = {}, {}
POSES = [(az, el, kick, 1.0) for az in (-45, 0, 45) for el in range(-5, 73, 7) for kick in (0, 0.2)] + [(0, 0, 0, d / 50) for d in range(51)]
for name in sorted(f[:-4] for f in os.listdir(folder) if f.endswith('.obj')):
    obj = os.path.join(folder, name + '.obj')
    a, b = K.Model(obj, axes), K6.OdolModel(obj, axes, cfg, mem)
    far, at = 0.0, None
    for az, el, kick, dep in POSES:
        p, q = a.pose(az, el, kick, dep, None), b.pose(az, el, kick, dep)
        d = np.linalg.norm(p - q, axis=1)
        k = int(d.argmax())
        if d[k] > far:
            far, at = float(d[k]), (az, el, kick, dep, next((n for n, i in a.ids.items() if k in i), '?'))
    R[name] = {'max_mm': round(far * 1000, 2), 'at': at, 'nodes': len(a.ids)}
    print(name, R[name])
# соосность: ось штока должна проходить через нижний палец корпуса при любом возвышении
m = K6.Engine(cfg, mem)
A = json.load(open(axes, encoding='utf-8'))
low, up = (np.array(A['gun'][k]['pivot'], float) for k in ('cyl_body', 'cyl_rod'))
gap = []
for el in np.arange(-5, 72.01, 0.5):
    W = m.world(0, float(el), 0, 1)
    T = lambda M, p: M[:3, :3] @ p + M[:3, 3]
    u0, u1 = T(W['cyl_rod'], up), T(W['cyl_rod'], up + (low - up) / np.linalg.norm(low - up) * A['gun']['cyl_rod']['rod'])
    b0, b1 = T(W['cyl_body'], low), T(W['cyl_body'], low + (up - low) / np.linalg.norm(up - low))
    d = (b1 - b0) / np.linalg.norm(b1 - b0)
    off = lambda p: float(np.linalg.norm((p - b0) - d * np.dot(p - b0, d)))
    gap.append(max(off(u0), off(u1)))
R['cylinder'] = {'max_mm': round(max(gap) * 1000, 2)}
print('цилиндр: шток от оси корпуса не дальше', R['cylinder']['max_mm'], 'мм')
json.dump(R, open(out, 'w', encoding='utf-8'), indent=1)
