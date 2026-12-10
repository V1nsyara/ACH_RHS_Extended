# Typhoon paint schemes for the Chaborz (user, 2026-11-16: "такие же раскраски как у Тайфунов"):
#   green / green_dirt / tan / tan_dirt / grey / grey_dirt, each as _co + _ca like the source schemes.
#
# Paint mask: pixels of the Standard BaseColor that differ from at least one other source scheme (Alternative,
#   Rosgvardia L1/L3, Winter repaint only the paint; rust, rubber, glass, lights, wood, decals are the same in all 5).
# Recolour: target colour x (pixel luminance / median paint luminance) per channel, so the panel detail stays.
# Colours are brought to the Chaborz material (DT 0.5 neutral, diffuse/ambient 1):
#   - green / tan / mud: K4386 paint medians (ACH_Typhoon body: 30,32,25 / 70,64,52, mud 41,36,25). The Typhoon
#     materials have a white DT (x2 diffuse), so linear value x2;
#   - grey: vanilla Qilin Black (CSAT_LSV_01_black_co panels 42.5,43.5,47.5), its rvmat has diffuse 0.4 / ambient 0.5,
#     so linear value x0.45. Same grey as the Typhoons (ACH_Typhoon/src/tools/grey_scheme.js).
# Dirt (no author dirt texture exists for the Chaborz): painted per pixel from its 3D position on the Chassis/Turret:
#   lower body (below ~0.8 m), spray around the wheel arches, dust on up-facing surfaces, broken up by 3D value noise.
# usage: blender -b 00_src.blend -P chaborz_schemes.py -- <source textures dir> <out png dir> [mask preview png]
import bpy, sys, os, math, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = map(os.path.abspath, a[:2]); PREVIEW = a[2] if len(a) > 2 else None
os.makedirs(OUT, exist_ok=True)
K = 1.10
WHEELS = [(0.900, -1.755), (0.902, 1.390), (-0.900, -1.755), (-0.902, 1.390)]     # x, y (scale 1.0), r 0.411
WR, WZ = 0.411 * K, 0.411 * K

def lin(v): v = np.asarray(v, np.float64) / 255; return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
def srgb(l): l = np.asarray(l, np.float64); return 255 * np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 0) ** (1 / 2.4) - 0.055)
TYPHOON = lambda c: srgb(lin(c) * 2.0)                 # Typhoon texture (white DT) -> Chaborz texture (neutral DT)
# Grey hue correction from the in-game test (2026-11-16, user: "серый выглядит тёмно-синим по сравнению с Квиллином"):
#  screenshot medians, same scene: Qilin Black hood 47,47,51; Typhoon grey hood 40,45,52 / K-53949 36,40,46; Chaborz grey
#  hood 45,49,56. In linear terms relative to G the ACH greys came out R x0.82, B x1.12-1.15 against the Qilin, so the
#  texture gets R x1.22, B x0.89 (linear). Same factors in ACH_Typhoon grey_scheme.js.
GREY_CORR = np.array([1.22, 1.0, 0.89])
COLOURS = {'green': TYPHOON([30, 32, 25]), 'tan': TYPHOON([70, 64, 52]), 'grey': srgb(lin([42.5, 43.5, 47.5]) * 0.45 * GREY_CORR)}
MUD = TYPHOON([41, 36, 25])
for k, v in COLOURS.items(): print('colour %s: %s' % (k, ', '.join('%.1f' % x for x in v)))
print('mud: %s' % ', '.join('%.1f' % x for x in MUD))

def load(name):
    img = bpy.data.images.load(os.path.join(SRC, name)); img.colorspace_settings.name = 'Non-Color'
    W, H = img.size; return np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)   # bottom-up rows, as UV
def save(arr, name, alpha):
    H, W = arr.shape[:2]; img = bpy.data.images.new(name, W, H, alpha=alpha); img.colorspace_settings.name = 'Non-Color'
    out = arr.astype(np.float32).copy()
    if not alpha: out[:, :, 3] = 1.0
    img.pixels = out.ravel(); img.filepath_raw = os.path.join(OUT, name + '.png'); img.file_format = 'PNG'
    img.alpha_mode = 'STRAIGHT' if alpha else 'NONE'; img.save(); print('saved', name)

std = load('RU_Chaborz_Standard_BaseColor.png'); H, W = std.shape[:2]
diff = np.zeros((H, W), np.float32)
for s in ['Alternative', 'Rosgvardia_L1', 'Rosgvardia_L3', 'Winter']:
    o = load('RU_Chaborz_%s_BaseColor.png' % s)
    diff = np.maximum(diff, np.abs(o[:, :, :3] - std[:, :, :3]).sum(axis=2) * 255)
