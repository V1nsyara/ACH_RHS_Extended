# Этап 13 (2026-12-26): затирает на островах лобового листа запечённые тени болтов и проушин. Лист расширен (stage12),
# крепёж переехал, и старые пятна оказались бы посреди него. Пятна берутся по карте AS (канал G), затираются в _co и _as.
# Вход: faces.json — грани res 1 модели ДО разрезания листа ({points, faces:[{v,uv,tex}]}), PNG-копии _co и _as.
# python stage13_plate_ao.py <faces.json> <co.png> <as.png> <папка выхода>
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

faces_path, co_path, as_path, out = sys.argv[1:]
data = json.load(open(faces_path, encoding='utf-8'))
co = np.array(Image.open(co_path).convert('RGB'), np.float32)
amb = np.array(Image.open(as_path).convert('RGB'))
size = co.shape[0]

# острова верха листа: грани листа, лежащие в верхней плоскости y = 2,549 + 0,303·z
island = Image.new('1', (size, size))
draw = ImageDraw.Draw(island)
for f in data['faces']:
    if f['tex'] != 'ach_sprut_co':
        continue
    p = [data['points'][i] for i in f['v']]
    if not all(1.40 < q[1] < 1.85 and -3.57 < q[2] < -2.49 and abs(q[0]) <= 1.51 and q[1] > 2.549 + 0.30303 * q[2] - 0.004 for q in p):
        continue
    if max(abs(p[0][0] - q[0]) + abs(p[0][2] - q[2]) for q in p) <= 0.12:
        continue                                                     # мелочь (головки болтов), не лист
    draw.polygon([(u * size, v * size) for u, v in f['uv']], fill=1, outline=1)
island = np.array(island)
labels, count = ndimage.label(island)
if count != 2:
    raise SystemExit(f'островов листа {count}, ждём 2')

inner = ndimage.binary_erosion(island, iterations=6)                  # кромку острова (потёртости по краю) не трогать
spots = ndimage.binary_dilation((amb[..., 1] < 250) & inner, iterations=10) & inner
valid = inner & ~ndimage.binary_dilation(spots, iterations=4)

# заливка: каждое пятно — копия чистого куска того же острова со сдвигом, край с растушёвкой
blob, n = ndimage.label(spots)
res = co.copy()
rng = np.random.default_rng(13)
for i, box in enumerate(ndimage.find_objects(blob), 1):
    pad = 8
    y0, y1 = max(box[0].start - pad, 0), min(box[0].stop + pad, size)
    x0, x1 = max(box[1].start - pad, 0), min(box[1].stop + pad, size)
    mask = ndimage.gaussian_filter((blob[y0:y1, x0:x1] == i).astype(np.float32), 2.0)
    mask = np.maximum(mask, (blob[y0:y1, x0:x1] == i))[..., None]
    h, w = y1 - y0, x1 - x0
    for attempt in range(400):
        r = (max(h, w) + 8) * (1 + attempt // 80)
        a = rng.uniform(0, 2 * np.pi)
        dy, dx = int(r * np.sin(a)), int(r * np.cos(a))
        if y0 + dy < 0 or x0 + dx < 0 or y1 + dy > size or x1 + dx > size:
            continue
        if valid[y0 + dy:y1 + dy, x0 + dx:x1 + dx][mask[..., 0] > 0.05].all():
            break
    else:
        raise SystemExit(f'нет чистого куска для пятна {i} ({w}×{h})')
    res[y0:y1, x0:x1] = res[y0:y1, x0:x1] * (1 - mask) + co[y0 + dy:y1 + dy, x0 + dx:x1 + dx] * mask

amb_out = amb.copy()
amb_out[..., 1][spots] = 255
os.makedirs(out, exist_ok=True)
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), 'RGB').save(os.path.join(out, 'ach_sprut_co.png'))
Image.fromarray(amb_out, 'RGB').save(os.path.join(out, 'ach_sprut_as.png'))
print('пятен', n, 'пикселей', int(spots.sum()))
