# Этап 4: текстуры своих узлов M1129. Краска — по цвету и зерну наружной крыши и бортов корпуса RHS, стойки
# боеукладки — по серой краске салона RHS, остальные материалы процедурные; затенение, грязь и потёртости — по картам,
# запечённым со своей геометрии (blender/textures/bake.py). Из Broken Arrow ничего не берётся.
# python m1129_textures.py <карты> <src/models> <PNG RHS> <корпус res1.obj> <корпус vc.obj> <рабочая папка> <data> [--paa]
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', 'textures'))
import classes as CL

maps, models, rhs, hull_obj, vc_obj, work, data = [a for a in sys.argv[1:] if not a.startswith('--')][:7]
MAKE_PAA = '--paa' in sys.argv
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
CAMOS = {'wd': '', 'd': '_d', 'od': '_od'}          # раскраски RHS: Olive, Tan, Olive (Dirty)
DIRT = {'wd': (58, 52, 40), 'd': (108, 92, 70), 'od': (112, 94, 72)}
DIRT_COMMON = (70, 61, 46)
LUM = np.array([0.299, 0.587, 0.114])
NAME = 'ach_m1129'


def png(name, mode='RGB'):
    return np.asarray(Image.open(os.path.join(rhs, name + '.png')).convert(mode), np.float32)


def box_blur(a, r):
    """среднее по квадрату (2r+1), края отражаются."""
    p = np.pad(a, [(r + 1, r)] * 2 + [(0, 0)] * (a.ndim - 2), mode='reflect')
    s = p.cumsum(0).cumsum(1)
    k = 2 * r + 1
    return (s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]) / (k * k)


# ---------- где у RHS краска ----------
def rhs_faces(obj):
    tex = json.load(open(obj[:-4] + '.textures.json', encoding='utf-8'))
    v, vt, vn, mtl = [], [], [], ''
    for line in open(obj, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(a) for a in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(a) for a in line.split()[1:3]])
        elif k == 'vn':
            vn.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('usemtl '):
            mtl = tex.get(line[7:].strip(), '').lower()
        elif k == 'f ':
            c = [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]
            yield mtl, np.array([v[i[0]] for i in c]), np.mean([vn[i[2]] for i in c], 0), np.array([vt[i[1]] for i in c])


def mask_of(polys):
    m = Image.new('L', (4096, 4096), 0)
    d = ImageDraw.Draw(m)
    for uv in polys:
        U = np.stack([uv[:, 0] % 1, (1 - uv[:, 1]) % 1], 1) * 4096
        if np.ptp(U, 0).max() <= 2048:
            d.polygon([tuple(p) for p in U], fill=255)
    return np.asarray(m) > 0


def outer_samples():
    """наружные крыша и борта корпуса (внутренние стенки RHS лежат на той же hull_co, но в серой краске салона)."""
    polys = {(t, c): [] for t in ('hull', 'slat') for c in ('roof', 'side')}
    area3 = areauv = 0.0
    for mtl, P, N, uv in rhs_faces(hull_obj):
        t = 'hull' if 'm1126_hull_co' in mtl else 'slat' if 'm1126_slat_co' in mtl else None
        if not t:
            continue
        if N[1] > 0.9 and P[:, 1].min() > 1.80 and P[:, 1].max() < 2.25 and P[:, 2].max() < 0.6 and abs(P[:, 0]).max() < 1.30:
            cls = 'roof'
        elif abs(N[0]) > 0.8 and N[0] * P[:, 0].mean() > 0 and abs(P[:, 0]).min() > 1.17 and P[:, 1].min() > 1.25 and P[:, 1].max() < 1.83 and P[:, 2].max() < 0.2:
            cls = 'side'
        else:
            continue
        polys[(t, cls)].append(uv)
        if t == 'hull':
            U = np.stack([uv[:, 0] % 1, (1 - uv[:, 1]) % 1], 1) * 4096
            if np.ptp(U, 0).max() <= 2048:
                for j in range(1, len(P) - 1):
                    area3 += np.linalg.norm(np.cross(P[j] - P[0], P[j + 1] - P[0])) / 2
                    e1, e2 = U[j] - U[0], U[j + 1] - U[0]
                    areauv += abs(e1[0] * e2[1] - e1[1] * e2[0]) / 2
    return {k: mask_of(v) for k, v in polys.items()}, float(np.sqrt(areauv / area3))


