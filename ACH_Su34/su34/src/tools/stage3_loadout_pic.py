# Этап 3: картинка самолёта сверху для окна подвесок Eden (1024x512, нос влево, как у МиГ-29 RHS).
# node stage2_obj.js <папка>; uv run --no-project --with numpy --with pillow stage3_loadout_pic.py <папка>
# Выход: <папка>/su34_3den_ca.png; в .paa — Pal2PacE.
import json, os, sys
import numpy as np
from PIL import Image

W, H, S = 1024, 512, 2
work = sys.argv[1]
L = json.load(open(os.path.join(work, 'uv.json')))['res 1']
P = np.array(L['points'])                                   # X влево, Y вверх, Z вперёд
used = sorted({i for f in L['faces'] for i in f['p']})
zc = (P[used, 2].min() + P[used, 2].max()) / 2
k = min((W * S * 0.92) / np.ptp(P[used, 2]), (H * S * 0.96) / np.ptp(P[used, 0]))
sx = W * S / 2 - (P[:, 2] - zc) * k                          # нос влево
sy = H * S / 2 - P[:, 0] * -k                                # вид сверху: левое крыло снизу при носе влево
zb = np.full((H * S, W * S), -1e9)
img = np.zeros((H * S, W * S))
light = np.array([0.35, 0.85, 0.4]); light /= np.linalg.norm(light)
for f in L['faces']:
    if f['num'] or f['t'] in ('car_light_flare2_ca', 'none'):
        continue
    n = np.mean(f['n'], 0); n /= np.linalg.norm(n) or 1
    c = 0.45 + 0.5 * max(0.0, float(n @ light))
    for q in range(2, len(f['p'])):
        i = [f['p'][0], f['p'][q - 1], f['p'][q]]
        x, y, h = sx[i], sy[i], P[i, 1]
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-6:
            continue
        X, Y = np.meshgrid(np.arange(max(0, int(x.min())), min(W * S, int(x.max()) + 2)), np.arange(max(0, int(y.min())), min(H * S, int(y.max()) + 2)))
        a = ((y[1] - y[2]) * (X - x[2]) + (x[2] - x[1]) * (Y - y[2])) / d
        b = ((y[2] - y[0]) * (X - x[2]) + (x[0] - x[2]) * (Y - y[2])) / d
        z = a * h[0] + b * h[1] + (1 - a - b) * h[2]
        m = (a >= 0) & (b >= 0) & (a + b <= 1) & (z > zb[Y, X])
        zb[Y[m], X[m]] = z[m]; img[Y[m], X[m]] = c
al = (zb > -1e8).astype(float)
out = np.dstack([img * 255] * 3 + [al * 255]).astype(np.uint8)
Image.fromarray(out, 'RGBA').resize((W, H), Image.LANCZOS).save(os.path.join(work, 'su34_3den_ca.png'))
# где стоят пилоны на картинке — для UIposition
pts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../stage1_points.json')))['pylons']
for i, (px, py, pz) in enumerate(pts, 1):
    print(i, round((W * S / 2 - (-pz - zc) * k) / (W * S), 3), round((H * S / 2 + px * k) / (H * S), 3))
