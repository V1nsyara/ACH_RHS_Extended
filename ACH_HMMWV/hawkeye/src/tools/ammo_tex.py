# Этап 5: текстуры боеукладки Hawkeye (стеллажи и выстрелы), свой малый атлас 1024: лес и пустыня.
# Стеллажи — та же краска, что у кузова: медианы RHS M1152 (paint.json этапа 4), пятна тем же объёмным рисунком nato_camo.
# Выстрел от окраски машины не зависит: гильза — медиана светлой латуни гильзы RHS, снаряд оливковый с жёлтой маркировкой.
# python ammo_tex.py <папка s5/ammo: uv, maps> <paint.json> <PNG текстур RHS> <раб. папка> <data> [--paa]
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', '_kit', 'py'))
from paint import LUM, nato_camo, noise3, smooth, stencil
from atlas_maps import load_atlas

src, paint_json, rhstex, work, data = [a for a in sys.argv[1:] if not a.startswith('--')][:5]
MAKE_PAA = '--paa' in sys.argv
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
NAME, TAG = 'ach_hmmwv_hk_ammo', 'ammo_'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
PAINT = json.load(open(paint_json))
brass = np.asarray(Image.open(os.path.join(rhstex, 'rhs_m14b2_catridge_co.png')).convert('RGB'), np.float32).reshape(-1, 3)
brass = np.median(brass[(brass @ LUM) > 90], 0) * 0.62          # у RHS гильза стреляная и начищенная; здесь матовая
SHELL, FUZE, YELLOW = np.array((58, 61, 42.0)), np.array((126, 117, 92.0)), np.array((168, 138, 44.0))
SMDI = {'paint': (PAINT['smdi']['median'][1], PAINT['smdi']['median'][2]), 'case': (120, 150), 'shell': (50, 110), 'fuze': (130, 165)}

T = load_atlas(src, json.load(open(os.path.join(src, 'uv', 'atlas.json'), encoding='utf-8'))['size'])
A, names, oid, p, n, ao, edge, tan = (T[k] for k in ('A', 'names', 'oid', 'p', 'n', 'ao', 'edge', 'tan'))
N = len(p)
kind = np.array([A['class'][x] for x in names])[oid]
painted = kind == 'paint'
rounds = json.load(open(os.path.join(src, 'own.json')))['rounds']
print('текселей: %.0f%% атласа %d, плотность %.0f пикс/м' % (T['used'].mean() * 100, A['size'], A['density']))

fine = noise3(p, 0.012, 1) * 0.55 + noise3(p, 0.035, 2) * 0.45
mid = noise3(p, 0.09, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.5, 5) * 0.65 + noise3(p, 0.17, 6) * 0.35
shade = ((1 - 0.55 * (1 - ao) ** 1.15) * (1 - 0.45 * smooth(0.30, 0.05, ao))).astype(np.float32)
wear_mask = smooth(0.016, 0.085, edge) * smooth(0.34, 0.66, mid * 0.5 + fine * 0.5) * smooth(0.35, 0.75, ao)
chips = smooth(0.045, 0.13, edge) * smooth(0.60, 0.74, fine) * smooth(0.5, 0.8, ao)
rim = smooth(0.008, 0.065, edge) * smooth(0.3, 0.7, ao)

