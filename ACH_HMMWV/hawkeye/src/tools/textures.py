# Этап 4: текстуры Hawkeye, лес и пустыня: атлас своих деталей и перекраска орудия из M119.
# Цвета — замеры краски RHS M1152 (rhs_paint.py), рисунок лесных пятен свой в объёме (один на оба атласа, поэтому пятна
# на лафете и тумбе согласованы), затенение, грязь и потёртости — по картам, запечённым со своей геометрии.
# Из текстур RHS берутся только: у орудия — мелкий рельеф краски (отклонение яркости от окрестности) и некрашеные
# участки (прицел с оптикой, хромированные штоки); развёртка M119 сохранена.
# python textures.py <папка s4> <paint.json> <PNG текстур RHS> <раб. папка> <data> [--paa]
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', '_kit', 'py'))
from paint import LUM, nato_camo, noise3, smooth, stencil
from atlas_maps import load_atlas

s4, paint_json, rhstex, work, data = [a for a in sys.argv[1:] if not a.startswith('--')][:5]
MAKE_PAA = '--paa' in sys.argv
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
NAME = 'ach_hmmwv_hk'
SCHEMES = {'wdl': 'w', 'des': 'd'}
PAINT = json.load(open(paint_json))
DIRT = {'des': (138, 118, 88), 'wdl': (68, 60, 45)}
ZONE_Z = -0.15                                               # позади задней стенки кабины — тон заднего кузова, впереди — кабины
# некрашеные участки m119_co (пиксели x0, y0, x1, y1): прицел с оптикой и хромированные штоки
M119_KEEP = {'прицел': (975, 212, 1095, 320), 'шток накатника': (1505, 228, 1645, 278), 'штоки люльки': (8, 628, 196, 702)}
FIXED = {'vinyl': (33, 32, 30), 'chrome': (150, 153, 152), 'pin': (58, 56, 50)}
SMDI = {'paint': (PAINT['smdi']['median'][1], PAINT['smdi']['median'][2]), 'vinyl': (22, 70), 'chrome': (190, 215),
        'pin': (90, 150), 'keep': (110, 165)}
OPEN_AS = 250.0                                              # открытая краска RHS на _as: кузов 255, кабина 244
CLASSES = ('paint', 'ground', 'deck', 'vinyl', 'chrome', 'pin', 'keep')
K = CLASSES.index


# ---------- карты атласа ----------
OWN = load_atlas(s4, json.load(open(os.path.join(s4, 'uv', 'atlas.json'), encoding='utf-8'))['size'])
GUN = load_atlas(os.path.join(s4, 'm119'), 1024)
A = OWN['A']
names, oid_o = OWN['names'], OWN['oid']
bone_of = np.array([x.split('|')[0] for x in names])
centre = np.array([A['center'][x] for x in names])
dims = np.array([A['dims'][x] for x in names])
NO, NG = len(OWN['p']), len(GUN['p'])
N = NO + NG
own_, gun_ = slice(0, NO), slice(NO, N)
join = lambda k: np.concatenate([OWN[k], GUN[k]])
p, n, ao, edge, tan = join('p'), join('n'), join('ao'), join('edge'), join('tan')
print('текселей: свои %.0f%% атласа %d, орудие %.0f%% атласа %dx%d'
      % (OWN['used'].mean() * 100, A['size'], GUN['used'].mean() * 100, GUN['shape'][1], GUN['shape'][0]))

# ---------- класс, зона и особые грани ----------
kind = np.full(N, K('paint'))
kind[own_] = np.array([K(A['class'][x]) for x in names])[oid_o]
donor = np.asarray(Image.open(os.path.join(rhstex, 'm119_co.png')).convert('RGB'), np.float32)
assert donor.shape[:2] == GUN['shape'], 'размер m119_co изменился'
keep_mask = np.zeros(GUN['shape'], bool)
for x0, y0, x1, y1 in M119_KEEP.values():
    keep_mask[y0:y1, x0:x1] = True
