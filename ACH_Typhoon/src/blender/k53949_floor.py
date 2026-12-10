# KamAZ-53949: procedural floor texture (2026-11-15, user: "the floor looks like a toy", reference = RHS Tigr floor:
# dark rubber mat with round studs in a hex pattern, dust). Own texture, nothing copied. Tileable.
#   ACH_Typhoon_K53949_floor_co.png  (1024 px = 0.6 m of floor, see FLOOR_TILE in k53949_interior.js)
#   ACH_Typhoon_K53949_floor_nohq.png
# usage: blender -b --factory-startup -P k53949_floor.py -- <out dir>
import bpy, sys, os, numpy as np

OUT = sys.argv[sys.argv.index('--') + 1:][0]
N = 1024
COLS, ROWS = 14, 16                     # 14 studs per row, 16 rows (8 row pairs) -> period fits the tile exactly
sx, sy = N / COLS, N / ROWS
R = 0.40 * sx                           # stud radius (~1.7 cm at 0.6 m per tile)
rng = np.random.default_rng(53949)

yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
# distance to the nearest stud centre (hex lattice: odd rows shifted by half a column), tile-periodic
d = np.full((N, N), 1e9, np.float32)
for r in range(-1, ROWS + 1):
    cy = (r + 0.5) * sy
    for c in range(-1, COLS + 1):
        cx = (c + 0.5 + 0.5 * (r % 2)) * sx
        d = np.minimum(d, np.hypot(xx - cx, yy - cy))


def box(a, r):
    for ax in (0, 1):
        a = sum(np.roll(a, k, axis=ax) for k in range(-r, r + 1)) / (2 * r + 1)
    return a


def noise(scale, octaves=4):  # tileable value noise
    out = np.zeros((N, N), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        g = max(2, int(N / scale * 2 ** o))
        lat = rng.random((g, g)).astype(np.float32)
        idx = (np.arange(N) * g / N)
        i0 = np.floor(idx).astype(int) % g; i1 = (i0 + 1) % g; t = idx - np.floor(idx); t = t * t * (3 - 2 * t)
        a = lat[i0][:, i0] * (1 - t)[None, :] + lat[i0][:, i1] * t[None, :]
        b = lat[i1][:, i0] * (1 - t)[None, :] + lat[i1][:, i1] * t[None, :]
        out += amp * (a * (1 - t)[:, None] + b * t[:, None]); tot += amp; amp *= 0.5
    return out / tot


# height: rounded studs with a soft shoulder, slightly worn tops
stud = np.clip(1 - d / R, 0, 1)
h = np.sqrt(np.clip(1 - (1 - stud) ** 2, 0, 1)) * (stud > 0)
h = box(h, 1)
grain = noise(6, 3)                                  # rubber grain
h_total = h * 0.85 + grain * 0.06

# colour: dark rubber, studs a bit lighter on top, dust in the gaps and in low-frequency patches
dust = np.clip((noise(220, 4) - 0.45) * 2.2, 0, 1)
wear = np.clip((noise(90, 3) - 0.5) * 2.0, 0, 1)
base = np.array([34, 33, 31], np.float32) / 255
top = np.array([58, 56, 52], np.float32) / 255
dustc = np.array([92, 86, 74], np.float32) / 255
col = base[None, None, :] * (1 - h[..., None]) + top[None, None, :] * h[..., None]
col *= (0.9 + 0.2 * grain)[..., None]
gap = 1 - np.clip(h * 3, 0, 1)
col = col * (1 - (0.55 * dust * gap)[..., None]) + dustc[None, None, :] * (0.55 * dust * gap)[..., None]
col = col * (1 - (0.25 * wear * h)[..., None]) + (top * 1.25)[None, None, :] * (0.25 * wear * h)[..., None]

gx = (np.roll(h_total, -1, 1) - np.roll(h_total, 1, 1)); gy = (np.roll(h_total, -1, 0) - np.roll(h_total, 1, 0))
s = 4.0
nx, ny, nz = -gx * s, gy * s, np.ones_like(gx)
ln = np.sqrt(nx * nx + ny * ny + nz * nz)
nrm = np.dstack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5])


def save(a, path):
    a = np.concatenate([a, np.ones((N, N, 1), np.float32)], 2)
    im = bpy.data.images.new(os.path.basename(path), N, N, alpha=True)
    im.pixels[:] = np.clip(a[::-1], 0, 1).ravel(); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    print('saved', path)


os.makedirs(OUT, exist_ok=True)
save(col.astype(np.float32), os.path.join(OUT, 'ACH_Typhoon_K53949_floor_co.png'))
save(nrm.astype(np.float32), os.path.join(OUT, 'ACH_Typhoon_K53949_floor_nohq.png'))
