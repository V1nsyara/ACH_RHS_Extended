# /// script
# dependencies = ["numpy", "scipy", "pillow", "pyamg"]
# ///
# Этап 2: окраски и звёзды. Запуск (после stage1_build.js и stage1_data.js):
#   uv run --no-project stage2_textures.py <рабочая папка>
# Всегда берёт исходники из донора (Air3.pbo), поэтому перезапускается без накопления правок.
# Пишет в addons/ACH_Su34/data:
#   body1_co.paa                     штатная: донор + 4 крыльевые звезды (body2_co донорская, не трогается)
#   body1_smdi.paa                   донор без пятен под старыми пилонами
#   body{1,2}_grey_{co,smdi,nohq}.paa тёмно-серая
#   su34_0{1,2}_grey[_damage|_destruct].rvmat
# PNG-копии результата остаются в <рабочая папка>/out (для рендеров).
import os, re, subprocess, sys
import numpy as np
import pyamg
from PIL import Image
from scipy import ndimage as nd
from scipy import sparse

from stage2_common import ADDON, DATA, HERE, SIZE, dilate_maps, load_lods, raster

A2PBO = r'D:\SteamLibrary\steamapps\common\Arma 2\AddOns\Air3.pbo'
I2P = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'

# --- цвета (sRGB в текстуре) ----------------------------------------------------------------------
GREY = np.array([80.0, 83.0, 86.0])            # тёмно-серый корпус
LIGHT = np.array([142.0, 145.0, 147.0])        # радиопрозрачный нос и законцовки килей
RED = np.array([142.0, 40.0, 44.0])
WHITE = np.array([196.0, 198.0, 198.0])
SPEC_G, SPEC_B = 26.0, 222.0                   # _smdi серой: сила блика и его резкость

# --- звёзды (координаты рендера: X влево, Y вверх, Z вперёд, м) -----------------------------------
FIN_R, FIN_LINE = 0.385, 0.033                 # как у донора: размер и кайма
FIN_STARS = [(2.107, 1.27, -5.56), (-2.107, 1.31, -5.59)]     # внешние стороны килей, где они у донора
WING_R, WING_LINE = 0.55, 0.045
WING_X, WING_Z = 5.25, -3.55                   # середина хорды между узлами подвески


# ---------------------------------------------------------------------------------------------------
def donor(work):
    src = os.path.join(work, 'donor')
    data = os.path.join(src, 'SU34', 'DATA')
    if not os.path.isdir(data):
        subprocess.run(['hemtt', 'utils', 'pbo', 'unpack', A2PBO, src], check=True, stdout=subprocess.DEVNULL)
    png = os.path.join(work, 'png')
    os.makedirs(png, exist_ok=True)
    out = {}
    for t in ('body1', 'body2'):
        for k in ('co', 'smdi', 'nohq'):
            p = os.path.join(png, f'{t}_{k}.png')
            if not os.path.isfile(p):
                subprocess.run([I2P, os.path.join(data, f'{t}_{k}.paa'), p], check=True, stdout=subprocess.DEVNULL)
            out[t, k] = np.array(Image.open(p).convert('RGB'), np.float64)
    return out


# пластины донорских пилонов под крылом: x, задний и передний конец (м); этап 8 поставил балки в другие места
OLD_PYLONS = ((3.37, -3.20, -0.82), (4.49, -3.61, -1.40), (6.01, -4.81, -2.60))
OLD_FEET = {3.37: (-1.47, -2.745), 4.49: (-2.01, -3.195), 6.01: (-3.21, -4.395)}   # корни стоек, нарисованные на крыле


