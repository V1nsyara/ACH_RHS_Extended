# Этап 4: замеры краски RHS M1097A2 по наружным граням res 1: медианы лесной и пустынной краски, три пятна лесной,
# краска салона кабины, блеск и затенение. Из текстур RHS в мод ничего не копируется.
# python rhs_paint.py <faces.json от ACH_LAV/lav_ad/src/tools/lav_tex_obj.js: OBJ> <папка PNG текстур RHS> <выход paint.json>
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '_kit', 'py'))
from paint import LUM, nato_classes, obj_faces, uv_mask as mask_of

obj, png, out_json = sys.argv[1:4]
FACES = list(obj_faces(obj))


def outer(P, n):
    c = P.mean(0)
    if c[1] < 0.75:
        return None
    if n[1] > 0.9:
        return 'roof'
    if (abs(n[0]) > 0.75 and n[0] * c[0] > 0 and abs(c[0]) > 0.8) or (abs(n[2]) > 0.75 and n[2] * c[2] > 0 and abs(c[2]) > 1.6):
        return 'side'
    return None


def cab_inside(P, n):
    c = P.mean(0)
    return (0.9 < c[1] < 1.85 and -0.3 < c[2] < 0.9 and abs(c[0]) < 1.1 and
            (n[0] * c[0] < -0.5 or n[2] < -0.8 or n[1] < -0.8 or n[2] > 0.8))


def load(name, blur=0):
    im = Image.open(os.path.join(png, name + '.png')).convert('RGB')
    if blur:
        im = im.filter(ImageFilter.BoxBlur(blur))
    return np.asarray(im, np.float32)


def select(texture, rule):
    return [uv for t, P, n, uv in FACES if t == texture and rule(P, n)]


SETS = {'d': ('m998_exterior_d_co', 'm998_2drcargo_d_co'), 'w': ('m998_exterior_w_co', 'm998_2drcargo_w_co')}
# модель res 1 покрашена пустынными текстурами; лесные легли в те же UV
UVS = SETS['d']
result = {}
for key, names in SETS.items():
    parts = {'roof': [], 'side': []}
    blurred = []
    for tex_uv, name in zip(UVS, names):
        a, soft = load(name), load(name, 4)
        for side in parts:
            m = mask_of(select(tex_uv, lambda P, n: outer(P, n) == side), a.shape[0])
            parts[side].append(a[m])
            blurred.append(soft[m])
    roof, side = np.concatenate(parts['roof']), np.concatenate(parts['side'])
    both = np.concatenate([roof, side])
    r = {'roof': np.median(roof, 0).tolist(), 'side': np.median(side, 0).tolist(), 'median': np.median(both, 0).tolist(),
         'std': float((both @ LUM).std()), 'roof_std': float((roof @ LUM).std()), 'p88': np.percentile(both, 88, 0).tolist()}
    if key == 'w':
        # три пятна NATO: k-средних по сглаженной краске в осях «яркость, красный-зелёный, зелёный-синий»
        px = np.concatenate(blurred)[::7]
        r['classes'], r['shares'] = nato_classes(px)
    interior = load('m998_interior_%s_co' % key)
    px = interior[mask_of(select('m998_interior_d_co', cab_inside), interior.shape[0])]
    light = px[(px @ LUM) > (px @ LUM).mean() * 0.8]              # тёмное на тех же гранях — нарисованные тени и приборы
    r['salon'] = np.median(light, 0).tolist()
    r['salon_std'] = float((light @ LUM).std())
    result[key] = r
for name in ('smdi', 'as'):
    a = load('m998_exterior_' + name)
    px = a[mask_of(select(UVS[0], lambda P, n: outer(P, n) is not None), a.shape[0])]
    result[name] = {'median': np.median(px, 0).tolist(), 'p75': np.percentile(px, 75, 0).tolist()}
json.dump(result, open(out_json, 'w'), indent=1)
for key in SETS:
    r = result[key]
    print(key, 'медиана', np.round(r['median']), 'верх', np.round(r['roof']), 'борт', np.round(r['side']), 'салон', np.round(r['salon']))
    for n, c in r.get('classes', {}).items():
        print('     пятно', n, np.round(c), '%.0f%%' % (r['shares'][n] * 100))
print('SMDI', result['smdi']['median'], 'AS', result['as']['median'], result['as']['p75'])