# ---------- выстрел: место вдоль оси считается от первого выстрела (остальные делят его участок) ----------
R0 = rounds[0]
along = (p - np.array(R0['at'])) @ np.array(R0['d'], float)
common = np.zeros((N, 3), np.float32)
common[kind == 'case'] = brass
common[kind == 'shell'] = SHELL
common[kind == 'fuze'] = FUZE
band = (kind == 'shell') & (along > 0.352) & (along < 0.3665)
common[band] = (134, 84, 52)                                     # медный ведущий поясок
common[(kind == 'shell') & (along > 0.684)] = (92, 90, 80)       # голая сталь у взрывателя
common *= (1 + (big - 0.5) * 0.10 + (mid - 0.5) * 0.12 + (fine - 0.5) * 0.10)[:, None].astype(np.float32)
crimp = (kind == 'case') * smooth(0.012, 0.0, np.abs(along - 0.335)) * 0.25
common *= (1 - crimp)[:, None].astype(np.float32)
mark = np.zeros(N, np.float32)
among = np.nonzero(kind == 'shell')[0]
STENCILS = []
d = np.array(R0['d'], float)
up = np.array((0, 1.0, 0))
side = np.cross(d, up)
for what, nn in (('сверху', up), ('сбоку', side), ('сбоку', -side)):
    c = np.array(R0['at']) + d * 0.455 + nn * 0.0474
    got = stencil(mark, p, n, among, c, nn, np.cross(nn, d) if abs(nn[1]) > 0.5 else up, 0.150, 0.040, [('105 H   TNT', 0.0085, 0.0135), ('SHELL M1', -0.0095, 0.0110)])
    assert got > 30, ('надпись не легла', what, got)
    STENCILS.append({'where': 'снаряд ' + what, 'text': '105 H TNT / SHELL M1', 'texels': got})
common += (YELLOW - common) * (mark * 0.9)[:, None]
dirt_c = smooth(0.90, 0.38, ao) * (0.25 + 0.7 * smooth(0.3, 0.75, mid)) * 0.35 * ~painted
common = common * shade[:, None]
common += (np.array((70, 62, 48), np.float32) - common) * dirt_c[:, None]
wear_c = np.clip(np.maximum(wear_mask * 0.30, rim * 0.18) * ~painted, 0, 0.5)
common += (np.minimum(common * 1.5 + 24, 210) - common) * wear_c[:, None]


def to_image(values, fill, where=None):
    img = np.empty(T['shape'] + np.shape(values)[1:], np.float32)
    img[...] = fill
    w = slice(None) if where is None else where
    img[T['iy'][w], T['ix'][w]] = values[w]
    return img


def save(name, arr, mode=None):
    path = os.path.join(work, name + '.png')
    Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), mode).save(path)
    return path


def paa(name, arr, mode=None):
    path = save(name, arr, mode)
    if MAKE_PAA:
        subprocess.run([TOOL, path, os.path.join(data, name + '.paa')], check=True, capture_output=True)


save(TAG + 'common', np.dstack([to_image(common, 0.0, ~painted), to_image(~painted * 255.0, 0.0)]), 'RGBA')
save(TAG + 'shade', np.dstack([to_image(shade * 255, 255, painted)] * 3))
save(TAG + 'stencil', np.dstack([to_image(np.zeros((N, 3), np.float32), 0.0), to_image(np.zeros(N, np.float32), 0.0)]), 'RGBA')

# ---------- стеллажи: краска кузова ----------
CAMO = nato_camo(p, painted, PAINT['w']['shares']['black'], PAINT['w']['shares']['brown'])
open_paint = painted & (ao > 0.82)
report = {'density': A['density'], 'zones': {}, 'stencils': STENCILS}