def retouch(images, maps):
    """Убрать нарисованные под крылом тени донорских пилонов и корни их стоек: тон берётся из краски вокруг,
    расшивка остаётся."""
    x, y, z = (maps['pos'][..., i] for i in range(3))
    under = maps['mask'] & (maps['nrm'][..., 1] < -0.5) & (np.abs(x) > 2.6) & (np.abs(x) < 6.9)
    spot = np.zeros(under.shape, bool)
    feet = np.zeros(under.shape, bool)
    for px, f0, f1 in OLD_PYLONS:
        dx = np.abs(x) - px
        spot |= np.hypot(dx, z - np.clip(z, f0, f1)) < 0.26
        for c in OLD_FEET[px]:
            feet |= (np.abs(dx) < 0.09) & (np.abs(z - c) < 0.22)
    spot &= under
    if spot.sum() < 5000:
        raise RuntimeError('пятна под пилонами не найдены в развёртке')
    spot = nd.binary_dilation(spot, iterations=3)
    keep = nd.binary_erosion(under, iterations=2) & ~spot
    weight = nd.gaussian_filter(keep.astype(float), 22)
    mix = np.clip(nd.gaussian_filter(spot.astype(float), 3) * 1.6, 0, 1)[..., None]
    out = []
    for img in images:
        base = nd.median_filter(img, (9, 9, 1))
        fill = np.dstack([nd.gaussian_filter(base[..., i] * keep, 22) for i in range(3)]) / np.maximum(weight, 1e-6)[..., None]
        detail = (img - base) * np.where(feet, 0.0, 1.0)[..., None]
        out.append(img * (1 - mix) + (fill + detail) * mix)
    return out


def small_parts(mask, limit):
    """Связные куски mask меньше limit пикселей."""
    lab, n = nd.label(mask)
    size = np.bincount(lab.ravel(), minlength=n + 1)
    return mask & (size[lab] < limit)


def segment(co, zones):
    """Где камуфляжная краска (P), её тон по пикселю (C: 0 тёмный, 1 средний, 2 светлый), светлое (N),
    дыры (звёзды донора и белые кляксы потёртости: под серым их надо затянуть)."""
    metal, light, discs = zones['metal'], zones['light'], zones['discs']
    R, G, B = co[..., 0], co[..., 1], co[..., 2]
    # отношение R/G не меняется от тени, а у трёх тонов камуфляжа разное: ~0,80 / 0,87 / 0,93
    rg = nd.median_filter(R / (G + 1e-3), 5)
    bg = nd.median_filter(B / (G + 1e-3), 5)
    metal = zones['petals'] | (metal & (rg >= 0.945))  # у среза мотогондол голубое — ещё краска, дальше сплошь металл
    star = nd.binary_fill_holes((R > 1.5 * G) & (R > 60) & (B < 1.2 * G))
    star &= ~small_parts(star, 1500)
    star = nd.binary_dilation(star, iterations=11)

    P = (G > 14) & (rg < 0.972) & (rg > 0.70) & (bg > 0.965) & (bg < 1.25)
    P = nd.binary_closing(nd.binary_opening(P), iterations=2)
    lab, n = nd.label(P)
    level = nd.median(G, lab, np.arange(1, n + 1))
    size = np.bincount(lab.ravel(), minlength=n + 1)[1:]
    drop = np.flatnonzero((size < 1500) & (level < 60)) + 1          # крапины на тёмном металле
    P &= ~np.isin(lab, drop)
    # в почти чёрном оттенок — шум: там краской считать только сплошные места, а не крапины
    dark = nd.median_filter(G, 9) < 45
    P &= ~dark | nd.binary_dilation(nd.binary_opening(P, iterations=4), iterations=4)
    P &= ~metal                                                        # сопла: металл, а не краска
    P |= small_parts(~P, 700) & (G > 30) & ~metal                      # заклёпки и риски внутри краски
    P |= star

    # белое вне обтекателя, законцовок и люков на хребте — не отдельная деталь, а клякса на краске
    neutral = (rg >= 0.985) & (rg < 1.025) & (G > 165) & (bg > 0.975) & (bg < 1.025)
    pale = (rg >= 0.955) & (rg < 1.05) & (G > 150) & (bg > 0.95) & (bg < 1.05)
    spot = small_parts((neutral | pale) & ~light & ~metal & ~discs, 5000)
    spot = nd.binary_dilation(spot, iterations=4) & ~light & ~metal & (G > 60)
    P = (P | spot) & ~light

    rg7 = nd.median_filter(rg, 7)
    C = np.where(rg7 < 0.838, 0, np.where(rg7 < 0.905, 1, 2))
    C[(C == 0) & (G > 110)] = 1                                       # голубые панели у кабины — не тёмное пятно
    rim = nd.binary_dilation(light & (G > 60), iterations=5) & ~light & ~metal & (G > 100)   # край белого донора
    P |= rim                                                            # без этого по стыку остаётся белый кант
    hole = star | ((spot | rim) & P)
    good = P & ~hole
    for c in (0, 1, 2):                                               # мелкие островки тона — это деталь, а не пятно
        good &= ~small_parts(P & (C == c) & ~hole, 1500)
    _, (iy, ix) = nd.distance_transform_edt(~good, return_indices=True)
    C = C[iy, ix]

    N = (light | (neutral & discs)) & (G > 60) & ~metal
    P &= ~N
    return P, C, N, star, hole


