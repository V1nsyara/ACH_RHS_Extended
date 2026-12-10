# Этап 4: убрать из краски башни RHS (sprut_turret_co) нарисованные тени и отпечатки снятых кормовых мортирок и правого
# ящика. Где они — показало сравнение затенения с убранными узлами и без них (blender/textures/shadow_bake.py).
# Заплатки делаются только из самой текстуры RHS: тон — с чистой части той же стенки, зерно — с чистой панели крыши,
# швы — с чистого участка того же шва; ящик у левого борта и круглый лючок — по их же чистой половине.
# python turret_clean.py <PNG RHS> <рабочая папка> [карты shadow_bake]
# Пишет sprut_turret_clean.png и слой заплаток sprut_turret_patch.png (RGBA, для PSD).
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

rhs, work = sys.argv[1:3]
maps = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(work, exist_ok=True)
SRC = np.asarray(Image.open(os.path.join(rhs, 'sprut_turret_co.png')).convert('RGB'), np.float32)
assert SRC.shape[:2] == (2048, 2048), SRC.shape
LUM = np.array([0.299, 0.587, 0.114], np.float32)
out = SRC.copy()
cover = np.zeros(SRC.shape[:2], np.float32)
Y, X = np.mgrid[0:2048, 0:2048].astype(np.float32)
smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def paste(new, alpha):
    global out, cover
    out = out + (new - out) * alpha[..., None]
    cover = np.maximum(cover, alpha)


def region(poly):
    im = Image.new('L', (2048, 2048), 0)
    ImageDraw.Draw(im).polygon(poly, fill=255)
    return np.asarray(im) > 0


def seg_dist(a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy)


# ---------- что берётся с самой текстуры ----------
wall = SRC[1440:1530, 24:80].reshape(-1, 3)
BASE = np.median(wall, 0)                                      # чистая краска кормовой стенки
patch = SRC[1480:1700, 196:262]                                # чистая панель крыши: пятна и зерно
low = ndimage.uniform_filter(patch, (41, 41, 1), mode='reflect')
grain = patch / np.maximum(low, 4)
grain /= np.median(grain.reshape(-1, 3), 0)


def tile(a, u, v):
    """зеркальное замощение участка."""
    h, w = a.shape[:2]
    m = lambda t, n: (n - 1 - np.abs((t % (2 * n - 2)) - (n - 1))).astype(np.int64)
    return a[m(v, h), m(u, w)]


def quilt(a, shape, block=28, seed=141):
    """зерно без повторов и зеркального узора: куски участка со случайным сдвигом, сшитые внахлёст (разброс сохранён)."""
    rng = np.random.default_rng(seed)
    h, w = a.shape[:2]
    win = np.outer(np.hanning(2 * block + 2)[1:-1], np.hanning(2 * block + 2)[1:-1]).astype(np.float32)
    acc = np.zeros(shape + (3,), np.float32)
    norm = np.zeros(shape, np.float32)
    for y in range(-block, shape[0], block):
        for x in range(-block, shape[1], block):
            sy, sx = rng.integers(0, h - 2 * block), rng.integers(0, w - 2 * block)
            piece = a[sy:sy + 2 * block, sx:sx + 2 * block] - 1
            y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y + 2 * block, shape[0]), min(x + 2 * block, shape[1])
            k = win[y0 - y:y1 - y, x0 - x:x1 - x]
            acc[y0:y1, x0:x1] += piece[y0 - y:y1 - y, x0 - x:x1 - x] * k[..., None]
            norm[y0:y1, x0:x1] += k * k
    return 1 + acc / np.sqrt(np.maximum(norm, 1e-6))[..., None]


