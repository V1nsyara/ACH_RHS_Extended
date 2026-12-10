# Выгрузка машин из kit_spec (spec.json) в OBJ через ACH_Stryker/src/tools/ba_export.py; бандл читается один раз на CAB-папку.
# python kit_sheets_export.py <spec.json> <папка tools ACH_Stryker> <cab_units> <cab_dlc2> <cab_dlc3> <выход> [id ...]
import json, os, sys, time
spec, tools, cu, c2, c3, out = sys.argv[1:7]
only = set(sys.argv[7:])
sys.path.insert(0, tools)
import UnityPy
import ba_export
CAB = {'units': cu, 'dlc2': c2, 'dlc3': c3}
_cache = {}
_load = UnityPy.load
def cached(*files):
    k = tuple(files)
    if k not in _cache:
        _cache[k] = _load(*files)
    return _cache[k]
ba_export.UnityPy.load = cached                     # тот же объект UnityPy: подмена действует на ba_export
ba_export.EXTRA_MATERIALS = r'$^'
base = 'Assets/Resources_moved/ModelPrefabs/'
done = set()
for sheet, items in json.load(open(spec, encoding='utf-8')).items():
    for v in items:
        if v['id'] in done or (only and v['id'] not in only):
            continue
        dst = os.path.join(out, v['id'])
        if os.path.exists(os.path.join(dst, 'materials.json')):
            done.add(v['id']); continue
        ba_export.PREFABS = {'p%d' % i: base + p + '.prefab' for i, p in enumerate(v['prefabs'])}
        t = time.time()
        try:
            ba_export.main(CAB[v['bundle']], dst)
            print('OK', v['id'], round(time.time() - t), 'с', flush=True)
        except Exception as e:
            print('ОШИБКА', v['id'], repr(e)[:200], flush=True)
        done.add(v['id'])
