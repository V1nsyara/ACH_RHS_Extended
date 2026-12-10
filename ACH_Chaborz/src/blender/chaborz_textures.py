# Chaborz M-6 textures from the Broken Arrow PBR set (2048): per scheme _co (opaque) + _ca (alpha cut-outs), shared
# _nohq (green flipped: the source is OpenGL-style, Arma _nohq DirectX-style - checked with probe_normal_convention.py),
# shared _smdi from metallic/roughness, own glass.
#   SMDI: R 1, G specular = 0.05 + 0.30 * metallic (K4386 paint: flat 0.057), B gloss = 1 - roughness (0.05..0.9).
# usage: blender -b --factory-startup -P chaborz_textures.py -- <source textures dir> <out png dir>
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[:2]
os.makedirs(OUT, exist_ok=True)
# The 5 source schemes are no longer shipped (user's decision 2026-11-17: only the ACH_Typhoon schemes of
# chaborz_schemes.py, which reads the source BaseColor PNGs itself). Old list, if ever needed again:
#   {'standard': 'Standard', 'alternative': 'Alternative', 'rosgvardia1': 'Rosgvardia_L1', 'rosgvardia3': 'Rosgvardia_L3', 'winter': 'Winter'}
SCHEMES = {}

def load(name):
    img = bpy.data.images.load(os.path.join(SRC, name)); img.colorspace_settings.name = 'Non-Color'   # raw bytes / 255
    W, H = img.size; return np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
def save(arr, name, alpha=True):
    H, W = arr.shape[:2]; img = bpy.data.images.new(name, W, H, alpha=alpha); img.colorspace_settings.name = 'Non-Color'
    out = arr.copy()
    if not alpha: out[:, :, 3] = 1.0
    img.pixels = out.ravel(); img.filepath_raw = os.path.join(OUT, name + '.png'); img.file_format = 'PNG'
    img.alpha_mode = 'STRAIGHT' if alpha else 'NONE'; img.save()
    print('saved', name, W, H)

for key, src in SCHEMES.items():
    c = load('RU_Chaborz_%s_BaseColor.png' % src)
    save(c, 'ach_chaborz_m6_%s_co' % key, alpha=False)
    ca = c.copy(); ca[:, :, 3] = np.where(ca[:, :, 3] < 0.5, 0.0, 1.0)      # hard cut-outs (alpha test)
    save(ca, 'ach_chaborz_m6_%s_ca' % key, alpha=True)
n = load('RU_Chaborz_Normal.png'); n[:, :, 1] = 1.0 - n[:, :, 1]; n[:, :, 3] = 1.0
save(n, 'ach_chaborz_m6_nohq', alpha=False)
m = load('RU_Chaborz_Metallic.png')[:, :, 0]; r = load('RU_Chaborz_Roughness.png')[:, :, 0]
s = np.ones(m.shape + (4,), dtype=np.float32)
s[:, :, 1] = 0.05 + 0.30 * m; s[:, :, 2] = np.clip(1.0 - r, 0.05, 0.9)
save(s, 'ach_chaborz_m6_smdi', alpha=False)
print('metallic mean %.3f, roughness mean %.3f -> spec mean %.3f gloss mean %.3f' % (m.mean(), r.mean(), s[:, :, 1].mean(), s[:, :, 2].mean()))
g = np.zeros((64, 64, 4), dtype=np.float32); g[:, :] = (0.10, 0.12, 0.12, 0.45)
save(g, 'ach_chaborz_m6_glass_ca', alpha=True)