kind[gun_][keep_mask[GUN['used']]] = K('keep')
is_ = lambda *k: np.isin(kind, [K(x) for x in k])
painted = is_('paint', 'ground', 'deck')
bed = np.ones(N, bool)
bed[own_] = centre[oid_o, 2] < ZONE_Z
# верх настилов в походе смотрит к кузову: у площадки вперёд, у подножек к середине машины
deck_top = np.zeros(N, bool)
of_bone = lambda rx: np.array([b.startswith(rx) for b in bone_of])[oid_o]
deck_top[own_] = (of_bone('platform') & (OWN['n'][:, 2] > 0.9)) | (of_bone('step_plate') & (OWN['n'][:, 0] * np.sign(centre[oid_o, 0]) < -0.9))
deck_top &= kind == K('deck')
thick = np.full(N, 1.0, np.float32)
thick[own_] = dims.min(1)[oid_o]
gun_names = GUN['names']
recoil = np.zeros(N, bool)
recoil[gun_] = np.array([x.startswith('recoil|') for x in gun_names])[GUN['oid']]

# ---------- шум и маски износа ----------
roofness = np.clip((n[:, 1] - 0.15) / 0.75, 0, 1).astype(np.float32)
sideness = np.clip(1 - np.abs(n[:, 1]) * 1.6, 0, 1).astype(np.float32)
fine = noise3(p, 0.012, 1) * 0.55 + noise3(p, 0.035, 2) * 0.45
mid = noise3(p, 0.09, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.5, 5) * 0.65 + noise3(p, 0.17, 6) * 0.35
streak = noise3(p * np.array([1.0, 0.08, 1.0]), 0.022, 7) * 0.7 + noise3(p * np.array([1.0, 0.12, 1.0]), 0.07, 8) * 0.3
TURN = np.linalg.qr(np.random.default_rng(5).standard_normal((3, 3)))[0]
pw = p @ TURN + np.stack([noise3(p, 0.028, 200 + k) - 0.5 for k in range(3)], 1) * 0.045
shade = 1 - 0.55 * (1 - ao) ** 1.15
shade *= 1 - 0.45 * smooth(0.30, 0.05, ao)
shade = np.where(is_('keep'), 1.0, shade).astype(np.float32)
solid = (0.22 + 0.78 * smooth(0.008, 0.034, thick))
wear_mask = smooth(0.016, 0.085, edge) * smooth(0.34, 0.66, mid * 0.5 + fine * 0.5) * smooth(0.35, 0.75, ao) * solid
chips = smooth(0.045, 0.13, edge) * smooth(0.63, 0.76, fine) * smooth(0.5, 0.8, ao) * solid
rim = smooth(0.008, 0.065, edge) * smooth(0.3, 0.7, ao) * solid
scuff = smooth(0.73, 0.86, noise3(pw, 0.021, 9) * 0.6 + noise3(pw, 0.007, 10) * 0.4) * smooth(0.50, 0.82, big) * smooth(0.6, 0.9, ao)
boots = deck_top * smooth(0.45, 0.72, noise3(pw, 0.07, 25) * 0.55 + noise3(pw, 0.018, 26) * 0.3 + noise3(pw, 0.006, 29) * 0.15)
mud = is_('ground') * smooth(0.34, 0.68, noise3(p, 0.05, 41) * 0.6 + noise3(p, 0.015, 42) * 0.4)