def boundaries(P, C):
    e = np.zeros(P.shape, bool)
    for ax in (0, 1):
        a = [slice(None)] * 2
        b = [slice(None)] * 2
        a[ax], b[ax] = slice(1, None), slice(None, -1)
        a, b = tuple(a), tuple(b)
        d = P[a] & P[b] & (C[a] != C[b])
        e[a] |= d
        e[b] |= d
    return e


def tone_ratios(base, P, C):
    """log-яркость тонов относительно светлого — по парам точек по разные стороны границ пятен."""
    diff = {}
    for a, b in ((0, 1), (1, 2), (0, 2)):
        dist, (iy, ix) = nd.distance_transform_edt(~(P & (C == b)), return_indices=True)
        y, x = np.nonzero(P & (C == a) & (dist > 7) & (dist < 9))
        ry, rx = 2 * iy[y, x] - y, 2 * ix[y, x] - x
        ok = (ry >= 0) & (rx >= 0) & (ry < SIZE) & (rx < SIZE)
        y, x, ry, rx = y[ok], x[ok], ry[ok], rx[ok]
        ok = P[ry, rx] & (C[ry, rx] == b)
        diff[a, b] = (np.median(base[y[ok], x[ok]] - base[ry[ok], rx[ok]]), int(ok.sum()))
    # решение по трём парам с весом по числу точек
    A, v, w = [[1, -1], [0, 1], [1, 0]], [diff[0, 1][0], diff[1, 2][0], diff[0, 2][0]], [diff[0, 1][1], diff[1, 2][1], diff[0, 2][1]]
    s = np.sqrt(np.array(w, float))
    t = np.linalg.lstsq(np.array(A, float) * s[:, None], np.array(v) * s, rcond=None)[0]
    return np.array([t[0], t[1], 0.0])


