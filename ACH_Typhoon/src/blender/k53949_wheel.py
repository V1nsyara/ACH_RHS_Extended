# KamAZ-53949 wheels: albedo + nohq from the source wheel_albedo.png (the FBX's brown-pink "dusty" rubber).
#   v2 (2026-11-13): recoloured to dark rubber (0.04 + 0.36 x luminance); the source looked pink in game.
#   v18 (2026-11-17, user: "wheels too black"): the K4386 wheel (ACH_Typhoon_KamAZ_wheel_co) has rubber at luminance
#   p50 32 / p90 46 plus a tread normal map; ours was p50 23 / p90 37 on a flat NOHQ -> a black blob. Now
#   0.07 + 0.40 x luminance (p50 ~32, p90 ~47), light dust on the most raised (brightest) parts, and _nohq from the
#   source luminance (tread blocks, sidewall lettering and rim edges get relief).
# Called by k53949_textures.py (section 6) or alone:
# usage: blender -b --factory-startup -P k53949_wheel.py -- <src textures dir> <out dir>
import bpy, sys, os, numpy as np


def box(a, r):
    for ax in (0, 1):
        pad = [(0, 0)] * a.ndim; pad[ax] = (r + 1, r)
        p = np.pad(a, pad, mode='edge'); c = np.cumsum(p, axis=ax, dtype=np.float64)
        hi = [slice(None)] * a.ndim; lo = [slice(None)] * a.ndim
        hi[ax] = slice(2 * r + 1, None); lo[ax] = slice(0, -2 * r - 1)
        a = ((c[tuple(hi)] - c[tuple(lo)]) / (2 * r + 1)).astype(np.float32)
    return a


def wheel(src_dir, out_dir, load, save):
    w = load(os.path.join(src_dir, 'wheel_albedo.png'))[..., :3]
    L = w[..., 0] * 0.299 + w[..., 1] * 0.587 + w[..., 2] * 0.114
    rub = (0.07 + 0.40 * L)[..., None] * np.array([1.0, 0.985, 0.95], np.float32)
    dust = np.clip((box(L, 2) - 0.25) / 0.3, 0, 1)[..., None] * 0.35
    rub = rub * (1 - dust) + np.array([0.33, 0.30, 0.26], np.float32) * dust
    save(rub, os.path.join(out_dir, 'ACH_Typhoon_K53949_wheel_co.png'))
    h = box(L, 1); gx = np.zeros_like(h); gy = np.zeros_like(h)
    gx[:, 1:-1] = h[:, 2:] - h[:, :-2]; gy[1:-1, :] = h[2:, :] - h[:-2, :]
    s = 3.0; nx = -gx * s; ny = gy * s; nz = np.ones_like(h)   # same convention as the body _nohq (k53949_textures.py)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    save(np.dstack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5]), os.path.join(out_dir, 'ACH_Typhoon_K53949_wheel_nohq.png'))
    Lr = 0.299 * rub[..., 0] + 0.587 * rub[..., 1] + 0.114 * rub[..., 2]
    print('wheel albedo p10/p50/p90 %s' % np.round(np.percentile(Lr, [10, 50, 90]) * 255, 1))


if __name__ == '__main__' and '--' in sys.argv:
    argv = sys.argv[sys.argv.index('--') + 1:]

    def load(path):
        im = bpy.data.images.load(path)
        a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        bpy.data.images.remove(im); return a

    def save(a, path):
        h, wd = a.shape[:2]
        if a.shape[2] == 3: a = np.concatenate([a, np.ones((h, wd, 1), np.float32)], 2)
        im = bpy.data.images.new(os.path.basename(path), wd, h, alpha=True)
        im.pixels[:] = np.clip(a, 0, 1).ravel(); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
        bpy.data.images.remove(im); print('saved', path)

    wheel(argv[0], argv[1], load, save)
