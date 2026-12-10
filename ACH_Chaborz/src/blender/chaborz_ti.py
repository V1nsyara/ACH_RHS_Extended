# Thermal map ach_chaborz_m6_ti_ca for the chassis texture, after the vanilla LSV_02 (Qilin) _ti_ca (decoded with
# ImageToPAA, 2026-11-16: R = 1 everywhere, G = engine-driven heat: ~0.22 base with surface detail plus bright engine bay /
# exhaust, B = movement-driven heat: tyres only, A = 0).
#   Painted per face by its 3D position (work coords, scale 1.10): engine under the rear bed, exhaust pipes (rear right,
#   low), tyres (B 0.75), rims/hubs (B 0.35). Faces rasterised in UV space; mirrored / shared UVs take the maximum.
# usage: blender -b 00_src.blend -P chaborz_ti.py -- <BaseColor.png> <out png> [size=1024]
import bpy, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
BASE, OUT = a[:2]; N = int(a[2]) if len(a) > 2 else 1024
K = 1.10
ENGINE_C, ENGINE_R = Vector((0.0, 1.45 * K, 0.55 * K)), 0.75 * K           # under the rear cargo platform
EXHAUSTS = [Vector((-0.45 * K, 2.15 * K, 0.42 * K)), Vector((-0.55 * K, 2.15 * K, 0.42 * K))]
WHEELS = {'1_1': (0.900, -1.755), '1_2': (0.902, 1.390), '2_1': (-0.900, -1.755), '2_2': (-0.902, 1.390)}
WR, WW, WZ = 0.411, 0.29, 0.411

img = bpy.data.images.load(BASE); img.colorspace_settings.name = 'Non-Color'; BW, BH = img.size
alb = np.array(img.pixels[:], dtype=np.float32).reshape(BH, BW, 4)
lum = (0.3 * alb[:, :, 0] + 0.59 * alb[:, :, 1] + 0.11 * alb[:, :, 2])
# base G with surface detail, like the Qilin (0.2 + albedo detail), at the TI resolution
ys = (np.arange(N) + 0.5) / N
li = lum[(ys * BH).astype(int)][:, (ys * BW).astype(int)]
G = np.clip(0.20 + 0.10 * (li - li.mean()) / (li.std() + 1e-6) * 0.5, 0.12, 0.30).astype(np.float32)
B = np.zeros((N, N), np.float32)

def heat(c):
    g, b = 0.0, 0.0
    for n, (x, y) in WHEELS.items():
        r = math.hypot(c.y - y, c.z - WZ)
        if abs(c.x - x) <= WW / 2 + 0.03 and r <= WR + 0.01:
            b = 0.75 if r > WR * 0.62 else 0.35                       # tyre / rim + hub (brake heat)
    d = (c - ENGINE_C).length
    if d < ENGINE_R and c.z < 0.95 * K: g = max(g, 0.85 * (1 - d / ENGINE_R) ** 0.6)
    for e in EXHAUSTS:
        d = (c - e).length
        if d < 0.35: g = max(g, 1.0 * (1 - d / 0.35) ** 0.5)
    return g, b

o = next(x for x in bpy.data.objects if x.name.endswith('Chassis'))
me = o.data; me.calc_loop_triangles(); uvl = me.uv_layers.active.data
painted = 0
for t in me.loop_triangles:
    c = sum((me.vertices[i].co for i in t.vertices), Vector()) / 3
    g, b = heat(c)
    if g <= 0 and b <= 0: continue
    uv = np.array([[uvl[l].uv.x % 1.0, uvl[l].uv.y % 1.0] for l in t.loops]) * N
    x0, y0 = np.floor(uv.min(axis=0)).astype(int); x1, y1 = np.ceil(uv.max(axis=0)).astype(int)
    x0, y0 = max(x0 - 1, 0), max(y0 - 1, 0); x1, y1 = min(x1 + 1, N - 1), min(y1 + 1, N - 1)
    if x1 < x0 or y1 < y0: continue
    px, py = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    (ax, ay), (bx, by), (cx, cy) = uv
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(den) < 1e-9: continue
    w1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den; w2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
    inside = (w1 >= -0.02) & (w2 >= -0.02) & (1 - w1 - w2 >= -0.02)
    if not inside.any(): continue
    sl = (slice(y0, y1 + 1), slice(x0, x1 + 1))
    if g > 0: G[sl] = np.where(inside, np.maximum(G[sl], g), G[sl])
    if b > 0: B[sl] = np.where(inside, np.maximum(B[sl], b), B[sl])
    painted += 1
out = np.zeros((N, N, 4), np.float32); out[:, :, 0] = 1.0; out[:, :, 1] = G; out[:, :, 2] = B; out[:, :, 3] = 0.0
im = bpy.data.images.new('ti', N, N, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'
im.pixels = out.ravel(); im.filepath_raw = OUT; im.file_format = 'PNG'; im.save()
print('TI: %d hot triangles; G mean %.3f max %.2f, B >0: %.1f %%' % (painted, G.mean(), G.max(), (B > 0).mean() * 100))
