# Этап 10 (2026-12-17): ach_sprut_wheel_co — катки, ленивцы и звёздочки (атлас RHS БМД-4М rhs_bmd4m_w_co) без ржавчины.
# Жалоба пользователя после теста: «траки покрыты ржавчиной, должны быть чистыми» — по уточнению речь о катках.
#   - краска переводится в оливковый тон корпуса «Спрута» (медиана sprut_hull_co 52/52/36), яркость и рисунок донорские;
#   - рыжие пятна (оттенок < 40°, насыщенность > 0,2) дополнительно сводятся по яркости к окрестности, чтобы не светились;
#   - тёмное (резина бандажей, < ~25 по яркости) остаётся почти нейтральным, без оливкового оттенка.
# Ставится из config.cpp через hiddenSelections camo3 (модель не меняется); rvmat, _nohq и _smdi донорские.
# Вход — PNG из ImageToPAA (rhs_bmd4m_w_co.png); выход — ach_sprut_wheel_co.png.
# uv run --no-project --with numpy --with pillow python -P stage10_wheel_texture.py <rhs_bmd4m_w_co.png> <папка выхода>
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)

img = Image.open(src).convert('RGBA')
a = np.asarray(img, np.float32)
rgb, alpha = a[..., :3], a[..., 3:]
W = np.array([0.299, 0.587, 0.114], np.float32)
lum = rgb @ W

# оттенок и насыщенность
mx, mn = rgb.max(-1), rgb.min(-1)
d = np.maximum(mx - mn, 1e-6)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)


def smooth(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# ржавчина: рыжий оттенок и заметная насыщенность, мягкая маска
rust = (1 - smooth(hue, 32, 45)) * smooth(sat, 0.18, 0.35) * smooth(lum, 18, 30)
rust = np.asarray(Image.fromarray((rust * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255

# яркость ржавых пятен — к окрестности (размытая яркость), но не до конца: остаются следы износа
local = np.asarray(Image.fromarray(np.clip(lum, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32)
lum2 = lum * (1 - 0.7 * rust) + np.minimum(local, lum) * 0.7 * rust

# цвет: оливковый корпуса для краски, почти нейтральный для тёмной резины
olive = np.array([52, 52, 36], np.float32); olive /= olive @ W
neutral = np.array([1.0, 1.0, 0.97], np.float32)
t = smooth(lum2, 22, 42)[..., None]
tint = neutral * (1 - t) + olive * t
grey = lum[..., None]
own = (rgb - grey) * (0.10 * (1 - rust[..., None]))       # 10 % своего цвета вне пятен — грязь не мёртвая
res = lum2[..., None] * tint + own

# чёрный фон атласа (вне островов) не трогается
keep = (mx < 6)[..., None]
res = np.where(keep, rgb, np.clip(res, 0, 255))
Image.fromarray(np.concatenate([res, alpha], -1).astype(np.uint8), 'RGBA').save(os.path.join(out, 'ach_sprut_wheel_co.png'))
print('ok, доля ржавчины', round(float((rust > 0.5).mean()), 4))