# мелкий рельеф краски донора: отклонение яркости от окрестности (сами пятна и тени донора отбрасываются)
lum = donor @ LUM.astype(np.float32)
soft = np.asarray(Image.fromarray(np.clip(lum + 0.5, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32)
detail = np.zeros(N, np.float32)
detail[gun_] = np.clip((lum - soft) / (soft + 14), -0.40, 0.22)[GUN['used']]
keep_colour = np.zeros((N, 3), np.float32)
keep_colour[gun_] = donor[GUN['used']] * 0.83                 # у донора detail-карта умножает на 0,83, у нас DT нейтральная

# ---------- трафареты ----------
ink = np.zeros(N, np.float32)
STENCILS = []


def bodies(bone, size, tol=0.02):
    """тексели тел данной кости с габаритом size (x, y, z)."""
    m = (bone_of == bone) & (np.abs(dims - np.array(size)).max(1) < tol)
    assert m.any(), (bone, size)
    return np.nonzero(m[oid_o])[0]


def mark(what, among, centre_, normal, up, width, height, lines):
    got = stencil(ink, p, n, among, centre_, normal, up, width, height, lines)
    assert got > 30, ('надпись не легла', what, got)
    STENCILS.append({'where': what, 'text': ' / '.join(t for t, _, _ in lines), 'texels': got})


for s, side in ((1, 'l'), (-1, 'r')):
    mark('стакан домкрата ' + side, bodies('jack_' + side, (0.124, 0.570, 0.142)), (s * 1.082, 0.90, 2.413), (s, 0, 0), (0, 1, 0),
         0.13, 0.09, [('KEEP', 0.018, 0.024), ('CLEAR', -0.018, 0.024)])
    mark('балка сошника ' + side, bodies('spade_' + side, (0.092, 1.760, 0.178)), (s * 0.746, 1.36, -2.585), (s, 0, 0), (0, 0, -1),
         0.56, 0.08, [('DANGER  STAND CLEAR', 0.0, 0.034)])
    mark('ящик-сиденье ' + side, bodies('ach_hull', (0.348, 0.312, 0.565)), (s * 0.710, 1.03, -0.46), (-s, 0, 0), (0, 1, 0),
         0.42, 0.14, [('BII STOWAGE', 0.022, 0.038), ('105MM  M20' if s > 0 else 'CREW EQUIPMENT', -0.034, 0.024)])
mark('щека колонки (левая)', bodies('otocvez', (0.042, 0.195, 0.415)), (0.300, 1.38, -1.83), (1, 0, 0), (0, 1, 0),
     0.30, 0.09, [('HYD FLUID', 0.020, 0.028), ('MIL-PRF-46170', -0.022, 0.024)])
mark('поперечина домкратов', bodies('ach_mount', (1.900, 0.100, 0.135)), (0.40, 0.68, 2.480), (0, 0, 1), (0, 1, 0),
     0.30, 0.07, [('NO STEP', 0.0, 0.038)])
print('трафаретов', len(STENCILS), 'текселей', int((ink > 0.5).sum()))

# ---------- краска по окраскам ----------
exterior = painted
CLASS_W = PAINT['w']['classes']
SHARES = PAINT['w']['shares']
CAMO = nato_camo(p, exterior, SHARES['black'], SHARES['brown'])
print('доли пятен', {k: '%.0f%%' % (v[exterior].mean() * 100) for k, v in CAMO.items()})
primer = np.array([52, 47, 40], np.float32)
open_paint = (kind == K('paint')) & (ao > 0.82)
atlas_masks = {'own': np.arange(N) < NO, 'gun': np.arange(N) >= NO}
zone_masks = {'bed': bed, 'cab': ~bed}
report = {'zones': {}, 'stencils': STENCILS}


def to_image(T, values, fill, where=None):
    shape = T['shape'] + np.shape(values)[1:]
    img = np.empty(shape, np.float32)
    img[...] = fill
    if where is None:
        img[T['iy'], T['ix']] = values
    else:
        img[T['iy'][where], T['ix'][where]] = values[where]
    return img


def save(name, arr, mode=None):
    path = os.path.join(work, name + '.png')
    Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), mode).save(path)
    return path