def salon_paint():
    """серая краска салона RHS в кормовом отсеке (View Cargo), одна на все окраски."""
    polys = []
    for mtl, P, N, uv in rhs_faces(vc_obj):
        inside = abs(P[:, 0]).max() < 1.28 and P[:, 1].min() > 0.79 and P[:, 1].max() < 2.10 and -3.1 < P[:, 2].min() and P[:, 2].max() < -1.0
        wall = N[0] * P[:, 0].mean() < -0.05
        shelf = N[1] > 0.8 and P[:, 1].max() < 1.4
        if 'm1126_hull_co' in mtl and inside and (wall or shelf):
            polys.append(uv)
    m = mask_of(polys)
    px = png('rhsusf_m1126_hull_co')[m]
    light = px[(px @ LUM) > 110]                      # светлая краска; тёмное на тех же гранях — резина и швы
    return np.median(light, 0), float((light @ LUM).std()), len(light) / len(px)


masks, RHS_PPM = outer_samples()
stats = {}
for camo, suf in CAMOS.items():
    tex = {t: png('rhsusf_m1126_%s%s_co' % (t, suf)) for t in ('hull', 'slat')}
    for cls in ('roof', 'side'):
        px = np.concatenate([tex[t][masks[(t, cls)]] for t in tex])
        stats[(camo, cls)] = {'median': np.median(px, 0), 'p88': np.percentile(px, 88, 0), 'std': float((px @ LUM).std()), 'n': len(px)}
        print(camo, cls, 'медиана', stats[(camo, cls)]['median'].round(), 'разброс %.1f' % stats[(camo, cls)]['std'])
SALON, SALON_STD, share = salon_paint()
print('салон RHS: медиана', SALON.round(), 'разброс %.1f, светлых пикселей %.0f%%' % (SALON_STD, share * 100))
print('плотность краски RHS %.0f пикс/м' % RHS_PPM)