rgb = std[:, :, :3] * 255
L = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
chroma = rgb.max(axis=2) - rgb.min(axis=2)
paint = (diff > 30) & (chroma < 45) & (L < 140) & (rgb[:, :, 2] <= np.minimum(rgb[:, :, 0], rgb[:, :, 1]) + 6)
# soft edge: 1 px feather so the recolour does not leave a hard olive rim on the panel borders
pf = paint.astype(np.float32)
pf = np.maximum(pf, 0.5 * np.maximum.reduce([np.roll(pf, 1, 0), np.roll(pf, -1, 0), np.roll(pf, 1, 1), np.roll(pf, -1, 1)]) * (diff > 15))
Lm = float(np.median(L[paint]))
print('paint %.1f %% of the texture, median lum %.1f, median rgb %s' % (paint.mean() * 100, Lm, np.median(rgb[paint], axis=0)))
if PREVIEW:
    pv = std.copy(); pv[paint, :3] = (1.0, 0.0, 1.0); im = bpy.data.images.new('pv', W, H); im.pixels = pv.ravel()
    im.filepath_raw = PREVIEW; im.file_format = 'PNG'; im.save()

# ---- 3D position / normal per texel (Chassis + Turret, RU_Chaborz faces) ----
import bmesh
from bpy_extras import bmesh_utils
pos = np.zeros((H, W, 3), np.float32); nrm = np.zeros((H, W, 3), np.float32); cov = np.zeros((H, W), bool)
isl = np.full((H, W), -1, np.int32); n_isl = 0                       # UV island id per texel (for the clean schemes)
for o in bpy.data.objects:
    if o.type != 'MESH' or not any(m and m.name == 'RU_Chaborz' for m in o.data.materials): continue
    me = o.data; me.calc_loop_triangles(); uvl = me.uv_layers.active.data; mw = o.matrix_world
    mat_ok = [bool(m and m.name == 'RU_Chaborz') for m in me.materials]
    vco = np.array([tuple(mw @ v.co) for v in me.vertices], np.float32)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    face_isl = np.zeros(len(me.polygons), np.int32)
    for k, faces in enumerate(bmesh_utils.bmesh_linked_uv_islands(bm, bm.loops.layers.uv.active)):
        for fc in faces: face_isl[fc.index] = n_isl + k
    n_isl += k + 1; bm.free()
    for t in me.loop_triangles:
        if not mat_ok[t.material_index]: continue
        uv = np.array([[uvl[l].uv.x % 1.0, uvl[l].uv.y % 1.0] for l in t.loops]) * (W, H)
        x0, y0 = np.floor(uv.min(axis=0)).astype(int) - 1; x1, y1 = np.ceil(uv.max(axis=0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0: continue
        px, py = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = uv
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12: continue
        w1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den; w2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
        w3 = 1 - w1 - w2; inside = (w1 >= -0.05) & (w2 >= -0.05) & (w3 >= -0.05)
        if not inside.any(): continue
        P = vco[list(t.vertices)]
        p3 = w1[..., None] * P[0] + w2[..., None] * P[1] + w3[..., None] * P[2]
        n = (mw.to_3x3() @ t.normal).normalized()
        sl = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        pos[sl] = np.where(inside[..., None], p3, pos[sl]); nrm[sl] = np.where(inside[..., None], tuple(n), nrm[sl])
        cov[sl] |= inside; isl[sl] = np.where(inside, face_isl[t.polygon_index], isl[sl])
print('texels with a 3D position: %.1f %%, %d UV islands' % (cov.mean() * 100, n_isl))

# ---- source dirt on the paint, removed in the clean schemes (user, after the in-game test 2026-11-16) ----
# The Standard texture has beige mud splashes, rusty panel edges and scuffs painted over the paint; they are the same in
# all 5 source schemes, so they are not in the paint mask. Painted island = UV island with >= 30 % paint texels; in it,
# every non-paint texel becomes paint except dark parts (L < 40: rubber, grilles, holes), blue/teal, strongly saturated
# lights (chroma > 90) and neutral light parts: bolts, metal strips, gauges (chroma < 14, L > 95).
ids = np.where(cov, isl, n_isl)
cnt = np.bincount(ids.ravel(), minlength=n_isl + 1); pcnt = np.bincount(ids.ravel(), weights=paint.ravel(), minlength=n_isl + 1)
frac = pcnt / np.maximum(cnt, 1); frac[n_isl] = 0
painted_isl = frac[ids] >= 0.30
keep = (L < 40) | (rgb[:, :, 2] > rgb[:, :, 0] + 10) | (chroma > 90) | ((chroma < 14) & (L > 95))
dirt = painted_isl & ~paint & ~keep
def box(a, r):
    c = np.cumsum(np.cumsum(np.pad(a, ((r + 1, r), (r + 1, r))), 0), 1)
    return c[2 * r + 1:, 2 * r + 1:] - c[:-2 * r - 1, 2 * r + 1:] - c[2 * r + 1:, :-2 * r - 1] + c[:-2 * r - 1, :-2 * r - 1]
pw = box(paint.astype(np.float64), 12); Lloc = np.where(pw > 3, box(L * paint, 12) / np.maximum(pw, 1e-6), Lm)
print('source dirt on paint: %.1f %% of the texture, %d of %d islands painted' % (dirt.mean() * 100, (frac[:n_isl] >= 0.3).sum(), n_isl))
if PREVIEW:
    pv = std.copy(); pv[paint, :3] = (1.0, 0.0, 1.0); pv[dirt, :3] = (0.0, 1.0, 1.0); im = bpy.data.images.new('pv2', W, H); im.pixels = pv.ravel()
    im.filepath_raw = PREVIEW.replace('.png', '_dirt.png'); im.file_format = 'PNG'; im.save()

# ---- 3D value noise ----
def vnoise(p, f, seed):
    q = p * f; i = np.floor(q).astype(np.int64); r = q - i; r = r * r * (3 - 2 * r)
    def h(dx, dy, dz):
        x = (i[..., 0] + dx) * 73856093 ^ (i[..., 1] + dy) * 19349663 ^ (i[..., 2] + dz) * 83492791 ^ seed * 2654435761
        x = (x ^ (x >> 13)) * 1274126177; x = x ^ (x >> 16)
        return (x & 0xFFFF).astype(np.float32) / 65535.0
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (r[..., 0] if dx else 1 - r[..., 0]) * (r[..., 1] if dy else 1 - r[..., 1]) * (r[..., 2] if dz else 1 - r[..., 2])
                out = out + w * h(dx, dy, dz)
    return out
def fbm(p, f, seed, octaves=4):
    s, amp, tot = 0, 1.0, 0
    for o in range(octaves): s = s + amp * vnoise(p, f * 2 ** o, seed + o); tot += amp; amp *= 0.5
    return s / tot

z = pos[..., 2]; nz = nrm[..., 2]
low = np.clip((0.85 * K - z) / (0.55 * K), 0, 1) ** 1.3                       # lower body
spray = np.zeros_like(z)
for wx, wy in WHEELS:
    d = np.hypot(pos[..., 1] - wy * K, z - WZ)
    near = np.abs(np.abs(pos[..., 0]) - abs(wx) * K) < 0.45 * K               # wheel side only
    spray = np.maximum(spray, np.where(near & (np.sign(pos[..., 0]) == np.sign(wx)), np.clip(1 - (d - WR) / (0.45 * K), 0, 1), 0))
dust = np.where(nz > 0.6, 0.35, 0.0) * np.clip((1.6 * K - z) / (0.8 * K), 0.3, 1)   # boots / bed floor, roof less
n1 = fbm(pos, 2.5, 11); n2 = fbm(pos, 9.0, 23, 3)
amount = np.maximum.reduce([low, spray * 0.9, dust]) * 1.35 + (n1 - 0.5) * 1.1 + (n2 - 0.5) * 0.45 - 0.25
mud = np.clip(amount * 1.8, 0, 1) * cov
mud = mud * (0.75 + 0.25 * (nz < -0.3))                                          # undersides fully caked
for _ in range(4):                                                               # bleed into the UV gutters (mips)
    nb = np.maximum.reduce([np.roll(mud, 1, 0), np.roll(mud, -1, 0), np.roll(mud, 1, 1), np.roll(mud, -1, 1)])
    mud = np.where(cov, mud, np.maximum(mud, nb * 0.95))
print('mud: mean %.3f, >0.5 on %.1f %% of covered texels' % (mud[cov].mean(), (mud[cov] > 0.5).mean() * 100))
mudcol = MUD[None, None, :] * (0.8 + 0.4 * n2[..., None]) * (L[..., None] / max(Lm, 1)) ** 0.25

alpha = np.where(std[:, :, 3] < 0.5, 0.0, 1.0)
for key, col in COLOURS.items():
    rec = col[None, None, :] * (L[..., None] / Lm)
    rc = rgb * (1 - pf[..., None]) + rec * pf[..., None]                       # dirty base: source dirt kept
    # clean: fine paint detail limited to +-20 % around the local paint level (mixed mud texels); the local level itself
    # (weathering blotches of the source paint, they read as dirt on light colours) flattened to ^0.35; dirt = local level
    lvl = (Lloc / Lm) ** 0.35
    rel = np.clip(L / np.maximum(Lloc, 1), 0.8, 1.2) * lvl
    clean = np.where((paint | dirt)[..., None], col[None, None, :] * np.where(dirt, lvl, rel)[..., None], rgb)
    clean = rgb * (1 - pf[..., None]) + clean * pf[..., None]
    clean = np.where(dirt[..., None], col[None, None, :] * lvl[..., None], clean)
    for suffix, img in (('', clean), ('_dirt', rc * (1 - 0.9 * mud[..., None]) + mudcol * 0.9 * mud[..., None])):
        o = np.zeros((H, W, 4), np.float32); o[..., :3] = np.clip(img / 255, 0, 1); o[..., 3] = 1
        save(o, 'ach_chaborz_m6_%s%s_co' % (key, suffix), alpha=False)
        o[..., 3] = alpha; save(o, 'ach_chaborz_m6_%s%s_ca' % (key, suffix), alpha=True)
