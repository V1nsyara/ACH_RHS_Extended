# Этап 3: сборка своих узлов вне миномёта — крыша (кронштейн M240B, дымы) и боеукладка.
# blender -b --factory-startup -P build.py -- <папка выхода (src/models/details)>
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hw
import roof
import stowage
S = hw.S

out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
info = {'coords': 'X влево, Y вверх от земли, Z вперёд, метры; MLOD = (x, y, -z)'}
for name, mod in (('roof', roof), ('stowage', stowage)):
    S.reset()
    mod.build()
    hw.chamfer(mod.CHAMFERS)
    S.finalize()
    if getattr(mod, 'PLAIN', None):
        print('без фаски', name, hw.plain(mod.PLAIN))
    S.export_obj(os.path.join(out, name + '.obj'))
    info.update(mod.pivots())
    info.setdefault('stats', {})[name] = S.stats()
    print('stats', name, json.dumps(info['stats'][name], ensure_ascii=False))
json.dump(info, open(os.path.join(out, 'details.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('BUILD DONE')
