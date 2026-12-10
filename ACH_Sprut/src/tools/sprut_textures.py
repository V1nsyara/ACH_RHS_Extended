# Этап 4: текстуры своих деталей и навесной брони «Спрут-СДМ». Цвет краски — по медиане наружной краски донора
# (крыши и борта корпуса и башни RHS), зерно и пятна — с чистой площадки на sprut_turret_co, микрорельеф — с чистого
# участка sprut_hull_nohq; остальные материалы процедурные. Затенение, грязь и износ — по картам, запечённым со своей
# геометрии (blender/textures/bake.py); износ как у корпуса RHS (решение пользователя 2026-12-06), надписей нет.
# Из Broken Arrow ничего не берётся.
# python sprut_textures.py <карты> <src/models> <PNG RHS> <shadow.obj> <рабочая папка> <data> [--paa]
# В <рабочая папка> лежит sprut_turret_clean.png (turret_clean.py).
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender', 'textures'))
import classes as CL

maps, models, rhs, donor_obj, work, data = [a for a in sys.argv[1:] if not a.startswith('--')][:6]
MAKE_PAA = '--paa' in sys.argv
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
NAME = 'ach_sprut'
LUM = np.array([0.299, 0.587, 0.114], np.float32)
DONOR_SIZE = 2048


def png(path, mode='RGB'):
    return np.asarray(Image.open(path).convert(mode), np.float32)


def box_blur(a, r):
    p = np.pad(a, [(r + 1, r)] * 2 + [(0, 0)] * (a.ndim - 2), mode='reflect')
    s = p.astype(np.float64).cumsum(0).cumsum(1)
    k = 2 * r + 1
    return ((s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]) / (k * k)).astype(np.float32)


# ---------- краска донора: где лежат наружные крыши, борта и низ ----------
def donor_faces():
    v, vt, vn, obj, mtl = [], [], [], '', ''
    for line in open(donor_obj, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(a) for a in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(a) for a in line.split()[1:3]])
        elif k == 'vn':
            vn.append([float(a) for a in line.split()[1:4]])
        elif k == 'o ':
            obj = line[2:].strip()
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif k == 'f ' and obj.startswith('keep'):
            c = [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]
            yield obj.split('|')[2], mtl, np.array([v[i[0]] for i in c]), np.mean([vn[i[2]] for i in c], 0), np.array([vt[i[1]] for i in c])


polys = {(t, c): [] for t in ('sprut_hull_co', 'sprut_turret_co') for c in ('roof', 'side', 'low')}
dens = [0.0, 0.0]
for bone, mtl, P, N, uv in donor_faces():
    if mtl not in ('sprut_hull_co', 'sprut_turret_co') or np.ptp(uv, 0).max() > 0.7:
        continue
    N = N / max(np.linalg.norm(N), 1e-9)
    c = P.mean(0)
    out = N[0] * c[0] + N[2] * (c[2] + 0.2) > 0
    cls = None
    if bone == 'hull':
        if N[1] > 0.9 and c[1] > 1.45:
            cls = 'roof'
        elif abs(N[0]) > 0.9 and N[0] * c[0] > 0 and abs(c[0]) > 1.40 and 1.05 < c[1] < 1.78:
            cls = 'side'
        elif abs(N[0]) > 0.7 and N[0] * c[0] > 0 and abs(c[0]) > 1.0 and c[1] <= 1.0:
            cls = 'low'
    elif bone == 'otocvez':
        if N[1] > 0.9 and c[1] > 2.2:
            cls = 'roof'
        elif abs(N[1]) < 0.45 and out and 1.9 < c[1] < 2.45:
            cls = 'side'
    if cls:
        polys[(mtl, cls)].append(uv)
        if cls != 'low':
            U = uv * DONOR_SIZE
            for j in range(1, len(P) - 1):
                dens[0] += np.linalg.norm(np.cross(P[j] - P[0], P[j + 1] - P[0])) / 2
                e1, e2 = U[j] - U[0], U[j + 1] - U[0]
                dens[1] += abs(e1[0] * e2[1] - e1[1] * e2[0]) / 2
RHS_PPM = float(np.sqrt(dens[1] / dens[0]))