iX, iY = X.astype(np.int64), Y.astype(np.int64)
grain_full = np.ones_like(SRC)
zone = (slice(1380, 1940), slice(0, 200))                      # где нужны заплатки на стенке
grain_full[zone] = np.clip(quilt(grain, (560, 200)), 0.55, 1.7)
mottle = ndimage.gaussian_filter(np.random.default_rng(141).standard_normal((2048, 2048)).astype(np.float32), 9)
mottle /= mottle.std()
# затенение у шва, как нарисовано у RHS на чистых краях той же стенки: яркость по расстоянию от шва
profile = np.median(SRC[1445:1535, 17:60] @ LUM, 0) / np.median(SRC[1445:1535, 60:80] @ LUM)
dist_axis = np.arange(17, 60) - 14.0
profile = np.clip(ndimage.uniform_filter1d(profile, 3), 0.45, 1.05)
profile[dist_axis > 24] = 1.0
edge_shade = lambda d: np.interp(d, dist_axis, profile)

top_mid = ((14, 1413), (180, 1431))                            # шов над средней гранью стенки
low_mid = ((14, 1752), (180, 1737))                            # шов между средней гранью и гранью у ящика
bottom = ((14, 1915), (168, 1893))
left = ((14, 1405), (14, 1925))
right_mid = ((177, 1428), (177, 1740))
right_box = ((180, 1742), (167, 1893))


def repaint(mask, seams, soft, tone=1.0):
    """mask — что красить; soft — мягкость открытых краёв (множитель 0..1); сам шов остаётся донорским."""
    d = np.minimum.reduce([seg_dist(*s) for s in seams])
    a = ndimage.gaussian_filter(mask.astype(np.float32) * soft, 0.8) * mask
    a *= smooth(2.5, 5.0, d)
    paste(BASE * tone * grain_full * (edge_shade(d) * (1 + 0.035 * mottle))[..., None], a)


def inner(mask, edges, feather):
    """плавный край от открытых (не шовных) границ."""
    a = mask.astype(np.float32)
    for s in edges:
        a *= smooth(0.0, feather, seg_dist(*s))
    return a


# 1) средняя грань кормовой стенки: обе пары мортирок, их нарисованные полосы и полутень между ними. Остаются крышка
#    люка с ободом, ряд крепежей под ней и прибор справа от люка
poly = [(72, 1420), (176, 1431), (176, 1738), (30, 1750), (30, 1648), (89, 1648), (89, 1626), (72, 1604)]
m = region(poly)
soft = inner(m, [((72, 1420), (72, 1604)), ((72, 1604), (89, 1626))], 13.0)
soft *= inner(m, [((30, 1648), (30, 1750)), ((30, 1648), (89, 1648)), ((89, 1626), (89, 1648))], 7.0)
soft *= smooth(43.0, 49.0, np.hypot(X - 66.0, Y - 1580.0))                                  # обод люка
soft *= 1 - ndimage.gaussian_filter(region([(125, 1570), (145, 1570), (145, 1591), (125, 1591)]).astype(np.float32), 3.0)   # прибор
repaint(m, [top_mid, low_mid, right_mid], soft)
dot = 1 - smooth(4.0, 8.0, np.hypot(X - 91.5, Y - 1652.0))                                    # конец нарисованной планки
paste(BASE * grain_full, dot)
# 2) грань у снятого ящика: отпечаток ящика, его тень и клин
m = region([(14, 1752), (180, 1737), (180, 1750), (168, 1893), (14, 1915)])
repaint(m, [low_mid, bottom, left, right_box], 1.0, tone=0.97)
# правый шов стенки у мортирок был затемнён вместе с гранью: переносим чистый кусок того же шва
clean = SRC[1537:1567, 168:187]
strip = tile(clean, iX - 168, iY - 1537)
xs = smooth(168, 171, X) * (1 - smooth(184, 186, X))
for y0, y1 in ((1432, 1533), (1630, 1737)):
    paste(strip, xs * smooth(y0 - 2, y0 + 5, Y) * (1 - smooth(y1 - 5, y1 + 3, Y)))
# 3) бок левого ящика, затенённый мортирками: нижний конец той же полосы, отражённый по вертикали
mirrored = SRC[np.clip(414 - iY, 0, 2047), iX]
for lift in (12, 24):                                          # нижний торец скошен: за ним берётся чуть выше
    mirrored = np.where((mirrored @ LUM > 0.5)[..., None], mirrored, SRC[np.clip(414 - lift - iY, 0, 2047), iX])