def paa(name, path):
    if MAKE_PAA:
        out = os.path.join(data, name + '.paa')
        subprocess.run([TOOL, path, out], check=True, capture_output=True)
        print(name, os.path.getsize(out) // 1024, 'КБ')


ATLASES = (('own', OWN, own_, ''), ('gun', GUN, gun_, 'm119_'))
# то, что от окраски не зависит
common = np.zeros((N, 3), np.float32)
for k, c in FIXED.items():
    common[kind == K(k)] = c
common *= (1 + (big - 0.5) * 0.11 + (mid - 0.5) * 0.09 + (fine - 0.5) * 0.09)[:, None].astype(np.float32)
common[kind == K('keep')] = keep_colour[kind == K('keep')]
dirt_common = (smooth(0.90, 0.38, ao) * (0.25 + 0.7 * smooth(0.3, 0.75, mid)) * 0.35 * is_('vinyl', 'pin')).astype(np.float32)
wear_common = np.clip(np.maximum(wear_mask * 0.35, rim * 0.2) * is_('pin', 'vinyl'), 0, 0.6).astype(np.float32)
common = common * np.where(is_('keep'), 1.0, shade)[:, None].astype(np.float32)
common += (np.array((70, 62, 48), np.float32) - common) * dirt_common[:, None]
common += (np.minimum(common * 1.6 + 26, 200) - common) * wear_common[:, None]
for _, T, s_, tag in ATLASES:
    coated = painted[s_]
    save(tag + 'common', np.dstack([to_image(T, common[s_], 0.0, ~coated), to_image(T, (~coated) * 255.0, 0.0)]), 'RGBA')
ink_layer = (ink * (1 - 0.85 * np.clip(chips * 0.9, 0, 1)) * painted).astype(np.float32)

finals = {}
for scheme, key in SCHEMES.items():
    zones = PAINT['zones']
    target = {z: np.array(zones[z][key]['median'], np.float32) for z in zone_masks}
    base = np.zeros((N, 3), np.float32)
    if scheme == 'wdl':
        overall = np.array(PAINT['w']['median'], np.float32)
        for k, w in CAMO.items():
            base += np.array(CLASS_W[k], np.float32)[None] * w[:, None]
        for z, m in zone_masks.items():
            base[m] *= (target[z] / overall).astype(np.float32)
        variation = (big - 0.5) * 0.14 + (mid - 0.5) * 0.09 + (noise3(p, 0.006, 21) - 0.5) * 0.10
    else:
        for z, m in zone_masks.items():
            base[m] = target[z]
        variation = (big - 0.5) * 0.11 + (mid - 0.5) * 0.08 + (noise3(p, 0.006, 21) - 0.5) * 0.09
    colour = (base * (1 + variation)[:, None] * (1 + detail * 0.55)[:, None]).astype(np.float32)

    dirt_col = np.array(DIRT[scheme], np.float32) * (0.8 + 0.4 * fine)[:, None]
    crevice = smooth(0.90, 0.38, ao) * (0.30 + 0.7 * smooth(0.3, 0.75, mid)) * (0.44 if scheme == 'des' else 0.50)
    dust = roofness * smooth(0.40, 0.82, big * 0.6 + mid * 0.4) * (0.22 if scheme == 'des' else 0.16)
    runs = sideness * smooth(0.55, 0.82, streak) * 0.16
    grime = smooth(0.985, 0.62, ao) * (0.35 + 0.65 * smooth(0.25, 0.75, noise3(p, 0.045, 22))) * 0.20
    splat = smooth(0.70, 0.83, noise3(pw, 0.017, 23) * 0.65 + noise3(pw, 0.006, 24) * 0.35) * smooth(0.42, 0.80, big) * (0.18 if scheme == 'des' else 0.30)
    dirt_a = np.clip(crevice + dust + runs + grime + splat + mud * (0.38 if scheme == 'des' else 0.55), 0, 0.75).astype(np.float32)

    worn = np.minimum(np.array(PAINT[key]['p88'], np.float32) * 1.08 + (14 if scheme == 'des' else 24), 220).astype(np.float32)
    steel = np.array((112, 106, 94) if scheme == 'des' else (82, 80, 70), np.float32)
    boots_k = 0.55 if scheme == 'des' else 0.40
    wear_col = np.where((chips > 0.35)[:, None], primer, np.where((boots > 0.4)[:, None], steel, worn)).astype(np.float32)
    wear_a = np.clip(np.maximum.reduce([wear_mask * 0.55, chips * 0.80, rim * 0.22, scuff * 0.30, boots * boots_k,
                                        mud * chips]), 0, 0.85).astype(np.float32)

    def compose(colour_):
        c = colour_ * shade[:, None]
        c += (dirt_col - c) * dirt_a[:, None]
        c += (wear_col - c) * wear_a[:, None]
        return c

    # подгонка по медиане RHS: каждый атлас и зона отдельно; в лесу — ещё и каждое пятно
    groups = []
    for _, at in atlas_masks.items():
        for z, zm in zone_masks.items():
            if scheme == 'des':
                groups.append((open_paint & at & zm, painted & at & zm, target[z]))
            else:
                ratio = target[z] / np.array(PAINT['w']['median'], np.float32)
                for k, w in CAMO.items():
                    groups.append((open_paint & at & zm & (w > 0.95), painted & at & zm & (w > 0.5),
                                   np.array(CLASS_W[k], np.float32) * ratio))
    for _ in range(4):
        got = compose(colour)
        for measure, apply_, want in groups:
            if measure.sum() > 200:
                colour[apply_] *= (want / np.maximum(np.median(got[measure], 0), 1)).astype(np.float32)
    if scheme == 'wdl':                                       # медиана трёх пятен вместе — под медиану RHS зоны
        for _ in range(3):
            got = compose(colour)
            for _, at in atlas_masks.items():
                for z, zm in zone_masks.items():
                    m = open_paint & at & zm
                    if m.sum() > 200:
                        colour[painted & at & zm] *= (target[z] / np.maximum(np.median(got[m], 0), 1)).astype(np.float32)
    final = compose(colour)

    r = {}
    for who, at in atlas_masks.items():
        for z, zm in zone_masks.items():
            m = open_paint & at & zm
            if m.sum() > 200:
                got = np.median(final[m], 0)
                r['%s %s' % (who, z)] = {'rhs': target[z].round().tolist(), 'got': got.round().tolist(),
                                         'diff': float(np.abs(got - target[z]).max().round(1)),
                                         'std': round(float((final[m] @ LUM).std()), 1), 'texels': int(m.sum())}
    if scheme == 'wdl':
        r['classes'] = {k: {'rhs': np.round(CLASS_W[k]).tolist(),
                            'got': np.median(final[open_paint & bed & (w > 0.95)], 0).round().tolist(),
                            'share': round(float(w[painted].mean() * 100)), 'rhs_share': round(SHARES[k] * 100)}
                        for k, w in CAMO.items()}
    report['zones'][scheme] = r
    final += (np.array((17, 18, 15), np.float32) - final) * (ink_layer * 0.86)[:, None]
    finals[scheme] = final

    for who, T, s_, tag in ATLASES:
        coated = painted[s_]
        fill = np.clip(target['bed'], 0, 255)
        save(tag + 'base_' + scheme, to_image(T, colour[s_], fill, coated))
        save(tag + 'dirt_' + scheme, np.dstack([to_image(T, dirt_col[s_].astype(np.float32), DIRT[scheme], coated),
                                                to_image(T, dirt_a[s_] * 255, 0, coated)]), 'RGBA')
        save(tag + 'wear_' + scheme, np.dstack([to_image(T, wear_col[s_], worn, coated),
                                                to_image(T, wear_a[s_] * 255, 0, coated)]), 'RGBA')
        out = to_image(T, final[s_].astype(np.float32), fill, coated)
        rest = ~coated
        out[T['iy'][rest], T['ix'][rest]] = common[s_][rest]
        if who == 'gun':                                      # незанятые участки (станины, колёса) не используются
            out[keep_mask] = donor[keep_mask] * 0.83
        name = '%s_%s%s_co' % (NAME, tag, scheme)
        paa(name, save(name, out))

# ---------- общие для окрасок карты ----------
for who, T, s_, tag in ATLASES:
    coated = painted[s_]
    grey = to_image(T, (shade[s_] * 255).astype(np.float32), 255, coated)
    save(tag + 'shade', np.dstack([grey] * 3))     # в RGB: серый PNG Photoshop пересчитывает через профиль, тени светлеют
    save(tag + 'stencil', np.dstack([to_image(T, np.tile(np.array((17, 18, 15), np.float32), (len(coated), 1)), (17, 18, 15)),
                                     to_image(T, ink_layer[s_] * 220, 0, coated)]), 'RGBA')

# нормали: у своих деталей запечённые; у орудия остаётся карта донора
tn = OWN['tan'] * 2 - 1
broken = tn[:, 2] < 0.45                       # на совпадающих гранях соприкасающихся тел запекание даёт «вывернутую» нормаль
tn[broken] = (0, 0, 1)
peel = np.stack([noise3(OWN['p'], 0.0045, 31) - 0.5, noise3(OWN['p'], 0.0045, 32) - 0.5], 1).astype(np.float32)
tn[:, :2] += peel * (0.07 * painted[own_])[:, None]
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa(NAME + '_nohq', save(NAME + '_nohq', to_image(OWN, ((tn + 1) * 127.5).astype(np.float32), (127.5, 127.5, 255))))
report['flat_normals'] = float(broken.mean())

# блеск: R 1, G — сила блика, B — гладкость; краска как у RHS
spec_k = {k: SMDI['paint'] if k in ('paint', 'ground', 'deck') else SMDI[k] for k in CLASSES}
spec = np.array([spec_k[k][0] for k in CLASSES], np.float32)[kind] + (fine - 0.5) * 6
gloss = np.array([spec_k[k][1] for k in CLASSES], np.float32)[kind] + (mid - 0.5) * 16
dirt_any = np.clip(smooth(0.88, 0.38, ao) * 0.6 + roofness * smooth(0.45, 0.85, big) * 0.3 + mud * 0.8, 0, 1)
bright = wear_mask + chips * 0.5 + boots * 0.5
spec += bright * 30 - dirt_any * 12
gloss += bright * 22 - dirt_any * 36
# тепловизор: R 1, G — нагрев от двигателя, B — от движения, A — от стрельбы (ствол и казённик)
heat = PAINT['ti']['median'][1] + 2 - (1 - ao) * 3
z = p[:, 2]
fire = np.where(recoil, 70 + 165 * smooth(-1.6, 0.9, z), 0.0)     # от казённика к дульному тормозу
fire = np.where(recoil & (z < -2.0), 110.0, fire)                  # казённая часть у затвора
for who, T, s_, tag in ATLASES:
    full = np.full(len(spec[s_]), 255, np.float32)
    paa(NAME + '_' + tag + 'smdi', save(NAME + '_' + tag + 'smdi',
        to_image(T, np.stack([full, spec[s_], gloss[s_]], 1).astype(np.float32), (255, SMDI['paint'][0], SMDI['paint'][1]))))
    shadow = OPEN_AS * (0.18 + 0.82 * ao[s_] ** 1.6)
    paa(NAME + '_' + tag + 'as', save(NAME + '_' + tag + 'as',
        to_image(T, np.stack([full, shadow, full], 1).astype(np.float32), (255, OPEN_AS, 255))))
    ti = np.dstack([to_image(T, np.stack([full, heat[s_], full * 0], 1).astype(np.float32), (255, PAINT['ti']['median'][1], 0)),
                    to_image(T, fire[s_].astype(np.float32), 0.0)])
    paa(NAME + '_' + tag + 'ti_ca', save(NAME + '_' + tag + 'ti_ca', ti, 'RGBA'))
report['ti_fire'] = {'texels': int((fire > 0).sum()), 'max': int(fire.max())}

# слой развёртки для PSD
size = A['size']
U = json.load(open(os.path.join(s4, 'uv', 'own_uv.json'), encoding='utf-8'))
wire = Image.new('RGBA', (size, size), (0, 0, 0, 0))
d = ImageDraw.Draw(wire)
for b in U['bodies']:
    if b['copy'] is None:
        for t in b['uv']:
            pts = [(u * size, (1 - v) * size) for u, v in t]
            d.line(pts + [pts[0]], fill=(255, 40, 200, 200), width=1)
wire.save(os.path.join(work, 'uv.png'))
wire = Image.new('RGBA', (GUN['shape'][1], GUN['shape'][0]), (0, 0, 0, 0))
d = ImageDraw.Draw(wire)
vt = []
for line in open(os.path.join(s4, 'm119.obj'), encoding='utf-8'):
    if line.startswith('vt '):
        vt.append([float(a) for a in line.split()[1:3]])
    elif line.startswith('f '):
        t = np.array([vt[int(c.split('/')[1]) - 1] for c in line.split()[1:]])
        t = t - np.floor(t.mean(0))
        pts = [(u * wire.width, (1 - v) * wire.height) for u, v in t]
        d.line(pts + [pts[0]], fill=(40, 220, 255, 200), width=1)
wire.save(os.path.join(work, 'm119_uv.png'))
for who, T, s_, tag in ATLASES:
    np.save(os.path.join(work, tag + 'kind.npy'), to_image(T, kind[s_].astype(np.float32), -1).astype(np.int8))
    zone = (open_paint * np.where(bed, 1, 2))[s_].astype(np.float32)          # открытая краска: 1 кузов, 2 кабина
    np.save(os.path.join(work, tag + 'open.npy'), to_image(T, zone, 0).astype(np.int8))
report['density'] = A['density']
json.dump(report, open(os.path.join(work, 'report.json'), 'w'), indent=1, ensure_ascii=False)
for k in SCHEMES:
    for who, r in report['zones'][k].items():
        print(k, who, r)