def poisson(domain, gx, gy, u0, lam=1e-6):
    """u с заданными разностями соседей (gx: вправо, gy: вниз) внутри domain; уровень каждого куска — как у u0."""
    idx = -np.ones(domain.shape, np.int64)
    n = int(domain.sum())
    idx[domain] = np.arange(n)
    rows, rhs = [], []
    for ax, g in ((1, gx), (0, gy)):
        a = [slice(None)] * 2
        b = [slice(None)] * 2
        a[ax], b[ax] = slice(None, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        both = domain[a] & domain[b]
        rows.append((idx[a][both], idx[b][both]))
        rhs.append(g[both])
    i = np.concatenate([r[0] for r in rows])
    j = np.concatenate([r[1] for r in rows])
    g = np.concatenate(rhs)
    m = len(g)
    D = sparse.csr_matrix((np.r_[-np.ones(m), np.ones(m)], (np.r_[np.arange(m), np.arange(m)], np.r_[i, j])), shape=(m, n))
    A = (D.T @ D + lam * sparse.identity(n)).tocsr()
    b = D.T @ g + lam * u0[domain]
    ml = pyamg.ruge_stuben_solver(A)
    u = ml.solve(b, x0=u0[domain], tol=1e-9, accel='cg', maxiter=200)
    out = u0.copy()
    out[domain] = u
    lab, k = nd.label(domain)
    shift = nd.median(u0 - out, lab, np.arange(1, k + 1))
    out[domain] += shift[lab[domain] - 1]
    return out


def flatten(co, zones):
    """Затенение и детали краски без пятен камуфляжа: D (1 — открытая краска), H — мелкая деталь."""
    P, C, N, star, hole = segment(co, zones)
    logG = np.log(np.maximum(co[..., 1], 6.0))
    base = nd.median_filter(logG, 9)                  # медиана держит ступеньку пятна, а линии и заклёпки уходят в H
    H = logG - base
    H[hole] = 0
    # край пятна рваный, медиана его точно не повторяет: остаётся цепочка точек вдоль старой границы — сгладить
    seam = nd.binary_dilation(boundaries(P, C), iterations=4)
    H = np.where(seam, np.clip(nd.median_filter(H, 5), -0.06, 0.06), H)
    t = tone_ratios(base, P, C)
    band = nd.binary_dilation(boundaries(P, C), iterations=6) | hole
    # в тёмном пятне шум после осветления заметнее — ослабить все перепады, чтобы пятно не читалось зерном
    k = nd.gaussian_filter(np.where(C == 0, 0.55, 1.0), 4)

    def grad(ax):
        a = [slice(None)] * 2
        b = [slice(None)] * 2
        a[ax], b[ax] = slice(1, None), slice(None, -1)
        a, b = tuple(a), tuple(b)
        cut = band[a] | band[b]
        return (np.where(cut, 0.0, base[a] - base[b]) + (H[a] - H[b])) * (k[a] + k[b]) / 2

    u0 = logG - t[C]
    u0 = np.where(hole, np.nan, u0)
    _, (iy, ix) = nd.distance_transform_edt(np.isnan(u0), return_indices=True)
    u = poisson(P, grad(1), grad(0), u0[iy, ix])
    ref = np.median(u[P & (co[..., 1] > 60)])
    D = np.where(P, np.exp(u - ref), 1.0)
    print('  тона к светлому: тёмный %.2f, средний %.2f; краска %.0f %%, нейтрально-светлое %.1f %%'
          % (np.exp(t[0]), np.exp(t[1]), P.mean() * 100, N.mean() * 100))
    return {'D': D, 'H': np.clip(H * k, -0.35, 0.35), 'P': P, 'C': C, 'N': N, 'star': star, 'band': band, 'edges': boundaries(P, C)}


# ---------------------------------------------------------------------------------------------------
def star_sdf(u, v, R):
    """Расстояние со знаком до пятиконечной звезды (луч вверх по v), < 0 внутри."""
    r = R * np.sin(np.radians(18)) / np.sin(np.radians(126))
    ang = np.radians(90 + 36 * np.arange(10))
    rad = np.where(np.arange(10) % 2 == 0, R, r)
    pts = np.stack([rad * np.cos(ang), rad * np.sin(ang)], 1)
    p = np.stack([u, v], 1)
    best = np.full(len(u), np.inf)
    inside = np.zeros(len(u), bool)
    for i in range(10):
        a, b = pts[i], pts[(i + 1) % 10]
        e, w = b - a, p - a
        h = np.clip((w @ e) / (e @ e), 0, 1)
        best = np.minimum(best, np.linalg.norm(w - h[:, None] * e, axis=1))
        cross = (a[1] > v) != (b[1] > v)
        inside ^= cross & (u < a[0] + (v - a[1]) / (b[1] - a[1] + 1e-12) * e[0])
    return np.where(inside, -best, best)


def stars(maps, specs):
    """Покрытие красным и белым по текстуре. specs: (центр, нормаль, ось 'вверх', R, кайма)."""
    red = np.zeros((SIZE, SIZE))
    white = np.zeros((SIZE, SIZE))
    count = []
    pos, nrm = maps['pos'], maps['nrm']
    for center, normal, up, R, line in specs:
        c, n, up = map(np.array, (center, normal, up))
        right = np.cross(up, n)
        rel = pos - c
        near = maps['mask'] & (np.linalg.norm(rel, axis=2) < R + line + 0.05) & (nrm @ n > 0.6)
        y, x = np.nonzero(near)
        q = rel[y, x]
        d = star_sdf(q @ right, q @ up, R)
        # ширина текселя в метрах — для сглаживания края
        step = np.median(np.linalg.norm(np.diff(pos[near.any(1)][:, near.any(0)], axis=1), axis=2))
        step = min(max(step, 0.003), 0.02)
        outer = np.clip(0.5 - (d - line) / step, 0, 1)
        inner = np.clip(0.5 - d / step, 0, 1)
        white[y, x] = np.maximum(white[y, x], outer - inner)
        red[y, x] = np.maximum(red[y, x], inner)
        count.append(int((inner > 0.5).sum()))
    return red, white, count


def paint_stars(img, f, red, white):
    shade = np.clip(f['D'] * np.exp(0.5 * f['H']), 0.55, 1.12)[..., None]
    a = np.clip(red + white, 0, 1)[..., None]
    col = (red[..., None] * RED + white[..., None] * WHITE) / np.maximum(a, 1e-6)
    return img * (1 - a) + col * shade * a


# ---------------------------------------------------------------------------------------------------
def grey_co(co, f):
    D = np.clip(f['D'] ** 0.9 * np.exp(0.5 * f['H']), 0.05, 1.45)
    D = np.where(D > 1.12, 1.12 + (D - 1.12) * 0.35, D)          # приглушить самые белые потёртости
    G = co[..., 1]
    w = f['P'] * np.clip((G - 10) / 12.0, 0, 1)
    w = np.maximum(w, f['star'])[..., None]
    out = co * (1 - w) + GREY * D[..., None] * w
    light = LIGHT * np.clip(G / 192.0, 0, 1.15)[..., None]
    n = f['N'][..., None].astype(float)
    return out * (1 - n) + light * n


def grey_smdi(smdi, f):
    """Блеск донора повторяет пятна камуфляжа — на краске он строится заново: ровный, с расшивкой."""
    w = nd.binary_dilation(f['P'], iterations=3) & ~f['N']
    w = np.maximum(nd.gaussian_filter(w.astype(float), 1.0), f['P'].astype(float))
    w *= np.clip((smdi[..., 1] - 1) / 6.0, 0, 1)                  # где у донора блеска нет, его и не будет
    w = np.maximum(w, f['star'])[..., None]
    paint = np.empty_like(smdi)
    paint[..., 0] = 255
    paint[..., 1] = SPEC_G * np.clip(f['D'], 0.35, 1.1) * np.exp(f['H'])
    paint[..., 2] = SPEC_B
    return smdi * (1 - w) + paint * w


def grey_nohq(nohq, f):
    """Донор выдавил контуры пятен в карте нормалей: вдоль них оставить рельеф только на расшивке и заклёпках."""
    xy = nohq[..., :2] / 127.5 - 1
    edge = nd.binary_dilation(f['edges'], iterations=8) | f['star']
    w = nd.gaussian_filter(edge.astype(float), 2.0)
    keep = nd.gaussian_filter(np.clip((np.abs(f['H']) - 0.025) / 0.04, 0, 1), 0.7)
    keep = np.where(f['star'], 0.0, np.clip(keep * 1.5, 0, 1))
    xy = xy * (1 - w * (1 - keep))[..., None]
    z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), 0, 1))
    out = np.dstack([xy, z])
    return np.where(w[..., None] > 0.01, (out + 1) * 127.5, nohq)