a = region([(497, 46), (557, 46), (557, 118), (497, 118)]).astype(np.float32) * (1 - smooth(103, 117, Y))
a *= (mirrored @ LUM > 0.5)
paste(mirrored, ndimage.gaussian_filter(a, 0.6) * (a > 0))
margin = np.ones_like(SRC)                                     # поле над швом торца — ровная краска поля под нижним швом
margin[40:80, 490:570] = np.clip(quilt(grain, (40, 80), block=10, seed=3), 0.6, 1.6)
a = region([(500, 50), (556, 50), (556, 70), (500, 70)]).astype(np.float32)
paste(np.median(SRC[346:353, 502:552].reshape(-1, 3), 0) * margin, ndimage.gaussian_filter(a, 0.7) * (a > 0))
# 4) круглый лючок под кормовым прибором: ровная краска его чистой стороны, крепежи затенённой стороны — копии
#    противоположных, повёрнутые на 180 градусов
CX, CY, R = 603.0, 328.0, 30.5
r = np.hypot(X - CX, Y - CY)
s = (X - CX) + (Y - CY)
lum = SRC @ LUM
good = (r < R - 4) & (s > 16) & (lum > 22)
disc_base = np.median(SRC[good], 0)
disc_grain = np.ones_like(SRC)
disc_grain[290:370, 560:650] = np.clip(quilt(grain, (80, 90), block=16, seed=7), 0.6, 1.6)
rim = 1 - 0.22 * smooth(R - 5.0, R - 1.0, r)
fill = disc_base * disc_grain * (rim * (1 + 0.02 * mottle))[..., None]
a = (1 - smooth(R - 1.0, R + 0.3, r)) * (1 - smooth(14.0, 22.0, s))
paste(fill, a)
rot = SRC[np.clip(np.rint(2 * CY - Y), 0, 2047).astype(np.int64), np.clip(np.rint(2 * CX - X), 0, 2047).astype(np.int64)]
for x0, y0, x1, y1 in ((593, 297, 609, 309), (572, 325, 585, 340)):                        # верхний и левый крепежи
    m = region([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    a = ndimage.gaussian_filter(m.astype(np.float32), 1.2) * (1 - smooth(R - 1.0, R + 0.3, r))
    paste(rot * 0.92, a)

res = np.clip(out + 0.5, 0, 255).astype(np.uint8)
Image.fromarray(res).save(os.path.join(work, 'sprut_turret_clean.png'))
alpha = (cover > 0.004)
layer = np.dstack([res * alpha[..., None], np.clip(cover * 255 + 0.5, 0, 255).astype(np.uint8)])
# в PSD слой кладётся поверх оригинала обычным наложением, поэтому цвет пересчитывается под альфу
full = np.where(alpha[..., None], SRC + (out - SRC) / np.maximum(cover[..., None], 1 / 255), 0)
layer[..., :3] = np.clip(full + 0.5, 0, 255)
Image.fromarray(layer.astype(np.uint8), 'RGBA').save(os.path.join(work, 'sprut_turret_patch.png'))

changed = np.abs(res.astype(np.float32) - SRC).max(2) > 2
report = {'changed_texels': int(changed.sum()), 'wall_base': BASE.round().tolist()}
if maps:
    o = np.load(os.path.join(maps, 'sh_without.npy')).astype(np.float32)
    isle = np.load(os.path.join(maps, 'sh_isle.npy')) > 0
    for rule in ('mortars', 'box'):
        d = (o - np.load(os.path.join(maps, 'sh_rule_%s.npy' % rule)).astype(np.float32) > 0.30) & isle
        report[rule] = {'shadow_texels': int(d.sum()), 'patched': round(float(changed[d].mean()), 3),
                        'median_before': np.median(SRC[d], 0).round().tolist(), 'median_after': np.median(res[d], 0).round().tolist()}
json.dump(report, open(os.path.join(work, 'turret_clean.json'), 'w'), indent=1)
print(json.dumps(report))
