# Общее для этапов текстур своих деталей на корпусе RHS: грани OBJ с текстурами, маска по UV, три пятна лесной
# краски донора, объёмный шум по мировым координатам и надписи трафаретов. Чистые функции, без путей и файлов машин.
# Используют: ACH_HMMWV/avenger/src/tools/{rhs_paint,textures}.py и ACH_HMMWV/hawkeye/src/tools/.
import json, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LUM = np.array([0.299, 0.587, 0.114])
FONT = 'C:/Windows/Fonts/arialbd.ttf'

smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


# ---------- донор: грани OBJ (lav_tex_obj.js) и краска на его текстурах ----------
def obj_faces(obj):
    """-> (имя текстуры без пути и .paa строчными, вершины, средняя нормаль, UV) по граням OBJ."""
    tex = json.load(open(obj[:-4] + '.textures.json', encoding='utf-8'))
    v, vt, vn, cur = [], [], [], ''
    for line in open(obj, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(a) for a in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(a) for a in line.split()[1:3]])
        elif k == 'vn':
            vn.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('usemtl '):
            cur = tex.get(line[7:].strip(), '').split(chr(92))[-1].lower().replace('.paa', '')
        elif k == 'f ':
            c = [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]
            yield cur, np.array([v[i[0]] for i in c]), np.mean([vn[i[2]] for i in c], 0), np.array([vt[i[1]] for i in c])


def uv_mask(polys, size):
    """маска size x size по многоугольникам UV (v снизу вверх), без кромки в 1 тексель."""
    m = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(m)
    for uv in polys:
        U = np.stack([uv[:, 0] % 1, (1 - uv[:, 1]) % 1], 1) * size
        if np.ptp(U, 0).max() <= size / 2:
            d.polygon([tuple(p) for p in U], fill=255)
    return np.asarray(m.filter(ImageFilter.MinFilter(3))) > 0


def nato_classes(px):
    """три пятна NATO: k-средних по пикселям сглаженной краски в осях «яркость, красный-зелёный, зелёный-синий»
    -> ({'black' | 'brown' | 'green': медиана}, {то же: доля})."""
    feat = np.stack([(px @ LUM) * 0.5, (px[:, 0] - px[:, 1]) * 2.5, (px[:, 1] - px[:, 2]) * 1.5], 1)
    centres = np.array([[18.0, 0.0, 0.0], [25.0, 8.0, 8.0], [27.0, -10.0, 10.0]])      # чёрный, коричневый, зелёный
    for _ in range(60):
        label = ((feat[:, None] - centres[None]) ** 2).sum(2).argmin(1)
        centres = np.array([feat[label == i].mean(0) if (label == i).any() else centres[i] for i in range(3)])
    names = ('black', 'brown', 'green')
    return ({n: np.median(px[label == i], 0).tolist() for i, n in enumerate(names)},
            {n: float((label == i).mean()) for i, n in enumerate(names)})


# ---------- шум ----------
POOL = ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2))


def noise3(q, cell, seed):
    """гладкий объёмный шум 0..1 по мировым координатам; большие массивы считаются кусками в несколько потоков."""
    if len(q) <= 200000:
        return noise_block(q, cell, seed)
    return np.concatenate(list(POOL.map(lambda a: noise_block(q[a:a + 200000], cell, seed), range(0, len(q), 200000))))


def noise_block(q, cell, seed):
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


def warp(q, cell, amp, seed):
    return q + np.stack([noise3(q, cell, seed + k) - 0.5 for k in range(3)], 1) * amp


def fbm(q, cell, seed):
    return noise3(q, cell, seed) * 0.78 + noise3(q, cell * 0.47, seed + 17) * 0.22


def nato_camo(p, exterior, black_share, brown_share):
    """свой рисунок трёх пятен в объёме: веса 0..1 по точкам p; доли заданы по точкам exterior."""
    share_above = lambda field, share: float(np.quantile(field[exterior], 1 - share))
    edge = lambda field, thr, w=0.012: smooth(thr - w, thr + w, field).astype(np.float32)
    black = fbm(warp(p, 0.34, 0.24, 101), 0.54, 131)
    brown = fbm(warp(p, 0.31, 0.22, 151), 0.50, 171)
    k = edge(black, share_above(black, black_share))
    b = edge(brown, share_above(brown, brown_share / (1 - black_share))) * (1 - k)
    return {'green': np.clip(1 - k - b, 0, 1), 'brown': b, 'black': k}


# ---------- трафареты ----------
def text_mask(lines, width, height, ppm=2400):
    """[(строка, центр по высоте от середины, высота букв)] в прямоугольнике width x height метров -> маска."""
    img = Image.new('L', (round(width * ppm), round(height * ppm)), 0)
    d = ImageDraw.Draw(img)
    for text, y, h in lines:
        f = ImageFont.truetype(FONT, round(h * ppm * 1.35))
        w = d.textlength(text, font=f)
        d.text(((img.width - w) / 2, img.height / 2 - y * ppm), text, font=f, fill=255, anchor='lm')
        assert w <= img.width, ('надпись шире места', text, w / ppm)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255


def sample(mask, u, v):
    ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    out = np.zeros(len(u), np.float32)
    out[ok] = mask[((1 - v[ok]) * (mask.shape[0] - 1)).astype(int), (u[ok] * (mask.shape[1] - 1)).astype(int)]
    return out


def stencil(ink, p, n, among, centre, normal, up, width, height, lines):
    """добавить в ink надпись на гранях точек among (индексы): центр, куда смотрит грань, где верх.
    -> сколько текселей легло."""
    nn, upv = np.array(normal, float), np.array(up, float)
    nn /= np.linalg.norm(nn)
    upv = upv - nn * (upv @ nn)
    upv /= np.linalg.norm(upv)
    right = np.cross(-nn, upv)
    rel = p[among] - np.array(centre, float)
    u = (rel @ right) / width + 0.5
    v = (rel @ upv) / height + 0.5
    keep = (n[among] @ nn > 0.9) & (np.abs(rel @ nn) < 0.020)
    got = sample(text_mask(lines, width, height), u, v) * keep
    ink[among] = np.maximum(ink[among], got)
    return int((got > 0.5).sum())