def mask_of(list_):
    m = Image.new('L', (DONOR_SIZE, DONOR_SIZE), 0)
    d = ImageDraw.Draw(m)
    for uv in list_:
        d.polygon([(u * DONOR_SIZE, (1 - v) * DONOR_SIZE) for u, v in uv], fill=255)
    return np.asarray(m.filter(ImageFilter.MinFilter(3))) > 0


texture = {'sprut_hull_co': png(os.path.join(rhs, 'sprut_hull_co.png')), 'sprut_turret_co': png(os.path.join(work, 'sprut_turret_clean.png'))}
stats = {}
for cls in ('roof', 'side', 'low'):
    px = np.concatenate([texture[t][mask_of(polys[(t, cls)])] for t in texture if polys[(t, cls)]])
    px = px[(px @ LUM) > 9]                                   # чёрное на этих гранях — дыры люков и щели
    stats[cls] = {'median': np.median(px, 0), 'p90': np.percentile(px, 90, 0), 'p25': np.percentile(px, 25, 0),
                  'std': float((px @ LUM).std()), 'n': len(px)}
    print('донор', cls, 'медиана', stats[cls]['median'].round(), 'p90', stats[cls]['p90'].round(), 'разброс %.1f' % stats[cls]['std'], 'пикселей', len(px))
print('плотность краски RHS %.0f пикс/м' % RHS_PPM)

# чистая площадка без швов: настил под башней (круг на sprut_turret_co); микрорельеф — ровный участок настила корпуса
PATCH = (slice(620, 950), slice(250, 620))
patch = texture['sprut_turret_co'][PATCH]
ratio = patch / np.maximum(box_blur(patch, 22), 4)
ratio /= np.median(ratio.reshape(-1, 3), 0)
ratio = np.clip(ratio, 0.55, 1.7)
tone = box_blur(patch, 5) / np.maximum(box_blur(patch, 45), 4) - 1          # пятна крупнее зерна, с цветом
nq_src = png(os.path.join(rhs, 'sprut_hull_nohq.png'))[1500:1800, 820:1100, :2] / 127.5 - 1
nq_src -= np.median(nq_src.reshape(-1, 2), 0)
nq_src = np.clip(nq_src, -0.35, 0.35).astype(np.float32)

# ---------- карты своих деталей ----------
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
names = A['parts']
POS = np.load(os.path.join(maps, 'pos.npy'))
SIZE = POS.shape[0]
NRM = np.load(os.path.join(maps, 'nrm.npy')).astype(np.float32)
OID = np.load(os.path.join(maps, 'oid.npy')).astype(np.int64)
up_ = lambda a: np.asarray(Image.fromarray(a.astype(np.float32), mode='F').resize((SIZE, SIZE), Image.BILINEAR), np.float32)
EDGE = up_(np.load(os.path.join(maps, 'edge.npy'))[..., 0])
AO = np.clip(up_(np.load(os.path.join(maps, 'ao.npy'))[..., 0]), 0, 1)
TAN = np.load(os.path.join(maps, 'tan.npy')).astype(np.float32)
USED = np.linalg.norm(NRM, axis=2) > 0.5
# на полях островов номера соседей усредняются и дают чужой номер: берётся номер ближайшего верного текселя
unique = np.array([n not in A['copy'] for n in names])
good = USED & (OID >= 0) & (OID < len(names))
good &= unique[np.clip(OID, 0, len(names) - 1)]
fixed = np.where(good, OID, -1)
for _ in range(24):
    if not (USED & (fixed < 0)).any():
        break
    for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
        near = np.roll(fixed, step, axis)
        take = USED & (fixed < 0) & (near >= 0)
        fixed[take] = near[take]
print('текселей с исправленным номером тела %.2f%%, без номера %d' % ((USED & ~good).sum() / USED.sum() * 100, (USED & (fixed < 0)).sum()))
USED &= fixed >= 0
iy, ix = np.nonzero(USED)
bp, bn = POS[USED], NRM[USED]
# карты лежат в осях Blender (x, -z, y) -> в координаты замеров: X влево, Y вверх, Z вперёд
p = np.stack([bp[:, 0], bp[:, 2], -bp[:, 1]], 1)
n = np.stack([bn[:, 0], bn[:, 2], -bn[:, 1]], 1)
# у разнесённых запеканием узлов положение берётся из первого прохода — на местах
ao, edge, oid = AO[USED], EDGE[USED], fixed[USED]
print('текселей занято %.0f%%' % (USED.mean() * 100))