def save(work, name, img):
    png = os.path.join(work, 'out', name + '.png')
    os.makedirs(os.path.dirname(png), exist_ok=True)
    Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8), 'RGB').save(png)
    paa = os.path.join(DATA, name + '.paa')
    subprocess.run([I2P, png, paa], check=True, stdout=subprocess.DEVNULL)
    if not os.path.isfile(paa):
        raise RuntimeError('ImageToPAA не записал ' + paa)


def rvmats():
    """Серые копии материалов донора: свои _smdi и _nohq; у целого — блик мягче."""
    for i in (1, 2):
        for state in ('', '_damage', '_destruct'):
            text = open(os.path.join(DATA, f'su34_0{i}{state}.rvmat'), encoding='latin-1').read()
            text = text.replace(f'body{i}_nohq.paa', f'body{i}_grey_nohq.paa').replace(f'body{i}_smdi.paa', f'body{i}_grey_smdi.paa')
            if not state:
                text, a = re.subn(r'specular\[\]\s*=\s*\{[^}]*\};', 'specular[]={0.4,0.4,0.4,1};', text)
                text, b = re.subn(r'specularPower\s*=\s*[\d.]+;', 'specularPower=60;', text)
                if a != 1 or b != 1:
                    raise RuntimeError(f'su34_0{i}.rvmat: не найден specular / specularPower')
            with open(os.path.join(DATA, f'su34_0{i}_grey{state}.rvmat'), 'w', encoding='latin-1', newline='') as f:
                f.write(text)


