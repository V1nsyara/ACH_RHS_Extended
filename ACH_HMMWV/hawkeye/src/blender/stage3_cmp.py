# Этап 3: раскладывание по model.cfg и осям из ODOL против исходных (без Blender, нужен numpy).
# python stage3_cmp.py <res1.obj> <axes.json> <model.cfg> <memory.json> <папка stage3_odol.js>
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage2_kin as K
import stage3_kin as K3

obj, axes, cfg, mem, work = sys.argv[1:6]
m = K.Model(obj, axes)
a = K3.Engine(cfg, mem)
b = K3.Engine(os.path.join(work, 'deb', 'model.cfg'), os.path.join(work, 'deb', 'memory.json'))
out = os.path.join(work, 'odol.json')
C = json.load(open(out, encoding='utf-8'))
C['bones'] = [len(a.anims), len(b.anims)]
C['anims'] = [sum(map(len, a.anims.values())), sum(map(len, b.anims.values()))]
C['parents_differ'] = [n for n in a.anims if a.parent.get(n) != b.parent.get(n)]
C['max_mm'] = round(1000 * max(float(np.linalg.norm(a.pose(m, k / 100) - b.pose(m, k / 100), axis=1).max()) for k in range(101)), 3)
json.dump(C, open(out, 'w', encoding='utf-8'), indent=1)
print('ODOL: костей %s, анимаций %s, родители разошлись: %s, наибольшее расхождение поз %.3f мм' % (C['bones'], C['anims'], C['parents_differ'] or 'нет', C['max_mm']))
