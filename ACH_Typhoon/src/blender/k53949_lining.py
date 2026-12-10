# KamAZ-53949: procedural wall/ceiling lining of the crew compartment (2026-11-16, user: "the interior is still empty" ->
# chose "wall lining"). Quilted anti-spall liner: olive-grey fabric, diamond stitching, puffed cells, weave, light wear.
# Own texture, nothing copied. Tileable; 1024 px = 0.5 m (LINING_TILE in k53949_furnish.js).
#   ACH_Typhoon_K53949_lining_co.png, ACH_Typhoon_K53949_lining_nohq.png
# usage: blender -b --factory-startup -P k53949_lining.py -- <out dir>
import bpy, sys, os, numpy as np

OUT = sys.argv[sys.argv.index('--') + 1:][0]
N = 1024
CELLS = 6                                   # diamonds per tile edge (~8 cm cells at 0.5 m per tile)
rng = np.random.default_rng(53950)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N


def noise(scale, octaves=4):  # tileable value noise
    out = np.zeros((N, N), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        g = max(2, int(N / scale * 2 ** o))
        lat = rng.random((g, g)).astype(np.float32)
        idx = np.arange(N) * g / N
        i0 = np.floor(idx).astype(int) % g; i1 = (i0 + 1) % g; t = idx - np.floor(idx); t = t * t * (3 - 2 * t)
        a = lat[i0][:, i0] * (1 - t)[None, :] + lat[i0][:, i1] * t[None, :]
        b = lat[i1][:, i0] * (1 - t)[None, :] + lat[i1][:, i1] * t[None, :]
        out += amp * (a * (1 - t)[:, None] + b * t[:, None]); tot += amp; amp *= 0.5
    return out / tot


# diamond lattice: distance to the nearest stitch line (lines u+v = k and u-v = k, periodic)
u = xx * CELLS; v = yy * CELLS
d1 = np.abs(((u + v) % 1.0) - 0.5); d2 = np.abs(((u - v) % 1.0) - 0.5)
edge = 0.5 - np.maximum(d1, d2)              # 0 on the stitch line, 0.5 in the cell centre
puff = np.clip(edge / 0.5, 0, 1) ** 0.6      # rounded cushion
stitch = np.exp(-(edge / 0.012) ** 2)        # stitch groove
dots = (np.sin(((u + v) if True else 0) * 2 * np.pi * 14) > 0.6) * np.exp(-(edge / 0.008) ** 2)  # thread dashes

weave = (np.sin(xx * N * 0.9) * np.sin(yy * N * 0.9)) * 0.5 + 0.5
grain = noise(5, 2)
wear = np.clip((noise(160, 4) - 0.5) * 2.0, 0, 1)
dirt = np.clip((noise(300, 3) - 0.55) * 2.5, 0, 1)

# v12 (user: "верни цвет обшивки"): the colour of the painted interior walls before (Green paint x white DT ~ 64,66,56)
base = np.array([60, 63, 52], np.float32) / 255     # dark olive fabric
col = base[None, None, :] * (0.82 + 0.22 * puff)[..., None]
col *= (0.94 + 0.06 * weave + 0.05 * (grain - 0.5))[..., None]
col *= (1 - 0.45 * stitch)[..., None]
col = col * (1 - (0.12 * wear)[..., None]) + (base * 1.25)[None, None, :] * (0.12 * wear)[..., None]
col = col * (1 - (0.25 * dirt)[..., None]) + np.array([60, 55, 45], np.float32)[None, None, :] / 255 * (0.25 * dirt)[..., None]
col = col * (1 - (0.3 * dots)[..., None]) + np.array([82, 82, 70], np.float32)[None, None, :] / 255 * (0.3 * dots)[..., None]

h = puff * 0.8 - stitch * 0.3 + weave * 0.03 + grain * 0.03
gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
s = 3.0
nx, ny, nz = -gx * s, gy * s, np.ones_like(gx)
ln = np.sqrt(nx * nx + ny * ny + nz * nz)
nrm = np.dstack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5])


def save(a, path):
    a = np.concatenate([a, np.ones((N, N, 1), np.float32)], 2)
    im = bpy.data.images.new(os.path.basename(path), N, N, alpha=True)
    im.pixels[:] = np.clip(a[::-1], 0, 1).ravel(); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    print('saved', path)


os.makedirs(OUT, exist_ok=True)
save(col.astype(np.float32), os.path.join(OUT, 'ACH_Typhoon_K53949_lining_co.png'))
save(nrm.astype(np.float32), os.path.join(OUT, 'ACH_Typhoon_K53949_lining_nohq.png'))