def check_traces(name, grey, f):
    """След камуфляжа: перепад яркости через старые границы пятен — против перепада через такие же точки в стороне."""
    def step(img, shift):
        L = nd.gaussian_filter(img[..., 1], 2)
        e = np.roll(f['edges'] & nd.binary_erosion(f['P'], iterations=8), shift, (0, 1))
        e &= nd.binary_erosion(f['P'], iterations=8) & ~f['star']
        gy, gx = np.gradient(nd.gaussian_filter(f['C'].astype(float), 2))
        y, x = np.nonzero(e)
        ny, nx = np.roll(gy, shift, (0, 1))[y, x], np.roll(gx, shift, (0, 1))[y, x]
        k = np.hypot(nx, ny) + 1e-9
        dy, dx = np.round(8 * ny / k).astype(int), np.round(8 * nx / k).astype(int)
        a = L[np.clip(y + dy, 0, SIZE - 1), np.clip(x + dx, 0, SIZE - 1)]
        b = L[np.clip(y - dy, 0, SIZE - 1), np.clip(x - dx, 0, SIZE - 1)]
        return np.median((a - b) / np.maximum((a + b) / 2, 8))
    lit = grey[..., 1] > 30
    rg = grey[..., 0][lit] / grey[..., 1][lit]
    print('  %s: перепад через старые границы пятен %+.1f %%, в стороне от них %+.1f %%; голубых пикселей (R/G<0,9) %.2f %%'
          % (name, step(grey, 0) * 100, step(grey, 60) * 100, (rg < 0.9).mean() * 100))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    work = os.path.abspath(sys.argv[1])
    os.makedirs(work, exist_ok=True)
    subprocess.run(['node', os.path.join(HERE, 'stage2_obj.js'), work], check=True, stdout=subprocess.DEVNULL)
    lods = load_lods(work)
    src = donor(work)
    up_y, fwd_z = (0, 1, 0), (0, 0, 1)
    specs = {
        'body1': {'wing': [((s * WING_X, y, WING_Z), (0, n, 0), fwd_z, WING_R, WING_LINE)
                           for s in (1, -1) for y, n in ((-0.44, 1), (-0.57, -1))]},
        'body2': {'fin': [(c, (np.sign(c[0]), 0, 0), up_y, FIN_R, FIN_LINE) for c in FIN_STARS]},
    }
    for t in ('body1', 'body2'):
        print(t)
        co = src[t, 'co']
        maps = dilate_maps(raster(lods, t + '_co'), 6)
        # участки сопел в атласе: грани позади среза мотогондол, по сторонам от хвостовой балки
        if t == 'body1':
            co, src[t, 'smdi'] = retouch((co, src[t, 'smdi']), maps)
            save(work, t + '_smdi', src[t, 'smdi'])
        x, z = maps['pos'][..., 0], maps['pos'][..., 2]
        y, on = maps['pos'][..., 1], maps['mask']
        zones = {
            'metal': on & (z < -6.6) & (np.abs(x) > 0.65) & (np.abs(x) < 1.73) & (y < -0.3),
            'petals': on & (z < -7.15) & (np.abs(x) > 0.65) & (np.abs(x) < 1.73) & (y < -0.3),
            # радиопрозрачный нос и законцовки килей — по месту на самолёте, цвет донора тут не помощник
            'light': on & (((z > 8.25) & (np.abs(x) < 1.0)) | ((np.abs(x) > 1.9) & (np.abs(x) < 2.25) & (y > 2.09) & (z < -5.2))),
            'discs': on & (np.abs(x) < 0.5) & (z > 2.0) & (z < 3.7) & (y > 0.85),
        }
        if t == 'body1':
            # белый датчик перед номером — деталь, не краска; левее и выше в атласе уже кончики стабилизаторов
            zones['metal'][1080:1175, 1972:] = True
            zones['metal'][1113:1175, 1930:] = True
        f = flatten(co, zones)
        wing = specs[t].get('wing', [])
        fin = specs[t].get('fin', [])
        if wing:
            red, white, count = stars(maps, wing)
            print('  крыльевые звёзды, красных текселей:', count)
            if min(count) < 2000:
                raise RuntimeError('звезда не легла на крыло')
            save(work, t + '_co', paint_stars(co, f, red, white))
        grey = grey_co(co, f)
        check_traces(t, grey, f)
        red, white, count = stars(maps, wing + fin)
        grey = paint_stars(grey, f, red, white)
        save(work, t + '_grey_co', grey)
        save(work, t + '_grey_smdi', grey_smdi(src[t, 'smdi'], f))
        save(work, t + '_grey_nohq', grey_nohq(src[t, 'nohq'], f))
    rvmats()
    print('готово:', os.path.normpath(DATA))


if __name__ == '__main__':
    main()
