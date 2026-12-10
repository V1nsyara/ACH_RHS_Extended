# Этап 9 (2026-12-09): две текстуры.
#   ach_sprut_track_co — гусеница донора без ржавого оттенка (жалоба пользователя «траки выглядят ржавыми»): цвет сведён к серой стали,
#     яркость и рисунок донорские; ставится из config.cpp через hiddenSelections pasoffsetl / pasoffsetp, модель не меняется;
#   ach_sprut_burnt_co — обгоревшая краска своего атласа для выбитых секций решёток (та же развёртка, половина разрешения).
# Вход — PNG из ImageToPAA: bmd34track_co.png (донор) и ach_sprut_co.png (addons/ACH_Sprut/data). Выход — PNG с теми же именами ach_sprut_*.
# python stage9_textures.py <bmd34track_co.png> <ach_sprut_co.png> <папка выхода>
import os
import sys

import numpy as np
from PIL import Image

track_src, paint_src, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)


def lum(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)


# ---------------- гусеница ----------------
img = np.asarray(Image.open(track_src).convert('RGBA'), np.float32)
rgb, alpha = img[..., :3], img[..., 3:]
grey = lum(rgb)[..., None]
# 8 % своего цвета оставлено, чтобы грязь и потёртости не стали мёртво-серыми; лёгкий холодный оттенок гасит коричневый
steel = (grey + (rgb - grey) * 0.08) * np.array([0.96, 0.99, 1.03], np.float32)
# белые поля текстуры (вырезы по альфе) не трогаются
keep = (grey[..., 0] > 235)[..., None]
res = np.where(keep, rgb, np.clip(steel, 0, 255))
Image.fromarray(np.concatenate([res, alpha], -1).astype(np.uint8), 'RGBA').save(os.path.join(out, 'ach_sprut_track_co.png'))


# ---------------- обгоревшая краска ----------------
def noise(size, cell, seed):
    rng = np.random.default_rng(seed)
    n = size // cell + 2
    small = Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8))
    return np.asarray(small.resize((n * cell, n * cell), Image.BICUBIC), np.float32)[:size, :size] / 255.0


paint = Image.open(paint_src).convert('RGB')
size = paint.width // 2
rgb = np.asarray(paint.resize((size, size), Image.LANCZOS), np.float32)
grey = lum(rgb)[..., None]
base = (grey + (rgb - grey) * 0.35) * 0.28                          # выгоревшая краска: темнее и почти без цвета
soot = np.clip((noise(size, 24, 1) * 0.65 + noise(size, 7, 2) * 0.35 - 0.42) * 3.2 + 0.15, 0, 1)[..., None]
res = base * (1 - soot) + np.array([17, 16, 15], np.float32) * soot  # копоть
bare = np.clip((noise(size, 12, 3) * 0.6 + noise(size, 4, 4) * 0.4 - 0.70) * 6.0, 0, 1)[..., None]
res = res * (1 - bare) + np.array([96, 90, 82], np.float32) * bare   # сколы до металла
res += (noise(size, 3, 5) - 0.5)[..., None] * 14
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), 'RGB').save(os.path.join(out, 'ach_sprut_burnt_co.png'))
print('ok', size)