for scheme, key in (('wdl', 'w'), ('des', 'd')):
    target = np.array(PAINT['zones']['bed'][key]['median'], np.float32)
    if scheme == 'wdl':
        base = sum(np.array(PAINT['w']['classes'][k], np.float32)[None] * w[:, None] for k, w in CAMO.items()) * (target / np.array(PAINT['w']['median'], np.float32))
    else:
        base = np.tile(target, (N, 1))
    colour = (base * (1 + (big - 0.5) * 0.12 + (mid - 0.5) * 0.09 + (noise3(p, 0.006, 21) - 0.5) * 0.10)[:, None]).astype(np.float32)
    dirt_col = np.array((138, 118, 88) if scheme == 'des' else (68, 60, 45), np.float32) * (0.8 + 0.4 * fine)[:, None]
    dirt_a = np.clip(smooth(0.90, 0.38, ao) * (0.30 + 0.7 * smooth(0.3, 0.75, mid)) * 0.46
                     + np.clip(n[:, 1], 0, 1) * smooth(0.40, 0.82, big * 0.6 + mid * 0.4) * 0.18, 0, 0.75).astype(np.float32)
    worn = np.minimum(np.array(PAINT[key]['p88'], np.float32) * 1.08 + (14 if scheme == 'des' else 24), 220).astype(np.float32)
    wear_col = np.where((chips > 0.35)[:, None], np.array((52, 47, 40), np.float32), worn).astype(np.float32)
    wear_a = np.clip(np.maximum.reduce([wear_mask * 0.55, chips * 0.80, rim * 0.22]), 0, 0.85).astype(np.float32)

    def compose(c):
        c = c * shade[:, None]
        c = c + (dirt_col - c) * dirt_a[:, None]
        return c + (wear_col - c) * wear_a[:, None]
    groups = [(open_paint & (w > 0.95), painted & (w > 0.5), np.array(PAINT['w']['classes'][k], np.float32) * target / np.array(PAINT['w']['median'], np.float32))
              for k, w in CAMO.items()] if scheme == 'wdl' else []
    for step in groups * 4 + [(open_paint, painted, target)] * 4:
        m, on, want = step
        if m.sum() > 200:
            colour[on] *= (want / np.maximum(np.median(compose(colour)[m], 0), 1)).astype(np.float32)
    final = compose(colour).astype(np.float32)
    got = np.median(final[open_paint], 0)
    report['zones'][scheme] = {'rhs': target.round().tolist(), 'got': got.round().tolist(), 'diff': float(np.abs(got - target).max().round(1)),
                               'std': round(float((final[open_paint] @ LUM).std()), 1), 'texels': int(open_paint.sum())}
    save(TAG + 'base_' + scheme, to_image(colour, target, painted))
    save(TAG + 'dirt_' + scheme, np.dstack([to_image(dirt_col.astype(np.float32), 0.0, painted), to_image(dirt_a * 255, 0, painted)]), 'RGBA')
    save(TAG + 'wear_' + scheme, np.dstack([to_image(wear_col, worn, painted), to_image(wear_a * 255, 0, painted)]), 'RGBA')
    final[~painted] = common[~painted]
    paa('%s_%s_co' % (NAME, scheme), to_image(final, target))
    print(scheme, report['zones'][scheme])

tn = tan * 2 - 1
tn[tn[:, 2] < 0.45] = (0, 0, 1)
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa(NAME + '_nohq', to_image(((tn + 1) * 127.5).astype(np.float32), (127.5, 127.5, 255)))
full = np.full(N, 255, np.float32)
spec = np.array([SMDI[k][0] for k in kind], np.float32) + (fine - 0.5) * 6 + wear_mask * 30
gloss = np.array([SMDI[k][1] for k in kind], np.float32) + (mid - 0.5) * 16 + wear_mask * 22
paa(NAME + '_smdi', to_image(np.stack([full, spec, gloss], 1).astype(np.float32), (255, *SMDI['paint'])))
paa(NAME + '_as', to_image(np.stack([full, 250 * (0.18 + 0.82 * ao ** 1.6), full], 1).astype(np.float32), (255, 250, 255)))
ti = PAINT['ti']['median'][1] - (1 - ao) * 3                     # боеукладка холодная
paa(NAME + '_ti_ca', np.dstack([to_image(np.stack([full, ti, full * 0], 1).astype(np.float32), (255, PAINT['ti']['median'][1], 0)), to_image(full * 0, 0.0)]), 'RGBA')

wire = Image.new('RGBA', (A['size'],) * 2, (0, 0, 0, 0))
dr = ImageDraw.Draw(wire)
for b in json.load(open(os.path.join(src, 'uv', 'own_uv.json'), encoding='utf-8'))['bodies']:
    if b['copy'] is None:
        for t in b['uv']:
            q = [(u * A['size'], (1 - v) * A['size']) for u, v in t]
            dr.line(q + [q[0]], fill=(255, 40, 200, 200), width=1)
wire.save(os.path.join(work, TAG + 'uv.png'))
json.dump(report, open(os.path.join(work, TAG + 'report.json'), 'w'), indent=1, ensure_ascii=False)