kind = np.array([CL.ORDER.index(A['class'][x]) for x in names])[oid]
is_ = lambda *k: np.isin(kind, [CL.ORDER.index(x) for x in k])
body_of = [x.split('|')[1] for x in names]
bone_of = [x.split('|')[0] for x in names]
named = lambda rx: np.array([bool(re.match(rx, b)) for b in body_of])[oid]
boned = lambda b: np.array([x == b for x in bone_of])[oid]
painted = is_('paint')
glassy = is_('glass')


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


weights = np.abs(n).astype(np.float32) ** 4
weights /= weights.sum(1, keepdims=True)


def triplanar(src, scale=1.0):
    """участок донора (зеркально замощённый) в трёх проекциях, в масштабе краски RHS."""
    h, w = src.shape[:2]
    mirror = lambda t, m: (m - 1 - np.abs((t % (2 * m - 2)) - (m - 1))).astype(np.int64)
    out = 0
    for axis, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):
        u = mirror(p[:, a] * RHS_PPM * scale + 137 * axis, w)
        v = mirror(-p[:, b] * RHS_PPM * scale + 71 * axis, h)
        s = src[v, u]
        out = out + s * (weights[:, axis][:, None] if s.ndim == 2 else weights[:, axis])
    return out.astype(np.float32)


smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
roofness = np.clip((n[:, 1] - 0.15) / 0.75, 0, 1)
sideness = np.clip(1 - np.abs(n[:, 1]) * 1.6, 0, 1)
fine = noise3(p, 0.012, 1) * 0.55 + noise3(p, 0.035, 2) * 0.45
mid = noise3(p, 0.09, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.55, 5) * 0.65 + noise3(p, 0.19, 6) * 0.35
streak = noise3(p * np.array([1.0, 0.07, 1.0]), 0.020, 7) * 0.7 + noise3(p * np.array([1.0, 0.12, 1.0]), 0.065, 8) * 0.3
speck = noise3(p, 0.0065, 9)

grain = triplanar(ratio)                                      # цветное зерно и пятнышки RHS
blot = triplanar(tone.astype(np.float32), 0.8)


