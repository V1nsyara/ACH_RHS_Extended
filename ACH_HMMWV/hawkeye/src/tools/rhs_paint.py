# Этап 4: замеры краски RHS M1152 по наружным граням res 1. У донора два тона: кабина и крылья (M1151_Ext) и задний
# кузов (M1152M1165) — в пустыне они различаются на 11 уровней, поэтому меряются порознь. Медианы берутся только по
# пикселям краски (чёрные детали и стёкла, что лежат на тех же гранях, отсеяны по пустынной текстуре: светлое и тёплое),
# «открытая» — где _as не затенён. Из текстур RHS здесь берутся только числа.
# python rhs_paint.py <OBJ res 1 донора от lav_tex_obj.js> <папка PNG текстур RHS> <выход paint.json>
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '_kit', 'py'))
from paint import LUM, nato_classes, obj_faces, uv_mask

obj, png, out_json = sys.argv[1:4]
GY = 1.66                                                     # земля у MLOD m1152 на -1,66
FACES = list(obj_faces(obj))
# модель покрашена пустынными текстурами; лесные лежат в тех же UV
ZONES = {'cab': ('rhsusf_m1151_ext_d_co', 'rhsusf_M1151_Ext_d_CO', 'rhsusf_M1151_Ext_wd_CO', 'rhsusf_M1151_Ext_AS', 'rhsusf_M1151_Ext_smdi'),
         'bed': ('rhsusf_m1152m1165_d_co', 'rhsusf_M1152M1165_d_CO', 'rhsusf_M1152M1165_wd_CO', 'rhsusf_M1152M1165_AS', 'rhsusf_M1152M1165_SMDI')}


def outer(P, n):
    c = P.mean(0)
    y = c[1] + GY
    if y < 0.75:
        return None
    if n[1] > 0.9 and y > 1.0:
        return 'roof'
    if (abs(n[0]) > 0.75 and n[0] * c[0] > 0 and abs(c[0]) > 0.9) or (abs(n[2]) > 0.75 and n[2] * c[2] > 0 and abs(c[2]) > 2.0):
        return 'side'
    return None


def load(name, size=None, blur=0):
    im = Image.open(os.path.join(png, name + '.png')).convert('RGB')
    if size and im.size[0] != size:
        im = im.resize((size, size), Image.BILINEAR)
    if blur:
        im = im.filter(ImageFilter.BoxBlur(blur))
    return np.asarray(im, np.float32)


result, pool = {'zones': {}}, {'d': [], 'w': []}
blurred, extra = [], {'smdi': [], 'as': []}
for zone, (tex, desert, wood, as_, smdi) in ZONES.items():
    D = load(desert)
    size = D.shape[0]
    masks = {side: uv_mask([uv for t, P, n, uv in FACES if t == tex and outer(P, n) == side], size) for side in ('roof', 'side')}
    paint = (D @ LUM > 100) & (D[..., 0] - D[..., 2] > 18)
    A = load(as_, size)
    opened = paint & (A[..., 1] > 225)
    r = {}
    for key, name in (('d', desert), ('w', wood)):
        a = D if key == 'd' else load(wood)
        roof, side = a[masks['roof'] & opened], a[masks['side'] & opened]
        both = np.concatenate([roof, side])
        r[key] = {'roof': np.median(roof, 0).tolist(), 'side': np.median(side, 0).tolist(), 'median': np.median(both, 0).tolist(),
                  'std': float((both @ LUM).std()), 'p88': np.percentile(both, 88, 0).tolist()}
        pool[key].append(both)
    blurred.append(load(wood, blur=4)[(masks['roof'] | masks['side']) & paint])
    outside = (masks['roof'] | masks['side']) & paint
    extra['as'].append(A[outside])
    extra['smdi'].append(load(smdi, size)[outside])
    r['paint_share'] = float(paint[masks['roof'] | masks['side']].mean())
    result['zones'][zone] = r
for key in ('d', 'w'):
    px = np.concatenate(pool[key])
    result[key] = {'median': np.median(px, 0).tolist(), 'std': float((px @ LUM).std()), 'p88': np.percentile(px, 88, 0).tolist()}
result['w']['classes'], result['w']['shares'] = nato_classes(np.concatenate(blurred)[::7])
for name, parts in extra.items():
    px = np.concatenate(parts)
    result[name] = {'median': np.median(px, 0).tolist(), 'p75': np.percentile(px, 75, 0).tolist()}
ti = load('rhsusf_M1151_Ext_ti_ca')
size = ti.shape[0]
px = ti[uv_mask([uv for t, P, n, uv in FACES if t == ZONES['cab'][0] and outer(P, n)], size)]
result['ti'] = {'median': np.median(px, 0).tolist()}
json.dump(result, open(out_json, 'w'), indent=1)
for zone, r in result['zones'].items():
    print(zone, 'краска %.0f%% наружных пикселей;' % (r['paint_share'] * 100),
          'пустыня', np.round(r['d']['median']), 'лес', np.round(r['w']['median']))
for n, c in result['w']['classes'].items():
    print('     пятно', n, np.round(c), '%.0f%%' % (result['w']['shares'][n] * 100))
print('SMDI', result['smdi']['median'], 'AS', result['as']['median'], 'TI', result['ti']['median'])