# участок без швов и деталей внутри краски крыши и бортов (один и тот же для всех раскрасок)
inside = np.asarray(Image.fromarray(((masks[('hull', 'roof')] | masks[('hull', 'side')]) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 0
base = png('rhsusf_m1126_hull_co') @ LUM
gy, gx = np.gradient(box_blur(base, 2))
busy = np.hypot(gx, gy)
for SIDE in (384, 320, 256, 192, 128, 96):
    ii = np.pad(inside.astype(np.float64).cumsum(0).cumsum(1), [(1, 0), (1, 0)])
    bb = np.pad(busy.astype(np.float64).cumsum(0).cumsum(1), [(1, 0), (1, 0)])
    win = lambda s: s[SIDE:, SIDE:] - s[:-SIDE, SIDE:] - s[SIDE:, :-SIDE] + s[:-SIDE, :-SIDE]
    full = win(ii) >= SIDE * SIDE - 0.5
    if full.any():
        score = np.where(full, win(bb), np.inf)
        py, px_ = np.unravel_index(int(np.argmin(score)), score.shape)
        break
else:
    raise SystemExit('нет чистого участка краски')
print('участок краски %d пикс в точке (%d, %d)' % (SIDE, px_, py))
crop = lambda a: a[py:py + SIDE, px_:px_ + SIDE]

# ---------- карты своих узлов ----------
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
parts = A['parts']                                   # [файл, кость|тело] по номеру
names = [n for _, n in parts]
POS = np.load(os.path.join(maps, 'pos.npy'))
SIZE = POS.shape[0]
NRM = np.load(os.path.join(maps, 'nrm.npy')).astype(np.float32)
OID = np.load(os.path.join(maps, 'oid.npy')).astype(np.int64)
up_ = lambda a: np.asarray(Image.fromarray(a.astype(np.float32), mode='F').resize((SIZE, SIZE), Image.BILINEAR), np.float32)
EDGE = up_(np.load(os.path.join(maps, 'edge.npy'))[..., 0])
AO = np.clip(up_(np.load(os.path.join(maps, 'ao.npy'))[..., 0]), 0, 1)
TAN = np.load(os.path.join(maps, 'tan.npy')).astype(np.float32)
USED = np.linalg.norm(NRM, axis=2) > 0.5
# на полях островов номера соседей усредняются и дают чужой номер: берём номер ближайшего верного текселя
unique = np.array([n not in A['copy'] for n in names])
good = USED & (OID >= 0) & (OID < len(names))
good &= unique[np.clip(OID, 0, len(names) - 1)]
fixed = np.where(good, OID, -1)
for _ in range(24):
    todo = USED & (fixed < 0)
    if not todo.any():
        break
    for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
        near = np.roll(fixed, step, axis)
        take = todo & (near >= 0) & (fixed < 0)
        fixed[take] = near[take]
print('текселей с исправленным номером тела %.2f%%, без номера %d' % ((USED & ~good).sum() / USED.sum() * 100, (USED & (fixed < 0)).sum()))
USED &= fixed >= 0
iy, ix = np.nonzero(USED)
bp, bn = POS[USED], NRM[USED]
# карты лежат в осях Blender (x, -z, y) -> в координаты замеров: X влево, Y вверх, Z вперёд
p = np.stack([bp[:, 0], bp[:, 2], -bp[:, 1]], 1)
n = np.stack([bn[:, 0], bn[:, 2], -bn[:, 1]], 1)
ao, edge, oid = AO[USED], EDGE[USED], fixed[USED]
print('текселей занято %.0f%%' % (USED.mean() * 100))

kind = np.array([CL.ORDER.index(A['class'][x]) for x in names])[oid]
is_ = lambda *k: np.isin(kind, [CL.ORDER.index(x) for x in k])
bone_of = np.array([x.split('|')[0] for x in names])
body_of = [CL.bare(x) for x in names]
named = lambda rx: np.array([bool(__import__('re').match(rx, b)) for b in body_of])[oid]
painted = is_('paint', 'tread')
mine = is_('mine_body', 'mine_band', 'mine_fuze', 'mine_fin', 'mine_charge', 'mine_primer')
glassy = is_('glass', 'screen', 'vial', 'lamp')
metal = is_('gun', 'steel', 'brass')


def noise3(q, cell, seed):
    """гладкий объёмный шум 0..1 по мировым координатам."""
    g = q / cell
    i = np.floor(g).astype(np.int64)
    f = (g - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(q), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[:, 0] + dx) * 73856093) ^ ((i[:, 1] + dy) * 19349663) ^ ((i[:, 2] + dz) * 83492791) ^ (seed * 2654435761)
                h = (h ^ (h >> 13)) * 1274126177
                val = ((h ^ (h >> 16)) & 0xffffff).astype(np.float32) / 0xffffff
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += val * w
    return out


weights = np.abs(n) ** 4
weights /= weights.sum(1, keepdims=True)


def triplanar(patch, scale=1.0):
    """участок краски (зеркально замощённый) в трёх проекциях, в масштабе RHS."""
    m = patch.shape[0]
    mirror = lambda t: (m - 1 - np.abs((t % (2 * m - 2)) - (m - 1))).astype(np.int64)
    out = 0
    for axis, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):
        u = mirror(p[:, a] * RHS_PPM * scale + 37 * axis)
        v = mirror(-p[:, b] * RHS_PPM * scale + 91 * axis)
        s = patch[v, u]
        out = out + s * (weights[:, axis][:, None] if s.ndim == 2 else weights[:, axis])
    return out


smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
roofness = np.clip((n[:, 1] - 0.15) / 0.75, 0, 1)
sideness = np.clip(1 - np.abs(n[:, 1]) * 1.6, 0, 1)
fine = noise3(p, 0.012, 1) * 0.55 + noise3(p, 0.035, 2) * 0.45
mid = noise3(p, 0.09, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.5, 5) * 0.65 + noise3(p, 0.17, 6) * 0.35
streak = noise3(p * np.array([1.0, 0.08, 1.0]), 0.022, 7) * 0.7 + noise3(p * np.array([1.0, 0.12, 1.0]), 0.07, 8) * 0.3

shade = 1 - 0.62 * (1 - ao) ** 1.15
shade *= 1 - 0.55 * smooth(0.30, 0.05, ao)          # глубина стволов и щелей
shade = np.where(glassy, 1 - 0.25 * (1 - ao), shade)
wear_mask = smooth(0.016, 0.085, edge) * smooth(0.34, 0.66, mid * 0.5 + fine * 0.5) * smooth(0.35, 0.75, ao)
chips = smooth(0.045, 0.13, edge) * smooth(0.66, 0.78, fine) * smooth(0.5, 0.8, ao)
rim = smooth(0.008, 0.065, edge) * smooth(0.3, 0.7, ao)          # ровная светлая кромка, как запечённая у RHS
scuff = smooth(0.74, 0.86, noise3(p, 0.021, 9) * 0.6 + noise3(p, 0.007, 10) * 0.4) * smooth(0.55, 0.85, big) * smooth(0.6, 0.9, ao)


def thickness():
    """толщина каждого тела, м: 4 x объём / площадь (у прутка — диаметр, у пластины — около двух толщин)."""
    out = {}
    for file in ('mortar', 'roof', 'stowage'):
        v, cur, acc = [], '', {}
        for line in open(os.path.join(models, 'uv', file + '.obj'), encoding='utf-8'):
            if line.startswith('v '):
                v.append([float(a) for a in line.split()[1:4]])
            elif line.startswith('o '):
                cur = line[2:].strip()
                acc[cur] = []
            elif line.startswith('f '):
                i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
                acc[cur].extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
        V = np.array(v)
        for name, tris in acc.items():
            t = V[np.array(tris)]
            t = t - t.reshape(-1, 3).mean(0)
            area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum() / 2
            volume = abs(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)
            out[name] = 4 * volume / max(area, 1e-9)
    return np.array([out[x] for x in names], np.float32)


# у прутков, рёбер и крепежа «кромкой» оказывается почти вся поверхность — износ там слабее, иначе они белеют
solid = (0.22 + 0.78 * smooth(0.008, 0.034, thickness()))[oid]
wear_mask *= solid
chips *= solid
rim *= solid
# настил под ногами расчёта: верх круга и насечка ступени
deck = (named(r'(deck_tread|disc$|step_deck)')) & (n[:, 1] > 0.85)
walked = deck * smooth(0.46, 0.78, noise3(p, 0.11, 12) * 0.55 + noise3(p, 0.025, 13) * 0.3 + noise3(p, 0.008, 14) * 0.15)


def to_image(values, fill, where=None):
    shape = (SIZE, SIZE) + np.shape(values)[1:]
    img = np.empty(shape, np.float32)
    img[...] = fill
    if where is None:
        img[iy, ix] = values
    else:
        img[iy[where], ix[where]] = values[where]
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


# ---------- общее для всех окрасок: стойки, металл, резина, мины, стёкла ----------
FIXED = {'gun': (49, 50, 48), 'black': (28, 28, 27), 'steel': (112, 111, 105), 'brass': (152, 118, 60), 'grenade': (58, 62, 46),
         'mine_body': (82, 85, 55), 'mine_band': (192, 158, 40), 'mine_fuze': (150, 118, 62), 'mine_fin': (78, 79, 66),
         'mine_charge': (168, 154, 122), 'mine_primer': (158, 122, 60), 'glass': (9, 15, 19), 'screen': (20, 32, 26),
         'vial': (148, 166, 62), 'lamp': (116, 62, 22)}
common = np.zeros((len(p), 3), np.float32)
for k, c in FIXED.items():
    common[is_(k)] = c
salon = is_('salon')
src = png('rhsusf_m1126_hull_co')
patch = crop(src)
lum = patch @ LUM
grain = np.clip(lum / np.maximum(box_blur(lum, 14), 1), 0.6, 1.5)
g3 = triplanar(grain)
common[salon] = SALON
variation = np.where(salon, (big - 0.5) * 0.09 + (mid - 0.5) * 0.08 + (fine - 0.5) * 0.07 + (g3 - 1) * 0.55,
                     (big - 0.5) * 0.12 + (mid - 0.5) * 0.09 + (fine - 0.5) * 0.08 + (g3 - 1) * 0.35)
common *= (1 + variation)[:, None]
common[glassy] = np.array([FIXED[CL.ORDER[k]] for k in kind[glassy]], np.float32) * (0.96 + 0.08 * mid[glassy])[:, None]


# ---------- мины: жёлтая маркировка на цилиндрической части; экран прицела ----------
def obj_verts(file, name):
    v, cur, used = [], '', set()
    for line in open(os.path.join(models, 'uv', file + '.obj'), encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            cur = line[2:].strip()
        elif line.startswith('f ') and cur == name:
            used.update(int(c.split('/')[0]) - 1 for c in line.split()[1:])
    return np.array([v[i] for i in sorted(used)])


FONT = 'C:/Windows/Fonts/arialbd.ttf'


def text_mask(lines, width, height, ppm=2600, bottom=0.0):
    """надпись в прямоугольнике width x height метров: [(строка, центр по высоте, высота букв)] -> маска."""
    img = Image.new('L', (round(width * ppm), round(height * ppm)), 0)
    d = ImageDraw.Draw(img)
    for text, y, h in lines:
        y -= bottom
        f = ImageFont.truetype(FONT, round(h * ppm * 1.35))
        w = d.textlength(text, font=f)
        d.text(((img.width - w) / 2, (height - y) * ppm), text, font=f, fill=255, anchor='lm')
    return np.asarray(img.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255


def sample(mask, u, v):
    """u, v — доли 0..1 слева направо и снизу вверх."""
    inside_ = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    out = np.zeros(len(u), np.float32)
    out[inside_] = mask[((1 - v[inside_]) * (mask.shape[0] - 1)).astype(int), (u[inside_] * (mask.shape[1] - 1)).astype(int)]
    return out


body_i = names.index('stow|round_cl00_body')
axis_xz = obj_verts('stowage', names[body_i])
tail_y = obj_verts('stowage', 'stow|round_cl00_primer')[:, 1].min()
cx, cz = (axis_xz[:, 0].max() + axis_xz[:, 0].min()) / 2, (axis_xz[:, 2].max() + axis_xz[:, 2].min()) / 2
on = oid == body_i
theta = np.arctan2(p[on, 0] - cx, p[on, 2] - cz)                # 0 — вперёд, к середине отсека; растёт слева направо
radius = 0.060
Y0, Y1 = 0.232, 0.450
mask = text_mask([('120MM HE', 0.394, 0.0128), ('M933', 0.373, 0.0128), ('MA-26C014', 0.353, 0.0075)], 0.096, Y1 - Y0, 3200, Y0)
ink = sample(mask, theta * radius / 0.096 + 0.5, (p[on, 1] - tail_y - Y0) / (Y1 - Y0))
colour = common[on]
colour += (np.array(FIXED['mine_band'], np.float32) - colour) * (ink * 0.92)[:, None]
common[on] = colour
print('маркировка мины: текселей', int((ink > 0.5).sum()))

P = json.load(open(os.path.join(models, 'mortar', 'pivots.json'), encoding='utf-8'))
el = np.radians(P['rest']['elevation'])
D = np.array([0.0, np.sin(el), -np.cos(el)])                    # вдоль ствола
N_ = np.array([0.0, np.cos(el), np.sin(el)])                    # поперёк вверх-вперёд: лицо экрана
TR = np.array(P['trunnion'])
rel = p - TR
su, ss = rel[:, 0], rel @ D
scr = is_('screen') & (n @ N_ > 0.9)
U0, U1, S0, S1 = -0.0815, 0.0075, 0.1905, 0.2575
mask = text_mask([('AZ 3200   EL 1138', 0.052, 0.0068), ('CHG 2   HE  PD', 0.036, 0.0062), ('GUN LAID  [ RDY ]', 0.019, 0.0062)], U1 - U0, S1 - S0, 4000)
u, v = (su[scr] - U0) / (U1 - U0), (ss[scr] - S0) / (S1 - S0)
ink = sample(mask, u, v)
frame = ((np.abs(u - 0.5) > 0.455) | (np.abs(v - 0.5) > 0.44)).astype(np.float32) * 0.35
rule = (np.abs(v - 0.90) < 0.012).astype(np.float32) * 0.6
colour = common[scr]
colour += (np.array((104, 150, 106), np.float32) - colour) * np.clip(ink + rule, 0, 1)[:, None] * 0.85
colour *= (1 - frame)[:, None]
common[scr] = colour
print('экран прицела: текселей', int(scr.sum()))

low = smooth(1.06, 0.80, p[:, 1])
c_dirt_col = np.array(DIRT_COMMON, np.float32) * (0.8 + 0.4 * fine)[:, None]
c_dirt = smooth(0.86, 0.35, ao) * (0.2 + 0.7 * smooth(0.3, 0.75, mid)) * 0.50 + low * smooth(0.35, 0.75, mid) * 0.30 * salon \
    + roofness * smooth(0.55, 0.85, big) * 0.14
c_dirt *= np.where(mine, 0.45, 1.0) * np.where(glassy, 0.25, 1.0) * np.where(is_('gun', 'black'), 0.55, 1.0)
c_dirt = np.clip(c_dirt, 0, 0.68)
primer = np.array([54, 48, 41], np.float32)
# что открывается под потёртостью: у краски — грунт на сколах и светлая кромка, у металла — голая сталь
bare_ = np.where(is_('gun')[:, None], np.array([112, 110, 103], np.float32),
                 np.where(salon[:, None], np.minimum(common * 1.16 + 6, 200), np.minimum(common * 1.5 + 24, 232)))
c_wear_col = np.where((salon | mine)[:, None] & (chips > 0.35)[:, None], primer, bare_)
k_mask = np.select([salon, mine, is_('gun'), is_('steel', 'brass')], [0.35, 0.30, 0.60, 0.45], 0.30)
k_chip = np.select([salon, mine, is_('gun'), is_('steel', 'brass')], [0.70, 0.35, 0.60, 0.45], 0.30)
k_rim = np.select([salon, mine, is_('gun'), is_('steel', 'brass')], [0.22, 0.10, 0.40, 0.35], 0.16)
c_wear = np.clip(np.maximum.reduce([wear_mask * k_mask, chips * k_chip, rim * k_rim, scuff * 0.3]), 0, 0.85)
c_wear[glassy] = 0
common_shaded = common * shade[:, None]
common_shaded += (c_dirt_col - common_shaded) * c_dirt[:, None]
common_shaded += (c_wear_col - common_shaded) * c_wear[:, None]
open_salon = salon & (ao > 0.82)
for _ in range(3):                                              # медиана открытой серой краски = медиане салона RHS
    gain = SALON / np.maximum(np.median(common_shaded[open_salon], 0), 1)
    common_shaded[salon] *= gain
got = np.median(common_shaded[open_salon], 0)
light = common_shaded[open_salon] @ LUM
salon_got = float(light[light > 110].std())
print('серая: темнее 110 — %.1f%% открытых текселей (у RHS %.0f%% тёмных)' % ((light <= 110).mean() * 100, (1 - share) * 100))
report = {'salon': {'target': SALON.round().tolist(), 'got': got.round().tolist(),
                    'std': round(salon_got, 1), 'rhs_std': round(SALON_STD, 1)}}
is_common = ~painted
layer = np.dstack([to_image(common_shaded, 0.0, is_common), to_image(is_common * 255.0, 0.0)])
save('common', layer, 'RGBA')

# ---------- краска машины ----------
for camo, suf in CAMOS.items():
    src = png('rhsusf_m1126_hull%s_co' % suf)
    patch = crop(src)
    lum = patch @ LUM
    grain = np.clip(lum / np.maximum(box_blur(lum, 14), 1), 0.6, 1.5)
    tint = box_blur(patch, 14)
    tint -= tint.reshape(-1, 3).mean(0)
    roof, side = stats[(camo, 'roof')], stats[(camo, 'side')]
    paint = side['median'] + (roof['median'] - side['median']) * roofness[:, None]
    wanted = (roof['std'] + side['std']) / 2
    # крупные пятна держатся слабыми: разброс яркости RHS дают швы и детали панелей, пятнами его не добирать
    amp = np.clip(wanted / roof['median'].mean(), 0.08, 0.15)
    variation = (triplanar(grain) - 1) * 1.25 + (big - 0.5) * amp * 0.9 + (mid - 0.5) * amp * 0.65 + (noise3(p, 0.006, 21) - 0.5) * amp * 0.45
    hue = triplanar(tint) * 0.75

    dirt_col = np.array(DIRT[camo], np.float32) * (0.8 + 0.4 * fine)[:, None]
    heavy = 1.0 if camo != 'od' else 1.55
    crevice = smooth(0.86, 0.35, ao) * (0.25 + 0.75 * smooth(0.3, 0.75, mid)) * 0.55
    dust = roofness * smooth(0.45, 0.85, big * 0.6 + mid * 0.4) * (0.16 if camo != 'od' else 0.42)
    runs = sideness * smooth(0.52, 0.80, streak) * (0.24 if camo != 'od' else 0.36) * smooth(1.9, 2.15, p[:, 1])      # потёки — только снаружи
    soles = walked * 0.42
    # налёт у стыков, рёбер и крепежа: по запечённому затенению, а не шумом
    grime = smooth(0.985, 0.62, ao) * (0.35 + 0.65 * smooth(0.25, 0.75, noise3(p, 0.045, 22))) * (0.30 if camo == 'd' else 0.24)
    dirt_a = np.clip((crevice + dust + runs + grime) * heavy + soles, 0, 0.78)

    worn = np.minimum(roof['p88'] * 1.06 + 8, 235).astype(np.float32)
    steel = np.array([108, 104, 94], np.float32)
    foot = walked * smooth(0.62, 0.80, noise3(p, 0.018, 15))
    tread_top = is_('tread') & (n[:, 1] > 0.8)
    nose = tread_top * smooth(0.25, 0.7, mid)
    wear_col = np.where((chips > 0.35)[:, None], primer, np.where((tread_top | (foot > 0.3))[:, None], steel, worn))
    wear_a = np.clip(np.maximum.reduce([wear_mask * 0.72, chips * 0.9, rim * 0.30, scuff * 0.42, foot * 0.55, nose * 0.62]), 0, 0.9)

    def compose(base_):
        c = base_ * shade[:, None]
        c = c + (dirt_col - c) * dirt_a[:, None]
        return c + (wear_col - c) * wear_a[:, None]

    # медиана открытой краски подгоняется под медиану краски RHS
    open_ = (ao > 0.82) & is_('paint')
    target = (roof['median'] + side['median']) / 2
    color = paint * (1 + variation)[:, None] + hue
    for _ in range(3):
        gain = target / np.maximum(np.median(compose(color)[open_], 0), 1)
        color = color * gain
    final = compose(color)
    got = np.median(final[open_], 0)
    report[camo] = {'rhs_roof': roof['median'].round().tolist(), 'rhs_side': side['median'].round().tolist(), 'target': target.round().tolist(),
                    'got': got.round().tolist(), 'std': round(float((final[open_] @ LUM).std()), 1), 'rhs_std': round(wanted, 1)}
    fill = np.clip(target, 0, 255)
    save('base_' + camo, to_image(color, fill, painted))
    save('dirt_' + camo, np.dstack([to_image(dirt_col, DIRT[camo], painted), to_image(dirt_a * 255, 0, painted)]), 'RGBA')
    save('wear_' + camo, np.dstack([to_image(wear_col, worn, painted), to_image(wear_a * 255, 0, painted)]), 'RGBA')
    out = to_image(final, fill, painted)
    out[iy[is_common], ix[is_common]] = common_shaded[is_common]
    name = '%s_%s_co' % (NAME, camo)
    paa(name, save(name, out))
save('shade', to_image(shade * 255, 255, painted))

# ---------- нормали, блеск, затенение, тепловизор ----------
nq = crop(png('rhsusf_m1126_hull_nohq'))[..., :2] / 127.5 - 1
nq -= nq.reshape(-1, 2).mean(0)
grain_n = triplanar(nq.astype(np.float32))
tn = TAN[USED] * 2 - 1
broken = tn[:, 2] < 0.45                      # на совпадающих гранях соприкасающихся тел запекание даёт «вывернутую» нормаль
tn[broken] = (0, 0, 1)
tn[glassy] = (0, 0, 1)
print('нормалей заменено ровными %.2f%%' % (broken.mean() * 100))
tn[:, :2] += grain_n * (0.7 * (painted | salon) + 0.25 * (mine | is_('gun', 'grenade')))[:, None]
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa(NAME + '_nohq', save(NAME + '_nohq', to_image((tn + 1) * 127.5, (127.5, 127.5, 255))))

# блеск: R 1, G — сила блика, B — гладкость
SMDI = {'paint': (52, 78), 'tread': (70, 90), 'salon': (50, 82), 'gun': (88, 104), 'black': (22, 55), 'steel': (122, 125),
        'brass': (150, 128), 'grenade': (40, 72), 'mine_body': (62, 96), 'mine_band': (62, 96), 'mine_fuze': (140, 122),
        'mine_fin': (66, 90), 'mine_charge': (20, 45), 'mine_primer': (140, 120), 'glass': (200, 200), 'screen': (120, 160),
        'vial': (180, 180), 'lamp': (150, 150)}
spec = np.array([SMDI[k][0] for k in CL.ORDER], np.float32)[kind] + (fine - 0.5) * 22
gloss = np.array([SMDI[k][1] for k in CL.ORDER], np.float32)[kind] + (mid - 0.5) * 10
dirt_any = np.clip(smooth(0.86, 0.35, ao) * 0.6 + roofness * smooth(0.45, 0.85, big) * 0.3 + walked * 0.5, 0, 1)
bright = np.where(painted, wear_mask + walked, c_wear)
spec += bright * 45 - dirt_any * 22 * ~glassy
gloss += bright * 14 - dirt_any * 9 * ~glassy
full = np.full(len(p), 255, np.float32)
paa(NAME + '_smdi', save(NAME + '_smdi', to_image(np.stack([full, spec, gloss], 1), (255, 52, 78))))
shadow = 255 * (0.14 + 0.86 * ao ** 1.8)
paa(NAME + '_as', save(NAME + '_as', to_image(np.stack([full, shadow, full], 1), (255, 200, 255))))
# тепловизор, как у RHS: R 1, G — нагрев от двигателя, B — от движения, A — от стрельбы (у CROWS RHS только на пулемёте)
heat = 14 - (1 - ao) * 7
along = rel @ D                                  # от цапф к дульному срезу
hot = named(r'(barrel_|muzzle_bell|collar_groove|band_ear)')
fire = np.where(hot, 80 + 155 * smooth(0.15, 1.20, along), 0)
fire = np.where(named(r'breech'), 45, fire)
fire = np.where(named(r'(cradle_sleeve|sleeve_(band|flange))'), 35, fire)
ti = np.dstack([to_image(np.stack([full, heat, full * 0], 1), (255, 14, 0)), to_image(fire, 0.0)])
paa(NAME + '_ti_ca', save(NAME + '_ti_ca', ti, 'RGBA'))
report['ti_fire'] = {'texels': int((fire > 0).sum()), 'max': int(fire.max())}

# слой развёртки для PSD
wire = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(wire)
for file in ('mortar', 'roof', 'stowage'):
    vt, cur = [], ''
    for line in open(os.path.join(models, 'uv', file + '.obj'), encoding='utf-8'):
        if line.startswith('vt '):
            vt.append([float(a) for a in line.split()[1:3]])
        elif line.startswith('o '):
            cur = line[2:].strip()
        elif line.startswith('f ') and cur not in A['copy']:
            pts = [(vt[int(c.split('/')[1]) - 1][0] * SIZE, (1 - vt[int(c.split('/')[1]) - 1][1]) * SIZE) for c in line.split()[1:]]
            d.line(pts + [pts[0]], fill=(255, 40, 200, 200), width=1)
wire.save(os.path.join(work, 'uv.png'))
report['density'] = A['density']
report['rhs_density'] = RHS_PPM
report['flat_normals'] = float(broken.mean())
json.dump(report, open(os.path.join(work, 'report.json'), 'w'), indent=1)
print(json.dumps(report, ensure_ascii=False))