def thickness():
    """толщина тела, м: 4 x объём / площадь (у прутка — диаметр, у листа — около двух толщин)."""
    v, cur, acc = [], '', {}
    for line in open(os.path.join(models, 'uv', 'own.obj'), encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            cur = line[2:].strip()
            acc[cur] = []
        elif line.startswith('f '):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            acc[cur].extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    V = np.array(v)
    out = {}
    for name, tris in acc.items():
        t = V[np.array(tris)]
        t = t - t.reshape(-1, 3).mean(0)
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum() / 2
        volume = abs(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)
        out[name] = 4 * volume / max(area, 1e-9)
    return np.array([out[x] for x in names], np.float32)


shade = 1 - 0.60 * (1 - ao) ** 1.15
shade *= 1 - 0.40 * smooth(0.32, 0.06, ao)
shade = np.where(glassy, 1 - 0.25 * (1 - ao), shade).astype(np.float32)
# у прутков и крепежа «кромкой» оказывается почти вся поверхность — износ там слабее, иначе они белеют
solid = (0.12 + 0.88 * smooth(0.012, 0.042, thickness()))[oid]
rim = smooth(0.006, 0.060, edge) * smooth(0.30, 0.70, ao) * solid                  # светлая кромка, как нарисованные швы RHS
wear_mask = smooth(0.016, 0.085, edge) * smooth(0.36, 0.68, mid * 0.5 + fine * 0.5) * smooth(0.35, 0.75, ao) * solid
chips = smooth(0.040, 0.13, edge) * smooth(0.64, 0.77, fine) * smooth(0.5, 0.8, ao) * solid
scuff = smooth(0.74, 0.88, noise3(p, 0.021, 10) * 0.6 + speck * 0.4) * smooth(0.52, 0.85, big) * smooth(0.6, 0.9, ao)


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


def blend(base, colour, alpha):
    return base + (colour - base) * alpha[:, None]


# ---------- краска машины ----------
roof, side, low = stats['roof'], stats['side'], stats['low']
target = (roof['median'] + side['median']) / 2
paint = side['median'] + (roof['median'] - side['median']) * roofness[:, None]
# каждой детали — свой чуть другой тон, как у отдельно крашенных щитов
tint = (np.random.default_rng(141).random(len(names)).astype(np.float32) - 0.5)[oid]
huge = noise3(p, 0.32, 41) * 0.6 + noise3(p, 0.11, 42) * 0.4
color = paint * (1 + (grain - 1) * 0.72 + blot * 0.80 + ((big - 0.5) * 0.18 + (huge - 0.5) * 0.20 + (mid - 0.5) * 0.08 + (speck - 0.5) * 0.03 + tint * 0.075)[:, None])
# бурые разводы и вертикальные потёки старой грязи, как на бортах и корме RHS
brown = smooth(0.56, 0.78, noise3(p, 0.24, 43) * 0.55 + noise3(p, 0.075, 44) * 0.45)
color = color + (paint * np.array([1.12, 0.90, 0.68], np.float32) - color) * (brown * 0.38)[:, None]

# грязь: пыль в стыках и сверху, бурая грязь и ржавчина на низу решёток и экранов, потёки по бортам
mud_col = low['median'] * np.array([1.18, 1.02, 0.84], np.float32)
dust_col = roof['p90'] * np.array([1.12, 1.02, 0.86], np.float32)
dirt_col = np.array([46, 37, 24], np.float32) * (0.75 + 0.5 * fine)[:, None]
rust_col = np.array([54, 39, 25], np.float32) * (0.75 + 0.5 * speck)[:, None]
# пятна ржавчины в несколько масштабов, чтобы не выходил ровный «горох»
rags = noise3(p, 0.075, 22) * 0.45 + noise3(p, 0.027, 26) * 0.35 + noise3(p, 0.009, 27) * 0.20
armour = boned('ach_armor')
lowness = smooth(1.22, 0.66, p[:, 1]) * armour
crevice = smooth(0.90, 0.40, ao) * (0.25 + 0.75 * smooth(0.28, 0.75, mid)) * 0.50
dust = roofness * smooth(0.38, 0.82, big * 0.55 + mid * 0.45) * 0.30
mud = lowness * smooth(0.28, 0.74, mid * 0.55 + fine * 0.45) * 0.70 + lowness * smooth(0.62, 0.80, speck) * 0.22
runs = sideness * smooth(0.52, 0.76, streak) * smooth(0.30, 0.66, big) * (0.30 + 0.20 * lowness)
seen = smooth(0.16, 0.50, ao)                      # в глухих щелях и на изнанке только темнеет
rust = (smooth(0.93, 0.62, ao) * seen * smooth(0.56, 0.74, rags) * (0.22 + 0.30 * lowness)
        + lowness * smooth(0.60, 0.76, noise3(p, 0.16, 23) * 0.4 + rags * 0.6) * 0.42
        + sideness * armour * smooth(0.66, 0.84, streak) * smooth(0.55, 0.80, noise3(p, 0.23, 24)) * 0.34)
rust += smooth(0.030, 0.11, edge) * smooth(0.60, 0.78, noise3(p, 0.04, 25)) * (0.18 + 0.28 * lowness) * solid
dirt_layers = [(dust_col * np.ones((len(p), 1), np.float32), np.clip(dust, 0, 0.45)), (dirt_col, np.clip(crevice, 0, 0.6)),
               (mud_col * (0.8 + 0.4 * fine)[:, None], np.clip(mud + runs, 0, 0.75)), (rust_col, np.clip(rust, 0, 0.62))]
dcol, dalpha = np.zeros((len(p), 3), np.float32), np.zeros(len(p), np.float32)
for c_, a_ in dirt_layers:                                    # слои грязи сводятся в один (для PSD)
    total = dalpha + a_ * (1 - dalpha)
    dcol = np.where(total[:, None] > 1e-5, (dcol * (dalpha * (1 - a_))[:, None] + c_ * a_[:, None]) / np.maximum(total, 1e-5)[:, None], dcol)
    dalpha = total
dalpha = dalpha.astype(np.float32)

# износ: светлая кромка, потёртости, сколы до тёмного грунта
light = np.minimum(roof['p90'] * np.array([1.55, 1.52, 1.45], np.float32), 150).astype(np.float32)
primer = np.array([30, 25, 18], np.float32)
bare = np.array([86, 82, 70], np.float32)
wear_a = np.clip(np.maximum.reduce([rim * 0.34, wear_mask * 0.62, chips * 0.85, scuff * 0.38]), 0, 0.85).astype(np.float32)
wear_col = np.where((chips * 0.85 >= wear_a - 1e-4)[:, None] & (speck > 0.55)[:, None], primer, light * (0.85 + 0.3 * fine)[:, None])
wear_col = np.where(((wear_mask > 0.75) & (speck < 0.3))[:, None], bare, wear_col).astype(np.float32)


def compose(base_):
    c = base_ * shade[:, None]
    c = blend(c, dcol, dalpha)
    return blend(c, wear_col, wear_a)


# медиана открытой краски по готовому цвету = медиане краски донора
open_ = (ao > 0.80) & painted
for _ in range(4):
    gain = target / np.maximum(np.median(compose(color)[open_], 0), 1)
    color = color * gain
final_paint = np.clip(compose(color), 0, 255)
got = np.median(final_paint[open_], 0)
report = {'paint': {'donor_roof': roof['median'].round(1).tolist(), 'donor_side': side['median'].round(1).tolist(), 'target': target.round(1).tolist(),
                    'got': got.round(1).tolist(), 'std': round(float((final_paint[open_] @ LUM).std()), 1),
                    'donor_std': round((roof['std'] + side['std']) / 2, 1),
                    'armour_got': np.median(final_paint[open_ & armour], 0).round(1).tolist(),
                    'turret_got': np.median(final_paint[open_ & ~armour], 0).round(1).tolist()}}

# ---------- остальные материалы (не зависят от окраски) ----------
# значения под белую detail-текстуру донора: в игре они удваиваются, как и краска
FIXED = {'cable': (13, 13, 12), 'chute': (27, 27, 23), 'whip': (19, 20, 16), 'grip': (14, 14, 13), 'optic': (11, 11, 10), 'glass': (5, 10, 14)}
common = np.zeros((len(p), 3), np.float32)
for k, c in FIXED.items():
    common[is_(k)] = c
common *= (1 + (grain @ LUM - 1) * 0.35 + (mid - 0.5) * 0.12)[:, None]
common[glassy] = np.array(FIXED['glass'], np.float32) * (0.9 + 0.2 * big[glassy])[:, None]
common_s = common * shade[:, None]
common_s = blend(common_s, dirt_col, np.where(glassy, 0.10 * smooth(0.9, 0.5, ao), np.clip(crevice * 0.55 + dust * 0.35, 0, 0.4)).astype(np.float32))
metal_wear = np.where(is_('chute'), np.maximum(rim * 0.55, wear_mask * 0.6), np.where(is_('whip', 'grip', 'cable'), scuff * 0.2, rim * 0.18))
common_s = blend(common_s, np.array([82, 79, 69], np.float32) * np.ones((len(p), 1), np.float32), np.where(glassy, 0, metal_wear).astype(np.float32))

other = ~painted
fill = np.clip(target, 0, 255)
out = to_image(final_paint, fill, painted)
out[iy[other], ix[other]] = common_s[other]
paa(NAME + '_co', save(NAME + '_co', out))
# слои PSD
save('base', to_image(np.clip(color, 0, 255), fill, painted))
save('shade', to_image(shade * 255, 255, painted))
save('dirt', np.dstack([to_image(dcol, (46, 37, 24), painted), to_image(dalpha * 255, 0, painted)]), 'RGBA')
save('wear', np.dstack([to_image(wear_col, light, painted), to_image(wear_a * 255, 0, painted)]), 'RGBA')
save('common', np.dstack([to_image(common_s, 0.0, other), to_image(other * 255.0, 0.0)]), 'RGBA')

# ---------- нормали, блеск, затенение, тепловизор ----------
tn = TAN[USED] * 2 - 1
broken = tn[:, 2] < 0.45                      # на совпадающих гранях соприкасающихся тел запекание даёт «вывернутую» нормаль
tn[broken] = (0, 0, 1)
tn[glassy] = (0, 0, 1)
print('нормалей заменено ровными %.2f%%' % (broken.mean() * 100))
relief = triplanar(nq_src)
tn[:, :2] += relief * (0.8 * painted + 0.3 * is_('chute'))[:, None]
pit = np.stack([noise3(p, 0.007, 31) - 0.5, noise3(p, 0.007, 32) - 0.5], 1)
tn[:, :2] += pit * (0.07 * painted + 0.20 * np.clip(rust * 1.5, 0, 1) * painted)[:, None]
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa(NAME + '_nohq', save(NAME + '_nohq', to_image((tn + 1) * 127.5, (127.5, 127.5, 255))))

# блеск как у краски донора: R 1, G (сила блика) около 7, B (гладкость) 1
smdi_donor = png(os.path.join(rhs, 'sprut_turret_smdi.png'))[PATCH].reshape(-1, 3)
G0, B0 = float(np.median(smdi_donor[:, 1])), float(np.median(smdi_donor[:, 2]))
SMDI = {'paint': (G0, B0), 'cable': (4, 140), 'chute': (20, 210), 'whip': (9, 220), 'grip': (4, 150), 'optic': (5, 190), 'glass': (170, 235)}
spec = np.array([SMDI[k][0] for k in CL.ORDER], np.float32)[kind] + (grain @ LUM - 1) * 9 * painted
gloss = np.array([SMDI[k][1] for k in CL.ORDER], np.float32)[kind].copy()
spec += painted * (wear_a * 9 - dalpha * 5) + np.where(is_('chute'), metal_wear * 25, 0)
gloss -= painted * (dalpha * 45)
spec = np.clip(spec, 0, 255)
full = np.full(len(p), 255, np.float32)
paa(NAME + '_smdi', save(NAME + '_smdi', to_image(np.stack([full, spec, gloss], 1), (255, G0, B0))))
shadow = 255 * (0.45 + 0.55 * ao ** 1.5)                    # затенение уже нарисовано в цвете, как у донора: здесь мягче
paa(NAME + '_as', save(NAME + '_as', to_image(np.stack([full, shadow, full], 1), (255, 220, 255))))
# тепловизор, как у донора: R около 0,49, G — двигатель, B — движение, A — нагрев от стрельбы (у донора только ствол)
ti_donor = png(os.path.join(rhs, 'sprut_turret_ti_ca.png'), 'RGBA').reshape(-1, 4)
R0 = float(np.median(ti_donor[:, 0]))
warm = float(np.percentile(ti_donor[:, 3][ti_donor[:, 3] > 128], 50))
base_r = np.full(len(p), R0, np.float32)
zero = np.zeros(len(p), np.float32)
fire = np.where(boned('recoilhlaven'), warm, 0).astype(np.float32)
ti = np.dstack([to_image(np.stack([base_r, zero, zero], 1), (R0, 0, 0)), to_image(fire, 0.0)])
paa(NAME + '_ti_ca', save(NAME + '_ti_ca', ti, 'RGBA'))
report['smdi'] = {'donor_G': G0, 'donor_B': B0}
report['ti'] = {'R': R0, 'fire_A': warm, 'fire_texels': int((fire > 0).sum())}

# краска башни без нарисованных теней
Image.open(os.path.join(work, 'sprut_turret_clean.png')).convert('RGB').save(os.path.join(work, NAME + '_turret_co.png'))
paa(NAME + '_turret_co', os.path.join(work, NAME + '_turret_co.png'))

# слой развёртки для PSD
wire = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(wire)
vt, cur = [], ''
for line in open(os.path.join(models, 'uv', 'own.obj'), encoding='utf-8'):
    if line.startswith('vt '):
        vt.append([float(a) for a in line.split()[1:3]])
    elif line.startswith('o '):
        cur = line[2:].strip()
    elif line.startswith('f ') and cur not in A['copy']:
        pts = [(vt[int(c.split('/')[1]) - 1][0] * SIZE, (1 - vt[int(c.split('/')[1]) - 1][1]) * SIZE) for c in line.split()[1:]]
        d.line(pts + [pts[0]], fill=(255, 40, 200, 200), width=1)
wire.save(os.path.join(work, 'uv.png'))
report['density'] = A['density_plain']
report['rhs_density'] = RHS_PPM
report['flat_normals'] = float(broken.mean())
json.dump(report, open(os.path.join(work, 'report.json'), 'w'), indent=1)
print(json.dumps(report, ensure_ascii=False))
