# Этап 3: крупные планы образца (только для замеров; геометрия образца в мод не идёт).
# blender -b --factory-startup -P stage3_ref.py -- <папка ba> <выход>
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import ref_ba as ref
import stage3_views as V
from scene import Scene

ba, out = sys.argv[sys.argv.index('--') + 1:][:2]
sc = Scene(out)
rng = np.random.default_rng(7)

for variant in ('stinger', 'hydra'):
    v, objs = ref.load(ba, 'turret_' + variant)
    for colour in (False, True):
        sc.clear()
        for (m, b), f in objs.items():
            if m.startswith('lod'):
                continue
            if not colour:
                sc.mesh('ref_%s_%s' % (m, b), v, f, (0.62, 0.64, 0.62))
                continue
            for k, c in enumerate(ref.components(v, f)):
                sc.mesh('c_%s_%d' % (b, k), v, c, tuple(0.18 + 0.75 * rng.random(3)))
        if variant == 'stinger':
            V.render(sc, 'colour' if colour else 'ref', ortho=not colour)
        elif not colour:
            V.render(sc, 'refhy', ortho=False)
# внутренности: только то, что ниже крыши, без оболочки половин
v, objs = ref.load(ba, 'turret_stinger')
sc.clear()
for (m, b), f in objs.items():
    comps = ref.components(v, f)
    for k, c in enumerate(comps):
        used = sorted({i for fc in c for i in fc})
        lo, hi = v[used].min(0), v[used].max(0)
        shell = b == 'turret_0' and (hi - lo)[0] > 2.0
        if lo[1] < 2.15 and not shell and hi[1] < 2.75:
            sc.mesh('i_%s_%d' % (b, k), v, c, (0.80, 0.55, 0.25) if m.startswith('lod') else tuple(0.25 + 0.6 * rng.random(3)))
for name, (d, t, lens, size) in V.INSIDE.items():
    sc.shot('ref_' + name, tuple(a + b for a, b in zip(t, d)), t, size, lens=lens)
print('done')
